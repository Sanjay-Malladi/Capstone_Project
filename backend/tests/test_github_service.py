import pytest
from app.github_service import parse_repo_url, GitHubProblem
@pytest.mark.parametrize("url,expected", [
    ("https://github.com/kubernetes/kubernetes", ("kubernetes", "kubernetes")),
    ("https://github.com/cncf/sandbox.git", ("cncf", "sandbox")),
    ("http://github.com/OWNER/repo/", ("OWNER", "repo")),
])
def test_parse_repo_url(url, expected): assert parse_repo_url(url) == expected
def test_reject_non_repository_url():
    with pytest.raises(GitHubProblem): parse_repo_url("https://github.com/topics/python")
