"""Rebuild the "Open Source Contributions" section of README.md from live GitHub data.

Finds every pull request the user opened in repositories they don't own,
drops the ones closed without merging, and renders the block between
<!-- OSS:START --> and <!-- OSS:END -->.

Standard library only. Needs GITHUB_TOKEN in the environment.
"""

import json
import os
import re
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path

USER = os.environ.get("UPSTREAM_USER", "Dhruv-Sh-git")
README = Path(__file__).resolve().parents[2] / "README.md"
START, END = "<!-- OSS:START -->", "<!-- OSS:END -->"
LOG_LINES = 8
TITLE_WIDTH = 56
REPO_WIDTH = 22
# Owners to leave out, e.g. friends' personal repos: UPSTREAM_EXCLUDE="alice,bob"
EXCLUDE = {o.strip().lower() for o in os.environ.get("UPSTREAM_EXCLUDE", "").split(",") if o.strip()}

RED, YELLOW, GREEN, BG = "F80D00", "F8D866", "2EA043", "0D1117"


def get(url):
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-readme-upstream",
    })
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


def personal_accounts(owners):
    """Owners that are individual users rather than organizations."""
    return {o for o in owners if get(f"https://api.github.com/users/{o}")["type"] == "User"}


def fetch_prs():
    query = f"is:pr author:{USER} -user:{USER}"
    prs, page = [], 1
    while page <= 10:  # the search API stops at 1000 results
        url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
            {"q": query, "per_page": 100, "page": page, "sort": "created"}
        )
        items = get(url)["items"]
        for it in items:
            merged_at = (it.get("pull_request") or {}).get("merged_at")
            if it["state"] == "closed" and not merged_at:
                continue  # closed without merging
            owner, repo = it["repository_url"].split("/")[-2:]
            if owner.lower() in EXCLUDE:
                continue
            prs.append({
                "owner": owner,
                "repo": repo,
                "number": it["number"],
                # drop leading tags like "[issue-3447] [FE] "
                "title": re.sub(r"^(\[[^\]]*\]\s*)+", "", it["title"]).strip() or it["title"],
                "url": it["html_url"],
                "merged": bool(merged_at),
                "when": merged_at or it["created_at"],
            })
        if len(items) < 100:
            break
        page += 1
    return prs


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def clip(text, width):
    return text if len(text) <= width else text[: width - 1] + "…"


def badge(label, value, color):
    return (f'<img src="https://img.shields.io/badge/{urllib.parse.quote(label)}-{value}-{color}'
            f'?style=for-the-badge&labelColor={BG}" alt="{label}: {value}" />')


def render(prs):
    merged = sum(p["merged"] for p in prs)
    by_repo = defaultdict(lambda: {"merged": 0, "open": 0})
    by_owner = defaultdict(int)
    for p in prs:
        key = (p["owner"], p["repo"])
        by_repo[key]["merged" if p["merged"] else "open"] += 1
        by_owner[p["owner"]] += 1
    # Personal (non-org) repos are grouped as "others" at the bottom.
    people = personal_accounts(by_owner)
    orgs = {o: n for o, n in by_owner.items() if o not in people}
    others_prs = sum(n for o, n in by_owner.items() if o in people)

    out = [
        START,
        '<p align="center">',
        '  <img src="assets/oss-header.svg" width="100%" '
        'alt="Open Source Contributions. The work speaks for itself. A live feed of code '
        'I\'ve shipped across open-source projects, synced every 6 hours." />',
        "</p>",
        "",
        '<p align="center">',
        "  " + badge("merged", merged, GREEN),
        "  " + badge("in review", len(prs) - merged, YELLOW),
        "  " + badge("repos", len(by_repo), RED),
        "  " + badge("orgs", len(orgs), RED),
        "</p>",
        "",
        '<p align="center">',
    ]

    # Avatar wall: one face per org, busiest first.
    for owner, n in sorted(orgs.items(), key=lambda kv: (-kv[1], kv[0].lower())):
        out.append(
            f'  <a href="https://github.com/{owner}" title="{owner} · {n} PR{"s" * (n != 1)}">'
            f'<img src="https://github.com/{owner}.png?size=80" width="40" height="40" alt="{owner}" /></a>'
        )
    if others_prs:
        out.append(f'  <br><sub>+ others · {others_prs} PR{"s" * (others_prs != 1)}</sub>')
    out += ["</p>", "", "<pre>"]

    # Terminal-style log of the latest merges.
    shipped = sorted((p for p in prs if p["merged"]), key=lambda p: p["when"], reverse=True)[:LOG_LINES]
    refs = [f"{clip(p['repo'], REPO_WIDTH)}#{p['number']}" for p in shipped]
    col = max(map(len, refs), default=0)
    out.append(f"<b>dhruv@open-source</b>:~$ git log --author={USER} --merged -n {LOG_LINES}")
    out.append("")
    for p, ref in zip(shipped, refs):
        date = datetime.strptime(p["when"][:10], "%Y-%m-%d").strftime("%b %d")
        out.append(
            f'<b>✔</b> {date}  <a href="{p["url"]}">{esc(ref)}</a>{" " * (col - len(ref))}'
            f'  {esc(clip(p["title"], TITLE_WIDTH))}'
        )
    out.append("")
    out.append(f"<i>+ {len(prs) - sum(p['merged'] for p in prs)} more in review across "
               f"{len({(p['owner'], p['repo']) for p in prs if not p['merged']})} repos</i>")
    out += ["</pre>", ""]

    # Full ledger, folded away.
    out += [
        "<details>",
        f"<summary><b>Full ledger</b> · {len(by_repo)} repositories</summary>",
        "<br>",
        "",
        "<table>",
        "  <tr><th align=\"left\">Repository</th><th>Merged</th><th>In review</th><th align=\"left\"></th></tr>",
    ]
    ranked = sorted(
        ((k, r) for k, r in by_repo.items() if k[0] not in people),
        key=lambda kv: (-kv[1]["merged"], -kv[1]["open"], kv[0][1].lower()),
    )
    for (owner, repo), r in ranked:
        bar = "█" * r["merged"] + "░" * r["open"]  # one block per PR
        link = f"https://github.com/{owner}/{repo}/pulls?q=is%3Apr+author%3A{USER}"
        out.append(
            f'  <tr><td><img src="https://github.com/{owner}.png?size=40" width="16" height="16" /> '
            f'<a href="{link}">{owner}/{repo}</a></td>'
            f'<td align="center">{r["merged"]}</td><td align="center">{r["open"]}</td>'
            f"<td><code>{bar}</code></td></tr>"
        )
    rest = [r for (o, _), r in by_repo.items() if o in people]
    if rest:
        m, o = sum(r["merged"] for r in rest), sum(r["open"] for r in rest)
        out.append(
            f'  <tr><td><i>Others</i> · {len(rest)} repo{"s" * (len(rest) != 1)}</td>'
            f'<td align="center">{m}</td><td align="center">{o}</td>'
            f'<td><code>{"█" * m + "░" * o}</code></td></tr>'
        )
    out += ["</table>", "", "<sub>█ merged · ░ in review · closed-unmerged PRs are left out</sub>",
            "</details>", END]
    return out


def main():
    raw = README.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    block = nl.join(render(fetch_prs()))
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(raw):
        raise SystemExit(f"README.md has no {START} … {END} markers")
    README.write_bytes(pattern.sub(lambda _: block, raw).encode("utf-8"))


if __name__ == "__main__":
    main()
