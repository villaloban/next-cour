import json

import pytest
import requests

from fakes import FakeClient
from nextcour import create_app
from nextcour.config import Config
from nextcour.data.llm_client import OpenAIClient, preference_schema

URL = "/api/v1/preferences/preview"
RECOMMEND = "/api/v1/recommendations"


def web(client=None):
    config = Config("fake", "test@example.com", "Example", "")
    return create_app(config, FakeClient(), llm_client=client).test_client()


class FakeParserClient:
    def __init__(self, data):
        self.data = data
        self.prompts = []

    def extract_preferences(self, prompt):
        self.prompts.append(prompt)
        return self.data


@pytest.mark.parametrize("source", [{"username": "testuser"}, {"favoriteIds": [1, 2, 4]}])
def test_preview_then_recommend(source):
    client = FakeParserClient({
        "requiredGenres": [" Drama "], "preferredGenres": ["Mystery"],
        "excludedGenres": ["Comedy"], "maxEpisodes": 24,
    })
    app = web(client)
    response = app.post(URL, json={"prompt": " Drama under 25 episodes, ideally mystery, no comedy "})
    assert response.status_code == 200
    prefs = response.json["preferences"]
    assert prefs["preferredGenres"] == ["mystery"]
    assert prefs["requiredGenres"] == ["drama"]
    assert prefs["maxEpisodes"] == 24
    results = app.post(RECOMMEND, json={**source, "preferences": prefs})
    assert results.status_code == 200
    assert results.json["recommendations"]
    for result in results.json["recommendations"]:
        assert "Drama" in result["show"]["genres"]
        assert "Comedy" not in result["show"]["genres"]
    assert client.prompts == ["Drama under 25 episodes, ideally mystery, no comedy"]


@pytest.mark.parametrize("body", [
    {}, [], {"prompt": True}, {"prompt": " "}, {"prompt": "x" * 501},
    {"prompt": "action", "username": "testuser"},
])
def test_bad_inputs_never_reach_provider(body):
    client = FakeParserClient({})
    assert web(client).post(URL, json=body).status_code == 400
    assert client.prompts == []


@pytest.mark.parametrize("data", [
    [], None, {"random": 1}, {"minRating": True}, {"maxEpisodes": 0},
    {"requiredGenres": ["Drama"], "excludedGenres": ["DRAMA"]},
])
def test_bad_model_output_is_rejected(data):
    response = web(FakeParserClient(data)).post(URL, json={"prompt": "drama"})
    assert response.status_code == 503
    assert response.json["error"]["code"] == "preview_unavailable"


def test_disabled_preview_keeps_manual_filters():
    app = web()
    assert app.post(URL, json={"prompt": "action"}).status_code == 503
    response = app.post(RECOMMEND, json={"username": "testuser", "preferences": {"minRating": 10}})
    assert response.status_code == 200
    assert response.json["recommendations"] == []


def test_timeout(monkeypatch):
    def timeout(*args, **kwargs):
        raise requests.Timeout("private detail")
    monkeypatch.setattr(requests, "post", timeout)
    response = web(OpenAIClient("fake", "test")).post(URL, json={"prompt": "action"})
    assert response.status_code == 503
    assert b"private detail" not in response.data


def test_provider_request(monkeypatch):
    def respond(url, **kwargs):
        assert kwargs["timeout"] == (2, 6)
        data = kwargs["json"]
        assert data["store"] is False
        assert data["messages"][-1]["content"] == "under 30 episodes"
        assert data["response_format"]["json_schema"]["strict"]
        response = requests.Response()
        response.status_code = 200
        response._content = json.dumps({"choices": [{
            "finish_reason": "stop", "message": {"content": '{"maxEpisodes":29}'}
        }]}).encode()
        return response
    monkeypatch.setattr(requests, "post", respond)
    response = web(OpenAIClient("fake", "test")).post(URL, json={"prompt": "under 30 episodes"})
    assert response.json["preferences"]["maxEpisodes"] == 29
    assert set(response.json["preferences"]) == set(preference_schema()["required"])
