"""The real server with invented shows, for the test that runs gunicorn."""

from fakes import FakeClient
from nextcour import create_app
from nextcour.config import Config

app = create_app(Config("x", "a@example.com", "Test", ""), FakeClient(), uses_worker=True)
