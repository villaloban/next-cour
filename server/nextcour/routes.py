"""The web addresses people can call. Each one checks its input, asks the
service or catalog for an answer, and sends that answer back."""

from flask import jsonify, render_template, request

from nextcour.validation import (
    MAX_HIDDEN,
    read_body,
    read_favorites,
    read_id_list,
    read_search,
    read_username,
)

SEARCH_RESULTS = 40


def everyone():
    """One shared key, so this limit covers all visitors together."""
    return "everyone"


def add_routes(app, limiter, config, catalog, service):
    @app.get("/health")
    @limiter.exempt
    def health():
        return jsonify({"status": "ok"})

    @app.get("/api/v1/shows")
    def shows():
        text = read_search(request.args.get("q", ""))
        found = []
        for show in catalog.search(text, SEARCH_RESULTS):
            found.append(show.to_dict())
        return jsonify({"shows": found})

    # POST keeps usernames out of web addresses, and so out of server logs.
    @app.post("/api/v1/recommendations")
    @limiter.limit("10 per minute")
    @limiter.limit("120 per minute", key_func=everyone)
    def recommendations():
        body = read_body(request.get_json(silent=True))
        hidden_ids = read_id_list(body.get("hiddenIds", []), "hiddenIds", MAX_HIDDEN)
        if "username" in body:
            username = read_username(body["username"])
            results = service.for_username(username, hidden_ids)
        else:
            favorite_ids = read_favorites(body["favoriteIds"])
            results = service.for_favorites(favorite_ids, hidden_ids)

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
