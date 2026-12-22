import random

from fakes import make_catalog_shows, make_show
from nextcour.catalog import Catalog
from nextcour.errors import source_unavailable
from nextcour.franchise import first_entries, franchise_key
from nextcour.models import RatedShow
from nextcour.recommender import recommend


class NoLuck:
    """Makes the random parts predictable."""

    def uniform(self, low, high):
        return 0

    def shuffle(self, items):
        pass


def ids_of(results):
    ids = []
    for result in results:
        ids.append(result.show.id)
    return ids


def rated_sample(shows):
    return [RatedShow(shows[1], 10), RatedShow(shows[0], 9), RatedShow(shows[3], 3)]


def known_sample(shows):
    return [shows[0], shows[1], shows[3]]


def test_liked_genres_rank_above_disliked_genres():
    shows = make_catalog_shows()
    results = recommend(
        rated_sample(shows), known_sample(shows), shows, [], 30, [], NoLuck()
    )
    ids = ids_of(results)
    assert ids[0] == 6
    if 5 in ids:
        assert ids.index(5) > ids.index(6)


def test_never_recommends_known_sequels_or_hidden_shows():
    shows = make_catalog_shows()
    ids = ids_of(recommend(rated_sample(shows), known_sample(shows), shows, [6], 30))
    for banned in [1, 2, 4, 6, 11]:
        assert banned not in ids


def test_reason_names_a_show_the_person_liked():
    shows = make_catalog_shows()
    results = recommend(rated_sample(shows), known_sample(shows), shows, [], 30)
    for result in results:
        assert result.reason["showId"] in [1, 2]
        for genre in result.reason["sharedGenres"]:
            assert genre in result.show.genres


def test_same_score_everywhere_still_works():
    shows = make_catalog_shows()
    rated = [RatedShow(shows[0], 5), RatedShow(shows[1], 5), RatedShow(shows[2], 5)]
    recommend(rated, shows[0:3], shows, [], 5)
    favorites = [RatedShow(shows[1], 10), RatedShow(shows[5], 10), RatedShow(shows[0], 10)]
    results = recommend(favorites, [shows[1], shows[5], shows[0]], shows, [], 5)
    assert len(results) > 0


def test_franchises():
    assert franchise_key("Clockwork Tide Season 2") == franchise_key("Clockwork Tide")
    assert franchise_key("Clockwork Tide 2nd Season") == franchise_key("Clockwork Tide")
    assert franchise_key("Clockwork Tide III") == franchise_key("Clockwork Tide")
    assert franchise_key("Part 2") != ""
    later = make_show(1, "Moth 2", ["Drama"], start="2022")
    first = make_show(2, "Moth", ["Drama"], start="2019")
    assert first_entries([later, first]) == [first]


class CountingClient:
    def __init__(self):
        self.calls = 0
        self.broken = False

    def fetch_popular(self, limit, offset):
        self.calls = self.calls + 1
        if self.broken:
            raise source_unavailable()
        adult = make_show(50, "Not Allowed", ["Ecchi"])
        mature = make_show(51, "Also Not Allowed", ["Drama"])
        mature.age_rating = "r+"
        return [make_show(1, "Fine", ["Drama"]), adult, mature]


def test_catalog_filters_caches_and_survives_an_outage():
    now = [0]
    client = CountingClient()
    catalog = Catalog(client, clock=lambda: now[0])
    assert len(catalog.get_shows(False)) == 1
    catalog.get_shows(False)
    assert client.calls == 3
    client.broken = True
    now[0] = 25 * 60 * 60
    assert len(catalog.get_shows(False)) == 1


def test_visitors_do_not_wait_during_a_refresh():
    now = [0]
    client = CountingClient()
    catalog = Catalog(client, clock=lambda: now[0])
    catalog.get_shows(False)
    now[0] = 25 * 60 * 60
    # Pretend that someone else is refreshing right now.
    catalog.lock.acquire()
    assert len(catalog.get_shows(False)) == 1
    assert client.calls == 3
    catalog.lock.release()
    catalog.get_shows(False)
    assert client.calls == 6


def big_catalog():
    genres = ["Drama", "Mystery", "Sci-Fi", "Time Travel", "Romance", "Music"]
    shows = []
    for number in range(200):
        first = genres[number % 6]
        second = genres[(number // 6 + 1) % 6]
        shows.append(make_show(1000 + number, "Story " + chr(97 + number % 26) * 5 + str(number) + "x", [first, second]))
    return shows


def liked_list():
    rated = []
    for number in range(12):
        genres = [["Drama"], ["Mystery"], ["Sci-Fi", "Drama"], ["Romance"]][number % 4]
        rated.append(RatedShow(make_show(number + 1, "Liked " + chr(97 + number) * 4, genres), 8 + number % 3))
    return rated


def test_asking_again_gives_new_picks():
    first = ids_of(recommend(liked_list(), [], big_catalog(), [], 20))
    second = ids_of(recommend(liked_list(), [], big_catalog(), [], 20, first))
    assert len(second) == 20
    assert set(first).isdisjoint(second)


def test_picks_change_even_without_a_history():
    first = ids_of(recommend(liked_list(), [], big_catalog(), [], 20, [], random.Random(1)))
    second = ids_of(recommend(liked_list(), [], big_catalog(), [], 20, [], random.Random(2)))
    assert first != second


def test_reasons_cover_many_liked_shows():
    results = recommend(liked_list(), [], big_catalog(), [], 20, [], random.Random(3))
    counts = {}
    for result in results:
        show_id = result.reason["showId"]
        counts[show_id] = counts.get(show_id, 0) + 1
    assert len(results) == 20
    assert max(counts.values()) <= 4
    assert len(counts) >= 7


def test_recent_shows_come_back_when_nothing_else_is_left():
    shows = big_catalog()[0:20]
    every_id = []
    for show in shows:
        every_id.append(show.id)
    assert len(recommend(liked_list(), [], shows, [], 10, every_id)) == 10
