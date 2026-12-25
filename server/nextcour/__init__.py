"""Creates each part of the server and connects them. No logic lives here."""

import logging

from flask import Flask

from nextcour.catalog import Catalog
from nextcour.config import load_config
from nextcour.mal_client import MalClient
from nextcour.routes import add_routes
from nextcour.security import (
    MAX_BODY_BYTES,
    add_error_handlers,
    add_security_headers,
    make_limiter,
)
from nextcour.service import RecommendationService


def start_logging():
    # Our own short messages only. Other packages may log visitors' addresses.
    log = logging.getLogger("nextcour")
    log.setLevel(logging.INFO)
    if len(log.handlers) == 0:
        log.addHandler(logging.StreamHandler())


def create_app(config=None, client=None, load_early=False):
    start_logging()
    if config is None:
        config = load_config()
    if client is None:
        client = MalClient(config.mal_client_id)
        load_early = True

    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_BODY_BYTES
    catalog = Catalog(client)
    if load_early:
        catalog.start_background_refresh()
    else:
        catalog.refresh_if_due()
    service = RecommendationService(client, catalog)

    limiter = make_limiter(app, config)
    add_error_handlers(app)
    add_security_headers(app)
    add_routes(app, limiter, config, catalog, service)
    return app
