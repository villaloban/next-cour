"""Creates each part of the server and connects them. No logic lives here."""

import logging

from flask import Flask

from nextcour.data.catalog import Catalog
from nextcour.config import load_config
from nextcour.data.mal_client import MalClient
from nextcour.api.routes import add_routes
from nextcour.api.security import (
    MAX_BODY_BYTES,
    add_error_handlers,
    add_security_headers,
    make_limiter,
)
from nextcour.services.recommendations import RecommendationService


def start_logging():
    # Our own short messages only. Other packages may log visitors' addresses.
    log = logging.getLogger("nextcour")
    log.setLevel(logging.INFO)
    if len(log.handlers) == 0:
        log.addHandler(logging.StreamHandler())


def create_app(config=None, client=None, uses_worker=False):
    start_logging()
    if config is None:
        config = load_config()
    if client is None:
        client = MalClient(config.mal_client_id)
        uses_worker = True

    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_BODY_BYTES
    catalog = Catalog(client)
    catalog.uses_worker = uses_worker
    app.extensions["nextcour_catalog"] = catalog
    if not uses_worker:
        catalog.refresh_if_due()
    service = RecommendationService(client, catalog)

    limiter = make_limiter(app, config)
    add_error_handlers(app)
    add_security_headers(app)
    add_routes(app, limiter, config, catalog, service)
    return app
