"""Translate a prompt to a preview without changing the user's saved filters."""

from nextcour.errors import AppError


class ParseUnavailable(Exception):
    """The provider did not return usable preferences."""


class PreferenceParser:
    def __init__(self, client, validate):
        self.client = client
        self.validate = validate

    def preview(self, prompt):
        if self.client is None:
            raise ParseUnavailable()
        data = self.client.extract_preferences(prompt)
        if not isinstance(data, dict):
            raise ParseUnavailable()
        try:
            prefs = self.validate(data)
        except AppError:
            # Invalid model output is not a malformed user request.
            raise ParseUnavailable() from None
        return {
            "requiredGenres": prefs.required_genres,
            "excludedGenres": prefs.excluded_genres,
            "preferredGenres": prefs.preferred_genres,
            "minEpisodes": prefs.min_episodes,
            "maxEpisodes": prefs.max_episodes,
            "minYear": prefs.min_year,
            "maxYear": prefs.max_year,
            "minRating": prefs.min_rating,
        }
