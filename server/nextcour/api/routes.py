"""The web addresses people can call. Each one checks its input, asks the
service or catalog for an answer, and sends that answer back."""

from flask import jsonify, render_template, request

from nextcour.errors import AppError, invalid_input
from nextcour.services.preference_parser import ParseUnavailable
from nextcour.api.validation import (
    MAX_HIDDEN,
    MAX_RECENT,
    read_body,
    read_favorites,
    read_id_list,
    read_mature,
    read_mature_text,
    read_page_start,
    read_preferences,
    read_search,
    read_username,
)

SHOWS_PER_PAGE = 60


def everyone():
    """One shared key, so this limit covers all visitors together."""
    return "everyone"


def add_routes(app, limiter, config, catalog, service, parser):
    @app.get("/health")
    @limiter.exempt
    def health():
        return jsonify({"status": "ok"})

    @app.get("/api/v1/shows")
    def shows():
        text = read_search(request.args.get("q", ""))
        start = read_page_start(request.args.get("start", "0"))
        mature = read_mature_text(request.args.get("mature", "0"))
        page = catalog.search(text, start, SHOWS_PER_PAGE, mature)
        found = []
        for show in page["shows"]:
            found.append(show.to_tile())
        return jsonify({"shows": found, "hasMore": page["has_more"]})

    @app.post("/api/v1/preferences/preview")
    @limiter.limit("5 per minute")
    @limiter.limit("30 per minute", key_func=everyone)
    def preview_preferences():
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or set(body) != {"prompt"}:
            raise invalid_input("Send only a prompt.")
        prompt = body["prompt"]
        if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 500:
            raise invalid_input("Enter a prompt between 1 and 500 characters.")
        try:
            preferences = parser.preview(prompt.strip())
        except ParseUnavailable:
            raise AppError(
                503, "preview_unavailable",
                "Could not read the prompt. Your manual filters are unchanged.",
            ) from None
        return jsonify({"preferences": preferences})

    # POST keeps usernames out of web addresses, and so out of server logs.
    @app.post("/api/v1/recommendations")
    @limiter.limit("10 per minute")
    @limiter.limit("120 per minute", key_func=everyone)
    def recommendations():

        # Read request body
        body = read_body(request.get_json(silent=True))

        # Validate existing fields
        hidden_ids = read_id_list(
            body.get("hiddenIds", []),
            "hiddenIds",
            MAX_HIDDEN
        )

        recent_ids = read_id_list(
            body.get("recentIds", []),
            "recentIds",
            MAX_RECENT
        )

        mature = read_mature(
            body.get("mature", False)
        )

        # NEW: Validate and construct preferences
        preferences = read_preferences(
            body.get("preferences")
        )

        # Username-based recommendations
        if "username" in body:

            username = read_username(body["username"])

            results = service.for_username(
                username,
                hidden_ids,
                recent_ids,
                mature,
                preferences=preferences
            )

        # Favorites-based recommendations
        else:

            favorite_ids = read_favorites(
                body["favoriteIds"]
            )

            results = service.for_favorites(
                favorite_ids,
                hidden_ids,
                recent_ids,
                mature,
                preferences=preferences
            )

        # Convert recommendations into JSON
        items = []

        for result in results:
            items.append(result.to_dict())

        return jsonify({"recommendations": items})

    @app.get("/privacy")
    def privacy():
        return render_template("privacy.html", config=config)

    @app.get("/support")
    def support():
        return render_template("support.html", config=config)
