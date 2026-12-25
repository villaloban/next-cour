"""Checks that shows are ready before people ask for them."""

import threading

from fakes import FakeClient, make_show
from nextcour.catalog import EARLY_SECONDS, MAX_AGE_SECONDS, RETRY_SECONDS, Catalog
from nextcour.errors import source_unavailable


def test_refreshes_shortly_before_the_shows_get_old():
    now = [0]
    client = FakeClient()
    catalog = Catalog(client, clock=lambda: now[0])
    catalog.refresh_if_due()
    calls = client.popular_calls
    now[0] = MAX_AGE_SECONDS - EARLY_SECONDS - 1
    catalog.refresh_if_due()
    assert client.popular_calls == calls
    now[0] = MAX_AGE_SECONDS - EARLY_SECONDS + 1
    catalog.refresh_if_due()
    assert client.popular_calls == calls * 2


def test_a_failed_first_load_waits_before_trying_again():
    now = [0]
    client = FakeClient()
    client.error = source_unavailable()
    catalog = Catalog(client, clock=lambda: now[0])
    catalog.refresh_if_due()
    calls = client.popular_calls
    now[0] = RETRY_SECONDS - 1
    catalog.refresh_if_due()
    assert client.popular_calls == calls
    client.error = None
    now[0] = RETRY_SECONDS + 1
    catalog.refresh_if_due()
    assert len(catalog.get_shows(False)) > 0


def test_a_failed_refresh_keeps_old_shows_and_waits():
    now = [0]
    client = FakeClient()
    catalog = Catalog(client, clock=lambda: now[0])
    catalog.refresh_if_due()
    client.error = source_unavailable()
    now[0] = MAX_AGE_SECONDS + 1
    catalog.refresh_if_due()
    calls = client.popular_calls
    now[0] = now[0] + 30
    catalog.refresh_if_due()
    assert client.popular_calls == calls
    assert len(catalog.get_shows(False)) > 0


def test_pages_are_fetched_together_and_stay_in_order():
    # Each page waits until all three have been asked for. Asking one after
    # another would never get there, and the barrier would raise an error.
    barrier = threading.Barrier(3, timeout=5)

    class PagedClient:
        def fetch_popular(self, limit, offset):
            barrier.wait()
            return [make_show(offset + 1, "Show Number " + str(offset), ["Drama"])]

    catalog = Catalog(PagedClient())
    ids = []
    for show in catalog.get_shows(False):
        ids.append(show.id)
    assert ids == [1, 501, 1001]
