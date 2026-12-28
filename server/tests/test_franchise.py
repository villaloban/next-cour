"""Uses real titles, because season names are messier than you'd expect."""

import pytest

from fakes import make_catalog_shows, make_show
from nextcour.domain.franchise import KnownSeries, franchise_key, group_by_franchise
from nextcour.domain.models import RatedShow
from nextcour.domain.recommender import merge_seasons, recommend, taste_profile

SERIES = [
    ["Gintama", "Gintama'", "Gintama': Enchousen", "Gintama°", "Gintama.",
     "Gintama. Porori-hen", "Gintama. Shirogane no Tamashii-hen",
     "Gintama. Shirogane no Tamashii-hen - Kouhan-sen", "Gintama: The Final"],
    ["Yahari Ore no Seishun Love Comedy wa Machigatteiru.",
     "Yahari Ore no Seishun Love Comedy wa Machigatteiru. Zoku",
     "Yahari Ore no Seishun Love Comedy wa Machigatteiru. Kan"],
    ["Kaguya-sama wa Kokurasetai: Tensai-tachi no Renai Zunousen",
     "Kaguya-sama wa Kokurasetai? Tensai-tachi no Renai Zunousen",
     "Kaguya-sama wa Kokurasetai: Ultra Romantic"],
    ["High School DxD", "High School DxD New", "High School DxD BorN",
     "High School DxD OVA", "High School DxD Hero"],
    ["Re:Zero kara Hajimeru Isekai Seikatsu",
     "Re:Zero kara Hajimeru Isekai Seikatsu 2nd Season",
     "Re:Zero kara Hajimeru Isekai Seikatsu 2nd Season Part 2"],
    ["Trinity Seven", "Trinity Seven Movie 1: Eternity Library to Alchemic Girl"],
    ["Kizumonogatari I: Tekketsu-hen", "Kizumonogatari II: Nekketsu-hen",
     "Kizumonogatari III: Reiketsu-hen"],
    ["Shinmai Maou no Testament", "Shinmai Maou no Testament Burst",
     "Shinmai Maou no Testament: Toujou Basara no Hard Sweet na Nichijou"],
    ["5-toubun no Hanayome", "5-toubun no Hanayome ∬"],
    ["Nisekoi", "Nisekoi:"],
    ["86", "86 Part 2"],
    ["Naruto", "Naruto: Shippuuden"],
    ["Chuunibyou demo Koi ga Shitai!", "Chuunibyou demo Koi ga Shitai! Ren"],
    ["Shokugeki no Souma", "Shokugeki no Souma: Ni no Sara",
     "Shokugeki no Souma: San no Sara - Tootsuki Ressha-hen"],
    ["Kono Subarashii Sekai ni Shukufuku wo!",
     "Kono Subarashii Sekai ni Shukufuku wo! 2",
     "Kono Subarashii Sekai ni Shukufuku wo! 2: Kono Subarashii Geijutsu ni Shukufuku wo!"],
    ["Boruto: Naruto Next Generations"], ["One Piece"], ["Ao Ashi"],
    ["Blue Period"], ["Kimi no Na wa."], ["Kimi no Suizou wo Tabetai"],
    ["Monster Musume no Iru Nichijou"], ["Monster Musume no Oishasan"],
    ["Dr. Stone", "Dr. Stone: Stone Wars"], ["Dr. Slump"],
    ["Fate/Zero", "Fate/Zero 2nd Season"], ["Isekai Quartet"],
    ["Mahouka Koukou no Rettousei", "Mahouka Koukou no Rettousei: Raihousha-hen"],
]


def test_real_series_group_exactly():
    shows = []
    expected = []
    for titles in SERIES:
        expected.append(sorted(titles))
        for title in titles:
            shows.append(make_show(len(shows) + 1, title, ["Drama"]))
    found = []
    for group in group_by_franchise(shows):
        titles = []
        for show in group:
            titles.append(show.title)
        found.append(sorted(titles))
    assert sorted(found) == sorted(expected)


@pytest.mark.parametrize("first,second", [
    ("Dr. Stone", "Dr. Slump"),
    ("Dragon Ball", "Dragon Quest"),
    ("Monster Musume no Iru Nichijou", "Monster Musume no Oishasan"),
])
def test_different_shows_stay_apart(first, second):
    known = KnownSeries([franchise_key(first)])
    assert not known.includes(franchise_key(second))


def test_a_long_series_counts_once_and_is_averaged():
    rated = []
    for number, title in enumerate(SERIES[0]):
        show = make_show(100 + number, title, ["Comedy"], start="20" + str(10 + number))
        rated.append(RatedShow(show, 10))
    rated.append(RatedShow(make_show(200, "Blue Period", ["Drama"]), 10))
    merged = merge_seasons(rated)
    assert len(merged) == 2
    assert merged[0].show.title in ["Gintama", "Blue Period"]
    weights = taste_profile(merged, 7)
    assert weights["Comedy"] == weights["Drama"]

    first = make_show(1, "Naruto", ["Action"], start="2002")
    second = make_show(2, "Naruto: Shippuuden", ["Action"], start="2007")
    merged = merge_seasons([RatedShow(second, 8), RatedShow(first, 7)])
    assert merged[0].score == 7.5
    assert merged[0].show.title == "Naruto"


def test_spin_offs_of_a_watched_series_are_not_recommended():
    shows = make_catalog_shows()
    shows.append(make_show(50, "High School DxD New", ["Drama", "Time Travel"], 9.5))
    watched = make_show(51, "High School DxD", ["Drama"])
    rated = [RatedShow(shows[1], 10), RatedShow(shows[0], 9), RatedShow(shows[3], 3)]
    known = [shows[0], shows[1], shows[3], watched]
    for result in recommend(rated, known, shows, [], 30):
        assert result.show.id != 50


@pytest.mark.parametrize("listed,candidate", [
    ("High School DxD", "High School DxD New"),
    ("High School DxD New", "High School DxD"),
    ("Haikyuu!!", "Haikyuu!! Second Season"),
])
def test_a_series_on_the_list_is_recognized(listed, candidate):
    known = KnownSeries([franchise_key(listed)])
    assert known.includes(franchise_key(candidate))


def test_two_different_long_names_are_not_joined():
    known = KnownSeries([franchise_key("High School DxD New")])
    assert not known.includes(franchise_key("High School DxD Hero"))
