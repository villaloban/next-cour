"""Gunicorn reads this file by itself when it starts in this folder."""


def post_worker_init(worker):
    # Runs inside the process that answers visitors, so the thread that loads
    # the shows starts in the right place. See start_background_refresh.
    app = worker.app.callable
    app.extensions["nextcour_catalog"].start_background_refresh()
