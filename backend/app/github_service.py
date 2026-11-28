import re
import requests
from datetime import datetime, timezone
from statistics import mean
from .config import GITHUB_TOKEN

API = "https://api.github.com"


class GitHubProblem(Exception):
    pass


def parse_repo_url(value: str):
    value = value.strip().rstrip("/")
    match = re.fullmatch(
        r"https?://(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)(?:\.git)?",
        value,
        re.I,
    )
    if not match:
        raise GitHubProblem(
            "Enter a valid public GitHub repository URL, such as "
            "https://github.com/kubernetes/kubernetes."
        )
    owner, repo = match.group(1), match.group(2).removesuffix(".git")
    if owner.lower() in {"features", "topics", "orgs", "settings", "marketplace", "login"}:
        raise GitHubProblem("That URL does not look like a repository. Enter github.com/owner/repository.")
    return owner, repo


class Client:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "InfraScope-Assessment",
        })
        if GITHUB_TOKEN:
            self.session.headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    def get(self, path, params=None):
        try:
            response = self.session.get(API + path, params=params, timeout=25)
        except requests.RequestException as exc:
            raise GitHubProblem("Could not connect to GitHub. Check your internet connection.") from exc
        if response.status_code == 404:
            raise GitHubProblem("Repository not found or not publicly accessible.")
        if response.status_code == 403 and response.headers.get("X-RateLimit-Remaining") == "0":
            raise GitHubProblem("GitHub API rate limit reached. Configure GITHUB_TOKEN in backend/.env and restart the backend.")
        if response.status_code == 401:
            raise GitHubProblem("GitHub rejected GITHUB_TOKEN. Create or copy a valid GitHub personal access token, put it in backend/.env as GITHUB_TOKEN=your_token_without_quotes, and restart the backend. Do not share the token in screenshots or commit it to source control.")
        if response.status_code >= 400:
            raise GitHubProblem(f"GitHub API returned HTTP {response.status_code}. Please try again later.")
        return response.json()


def analyze_repository(url: str):
    owner, repo = parse_repo_url(url)
    client = Client()
    base = f"/repos/{owner}/{repo}"
    data = client.get(base)

    contributors = []
    for page in range(1, 4):
        batch = client.get(base + "/contributors", {"per_page": 100, "page": page})
        contributors.extend(batch)
        if len(batch) < 100:
            break

    commits = []
    for page in range(1, 4):
        batch = client.get(base + "/commits", {"per_page": 100, "page": page})
        commits.extend(batch)
        if len(batch) < 100:
            break

    counts = {}
    for commit in commits:
        author = commit.get("author") or {}
        raw_author = commit.get("commit", {}).get("author") or {}
        login = author.get("login") or raw_author.get("email") or "unknown"
        counts[login] = counts.get(login, 0) + 1

    total_commits = sum(counts.values())
    top_share = max(counts.values(), default=0) / total_commits if total_commits else 0
    hhi = sum((count / total_commits) ** 2 for count in counts.values()) if total_commits else 0

    releases = []
    for page in range(1, 3):
        batch = client.get(base + "/releases", {"per_page": 100, "page": page})
        releases.extend(batch)
        if len(batch) < 100:
            break

    release_dates = []
    for release in releases:
        stamp = release.get("published_at") or release.get("created_at")
        if stamp:
            try:
                parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=timezone.utc)
                release_dates.append(parsed)
            except ValueError:
                pass
    release_dates.sort()
    gaps = [(release_dates[i] - release_dates[i - 1]).total_seconds() / 86400 for i in range(1, len(release_dates))]
    average_gap = round(mean(gaps), 2) if gaps else None
    latest_release_age = round((datetime.now(timezone.utc) - release_dates[-1]).total_seconds() / 86400, 1) if release_dates else None

    # O3: composite indicator intentionally excludes stars/forks to reduce popularity dependence.
    # Component definitions are transparent heuristics, not learned model weights.
    contributor_breadth = min(len(contributors) / 20, 1) * 30
    concentration_component = max(0, 1 - top_share) * 35
    release_volume_component = min(len(releases) / 12, 1) * 20
    if latest_release_age is None:
        recency_component = 0
    elif latest_release_age <= 180:
        recency_component = 15
    elif latest_release_age <= 365:
        recency_component = 10
    elif latest_release_age <= 730:
        recency_component = 5
    else:
        recency_component = 0
    sustainability_score = round(contributor_breadth + concentration_component + release_volume_component + recency_component, 1)

    if sustainability_score >= 70:
        continuity_band = "Higher observed continuity signals"
    elif sustainability_score >= 40:
        continuity_band = "Mixed observed continuity signals"
    else:
        continuity_band = "Lower observed continuity signals"

    limitations = [
        "Commit author counts use up to 300 recent commits, not the repository's complete history.",
        "The contributors endpoint can be capped and may omit anonymous contributors.",
        "Release cadence depends on project-specific release practices; some mature projects release infrequently.",
        "The sustainability score is a transparent heuristic that excludes stars and forks; it is not a trained or independently validated model.",
        "The continuity band is exploratory decision support, not a probability, guarantee, security assessment, or adoption verdict.",
    ]
    license_data = data.get("license") or {}
    distribution = sorted(
        [{"author": name, "commits": count, "share": round(count / total_commits, 4) if total_commits else 0} for name, count in counts.items()],
        key=lambda item: item["commits"], reverse=True,
    )[:20]
    return {
        "repo_url": data.get("html_url", url),
        "repo_full_name": data.get("full_name", f"{owner}/{repo}"),
        "stars": data.get("stargazers_count", 0),
        "forks": data.get("forks_count", 0),
        "issues_count": data.get("open_issues_count", 0),
        "contributors_count": len(contributors),
        "active_commit_authors": len(counts),
        "top1_share": round(top_share, 4),
        "hhi": round(hhi, 4),
        "releases_count": len(releases),
        "average_release_gap": average_gap,
        "latest_release_age_days": latest_release_age,
        "sustainability_score": sustainability_score,
        "continuity_band": continuity_band,
        "score_components": {
            "contributor_breadth": round(contributor_breadth, 1),
            "contributor_distribution": round(concentration_component, 1),
            "release_volume": round(release_volume_component, 1),
            "release_recency": round(recency_component, 1),
        },
        "score_method": "Transparent 0-100 heuristic based on contributor breadth, sampled contributor concentration, observed release volume, and latest release recency. Stars and forks are excluded.",
        "prediction_status": "exploratory_heuristic_not_validated",
        "description": data.get("description"),
        "default_branch": data.get("default_branch"),
        "language": data.get("language"),
        "license_name": license_data.get("spdx_id"),
        "commit_sample_size": len(commits),
        "commit_author_distribution": distribution,
        "release_dates": [date.isoformat() for date in release_dates],
        "limitations": limitations,
    }
