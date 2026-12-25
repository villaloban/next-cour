"""Errors the app knows how to explain to a person."""


class AppError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def invalid_input(message):
    return AppError(400, "invalid_input", message)


def list_not_available():
    return AppError(
        404,
        "list_not_available",
        "We couldn't open that list. Check the spelling, and make sure the list is public.",
    )


def not_enough_ratings():
    return AppError(
        422,
        "not_enough_ratings",
        "That list needs at least 3 different series with scores. You can pick favorites instead.",
    )


def source_unavailable():
    return AppError(
        503,
        "source_unavailable",
        "The anime database isn't responding. Please try again in a minute.",
    )


def still_starting():
    return AppError(
        503,
        "starting",
        "The server is waking up. Please try again in a few seconds.",
    )
