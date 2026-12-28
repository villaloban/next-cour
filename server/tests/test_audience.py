import pytest

from fakes import FakeClient, make_show
from nextcour import create_app
from nextcour.domain.audience import is_suitable
from nextcour.config import Config
from nextcour.domain.models import RatedShow

URL = "/api/v1/recommendations"
SAFE = 1
ECCHI = 70
NUDITY = 71
UNSURE = 72
EXPLICIT = [80, 81, 82, 83, 84]


class MixedClient(FakeClient):
    def __init__(self):
        super().__init__()
        extra = [
            [ECCHI, "Ecchi", "", "white"],
            [NUDITY, "Drama", "r+", "white"],
            [UNSURE, "Drama", "", "gray"],
            [80, "Hentai", "", "white"],
            [81, "Erotica", "", "white"],
            [82, "Drama", "rx", "white"],
            [83, "Drama", "", "black"],
            [84, "Drama", "", ""],
        ]
        for row in extra:
            show = make_show(row[0], "Extra " + "abcdefgh"[row[0] % 8] * 5, [row[1], "Drama"])
            show.age_rating = row[2]
            show.nsfw_label = row[3]
            self.shows.append(show)

    def fetch_user_list(self, username):
        everything = super().fetch_user_list(username)
        for show in self.shows:
            if show.id in [ECCHI] + EXPLICIT:
                everything.append(RatedShow(show, 10))
        return everything


@pytest.fixture
def web():
    config = Config("id", "help@example.com", "Test Operator", "")
    return create_app(config, MixedClient()).test_client()


def browse(web, query):
    ids = []
    for show in web.get("/api/v1/shows" + query).json["shows"]:
        ids.append(show["id"])
    return ids


def picks(web, body):
    ids = []
    for item in web.post(URL, json=body).json["recommendations"]:
        ids.append(item["show"]["id"])
        ids.append(item["reason"]["showId"])
    return ids


def test_mature_is_off_unless_asked_for(web):
    for ids in [browse(web, ""), browse(web, "?mature=0"),
                picks(web, {"username": "good_name"}),
                picks(web, {"favoriteIds": [1, 2, 6]})]:
        assert SAFE in ids
        for hidden in [ECCHI, NUDITY, UNSURE] + EXPLICIT:
            assert hidden not in ids


def test_turning_it_on_adds_mature_but_never_explicit(web):
    ids = browse(web, "?mature=1")
    for wanted in [SAFE, ECCHI, NUDITY, UNSURE]:
        assert wanted in ids
    named = picks(web, {"username": "good_name", "mature": True})
    assert NUDITY in named
    for blocked in EXPLICIT:
        assert blocked not in ids
        assert blocked not in named


def test_a_mature_show_already_on_the_list_is_not_recommended(web):
    results = web.post(URL, json={"username": "good_name", "mature": True}).json
    for item in results["recommendations"]:
        assert item["show"]["id"] != ECCHI


def test_mature_favorites_need_the_setting(web):
    body = {"favoriteIds": [ECCHI, NUDITY, UNSURE]}
    assert web.post(URL, json=body).status_code == 400
    body["mature"] = True
    assert web.post(URL, json=body).status_code == 200


@pytest.mark.parametrize("value", ["true", 1, None, "yes", []])
def test_only_a_real_true_turns_it_on(web, value):
    body = {"favoriteIds": [1, 2, 6], "mature": value}
    assert web.post(URL, json=body).status_code == 400
    response = web.get("/api/v1/shows", query_string={"mature": "yes"})
    assert response.status_code == 400


def test_a_show_without_a_label_is_blocked():
    show = make_show(1, "Unknown", ["Drama"])
    show.nsfw_label = ""
    assert not is_suitable(show, True)
