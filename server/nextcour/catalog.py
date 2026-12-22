"""Holds the popular shows we can recommend, refreshed once a day.

This is public anime information only. No personal data is kept here.
"""

import threading
import time

from nextcour.audience import is_suitable
from nextcour.errors import AppError, source_unavailable
from nextcour.franchise import first_entries

MAX_AGE_SECONDS = 24 * 60 * 60
RETRY_SECONDS = 60
PAGE_SIZE = 500
PAGE_COUNT = 3


class Catalog:
    def __init__(self, client, clock=time.monotonic):
        self.client = client
        self.clock = clock
        self.lock = threading.Lock()
        # Two lists: one for everybody, and one that also has mature shows.
        self.general_shows = []
        self.all_shows = []
        self.refresh_at = None

    def _is_fresh(self):
        return self.refresh_at is not None and self.clock() < self.refresh_at

    def get_shows(self, mature_allowed):
        # Only one request refreshes. If we already have shows, the others
        # use the old ones right away instead of waiting in line.
        if not self._is_fresh():
            must_wait = len(self.all_shows) == 0
            got_lock = self.lock.acquire(blocking=must_wait)
            if got_lock:
                try:
                    if not self._is_fresh():
                        self._refresh(self.clock())
                finally:
                    self.lock.release()
        if len(self.all_shows) == 0:
            raise source_unavailable()
        if mature_allowed:
            return self.all_shows
        return self.general_shows

    def _refresh(self, now):
        try:
            found = []
            for page in range(PAGE_COUNT):
                found = found + self.client.fetch_popular(PAGE_SIZE, page * PAGE_SIZE)
        except AppError:
            # Keep yesterday's shows if we have them, and try again soon.
            self.refresh_at = now + RETRY_SECONDS
            return

        general = []
        everything = []
        for show in found:
            if len(show.genres) == 0:
                continue
            if is_suitable(show, False):
                general.append(show)
            if is_suitable(show, True):
                everything.append(show)
        self.general_shows = first_entries(general)
        self.all_shows = first_entries(everything)
        self.refresh_at = now + MAX_AGE_SECONDS

    def find_many(self, show_ids, mature_allowed):
        wanted = set(show_ids)
        found = []
        for show in self.get_shows(mature_allowed):
            if show.id in wanted:
                found.append(show)
        return found

    def search(self, text, start, limit, mature_allowed):
        """Return one page of matches, and whether there are more after it."""
        wanted = text.lower()
        matches = []
        for show in self.get_shows(mature_allowed):
            # Search both titles, so "Titan" and "Shingeki" both work.
            both_titles = (show.english_title + " " + show.title).lower()
            if wanted in both_titles:
                matches.append(show)
        matches.sort(key=get_members, reverse=True)
        end = start + limit
        return {"shows": matches[start:end], "has_more": end < len(matches)}


def get_members(show):
    return show.members
