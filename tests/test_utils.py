import pytest
from jules_cli.utils import detect_github_repo, get_gcloud_access_token
from unittest.mock import patch, MagicMock
import subprocess

def test_detect_github_repo_no_git():
    with patch("subprocess.run") as mock_run:
        mock_run.side_effect = subprocess.CalledProcessError(1, "git")
        assert detect_github_repo() is None

def test_detect_github_repo_https():
    with patch("subprocess.run") as mock_run:
        # Mock rev-parse
        mock_run.return_value = MagicMock(stdout="")
        
        # Mock remote -v
        mock_remote = MagicMock()
        mock_remote.stdout = "origin\thttps://github.com/user/repo.git (fetch)\n"
        mock_run.side_effect = [MagicMock(), mock_remote]
        
        assert detect_github_repo() == "sources/github/user/repo"

def test_get_gcloud_access_token_success():
    with patch("subprocess.run") as mock_run:
        mock_result = MagicMock()
        mock_result.stdout = "mock-token\n"
        mock_run.return_value = mock_result

        assert get_gcloud_access_token() == "mock-token"
        mock_run.assert_called_once_with(
            ["gcloud", "auth", "print-access-token"],
            check=True, capture_output=True, text=True
        )

def test_get_gcloud_access_token_failure():
    with patch("subprocess.run") as mock_run:
        mock_run.side_effect = Exception("gcloud not found")

        assert get_gcloud_access_token() is None

def test_detect_github_repo_ssh():
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(stdout="")
        
        mock_remote = MagicMock()
        mock_remote.stdout = "origin\tgit@github.com:org/project.git (fetch)\n"
        mock_run.side_effect = [MagicMock(), mock_remote]
        
        assert detect_github_repo() == "sources/github/org/project"

def test_detect_github_repo_multiple_remotes_prefer_origin():
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(stdout="")
        
        mock_remote = MagicMock()
        mock_remote.stdout = (
            "upstream\thttps://github.com/other/repo.git (fetch)\n"
            "origin\thttps://github.com/user/repo.git (fetch)\n"
        )
        mock_run.side_effect = [MagicMock(), mock_remote]
        
        assert detect_github_repo() == "sources/github/user/repo"
