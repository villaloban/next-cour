"""The only file that talks to the MyAnimeList API."""

import logging
from urllib.parse import quote, urlparse

import requests

from nextcour.errors import list_not_available, source_unavailable
from nextcour.domain.models import RatedShow, Show

log = logging.getLogger(__name__)

BASE_URL = "https://api.myanimelist.net/v2"
IMAGE_HOSTS = ["cdn.myanimelist.net", "api-cdn.myanimelist.net"]
# How long to wait for a connection, and then for an answer.
TIMEOUT_SECONDS = (5, 25)
MAX_SYNOPSIS_LENGTH = 1500
LIST_PAGE_SIZE = 1000
MAX_LIST_PAGES = 5

SHOW_FIELDS = (
    "id,title,alternative_titles,main_picture,synopsis,mean,num_list_users,"
    "media_type,start_date,genres,rating,nsfw,num_episodes"
)


def safe_image_url(value):
    """Only pass on https images hosted by MyAnimeList."""
    if not isinstance(value, str):
        return None
    parts = urlparse(value)
    if parts.scheme != "https":
        return None
    if parts.hostname not in IMAGE_HOSTS:
        return None
    return value


def show_from_node(node):
    genres = []
    for genre in node.get("genres", []):
        genres.append(genre["name"])

    show = Show(node["id"], node["title"], genres)
    other_titles = node.get("alternative_titles") or {}
    show.english_title = (other_titles.get("en") or "").strip()
    pictures = node.get("main_picture") or {}
    show.image_url = safe_image_url(pictures.get("large") or pictures.get("medium"))
    show.thumb_url = safe_image_url(pictures.get("medium") or pictures.get("large"))
    show.synopsis = (node.get("synopsis") or "")[0:MAX_SYNOPSIS_LENGTH]
    show.mean = node.get("mean")
    show.members = node.get("num_list_users") or 0
    show.media_type = node.get("media_type") or ""
    show.start_date = node.get("start_date") or ""
    show.episodes = node.get("num_episodes") or 0
    show.age_rating = node.get("rating") or ""
    show.nsfw_label = node.get("nsfw") or ""
    return show


class MalClient:
    def __init__(self, client_id):
        self.client_id = client_id

    def _get(self, path, params):
        try:
            response = requests.get(
                BASE_URL + path,
                params=params,
                headers={"X-MAL-CLIENT-ID": self.client_id},
                timeout=TIMEOUT_SECONDS,
                allow_redirects=False,
            )
        except requests.RequestException as error:
            # Only the kind of error. The path could hold a username.
            log.warning("MyAnimeList request failed: %s", type(error).__name__)
            # "from None" keeps the request (and its headers) out of the logs.
            raise source_unavailable() from None
        if response.status_code != 200:
            log.warning("MyAnimeList answered with status %d", response.status_code)
        return response

    def _read_json(self, response):
        try:
            body = response.json()
        except ValueError:
            raise source_unavailable() from None
        if not isinstance(body, dict) or not isinstance(body.get("data"), list):
            raise source_unavailable()
        return body

    def fetch_popular(self, limit, offset):
        """Return popular shows of every kind. The catalog sorts out who sees what."""
        response = self._get(
            "/anime/ranking",
            {
                "ranking_type": "bypopularity",
                "limit": limit,
                "offset": offset,
                "fields": SHOW_FIELDS,
                "nsfw": "true",
            },
        )
        if response.status_code != 200:
            raise source_unavailable()

        shows = []
        for entry in self._read_json(response)["data"]:
            shows.append(show_from_node(entry["node"]))
        return shows

    def fetch_user_list(self, username):
        """Return a person's public list. Nothing here is saved anywhere."""
        path = "/users/" + quote(username, safe="") + "/animelist"
        rated_shows = []

        for page in range(MAX_LIST_PAGES):
            response = self._get(
                path,
                {
                    "fields": (
                        "list_status,alternative_titles,genres,"
                        "start_date,rating,nsfw"
                    ),
                    # Without this, MyAnimeList leaves mature shows out, and we
                    # could recommend something already on the list.
                    "nsfw": "true",
                    "limit": LIST_PAGE_SIZE,
                    "offset": page * LIST_PAGE_SIZE,
                },
            )
            if response.status_code == 403 or response.status_code == 404:
                raise list_not_available()
            if response.status_code != 200:
                raise source_unavailable()

            body = self._read_json(response)
            for entry in body["data"]:
                show = show_from_node(entry["node"])
                score = entry.get("list_status", {}).get("score") or 0
                rated_shows.append(RatedShow(show, score))

            # We build the next page ourselves and never follow a URL we were sent.
            if "next" not in body.get("paging", {}):
                break

        return rated_shows
