"""Every setting the server needs, read from environment variables.

Secrets live in the environment only. They are never written in the code,
never sent to the phone app and never logged.
"""

import os


class ConfigError(Exception):
    pass


class Config:
    def __init__(self, mal_client_id, support_email, operator_name, client_ip_header,
                 openai_key="", openai_model=""):
        self.mal_client_id = mal_client_id
        self.support_email = support_email
        self.operator_name = operator_name
        self.client_ip_header = client_ip_header
        self.openai_key = openai_key
        self.openai_model = openai_model


def read_required(name):
    value = os.environ.get(name, "").strip()
    if value == "":
        raise ConfigError("Missing environment variable: " + name)
    return value


def load_config():
    return Config(
        mal_client_id=read_required("MAL_CLIENT_ID"),
        support_email=read_required("SUPPORT_EMAIL"),
        operator_name=read_required("OPERATOR_NAME"),
        openai_key=os.environ.get("OPENAI_API_KEY", "").strip(),
        openai_model=os.environ.get("OPENAI_MODEL", "").strip(),
        # Only set this when your host guarantees the header. See README.
        client_ip_header=os.environ.get("CLIENT_IP_HEADER", "").strip(),
    )
