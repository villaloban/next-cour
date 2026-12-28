"""A stand-in for MyAnimeList with invented shows, so tests need no internet."""

from nextcour.errors import list_not_available
from nextcour.domain.models import RatedShow, Show


def make_show(show_id, title, genres, mean=7.5, members=1000, start="2020-01-01"):
    show = Show(show_id, title, genres)
    show.mean = mean
    show.members = members
    show.start_date = start
    show.media_type = "tv"
    show.episodes = 12
    show.nsfw_label = "white"
    show.synopsis = "An invented show used for testing."
    return show


def make_catalog_shows():
    return [
        make_show(1, "Lanterns of the Deep", ["Drama", "Mystery"], 8.4, 9000),
        make_show(2, "Clockwork Tide", ["Sci-Fi", "Time Travel", "Drama"], 8.8, 8800),
        make_show(3, "Paper Satellite", ["Sci-Fi", "Slice of Life"], 7.9, 8000),
        make_show(4, "Goalpost Summer", ["Sports", "Comedy"], 7.7, 7600),
        make_show(5, "Second Serve", ["Sports", "School"], 7.8, 7000),
        make_show(6, "The Hours We Borrowed", ["Time Travel", "Drama"], 8.1, 6500),
        make_show(7, "Kitchen at the End of the Line", ["Slice of Life", "Gourmet"], 8.0, 6000),
        make_show(8, "Ninth Bell Detective", ["Mystery", "Suspense"], 8.2, 5500),
        make_show(9, "Rooftop Astronomers", ["School", "Slice of Life", "Romance"], 7.6, 5000),
        make_show(10, "Iron Orchard", ["Sci-Fi", "Action", "Drama"], 7.4, 4800),
        make_show(11, "Clockwork Tide Season 2", ["Sci-Fi", "Time Travel"], 8.9, 8700, "2023-01-01"),
        make_show(12, "Moth and Ember", ["Fantasy", "Romance"], 7.9, 4400),
        make_show(13, "Tomorrow Repeats", ["Time Travel", "Suspense"], 7.5, 4000),
        make_show(14, "Saltwater Knights", ["Fantasy", "Action"], 7.2, 3900),
        make_show(15, "Quiet Frequency", ["Drama", "Music"], 8.3, 3500),
    ]


class FakeClient:
    def __init__(self):
        self.shows = make_catalog_shows()
        self.popular_calls = 0
        self.error = None

    def fetch_popular(self, limit, offset):
        self.popular_calls = self.popular_calls + 1
        if self.error is not None:
            raise self.error
        return self.shows[offset:offset + limit]

    def fetch_user_list(self, username):
        if username == "missing":
            raise list_not_available()
        if username == "unscored":
            return [RatedShow(self.shows[0], 0)]
        if username == "crash":
            raise RuntimeError("secret detail about crash")
        return [
            RatedShow(self.shows[1], 10),
            RatedShow(self.shows[0], 9),
            RatedShow(self.shows[3], 3),
            RatedShow(self.shows[8], 0),
        ]
