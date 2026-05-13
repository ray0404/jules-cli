import pytest
from jules_cli.client import JulesClient
from unittest.mock import patch, MagicMock
import json

@pytest.fixture
def client():
    return JulesClient("test-api-key")

def test_client_headers(client):
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_response = MagicMock()
        mock_response.read.return_value = b'{}'
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response

        client.get_sources()
        
        args, _ = mock_urlopen.call_args
        req = args[0]
        
        assert req.get_header("X-goog-api-key") == "test-api-key"
        assert req.get_header("Content-type") == "application/json"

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

def test_create_repoless_session_payload(client):
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_response = MagicMock()
        mock_response.read.return_value = b'{"id": "session-456"}'
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response

        client.create_session("repoless prompt")
        
        args, kwargs = mock_urlopen.call_args
        req = args[0]
        
        payload = json.loads(req.data.decode())
        assert payload["prompt"] == "repoless prompt"
        assert "sourceContext" not in payload

def test_client_exclusive_auth_token_wins(client):
    client.access_token = "test-token"
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_response = MagicMock()
        mock_response.read.return_value = b'{}'
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response

        client.get_sources()
        
        args, kwargs = mock_urlopen.call_args
        req = args[0]
        
        # Access Token should be present (urllib capitalizes the first letter of each word)
        assert req.get_header("Authorization") == "Bearer test-token"
        # API Key should NOT be present in the actual request headers
        assert req.get_header("X-goog-api-key") is None

def test_client_api_key_used_if_no_token():
    client = JulesClient(api_key="only-key")
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_response = MagicMock()
        mock_response.read.return_value = b'{}'
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response

        client.get_sources()
        
        args, kwargs = mock_urlopen.call_args
        req = args[0]
        
        assert req.get_header("X-goog-api-key") == "only-key"
        assert req.get_header("Authorization") is None
