"""Decides who a show is for.

General: fine for everyone.
Mature:  ecchi and shows with some nudity, only for adults who turn it on.
Blocked: explicit adult shows. Nobody gets these, and app stores ban them.
"""

BLOCKED_AGE_RATINGS = ["rx"]
BLOCKED_GENRES = ["Hentai", "Erotica"]
MATURE_AGE_RATINGS = ["r+"]
MATURE_GENRES = ["Ecchi"]
# MyAnimeList's own labels: "white" is safe, "gray" might not be, and
# "black" isn't. A show with no label is treated as blocked, to be careful.
SAFE_LABEL = "white"
UNSURE_LABEL = "gray"


def has_any(genres, wanted):
    for genre in genres:
        if genre in wanted:
            return True
    return False


def is_blocked(show):
    if show.nsfw_label not in [SAFE_LABEL, UNSURE_LABEL]:
        return True
    if show.age_rating in BLOCKED_AGE_RATINGS:
        return True
    return has_any(show.genres, BLOCKED_GENRES)


def is_mature(show):
    if show.nsfw_label != SAFE_LABEL:
        return True
    if show.age_rating in MATURE_AGE_RATINGS:
        return True
    return has_any(show.genres, MATURE_GENRES)


def is_suitable(show, mature_allowed):
    if is_blocked(show):
        return False
    if mature_allowed:
        return True
    return not is_mature(show)
