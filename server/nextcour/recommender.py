"""Decides what to recommend. Pure Python: no web, no database, no API.

How it works:
0. Seasons of one series are averaged into a single score, so a long series
   doesn't count more than a short one.
1. Every genre gets a weight. Genres on shows you scored above your own
   average go up, and genres on shows you scored below it go down.
2. Rare genres count for more. Sharing "Time Travel" says more about your
   taste than sharing "Action".
3. Every show you haven't seen gets a score: mostly how well its genres fit
   you, partly how well it is rated overall.
"""

import math

from nextcour.franchise import (
    first_released,
    franchise_key,
    group_by_franchise,
    same_franchise,
)
from nextcour.models import RatedShow, Recommendation

TASTE_SHARE = 0.75
QUALITY_SHARE = 0.25
# Stops one show from deciding a whole genre.
CAUTION = 3
MAX_PER_REASON = 3
FAVORITES_BASELINE = 6
# These describe a show's reception, not what it is like.
IGNORED_GENRES = ["Award Winning"]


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
        rarity[genre] = 1 + math.log(len(shows) / counts[genre])
    return rarity


def merge_seasons(rated_shows):
    """Turn every series into one rating: the average of its scored entries."""
    scores = {}
    shows = []
    for rated in rated_shows:
        scores[rated.show.id] = rated.score
        shows.append(rated.show)

    merged = []
    for group in group_by_franchise(shows):
        total = 0
        for show in group:
            total = total + scores[show.id]
        merged.append(RatedShow(first_released(group), total / len(group)))
    return merged


def average_score(rated_shows):
    """The person's own average. Someone who scores everything 9 is not
    ten times happier than someone who scores everything 6."""
    total = 0
    all_the_same = True
    for rated in rated_shows:
        total = total + rated.score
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
            totals[genre] = totals.get(genre, 0) + (rated.score - baseline)
            counts[genre] = counts.get(genre, 0) + 1

    weights = {}
    for genre in totals:
        weights[genre] = totals[genre] / (counts[genre] + CAUTION)
    return weights


def taste_match(show, weights, rarity):
    genres = useful_genres(show)
    if len(genres) == 0:
        return 0
    total = 0
    for genre in genres:
        total = total + weights.get(genre, 0) * rarity.get(genre, 1)
    # Without this, shows with a long list of genres would always win.
    return total / math.sqrt(len(genres))


def quality(show):
    """Turn a public average of 6 to 9 into a number from 0 to 1."""
    if show.mean is None:
        return 0
    value = (show.mean - 6) / 3
    return max(0, min(1, value))


def explain(show, rated_shows, baseline, rarity):
    """Find the liked show that has the most in common with this one."""
    best = None
    best_strength = 0
    best_shared = []
    genres = useful_genres(show)

    for rated in rated_shows:
        if rated.score < baseline:
            continue
        shared = []
        strength = 0
        for genre in genres:
            if genre in rated.show.genres:
                shared.append(genre)
                strength = strength + rarity.get(genre, 1)
        strength = strength * rated.score
        if strength > best_strength:
            best = rated
            best_strength = strength
            best_shared = shared

    if best is None:
        return None
    return {
        "showId": best.show.id,
        "showTitle": best.show.title,
        "showImageUrl": best.show.image_url,
        "sharedGenres": best_shared[0:3],
    }


def is_known_franchise(show, known_franchises):
    key = franchise_key(show.title)
    if key in known_franchises:
        return True
    for known in known_franchises:
        if same_franchise(key, known):
            return True
    return False


def get_score(item):
    return item["score"]


def recommend(rated_shows, known_shows, catalog_shows, hidden_ids, limit):
    """
    rated_shows: shows with a score from 1 to 10
    known_shows: every show the person already has on their list
    hidden_ids:  shows the person said they don't want
    """
    known_ids = set(hidden_ids)
    known_franchises = set()
    for show in known_shows:
        known_ids.add(show.id)
        known_franchises.add(franchise_key(show.title))

    baseline = average_score(rated_shows)
    rarity = genre_rarity(catalog_shows)
    weights = taste_profile(rated_shows, baseline)

    candidates = []
    strongest = 0
    for show in catalog_shows:
        if show.id in known_ids:
            continue
        if is_known_franchise(show, known_franchises):
            continue
        match = taste_match(show, weights, rarity)
        strongest = max(strongest, abs(match))
        candidates.append({"show": show, "match": match, "score": 0})

    for item in candidates:
        match = 0
        if strongest > 0:
            match = item["match"] / strongest
        item["score"] = TASTE_SHARE * match + QUALITY_SHARE * quality(item["show"])
    candidates.sort(key=get_score, reverse=True)

    results = []
    reason_counts = {}
    for item in candidates:
        if len(results) == limit:
            break
        reason = explain(item["show"], rated_shows, baseline, rarity)
        if reason is None:
            continue
        used = reason_counts.get(reason["showId"], 0)
        # Ten shows that all say "because you liked X" would be boring.
        if used >= MAX_PER_REASON and len(rated_shows) * MAX_PER_REASON > limit:
            continue
        reason_counts[reason["showId"]] = used + 1
        results.append(Recommendation(item["show"], reason))
    return results
