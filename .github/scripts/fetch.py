"""Live numbers for the profile: upstream pull requests and contest ratings."""

import base64
import http.client
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

USER = os.environ.get("UPSTREAM_USER", "Dhruv-Sh-git")
CODEFORCES = "Dr3w"
LEETCODE = "dhruv-bit"
# Owners to leave out, e.g. friends' personal repos: UPSTREAM_EXCLUDE="alice,bob"
EXCLUDE = {o.strip().lower() for o in os.environ.get("UPSTREAM_EXCLUDE", "").split(",") if o.strip()}
# Last good contest numbers, used when a contest site does not answer.
LAST_GOOD = Path(__file__).with_name("last_good.json")
AGENT = "profile-readme-build"


def _open(url, data=None, headers=None, timeout=30, tries=4):
    """urlopen with a few retries, since a dropped connection should not fail the build."""
    req = urllib.request.Request(url, data=data, headers={"User-Agent": AGENT, **(headers or {})})
    for attempt in range(tries):
        try:
            return urllib.request.urlopen(req, timeout=timeout)
        except urllib.error.HTTPError as err:
            if err.code < 500 or attempt == tries - 1:
                raise
        except (urllib.error.URLError, http.client.HTTPException, OSError):
            if attempt == tries - 1:
                raise
        time.sleep(2 * (attempt + 1))


def github(url):
    with _open(url, headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                             "Accept": "application/vnd.github+json"}) as resp:
        return json.load(resp)


def pull_requests():
    """Every PR the user opened in repos they don't own, minus the ones closed unmerged."""
    query = f"is:pr author:{USER} -user:{USER}"
    prs, page = [], 1
    while page <= 10:  # the search API stops at 1000 results
        url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
            {"q": query, "per_page": 100, "page": page, "sort": "created"})
        items = github(url)["items"]
        for it in items:
            merged_at = (it.get("pull_request") or {}).get("merged_at")
            if it["state"] == "closed" and not merged_at:
                continue
            owner, repo = it["repository_url"].split("/")[-2:]
            if owner.lower() in EXCLUDE:
                continue
            prs.append({
                "owner": owner,
                "repo": repo,
                "number": it["number"],
                # drop leading tags like "[issue-3447] [FE] " and bot markers
                "title": re.sub(r"^((\[[^\]]*\]|🤖)\s*)+", "", it["title"]).strip() or it["title"],
                "url": it["html_url"],
                "merged": bool(merged_at),
                "when": merged_at or it["created_at"],
            })
        if len(items) < 100:
            break
        page += 1
    return prs


def personal_accounts(owners):
    """Owners that are individual users rather than organizations."""
    return sorted(o for o in owners if github(f"https://api.github.com/users/{o}")["type"] == "User")


def avatar(owner):
    """Org avatar as a data URI, or None."""
    try:
        with _open(f"https://github.com/{owner}.png?size=64") as resp:
            kind = resp.headers.get_content_type()
            return f"data:{kind};base64,{base64.b64encode(resp.read()).decode()}"
    except Exception as err:  # the artwork falls back to a monogram
        print(f"avatar {owner}: {err}")
        return None


def codeforces():
    with _open(f"https://codeforces.com/api/user.info?handles={CODEFORCES}") as resp:
        user = json.load(resp)["result"][0]
    return {"rating": int(user["rating"]), "rank": user["rank"].title()}


def _leetcode(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    with _open("https://leetcode.com/graphql", data=body,
               headers={"Content-Type": "application/json", "Referer": "https://leetcode.com"}) as resp:
        return json.load(resp)["data"]


def leetcode():
    data = _leetcode(
        "query($u:String!){userContestRanking(username:$u){rating topPercentage badge{name}}"
        "matchedUser(username:$u){submitStats{acSubmissionNum{difficulty count}}}}", {"u": LEETCODE})
    rank = data["userContestRanking"]
    solved = {r["difficulty"]: r["count"] for r in data["matchedUser"]["submitStats"]["acSubmissionNum"]}
    # Submissions per day for the last 53 weeks, as {"YYYY-MM-DD": count}.
    today = datetime.now(timezone.utc).date()
    first = today - timedelta(days=370)
    days = {}
    for year in sorted({first.year, today.year}):
        cal = _leetcode("query($u:String!,$y:Int){matchedUser(username:$u){userCalendar(year:$y)"
                        "{submissionCalendar}}}", {"u": LEETCODE, "y": year})
        for ts, count in json.loads(cal["matchedUser"]["userCalendar"]["submissionCalendar"]).items():
            day = datetime.fromtimestamp(int(ts), timezone.utc).date()
            if first <= day <= today:
                days[day.isoformat()] = count
    return {"rating": round(rank["rating"]), "top": round(rank["topPercentage"], 1),
            "badge": (rank.get("badge") or {}).get("name") or "", "solved": solved.get("All", 0),
            "easy": solved.get("Easy", 0), "medium": solved.get("Medium", 0), "hard": solved.get("Hard", 0),
            "days": dict(sorted(days.items()))}


# Markup, config and notebook output say little about what the code is written in.
HIDDEN_LANGUAGES = {"HTML", "CSS", "Batchfile", "Makefile", "Nix", "kvlang", "Jupyter Notebook",
                    "Dockerfile", "Shell", "MDX", "SCSS", "PowerShell", "Procfile"}


def languages(top=6):
    """Share per language across the user's own repos, weighing size and repo count equally."""
    size, count = defaultdict(int), defaultdict(int)
    repos = github(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100")
    for repo in repos:
        if repo["fork"]:
            continue
        for name, nbytes in github(repo["languages_url"]).items():
            if name not in HIDDEN_LANGUAGES:
                size[name] += nbytes
                count[name] += 1
    score = {name: (size[name] * count[name]) ** 0.5 for name in size}
    best = sorted(score, key=lambda k: (-score[k], k))[:top]
    total = sum(score[k] for k in best) or 1
    return [[k, round(100 * score[k] / total, 1)] for k in best]


def contests():
    """Contest numbers, falling back to the last good ones per site."""
    good = json.loads(LAST_GOOD.read_text(encoding="utf-8"))
    for key, source in (("codeforces", codeforces), ("leetcode", leetcode)):
        try:
            good[key] = source()
        except Exception as err:
            print(f"{key}: keeping last good numbers ({err})")
    LAST_GOOD.write_text(json.dumps(good, indent=2) + "\n", encoding="utf-8", newline="\n")
    return good


def collect():
    prs = pull_requests()
    owners = sorted({p["owner"] for p in prs})
    people = personal_accounts(owners)
    merged_owners = {p["owner"] for p in prs if p["merged"] and p["owner"] not in people}
    repos = sorted({f'{p["owner"]}/{p["repo"]}' for p in prs if p["owner"] not in people})
    return {
        "user": USER,
        "prs": prs,
        "people": people,
        "avatars": {o: avatar(o) for o in sorted(merged_owners)},
        "stars": {r: github(f"https://api.github.com/repos/{r}")["stargazers_count"] for r in repos},
        "languages": languages(),
        **contests(),
    }
