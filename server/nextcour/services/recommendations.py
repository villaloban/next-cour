"""Connects the API client, the catalog and the recommender."""

from nextcour.domain.audience import is_suitable
from nextcour.errors import invalid_input, not_enough_ratings
from nextcour.domain.models import RatedShow
from nextcour.domain.recommender import merge_seasons, recommend

RESULT_COUNT = 20
MIN_RATED = 3
FAVORITE_SCORE = 10


class RecommendationService:
    def __init__(self, client, catalog):
        self.client = client
        self.catalog = catalog

    def for_username(
        self,
        username,
        hidden_ids,
        recent_ids,
        mature_allowed,
        preferences=None  # NEW
    ):
        """Retrieve ratings from the user's MyAnimeList."""

        user_list = self.client.fetch_user_list(username)

        rated_shows = []
        known_shows = []

        for entry in user_list:
            known_shows.append(entry.show)

            if entry.score > 0 and is_suitable(
                entry.show, mature_allowed
            ):
                rated_shows.append(entry)

        rated_shows = merge_seasons(rated_shows)

        if len(rated_shows) < MIN_RATED:
            raise not_enough_ratings()

        return self._rank(
            rated_shows,
            known_shows,
            hidden_ids,
            recent_ids,
            mature_allowed,
            preferences=preferences  # NEW
        )
    def for_favorites(
        self,
        favorite_ids,
        hidden_ids,
        recent_ids,
        mature_allowed,
        preferences=None  # NEW
    ):
        """Generate recommendations from manually selected favorites."""

        favorites = self.catalog.find_many(
            favorite_ids,
            mature_allowed
        )

        if len(favorites) < MIN_RATED:
            raise invalid_input(
                "Some of those shows are no longer available."
            )

        rated_shows = []

        for show in favorites:
            rated_shows.append(
                RatedShow(show, FAVORITE_SCORE)
            )

        return self._rank(
            rated_shows,
            favorites,
            hidden_ids,
            recent_ids,
            mature_allowed,
            preferences=preferences  # NEW
        )

    def _rank(
        self,
        rated_shows,
        known_shows,
        hidden_ids,
        recent_ids,
        mature_allowed,
        preferences=None
    ):
        """Both input modes use the same catalog and ranking rules."""

        shows = self.catalog.get_shows(mature_allowed)

        return recommend(
            rated_shows,
            known_shows,
            shows,
            hidden_ids,
            RESULT_COUNT,
            recent_ids,
            preferences=preferences
        )