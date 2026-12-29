import pytest
import requests

from fakes import FakeClient, make_show
from nextcour import create_app
from nextcour.config import Config, ConfigError, load_config
from nextcour.errors import AppError, source_unavailable
from nextcour.data.mal_client import MalClient, safe_image_url

URL = "/api/v1/recommendations"


def make_config(header=""):
    return Config("test-secret-id", "help@example.com", "Test Operator", header)


@pytest.fixture
def fake():
    return FakeClient()


@pytest.fixture
def web(fake):
    return create_app(make_config(), fake).test_client()


def test_username_and_favorites_work(web):
    response = web.post(URL, json={"username": "good_name"})
    assert response.status_code == 200
    assert len(response.json["recommendations"]) > 0
    response = web.post(URL, json={"favoriteIds": [1, 2, 6], "hiddenIds": [13]})
    assert response.status_code == 200
    for item in response.json["recommendations"]:
        assert item["show"]["id"] not in [1, 2, 6, 13]


@pytest.mark.parametrize("name", [
    "", "a", "x" * 17, "../../etc", "a/b", "a?b=c", "name\n", "@me", "é" * 4,
    "<script>", None, 5, ["ab"], {"a": 1},
])
def test_hostile_usernames_are_refused(web, name):
    assert web.post(URL, json={"username": name}).status_code == 400


@pytest.mark.parametrize("body", [
    None, [], "text", {}, {"username": "ok_name", "favoriteIds": [1, 2, 3]},
    {"favoriteIds": [1, 2]}, {"favoriteIds": [1, 1, 1]}, {"favoriteIds": "123"},
    {"favoriteIds": [True, 2, 3]}, {"favoriteIds": [-1, 2, 3]},
    {"favoriteIds": [1.5, 2, 3]}, {"favoriteIds": list(range(1, 40))},
    {"username": "ok_name", "hiddenIds": {"a": 1}},
    {"username": "ok_name", "hiddenIds": list(range(1, 600))},
    {"favoriteIds": [901, 902, 903]},
])
def test_bad_bodies_are_refused(web, body):
    assert web.post(URL, json=body).status_code == 400


def test_recent_ids_are_checked(web):
    good = {"favoriteIds": [1, 2, 6], "recentIds": [13]}
    assert web.post(URL, json=good).status_code == 200
    for bad in ["x", [0], list(range(1, 300))]:
        body = {"favoriteIds": [1, 2, 6], "recentIds": bad}
        assert web.post(URL, json=body).status_code == 400


def test_english_titles_are_shown_and_both_can_be_searched(fake):
    fake.shows[0].title = "Shinkai no Akari"
    fake.shows[0].english_title = "Lanterns of the Deep"
    web = create_app(make_config(), fake).test_client()
    for text in ["shinkai", "lanterns"]:
        found = web.get("/api/v1/shows?q=" + text).json["shows"]
        assert found[0]["title"] == "Lanterns of the Deep"


def test_browsing_goes_page_by_page(fake):
    for number in range(130):
        fake.shows.append(make_show(500 + number, "Tale " + "x" * number, ["Drama"]))
    web = create_app(make_config(), fake).test_client()
    seen = []
    start = 0
    has_more = True
    while has_more:
        page = web.get("/api/v1/shows?start=" + str(start)).json
        for show in page["shows"]:
            seen.append(show["id"])
        has_more = page["hasMore"]
        start = start + len(page["shows"])
    assert len(seen) == len(set(seen))
    assert len(seen) > 120
    past_the_end = web.get("/api/v1/shows?start=9999").json
    assert past_the_end == {"shows": [], "hasMore": False}


@pytest.mark.parametrize("start", ["-1", "x", "1.5", "99999", "", "1;2", "\u0661"])
def test_bad_page_starts_are_refused(web, start):
    assert web.get("/api/v1/shows", query_string={"start": start}).status_code == 400


def test_broken_json_and_huge_bodies(web):
    response = web.post(URL, data="{oops", content_type="application/json")
    assert response.status_code == 400
    response = web.post(URL, data="x" * 50000, content_type="application/json")
    assert response.status_code in [400, 413]


def test_friendly_errors(web, fake):
    assert web.post(URL, json={"username": "missing"}).status_code == 404
    response = web.post(URL, json={"username": "unscored"})
    assert response.json["error"]["code"] == "not_enough_ratings"


def test_outage_returns_503(fake):
    fake.error = source_unavailable()
    web = create_app(make_config(), fake).test_client()
    assert web.get("/api/v1/shows").status_code == 503


def test_crashes_reveal_nothing(web, caplog):
    response = web.post(URL, json={"username": "crash"})
    assert response.status_code == 500
    assert "secret" not in response.get_data(as_text=True)
    assert "secret" not in caplog.text


def test_rate_limit_and_fake_ip_header(fake):
    web = create_app(make_config("CF-Connecting-IP"), fake).test_client()
    codes = []
    for number in range(12):
        headers = {
            "CF-Connecting-IP": "203.0.113.5",
            "X-Forwarded-For": "198.51.100." + str(number),
        }
        response = web.post(URL, json={"username": "good_name"}, headers=headers)
        codes.append(response.status_code)
    assert codes[9] == 200
    assert codes[10] == 429
    other = web.post(URL, json={"username": "good_name"},
                     headers={"CF-Connecting-IP": "203.0.113.6"})
    assert other.status_code == 200


def test_shared_limit_stops_many_addresses(fake):
    web = create_app(make_config("CF-Connecting-IP"), fake).test_client()
    last = None
    for number in range(121):
        headers = {"CF-Connecting-IP": "203.0.113." + str(number)}
        last = web.post(URL, json={"username": "good_name"}, headers=headers)
    assert last.status_code == 429


def test_search_pages_and_headers(web):
    response = web.get("/api/v1/shows?q=clockwork")
    assert len(response.json["shows"]) == 1
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    for page in ["/privacy", "/support"]:
        text = web.get(page).get_data(as_text=True)
        assert "help@example.com" in text
        assert "test-secret-id" not in text


def test_missing_settings_stop_the_server(monkeypatch):
    monkeypatch.delenv("MAL_CLIENT_ID", raising=False)
    with pytest.raises(ConfigError):
        load_config()


def test_only_trusted_images():
    good = "https://cdn.myanimelist.net/images/a.jpg"
    assert safe_image_url(good) == good
    assert safe_image_url("http://cdn.myanimelist.net/a.jpg") is None
    assert safe_image_url("https://cdn.myanimelist.net.evil.com/a.jpg") is None
    assert safe_image_url("https://evil.com@evil.org/a.jpg") is None


class FakeResponse:
    def __init__(self, status, body):
        self.status_code = status
        self.body = body

    def json(self):
        if self.body is None:
            raise ValueError("not json")
        return self.body


def test_client_pages_safely_and_reads_the_documented_format(monkeypatch):
    calls = []

    def fake_get(url, params, headers, timeout, allow_redirects):
        calls.append([url, params["offset"]])
        assert headers["X-MAL-CLIENT-ID"] == "abc"
        assert allow_redirects is False
        assert params["nsfw"] == "true"
        node = {"id": 5, "title": "T", "genres": [{"id": 1, "name": "Drama"}], "nsfw": "gray",
                "alternative_titles": {"en": "English T", "ja": "x", "synonyms": []}}
        body = {"data": [{"node": node, "list_status": {"score": 8}}], "paging": {}}
        if len(calls) == 1:
            body["paging"]["next"] = "https://evil.example/steal"
        return FakeResponse(200, body)

    monkeypatch.setattr(requests, "get", fake_get)
    found = MalClient("abc").fetch_user_list("name")
    assert found[0].score == 8
    assert found[0].show.genres == ["Drama"]
    assert found[0].show.title == "T"
    assert found[0].show.nsfw_label == "gray"
    assert found[0].show.display_title() == "English T"
    assert len(calls) == 2
    assert calls[1] == ["https://api.myanimelist.net/v2/users/name/animelist", 1000]


@pytest.mark.parametrize("status,body,expected", [
    (403, {}, 404), (404, {}, 404), (500, {}, 503), (200, None, 503), (200, [], 503),
])
def test_client_errors(monkeypatch, status, body, expected):
    monkeypatch.setattr(requests, "get", lambda *a, **k: FakeResponse(status, body))
    with pytest.raises(AppError) as caught:
        MalClient("abc").fetch_user_list("name")
    assert caught.value.status == expected

@pytest.mark.parametrize(
    "source",
    [
        {"username": "testuser"},
        {"favoriteIds": [1, 2, 4]},
    ]
)
def test_api_required_genres(web, source):

    # Arrange
    body = {
        **source,
        "preferences": {
            "requiredGenres": ["Drama"]
        }
    }

    # Act
    response = web.post(URL, json=body)

    # Assert
    assert response.status_code == 200

    results = response.json["recommendations"]

    assert len(results) > 0

    for result in results:
        assert "Drama" in result["show"]["genres"]

@pytest.mark.parametrize(
    "preferences",
    [
        {"minRating": "banana"},
        {"minRating": 11.0},
        {"minRating": -1.0},
        {"maxEpisodes": True},
        {"minEpisodes": -5},
        {"minEpisodes": 50, "maxEpisodes": 12},
        {"requiredGenres": "Action"},
        {"requiredGenres": ["Action", 5]},
        {"requiredGenres": ["   "]},
        {"minYear": 2020, "maxYear": 2010},
        {"unknownField": 100},
        {
            "requiredGenres": ["Action"],
            "excludedGenres": ["ACTION"]
        },
        [],
        "invalid",
        42,
        True,
    ]
)
def test_api_invalid_preferences(web, preferences):

    body = {
        "username": "testuser",
        "preferences": preferences
    }

    response = web.post(URL, json=body)

    assert response.status_code == 400

def test_api_min_rating(web):
    body = {
        "username": "testuser",
        "preferences": {
            "minRating": 8.0
        }
    }

    response = web.post(URL, json=body)

    assert response.status_code == 200

    results = response.json["recommendations"]

    assert len(results) > 0

    for result in results:
        assert result["show"]["mean"] is not None
        assert result["show"]["mean"] >= 8.0

def test_api_no_matching_shows(web):
    body = {
        "username": "testuser",
        "preferences": {
            "minRating": 10.0
        }
    }

    response = web.post(URL, json=body)

    assert response.status_code == 200

    results = response.json["recommendations"]

    assert len(results) == 0

def test_api_without_preferences(web):
    body = {
        "username": "testuser"
    }

    response = web.post(URL, json=body)

    assert response.status_code == 200

    results = response.json["recommendations"]

    assert len(results) > 0

@pytest.mark.parametrize(
    "source",
    [
        {"username": "testuser"},
        {"favoriteIds": [1, 2, 4]},
    ]
)
def test_api_preferred_genres(web, source):

    body = {
        **source,
        "preferences": {
            "preferredGenres": ["Drama", "Mystery"]
        }
    }

    response = web.post(URL, json=body)

    assert response.status_code == 200
    assert len(response.json["recommendations"]) > 0

@pytest.mark.parametrize(
    "genres",
    [
        "Action",
        [123],
        [True],
        ["   "],
        ["Action", None],
        None,
    ]
)
def test_api_invalid_preferred_genres(web, genres):

    body = {
        "username": "testuser",
        "preferences": {
            "preferredGenres": genres
        }
    }

    response = web.post(URL, json=body)

    assert response.status_code == 400