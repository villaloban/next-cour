"""Decides what to recommend. Pure Python: no web, no database, no API.

How it works:
0. Seasons of one series are averaged into a single score.
1. Every genre gets a weight based on the user's ratings.
2. Rare genres count for more than common genres.
3. Hard constraints eliminate ineligible shows.
4. Eligible shows are scored based on taste and quality.
5. A little luck is added, and recently recommended shows
   are moved to the end.
"""

import math
import random

from nextcour.domain.franchise import (
    KnownSeries,
    first_released,
    group_by_franchise,
    key_of,
)
from nextcour.domain.models import RatedShow, Recommendation

# NEW
from nextcour.domain.filters import filter_candidates
from nextcour.domain.preferences import AnimePreferences


# ----------------------------------------
# Recommendation constants
# ----------------------------------------

TASTE_SHARE = 0.75
QUALITY_SHARE = 0.25
PREFERENCE_SHARE = 0.20

# Stops one show from deciding a whole genre.
CAUTION = 3

MAX_PER_REASON = 2

# Controls how much randomness affects recommendations.
LUCK = 0.25

# A liked show can be the reason if it is nearly
# as close as the closest match.
CLOSE_ENOUGH = 0.75

FAVORITES_BASELINE = 6

IGNORED_GENRES = ["Award Winning"]


# ----------------------------------------
# Genre processing
# ----------------------------------------

def useful_genres(show):
    genres = []

    for genre in show.genres:
        if genre not in IGNORED_GENRES:
            genres.append(genre)

    return genres


def genre_rarity(shows):
    counts = {}

    for show in shows:
        for genre in useful_genres(show):
            counts[genre] = counts.get(genre, 0) + 1

    rarity = {}

    for genre in counts:
        rarity[genre] = 1 + math.log(
            len(shows) / counts[genre]
        )

    return rarity


# ----------------------------------------
# Season merging
# ----------------------------------------

def merge_seasons(rated_shows):
    """Average multiple seasons into a single rating."""

    scores = {}
    shows = []

    for rated in rated_shows:
        scores[rated.show.id] = rated.score
        shows.append(rated.show)

    merged = []

    for group in group_by_franchise(shows):
        total = 0

        for show in group:
            total += scores[show.id]

        merged.append(
            RatedShow(
                first_released(group),
                total / len(group)
            )
        )

    return merged


# ----------------------------------------
# User taste profile
# ----------------------------------------

def average_score(rated_shows):
    """Calculate the user's personal rating baseline."""

    total = 0
    all_the_same = True

    for rated in rated_shows:
        total += rated.score

        if rated.score != rated_shows[0].score:
            all_the_same = False

    if all_the_same:
        return FAVORITES_BASELINE

    return total / len(rated_shows)


def taste_profile(rated_shows, baseline):
    totals = {}
    counts = {}

    for rated in rated_shows:
        for genre in useful_genres(rated.show):

            totals[genre] = (
                totals.get(genre, 0)
                + (rated.score - baseline)
            )

            counts[genre] = counts.get(genre, 0) + 1

    weights = {}

    for genre in totals:
        weights[genre] = (
            totals[genre] / (counts[genre] + CAUTION)
        )

    return weights


# ----------------------------------------
# Candidate scoring
# ----------------------------------------

def taste_match(show, weights, rarity):
    genres = useful_genres(show)

    if len(genres) == 0:
        return 0

    total = 0

    for genre in genres:
        total += (
            weights.get(genre, 0)
            * rarity.get(genre, 1)
        )

    # Prevent shows with many genres from dominating.
    return total / math.sqrt(len(genres))

def preference_match(
    show,
    preferred_genres: set[str]
) -> float:

    # Handle empty preferences
    if not preferred_genres:
        return 0.0

    # Normalize show genres
    show_genres = {
        genre.strip().lower()
        for genre in useful_genres(show)
    }

    # Calculate matching genres
    matching = show_genres & preferred_genres

    # Return normalized preference score
    return len(matching) / len(preferred_genres)

def quality(show):
    """Normalize a public rating between 6 and 9 to 0–1."""

    if show.mean is None:
        return 0

    value = (show.mean - 6) / 3

    return max(0, min(1, value))


# ----------------------------------------
# Recommendation explanations
# ----------------------------------------

def explain(
    show,
    rated_shows,
    baseline,
    rarity,
    times_used,
    luck
):
    """Choose which liked show to use as the recommendation reason."""

    options = []
    best_strength = 0
    genres = useful_genres(show)

    for rated in rated_shows:

        if rated.score < baseline:
            continue

        shared = []
        strength = 0

        for genre in genres:
            if genre in rated.show.genres:
                shared.append(genre)
                strength += rarity.get(genre, 1)

        strength *= rated.score

        if strength > 0:
            options.append({
                "rated": rated,
                "strength": strength,
                "shared": shared
            })

            best_strength = max(
                best_strength,
                strength
            )

    luck.shuffle(options)

    chosen = None
    fewest_uses = 0

    for option in options:

        if option["strength"] < best_strength * CLOSE_ENOUGH:
            continue

        uses = times_used.get(
            option["rated"].show.id,
            0
        )

        if chosen is None or uses < fewest_uses:
            chosen = option
            fewest_uses = uses

    if chosen is None:
        return None

    liked = chosen["rated"].show

    return {
        "showId": liked.id,
        "showTitle": liked.display_title(),
        "showImageUrl": liked.thumb_url,
        "sharedGenres": chosen["shared"][0:3],
    }


# ----------------------------------------
# Sorting helpers
# ----------------------------------------

def get_score(item):
    return item["score"]


def recent_last(candidates, recent_ids):
    fresh = []
    recent = []

    for item in candidates:

        if item["show"].id in recent_ids:
            recent.append(item)
        else:
            fresh.append(item)

    return fresh + recent


# ----------------------------------------
# Main recommendation engine
# ----------------------------------------

def recommend(
    rated_shows,
    known_shows,
    catalog_shows,
    hidden_ids,
    limit,
    recent_ids=(),
    luck=None,
    preferences: AnimePreferences | None = None  # NEW
):
    """
    rated_shows: Shows with a score from 1 to 10.
    known_shows: Every show already on the user's list.
    catalog_shows: Available anime catalog.
    hidden_ids: Shows the user explicitly excluded.
    limit: Maximum number of recommendations.
    recent_ids: Previously recommended shows.
    luck: Random number generator.
    preferences: Optional user-defined constraints.
    """

    if luck is None:
        luck = random.Random()

    # ----------------------------------------
    # Identify previously watched shows
    # ----------------------------------------

    known_ids = set(hidden_ids)
    known_keys = []

    for show in known_shows:
        known_ids.add(show.id)
        known_keys.append(key_of(show))

    known_series = KnownSeries(known_keys)

    # ----------------------------------------
    # Calculate user preferences and rarity
    # ----------------------------------------

    baseline = average_score(rated_shows)
    rarity = genre_rarity(catalog_shows)
    weights = taste_profile(rated_shows, baseline)

    # ----------------------------------------
    # NEW: Apply hard constraints
    # ----------------------------------------

    if preferences is not None:
        eligible_shows = filter_candidates(
            catalog_shows,
            preferences
        )
    else:
        eligible_shows = catalog_shows

    # ----------------------------------------
    # Calculate candidate taste matches
    # ----------------------------------------

    candidates = []
    strongest = 0

    # NEW: Iterate through eligible shows
    for show in eligible_shows:

        if show.id in known_ids:
            continue

        if known_series.includes(key_of(show)):
            continue

        match = taste_match(
            show,
            weights,
            rarity
        )

        strongest = max(strongest, abs(match))

        candidates.append({
            "show": show,
            "match": match,
            "score": 0
        })

    # ----------------------------------------
    # Normalize and calculate final scores
    # ----------------------------------------

    preferred = set()

    if preferences is not None:
        # Your implementation
        preferred = set(preferences.preferred_genres)
        


    for item in candidates:

        match = 0

        if strongest > 0:
            match = item["match"] / strongest

        base_score = (
            TASTE_SHARE * match
            + QUALITY_SHARE * quality(item["show"])
        )

        if preferred:
            # Calculate preference score
            preference_score = preference_match(item["show"], preferred)

            # Calculate weighted score
            item["score"] = (1 - PREFERENCE_SHARE) * base_score + PREFERENCE_SHARE * preference_score

        else:
            # Preserve original scoring
            item["score"] = base_score

        item["score"] += luck.uniform(0, LUCK)
    # ----------------------------------------
    # Sort candidates
    # ----------------------------------------

    candidates.sort(
        key=get_score,
        reverse=True
    )

    candidates = recent_last(
        candidates,
        recent_ids
    )

    # ----------------------------------------
    # Generate recommendation explanations
    # ----------------------------------------

    results = []
    set_aside = []
    reason_counts = {}

    for item in candidates:

        if len(results) == limit:
            break

        reason = explain(
            item["show"],
            rated_shows,
            baseline,
            rarity,
            reason_counts,
            luck
        )

        if reason is None:
            continue

        result = Recommendation(
            item["show"],
            reason
        )

        used = reason_counts.get(
            reason["showId"],
            0
        )

        # Avoid repeatedly using the same recommendation reason.
        if used >= MAX_PER_REASON:
            set_aside.append(result)
            continue

        reason_counts[reason["showId"]] = used + 1

        results.append(result)

    # Fill remaining slots with recommendations set aside earlier.
    missing = limit - len(results)

    return results + set_aside[0:missing]