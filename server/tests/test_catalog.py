"""Checks how shows are loaded, above all when MyAnimeList is slow or down."""

import os
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest
import requests

from fakes import FakeClient, make_show
from nextcour.data import catalog as catalog_file
from nextcour import create_app
from nextcour.data.catalog import MAX_WAITING, RETRY_SECONDS, Catalog
from nextcour.config import Config
from nextcour.errors import AppError, source_unavailable


class SilentClient:
    """MyAnimeList never answers until the test lets it."""

    def __init__(self):
        self.answer = threading.Event()
        self.calls = 0

    def fetch_popular(self, limit, offset):
        self.calls = self.calls + 1
        self.answer.wait(10)
        return [make_show(offset + 1, "Show Number " + str(offset), ["Drama"])]


def test_many_visitors_cannot_block_the_server(monkeypatch):
    monkeypatch.setattr(catalog_file, "WAIT_SECONDS", 1)
    client = SilentClient()
    config = Config("x", "a@example.com", "T", "")
    app = create_app(config, client, uses_worker=True)
    codes = []

    def visit():
        response = app.test_client().get("/api/v1/shows")
        codes.append(response.json["error"]["code"])

    visitors = []
    for number in range(20):
        visitors.append(threading.Thread(target=visit))
    for visitor in visitors:
        visitor.start()
    time.sleep(0.4)

    # Only a few are still waiting. The rest already have an answer.
    waiting = 0
    for visitor in visitors:
        if visitor.is_alive():
            waiting = waiting + 1
    assert waiting <= MAX_WAITING
    assert app.test_client().get("/health").status_code == 200
    for visitor in visitors:
        visitor.join(5)
    assert codes == ["starting"] * 20
    # Twenty visitors, but MyAnimeList was only asked once for each page.
    assert client.calls == 3

    client.answer.set()
    for attempt in range(50):
        response = app.test_client().get("/api/v1/shows")
        if response.status_code == 200:
            break
        time.sleep(0.05)
    assert response.status_code == 200


def test_a_failed_first_load_answers_at_once_and_retries_later():
    now = [0]
    client = FakeClient()
    client.error = source_unavailable()
    catalog = Catalog(client, clock=lambda: now[0])
    catalog.refresh_if_due()
    started = time.time()
    with pytest.raises(AppError):
        catalog.get_shows(False)
    assert time.time() - started < 1
    calls = client.popular_calls
    now[0] = RETRY_SECONDS - 1
    catalog.refresh_if_due()
    assert client.popular_calls == calls
    client.error = None
    now[0] = RETRY_SECONDS + 1
    catalog.refresh_if_due()
    assert len(catalog.get_shows(False)) > 0


def test_one_failed_page_still_gives_shows():
    class PartlyBroken:
        broken = True

        def fetch_popular(self, limit, offset):
            if offset > 0 and self.broken:
                raise source_unavailable()
            return [make_show(offset + 1, "Show Number " + str(offset), ["Drama"])]

    now = [0]
    client = PartlyBroken()
    catalog = Catalog(client, clock=lambda: now[0])
    catalog.refresh_if_due()
    assert len(catalog.get_shows(False)) == 1
    client.broken = False
    now[0] = RETRY_SECONDS + 1
    catalog.refresh_if_due()
    assert len(catalog.get_shows(False)) == 3
    client.broken = True
    now[0] = 48 * 60 * 60
    catalog.refresh_if_due()
    assert len(catalog.get_shows(False)) == 3


def test_pages_are_fetched_together_and_stay_in_order():
    # Each page waits until all three have been asked for. Asking one after
    # another would never get there, and the barrier would raise an error.
    barrier = threading.Barrier(3, timeout=5)

    class PagedClient:
        def fetch_popular(self, limit, offset):
            barrier.wait()
            return [make_show(offset + 1, "Show Number " + str(offset), ["Drama"])]

    catalog = Catalog(PagedClient())
    catalog.refresh_if_due()
    ids = []
    for show in catalog.get_shows(False):
        ids.append(show.id)
    assert ids == [1, 501, 1001]


SERVER_FOLDER = Path(__file__).parent.parent


@pytest.mark.parametrize("settings", ["", "--preload"])
def test_shows_load_on_the_real_server(settings):
    """Render starts gunicorn with --preload, which once stopped the loading."""
    with socket.socket() as finder:
        finder.bind(("127.0.0.1", 0))
        port = finder.getsockname()[1]
    environment = dict(os.environ)
    environment["GUNICORN_CMD_ARGS"] = settings
    environment["PYTHONPATH"] = str(SERVER_FOLDER / "tests")
    server = subprocess.Popen(
        [sys.executable, "-m", "gunicorn", "run_with_fakes:app",
         "--workers", "1", "--threads", "8", "--bind", "127.0.0.1:" + str(port)],
        cwd=SERVER_FOLDER, env=environment,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    session = requests.Session()
    session.trust_env = False
    status = None
    try:
        for attempt in range(40):
            try:
                url = "http://127.0.0.1:" + str(port) + "/api/v1/shows"
                status = session.get(url, timeout=10).status_code
            except requests.ConnectionError:
                status = None
            if status == 200:
                break
            time.sleep(0.25)
    finally:
        server.terminate()
        server.wait(10)
    assert status == 200
