"""Holds the popular shows we can recommend, refreshed once a day.

This is public anime information only. No personal data is kept here.
"""

import threading
import time

from nextcour.errors import AppError, source_unavailable
from nextcour.franchise import first_entries

MAX_AGE_SECONDS = 24 * 60 * 60
RETRY_SECONDS = 60
PAGE_SIZE = 500
PAGE_COUNT = 3
BLOCKED_AGE_RATINGS = ["r+", "rx"]
BLOCKED_GENRES = ["Hentai", "Erotica", "Ecchi"]


def is_allowed(show):
    if show.age_rating in BLOCKED_AGE_RATINGS:
        return False
    for genre in show.genres:
        if genre in BLOCKED_GENRES:
            return False
    return len(show.genres) > 0


class Catalog:
    def __init__(self, client, clock=time.monotonic):
        self.client = client
        self.clock = clock
        self.lock = threading.Lock()
        self.shows = []
        self.refresh_at = None

    def _is_fresh(self):
        return self.refresh_at is not None and self.clock() < self.refresh_at

    def get_shows(self):
        # Only one request refreshes. If we already have shows, the others
        # use the old ones right away instead of waiting in line.
        if not self._is_fresh():
            must_wait = len(self.shows) == 0
            got_lock = self.lock.acquire(blocking=must_wait)
            if got_lock:
                try:
                    if not self._is_fresh():
                        self._refresh(self.clock())
                finally:
                    self.lock.release()
        if len(self.shows) == 0:
            raise source_unavailable()
        return self.shows

    def _refresh(self, now):
        try:
            found = []
            for page in range(PAGE_COUNT):
                for show in self.client.fetch_popular(PAGE_SIZE, page * PAGE_SIZE):
                    if is_allowed(show):
                        found.append(show)
        except AppError:
            # Keep yesterday's shows if we have them, and try again soon.
            self.refresh_at = now + RETRY_SECONDS
            return
        self.shows = first_entries(found)
        self.refresh_at = now + MAX_AGE_SECONDS

    def find_many(self, show_ids):
        wanted = set(show_ids)
        found = []
        for show in self.get_shows():
            if show.id in wanted:
                found.append(show)
        return found

    def search(self, text, limit):
        wanted = text.lower()
        matches = []
        for show in self.get_shows():
            if wanted == "" or wanted in show.title.lower():
                matches.append(show)
        matches.sort(key=get_members, reverse=True)
        return matches[0:limit]


def get_members(show):
    return show.members
