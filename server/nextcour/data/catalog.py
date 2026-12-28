"""Holds the popular shows we can recommend, refreshed once a day.

One background worker is the only thing that asks MyAnimeList for them. A
visitor never does, so a slow MyAnimeList can't fill the server with people
waiting in line.

This is public anime information only. No personal data is kept here.
"""

import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from nextcour.domain.audience import is_suitable
from nextcour.errors import AppError, source_unavailable, still_starting
from nextcour.domain.franchise import first_entries

log = logging.getLogger(__name__)

MAX_AGE_SECONDS = 24 * 60 * 60
RETRY_SECONDS = 20
CHECK_SECONDS = 5
PAGE_SIZE = 500
PAGE_COUNT = 3
# Right after the server starts, a few visitors may wait a moment for the
# first shows. The rest are told to try again, so there is always room left
# to answer health checks.
MAX_WAITING = 4
WAIT_SECONDS = 8


class Catalog:
    def __init__(self, client, clock=time.monotonic):
        self.client = client
        self.clock = clock
        # Two lists: one for everybody, and one that also has mature shows.
        self.general_shows = []
        self.all_shows = []
        self.refresh_at = None
        self.last_try_failed = False
        self.loaded = threading.Event()
        self.seats = threading.Semaphore(MAX_WAITING)
        # On for the real server. Tests load the shows themselves.
        self.uses_worker = False
        self.worker_started = False
        self.worker_lock = threading.Lock()

    def start_background_refresh(self):
        """Start the worker, unless it's already running.

        Never call this from create_app. Render creates the app first and then
        copies the process, and threads don't survive being copied.
        """
        with self.worker_lock:
            if self.worker_started:
                return
            self.worker_started = True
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
                log.error("Background refresh failed: %s", type(error).__name__)
                self.refresh_at = self.clock() + RETRY_SECONDS
            time.sleep(CHECK_SECONDS)

    def refresh_if_due(self):
        if self.refresh_at is None or self.clock() >= self.refresh_at:
            self._refresh()

    def get_shows(self, mature_allowed):
        if self.uses_worker and not self.worker_started:
            # gunicorn.conf.py normally did this already.
            self.start_background_refresh()
        if not self.loaded.is_set():
            self._wait_a_moment()
        if mature_allowed:
            return self.all_shows
        return self.general_shows

    def _wait_a_moment(self):
        if self.last_try_failed:
            raise source_unavailable()
        got_seat = self.seats.acquire(blocking=False)
        if got_seat:
            try:
                self.loaded.wait(WAIT_SECONDS)
            finally:
                self.seats.release()
        if self.loaded.is_set():
            return
        if self.last_try_failed:
            raise source_unavailable()
        raise still_starting()

    def _refresh(self):
        started = self.clock()
        found = self._fetch_all_pages()
        general = []
        everything = []
        for show in found["shows"]:
            if len(show.genres) == 0:
                continue
            if is_suitable(show, False):
                general.append(show)
            if is_suitable(show, True):
                everything.append(show)

        finished = self.clock()
        self.last_try_failed = found["failed_pages"] > 0
        self.refresh_at = finished + MAX_AGE_SECONDS
        if self.last_try_failed:
            self.refresh_at = finished + RETRY_SECONDS
        log.info(
            "Shows found: %d. Pages that failed: %d. Seconds: %.1f",
            len(everything), found["failed_pages"], finished - started,
        )

        # Part of the list is better than nothing, but never swap a full list
        # for a shorter one because of an outage.
        if self.last_try_failed and len(everything) <= len(self.all_shows):
            return
        if len(general) > 0:
            self.general_shows = first_entries(general)
            self.all_shows = first_entries(everything)
            self.loaded.set()

    def _fetch_all_pages(self):
        """Ask for every page at the same time instead of one after another."""
        shows = []
        failed_pages = 0
        with ThreadPoolExecutor(max_workers=PAGE_COUNT) as pool:
            jobs = []
            for page in range(PAGE_COUNT):
                job = pool.submit(self.client.fetch_popular, PAGE_SIZE, page * PAGE_SIZE)
                jobs.append(job)
            for job in jobs:
                try:
                    shows = shows + job.result()
                except AppError:
                    failed_pages = failed_pages + 1
        return {"shows": shows, "failed_pages": failed_pages}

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
