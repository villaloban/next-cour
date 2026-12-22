"""Connects the API client, the catalog and the recommender."""

from nextcour.audience import is_suitable
from nextcour.errors import invalid_input, not_enough_ratings
from nextcour.models import RatedShow
from nextcour.recommender import merge_seasons, recommend

RESULT_COUNT = 20
MIN_RATED = 3
FAVORITE_SCORE = 10


class RecommendationService:
    def __init__(self, client, catalog):
        self.client = client
        self.catalog = catalog

    def for_username(self, username, hidden_ids, recent_ids, mature_allowed):
        """The list is used inside this function and then forgotten."""
        user_list = self.client.fetch_user_list(username)
        rated_shows = []
        known_shows = []
        for entry in user_list:
            known_shows.append(entry.show)
            # With mature shows off, don't learn from them or name them either.
            if entry.score > 0 and is_suitable(entry.show, mature_allowed):
                rated_shows.append(entry)
        rated_shows = merge_seasons(rated_shows)
        if len(rated_shows) < MIN_RATED:
            raise not_enough_ratings()
        shows = self.catalog.get_shows(mature_allowed)
        return recommend(
            rated_shows, known_shows, shows, hidden_ids, RESULT_COUNT, recent_ids
        )

    def for_favorites(self, favorite_ids, hidden_ids, recent_ids, mature_allowed):
        favorites = self.catalog.find_many(favorite_ids, mature_allowed)
        if len(favorites) < MIN_RATED:
            raise invalid_input("Some of those shows are no longer available.")
        rated_shows = []
        for show in favorites:
            rated_shows.append(RatedShow(show, FAVORITE_SCORE))
        shows = self.catalog.get_shows(mature_allowed)
        return recommend(
            rated_shows, favorites, shows, hidden_ids, RESULT_COUNT, recent_ids
        )
