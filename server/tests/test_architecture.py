"""Fails if a file starts depending on something it shouldn't."""

from pathlib import Path

SERVER = Path(__file__).parent.parent / "nextcour"

# Only these files may use the web framework or the internet.
WEB_FILES = ["__init__.py", "routes.py", "security.py"]
INTERNET_FILES = ["mal_client.py"]


def test_web_and_internet_code_stay_in_their_own_files():
    for path in SERVER.glob("*.py"):
        text = path.read_text()
        if path.name not in WEB_FILES:
            assert "from flask" not in text, path.name
        if path.name not in INTERNET_FILES:
            assert "import requests" not in text, path.name


def test_the_recommender_only_knows_plain_data():
    text = (SERVER / "recommender.py").read_text()
    for name in ["catalog", "service", "mal_client", "routes", "config"]:
        assert "nextcour." + name not in text
