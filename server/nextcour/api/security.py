"""Rate limits, safe error messages and security headers."""

from flask import jsonify, request
from flask_limiter import Limiter
from werkzeug.exceptions import HTTPException

from nextcour.errors import AppError

MAX_BODY_BYTES = 16 * 1024


def make_limiter(app, config):
    def visitor_ip():
        if config.client_ip_header != "":
            value = request.headers.get(config.client_ip_header, "").strip()
            if value != "":
                return value
        return request.remote_addr or "unknown"

    # Counters are kept in memory, which is correct for one server process.
    # If you ever run several, give storage_uri a Redis address.
    return Limiter(
        visitor_ip,
        app=app,
        default_limits=["120 per minute"],
        storage_uri="memory://",
    )


def add_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(error):
        body = {"error": {"code": error.code, "message": error.message}}
        return jsonify(body), error.status

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        code = "request_failed"
        message = "That request didn't work."
        if error.code == 429:
            code = "too_many_requests"
            message = "That's a lot of requests. Please wait a minute."
        return jsonify({"error": {"code": code, "message": message}}), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        # Log the type only: a message could contain someone's data.
        app.logger.error("Unexpected error: %s", type(error).__name__)
        body = {"error": {"code": "server_error", "message": "Something went wrong."}}
        return jsonify(body), 500


def add_security_headers(app):
    @app.after_request
    def add_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; style-src 'self'; "
            "frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
        )
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response
