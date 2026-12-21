"""The live parts of README.md: the open-source block and the numbers quoted in the prose."""

import re
from art import upstream

START, END = "<!-- OSS:START -->", "<!-- OSS:END -->"
IN_REVIEW_NAMES = 6


def face(owner, size=20):
    return (f'<img src="https://github.com/{owner}.png?size={size * 2}" width="{size}" height="{size}" '
            f'alt="" align="top" />')


def oss_block(data):
    user, up = data["user"], upstream(data)
    people = set(data["people"])

    def mine(owner, repo):
        return f"https://github.com/{owner}/{repo}/pulls?q=is%3Apr+author%3A{user}"

    merged = sorted(((k, v) for k, v in up["repos"].items() if v["merged"]),
                    key=lambda kv: (-kv[1]["merged"], kv[0][1].lower()))
    shipped = ", ".join(f'<a href="{mine(o, r)}">{o}/{r}</a>&nbsp;({v["merged"]})' for (o, r), v in merged)
    out = [START, f'<b>{up["merged"]} pull requests merged</b> into {shipped}.', ""]

    # Repos with nothing merged yet, best known first.
    waiting = sorted((k for k, v in up["repos"].items() if not v["merged"]),
                     key=lambda k: -data["stars"].get("/".join(k), 0))
    if waiting:
        names = ", ".join(f'<a href="{mine(o, r)}">{o}/{r}</a>' for o, r in waiting[:IN_REVIEW_NAMES])
        out += [f'{up["open"]} more are in review, in {names} and others.', ""]

    out += ["<details>",
            f'<summary>All {len(up["repos"])} repositories</summary>',
            "<br>", "", "<table>",
            '  <tr><th align="left">Repository</th><th>Merged</th><th>In review</th><th align="left"></th></tr>']
    ranked = sorted(up["repos"].items(), key=lambda kv: (-kv[1]["merged"], -kv[1]["open"], kv[0][1].lower()))
    for (owner, repo), r in ranked:
        out.append(
            f'  <tr><td>{face(owner, 16)} <a href="{mine(owner, repo)}">{owner}/{repo}</a></td>'
            f'<td align="center">{r["merged"]}</td><td align="center">{r["open"]}</td>'
            f'<td><code>{"█" * r["merged"] + "░" * r["open"]}</code></td></tr>')
    rest = [p for p in data["prs"] if p["owner"] in people]
    if rest:
        m = sum(p["merged"] for p in rest)
        o = len(rest) - m
        count = len({(p["owner"], p["repo"]) for p in rest})
        out.append(
            f'  <tr><td><i>Friends\' and team repos</i> · {count} (not counted above)</td>'
            f'<td align="center">{m}</td><td align="center">{o}</td>'
            f'<td><code>{"█" * m + "░" * o}</code></td></tr>')
    out += ["</table>", "", "<sub>█ merged · ░ in review · pull requests closed without merging are left out</sub>",
            "</details>", END]
    return out


def update(path, data):
    raw = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(raw):
        raise SystemExit(f"README.md has no {START} … {END} markers")
    raw = pattern.sub(lambda _: nl.join(oss_block(data)), raw)
    up = upstream(data)
    live = {
        "merged": up["merged"], "open": up["open"],
        "lc": data["leetcode"]["rating"], "lctop": data["leetcode"]["top"],
        "cf": data["codeforces"]["rating"],
    }
    for key, value in live.items():   # <!--merged-->37<!--/merged-->
        raw = re.sub(f"<!--{key}-->.*?<!--/{key}-->", f"<!--{key}-->{value}<!--/{key}-->", raw)
    path.write_bytes(raw.encode("utf-8"))
