"""Holds the popular shows we can recommend, refreshed once a day.

The server loads them as soon as it starts and refreshes them in the
background, so people almost never wait for MyAnimeList.

This is public anime information only. No personal data is kept here.
"""

import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from nextcour.audience import is_suitable
from nextcour.errors import AppError, source_unavailable
from nextcour.franchise import first_entries

MAX_AGE_SECONDS = 24 * 60 * 60
RETRY_SECONDS = 60
# The background worker refreshes this long before the shows get old.
EARLY_SECONDS = 30 * 60
CHECK_SECONDS = 30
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
        # When a request must refresh, and when the background worker should.
        self.refresh_at = None
        self.worker_refresh_at = None

    def _is_fresh(self):
        return self.refresh_at is not None and self.clock() < self.refresh_at

    def _worker_can_wait(self):
        return self.worker_refresh_at is not None and self.clock() < self.worker_refresh_at

    def start_background_refresh(self):
        # A daemon thread stops by itself when the server stops.
        worker = threading.Thread(target=self._refresh_forever, daemon=True)
        worker.start()

    def _refresh_forever(self):
        while True:
            try:
                self.refresh_if_due()
            except Exception as error:
                # Keep the worker alive. Log only the kind of error, because
                # its message could hold private details.
                logging.error("Background refresh failed: %s", type(error).__name__)
            time.sleep(CHECK_SECONDS)

    def refresh_if_due(self):
        with self.lock:
            if not self._worker_can_wait():
                self._refresh(self.clock())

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
            found = self._fetch_all_pages()
        except AppError:
            # Keep yesterday's shows if we have them, and try again soon.
            self.refresh_at = now + RETRY_SECONDS
            self.worker_refresh_at = self.refresh_at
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
        self.worker_refresh_at = self.refresh_at - EARLY_SECONDS

    def _fetch_all_pages(self):
        """Ask for every page at the same time instead of one after another."""
        with ThreadPoolExecutor(max_workers=PAGE_COUNT) as pool:
            jobs = []
            for page in range(PAGE_COUNT):
                job = pool.submit(self.client.fetch_popular, PAGE_SIZE, page * PAGE_SIZE)
                jobs.append(job)
            found = []
            for job in jobs:
                found = found + job.result()
        return found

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
