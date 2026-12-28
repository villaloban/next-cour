from dataclasses import dataclass, field


@dataclass
class AnimePreferences:

    # Hard constraints
    required_genres: list[str] = field(default_factory=list)
    excluded_genres: list[str] = field(default_factory=list)

    min_episodes: int | None = None
    max_episodes: int | None = None

    min_rating: float | None = None

    min_year: int | None = None
    max_year: int | None = None

    # Soft preferences
    preferred_genres: list[str] = field(default_factory=list)
    tone: list[str] = field(default_factory=list)
    reference_anime: list[str] = field(default_factory=list)

    def __post_init__(self):

        # Validate episode counts independently
        if self.min_episodes is not None and self.min_episodes < 1:
            raise ValueError("min_episodes must be at least 1")

        if self.max_episodes is not None and self.max_episodes < 1:
            raise ValueError("max_episodes must be at least 1")

        # Validate episode range
        if self.min_episodes is not None and self.max_episodes is not None:
            if self.min_episodes > self.max_episodes:
                raise ValueError("min_episodes cannot exceed max_episodes")

        # Validate rating
        if self.min_rating is not None and not 0 <= self.min_rating <= 10:
            raise ValueError("min_rating must be between 0 and 10")

        # Validate release year range
        if self.min_year is not None and self.max_year is not None:
            if self.min_year > self.max_year:
                raise ValueError("min_year cannot exceed max_year")

        # Normalize genre names
        self.required_genres = [
            genre.strip().lower() for genre in self.required_genres
        ]

        self.excluded_genres = [
            genre.strip().lower() for genre in self.excluded_genres
        ]

        self.preferred_genres = [
            genre.strip().lower() for genre in self.preferred_genres
        ]

        # Check for conflicting genres
        overlap = set(self.required_genres) & set(self.excluded_genres)

        if overlap:
            raise ValueError(f"Conflicting genres: {sorted(overlap)}")