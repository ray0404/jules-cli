import pytest
from jules_cli.client import JulesClient
from unittest.mock import patch, MagicMock
import json

@pytest.fixture
def client():
    return JulesClient("test-api-key")

def test_client_headers(client):
    assert client.headers["X-Goog-Api-Key"] == "test-api-key"
    assert client.headers["Content-Type"] == "application/json"

def test_create_session_payload(client):
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_response = MagicMock()
        mock_response.read.return_value = b'{"id": "session-123"}'
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response

        client.create_session("test prompt", "sources/github/user/repo", "main")
        
        args, kwargs = mock_urlopen.call_args
        req = args[0]
        
        assert req.get_method() == "POST"
        payload = json.loads(req.data.decode())
        assert payload["prompt"] == "test prompt"
        assert payload["sourceContext"]["source"] == "sources/github/user/repo"
        assert payload["sourceContext"]["githubRepoContext"]["startingBranch"] == "main"

def test_list_sources_request(client):
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_response = MagicMock()
        mock_response.read.return_value = b'{"sources": []}'
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response

        client.get_sources()
        
        args, kwargs = mock_urlopen.call_args
        req = args[0]
        assert req.get_method() == "GET"
        assert "sources" in req.full_url
