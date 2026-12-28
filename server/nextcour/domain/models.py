"""Plain data objects shared by the other files."""


class Show:
    def __init__(self, show_id, title, genres):
        self.id = show_id
        # The original title. Used for matching seasons, which it does best.
        self.title = title
        self.english_title = ""
        self.genres = genres
        # Filled in by franchise.py the first time it is needed.
        self.series_key = None
        self.image_url = None
        # A smaller picture for grids, which loads much faster.
        self.thumb_url = None
        self.synopsis = ""
        self.mean = None
        self.members = 0
        self.media_type = ""
        self.start_date = ""
        self.episodes = 0
        self.age_rating = ""
        self.nsfw_label = ""

    def display_title(self):
        """What people see: the English title, if there is one."""
        if self.english_title != "":
            return self.english_title
        return self.title

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.display_title(),
            "genres": self.genres,
            "imageUrl": self.image_url,
            "thumbUrl": self.thumb_url,
            "synopsis": self.synopsis,
            "mean": self.mean,
            "mediaType": self.media_type,
            "year": self.start_date[0:4],
            "episodes": self.episodes,
        }

    def to_tile(self):
        """Only what a poster grid needs, so the first screen loads faster."""
        return {
            "id": self.id,
            "title": self.display_title(),
            "genres": self.genres,
            "thumbUrl": self.thumb_url,
        }


class RatedShow:
    """A show plus the score a person gave it (1 to 10, or 0 for no score)."""

    def __init__(self, show, score):
        self.show = show
        self.score = score


class Recommendation:
    def __init__(self, show, reason):
        self.show = show
        self.reason = reason

    def to_dict(self):
        return {"show": self.show.to_dict(), "reason": self.reason}

def get_highest_rated(rated_shows):
    if not rated_shows:
        return None
    max_score = -1
    highest_rated = None
    for rs in rated_shows:
        if rs.score > max_score:
            max_score = rs.score
            highest_rated = rs
    return highest_rated.show.title
