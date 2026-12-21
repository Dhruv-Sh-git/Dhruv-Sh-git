"""The profile artwork. Each function returns one SVG document as a string."""

from collections import defaultdict

from kit import (BG, BORDER, EMBER1, EMBER2, EMBER3, FAINT, GREEN, MUTED, PANEL, PANEL2, SOFT, TEXT,
                 Doc, elbow, fit, measure, n, typed, wrap)

W = 1200


def upstream(data):
    """Counts for PRs in organization-owned repos (friends' personal repos are left out)."""
    people = set(data["people"])
    prs = [p for p in data["prs"] if p["owner"] not in people]
    repos = defaultdict(lambda: {"merged": 0, "open": 0})
    for p in prs:
        repos[(p["owner"], p["repo"])]["merged" if p["merged"] else "open"] += 1
    return {
        "prs": prs,
        "repos": dict(repos),
        "merged": sum(p["merged"] for p in prs),
        "open": sum(not p["merged"] for p in prs),
        "merged_orgs": len({p["owner"] for p in prs if p["merged"]}),
        "orgs": len({p["owner"] for p in prs}),
    }


# --------------------------------------------------------------------------
# hero
# --------------------------------------------------------------------------
def hero(data):
    up = upstream(data)
    lc, cf = data["leetcode"], data["codeforces"]
    d = Doc(W, 640, f"Dhruv Shaswat, full-stack and AI systems engineer. {up['merged']} pull requests "
                    f"merged upstream across {up['merged_orgs']} open-source organizations. "
                    f"LeetCode {lc['badge']} {lc['rating']}, Codeforces {cf['rank']} {cf['rating']}.")
    d.backdrop(glow=(0.86, 0.08), glow_strength=0.26)
    ember = d.ember()
    X = 72

    # -- left: identity ----------------------------------------------------
    d.add(f'<g class="fade"><circle cx="{X + 6}" cy="87" r="5" fill="{GREEN}"/>'
          f'<circle class="ping" cx="{X + 6}" cy="87" r="5" fill="{GREEN}"/>',
          d.text("SOFTWARE ENGINEER  ·  BIT MESRA ’27  ·  INDIA", X + 24, 92.5, 15.5, "m4", MUTED, track=2.2),
          "</g>")
    d.add(f'<g class="rise" style="animation-delay:.1s">{d.text("Dhruv", X - 6, 216, 124, "d7", TEXT, track=-3)}</g>',
          f'<g class="rise" style="animation-delay:.22s">'
          f'{d.ember_text("Shaswat", X - 6, 330, 124, "d7", track=-3)}</g>',
          f'<g class="rise" style="animation-delay:.36s">'
          f'{d.text("Full-stack & AI systems engineer", X, 388, 30, "d5", SOFT)}</g>')
    phrases = [
        f"{up['merged']} pull requests merged upstream",
        "multi-agent backends, shipped on AWS",
        f"LeetCode {lc['badge']} · Codeforces {cf['rank']}",
        "work in silence. let outcomes talk.",
    ]
    d.add(f'<g class="fade" style="animation-delay:.6s">'
          f'<path d="M{X} 431 l9 8 l-9 8" fill="none" stroke="{EMBER2}" stroke-width="3" '
          f'stroke-linecap="round" stroke-linejoin="round"/>',
          typed(d, phrases, X + 26, 446, 20, "m4", TEXT),
          "</g>")

    # -- right: merges flowing into main -----------------------------------
    rows = sorted(((k, v["merged"]) for k, v in up["repos"].items() if v["merged"]),
                  key=lambda kv: (-kv[1], kv[0][1].lower()))
    extra = None
    if len(rows) > 7:
        rest = rows[6:]
        rows, extra = rows[:6], (len(rest), sum(c for _, c in rest))
    x0, cw, trunk, top, tile_y = 632, 362, 1096, 104, 500
    ember_v = d.ember((0, 70, 0, tile_y))
    step = 49 if len(rows) + bool(extra) >= 7 else 54
    d.add(f'<g class="fade" style="animation-delay:.3s">',
          d.text("MERGED INTO", x0 + 4, 66, 13.5, "m4", MUTED, track=2.4),
          d.text("PRS", x0 + cw - 14, 66, 13.5, "m4", MUTED, anchor="end", track=2.4),
          d.text("main", trunk, 56, 14, "m4", MUTED, anchor="middle"),
          "</g>")
    d.add(f'<path class="draw" pathLength="1" d="M{trunk} 70 V{tile_y}" fill="none" '
          f'stroke="url(#{ember_v})" stroke-width="3" stroke-linecap="round" style="animation-delay:.4s"/>',
          f'<circle cx="{trunk}" cy="70" r="5" fill="{BG}" stroke="{EMBER1}" stroke-width="2.5"/>')

    entries = [(f"{o}", r, c, data["avatars"].get(o)) for (o, r), c in rows]
    if extra:
        entries.append((f"+ {extra[0]} more repos", "", extra[1], None))
    for i, (owner, repo, count, avatar) in enumerate(entries):
        cy = top + i * step
        delay = 0.5 + i * 0.09
        path = elbow(x0 + cw, cy, trunk, cy + 36, 36)
        # chip
        chip = [f'<rect x="{x0}" y="{cy - 19}" width="{cw}" height="38" rx="11" fill="{PANEL}" '
                f'stroke="{BORDER}"/>']
        tx = x0 + 14
        if repo:
            clip = d.uid("av")
            d.defs.append(f'<clipPath id="{clip}"><rect x="{x0 + 8}" y="{cy - 12}" width="24" height="24" '
                          f'rx="6"/></clipPath>')
            chip.append(f'<rect x="{x0 + 8}" y="{cy - 12}" width="24" height="24" rx="6" fill="#fff"/>')
            if avatar:
                chip.append(f'<image href="{avatar}" x="{x0 + 8}" y="{cy - 12}" width="24" height="24" '
                            f'clip-path="url(#{clip})"/>')
            else:
                chip.append(d.text(owner[0].upper(), x0 + 20, cy + 6, 16, "d7", BG, anchor="middle"))
            tx = x0 + 42
        chip.append(d.text(owner, tx, cy + 5.5, 16, "d7", TEXT))
        count_w = measure(str(count), 16, "m7")
        if repo:
            ox = tx + measure(owner, 16, "d7")
            room = x0 + cw - 14 - count_w - 16 - ox - measure(" / ", 14, "m4")
            chip.append(d.text(" / " + fit(repo, 14, "m4", room), ox, cy + 5, 14, "m4", MUTED))
        chip.append(d.text(str(count), x0 + cw - 14, cy + 5.5, 16, "m7", f"url(#{ember})", anchor="end"))
        d.add(f'<g class="rise" style="animation-delay:{n(delay)}s">{"".join(chip)}</g>')
        # branch into the trunk
        d.add(f'<path class="draw" pathLength="1" d="{path}" fill="none" stroke="{EMBER2}" '
              f'stroke-opacity=".5" stroke-width="2" style="animation-delay:{n(delay + .2)}s"/>',
              f'<circle cx="{trunk}" cy="{cy + 36}" r="4" fill="{BG}" stroke="{EMBER2}" stroke-width="2"/>')
        # commits travelling down the branch, more of them for busier repos
        dots = min(3, 1 + count // 5)
        dur = 3.6 + (i % 3) * 0.5
        for k in range(dots):
            begin = 1.6 + i * 0.37 + k * dur / dots
            d.add(f'<circle r="4.5" fill="{EMBER3}" opacity="0">'
                  f'<animateMotion dur="{n(dur)}s" begin="{n(begin)}s" repeatCount="indefinite" '
                  f'path="{path} V{tile_y}" calcMode="linear"/>'
                  f'<animate attributeName="opacity" dur="{n(dur)}s" begin="{n(begin)}s" '
                  f'repeatCount="indefinite" values="0;1;1;0" keyTimes="0;.08;.9;1"/></circle>')

    # -- bottom: numbers ---------------------------------------------------
    tiles = [
        (str(lc["rating"]), f"LEETCODE {lc['badge'].upper()} · TOP {lc['top']}%", TEXT),
        (str(cf["rating"]), f"CODEFORCES {cf['rank'].upper()}", TEXT),
        ("1000+", "DSA PROBLEMS SOLVED", TEXT),
        (str(up["merged"]), "PRS MERGED UPSTREAM", f"url(#{ember})"),
    ]
    tw, gap = 252, 16
    for i, (value, label, fill) in enumerate(tiles):
        tx = X + i * (tw + gap)
        hot = i == len(tiles) - 1
        d.add(f'<g class="rise" style="animation-delay:{n(.7 + i * .1)}s">'
              f'<rect x="{tx}" y="{tile_y}" width="{tw}" height="104" rx="18" fill="{PANEL}" '
              f'stroke="{f"url(#{ember})" if hot else BORDER}" stroke-width="{1.5 if hot else 1}"/>',
              d.odometer(value, tx + 24, tile_y + 58, 48, "d7", fill, delay=1.0 + i * 0.12, track=-1),
              d.label(label, tx + 24, tile_y + 85, 13.5, tw - 44),
              "</g>")
    d.add(f'<circle cx="{trunk}" cy="{tile_y}" r="6.5" fill="{EMBER2}"/>'
          f'<circle class="ping" cx="{trunk}" cy="{tile_y}" r="6.5" fill="{EMBER2}"/>')
    return d.render()


# --------------------------------------------------------------------------
# section headers
# --------------------------------------------------------------------------
def section(index, title, note):
    d = Doc(W, 92, f"{title}. {note}")
    d.backdrop(glow=(0.02, 0.5), radius=22, grid=False, glow_strength=0.22)
    line = d.ember((40, 0, 420, 0))
    d.add(f'<g class="rise">{d.text(index, 40, 57, 17, "m7", EMBER2, track=1)}',
          d.text(title, 84, 59, 31, "d7", TEXT, track=-0.4), "</g>",
          f'<g class="fade" style="animation-delay:.3s">'
          f'{d.label(note, W - 40, 56, 14, 560, fill=MUTED, track=1.2, anchor="end")}</g>',
          f'<path class="draw" pathLength="1" d="M40 91 H420" stroke="url(#{line})" stroke-width="2.5" '
          f'stroke-linecap="round" fill="none" style="animation-delay:.2s"/>')
    return d.render()


# --------------------------------------------------------------------------
# AgentflowAI architecture
# --------------------------------------------------------------------------
def _node(d, x, cy, w, h, title, sub, hot=False, delay=0.0):
    stroke = EMBER2 if hot else BORDER
    out = (f'<g class="rise" style="animation-delay:{n(delay)}s">'
           f'<rect x="{n(x)}" y="{n(cy - h / 2)}" width="{n(w)}" height="{n(h)}" rx="14" fill="{PANEL}" '
           f'stroke="{stroke}" stroke-width="{1.5 if hot else 1}"/>')
    if sub:
        out += d.text(title, x + 16, cy - 2, 17, "d7", TEXT) + d.label(sub, x + 16, cy + 17, 12, w - 28, track=0.3)
    else:
        out += d.text(title, x + 16, cy + 6, 17, "d7", TEXT)
    return out + "</g>"


def agentflow(data):
    d = Doc(W, 700, "AgentflowAI architecture: a React client behind a load balancer and an API gateway, "
                    "with auth, chat, agent and billing services on AWS ECS Fargate, backed by Redis, "
                    "MongoDB, Qdrant, S3 and Razorpay.")
    d.backdrop(glow=(0.1, 0.0), glow_strength=0.2)
    X = 64
    d.add(f'<g class="rise">{d.text("FLAGSHIP BUILD", X, 66, 13, "m7", EMBER2, track=2.6)}',
          d.text("AgentflowAI", X, 116, 48, "d7", TEXT, track=-1),
          d.text("A multi-agent AI platform, split into microservices and deployed on AWS ECS Fargate.",
                 X, 152, 20, "d5", SOFT), "</g>")
    link, lw = d.chip("view the repo  ↗", 0, 0, 14.5, "m7", TEXT, PANEL2, EMBER2, pad=18, h=40)
    d.add(f'<g class="fade" transform="translate({n(W - X - lw)} 52)">{link}</g>')

    mid = 414
    # edges first, so nodes sit on top
    client, alb, gw = (X, 150), (252, 132), (434, 172)
    services = [("Auth", "Firebase Admin", 240, 60), ("Chat", "conversations", 326, 60),
                ("Agent", "LangGraph · 8 agents", 432, 84), ("Billing", "plans · payments", 538, 60)]
    stores = [("Redis", "cache · rate limits", 240), ("MongoDB", "users · chats", 326),
              ("Qdrant", "RAG vectors", 400), ("Amazon S3", "generated files", 464),
              ("Razorpay", "subscriptions", 538)]
    sx, sw, tx, tw = 694, 196, 956, 180
    links = [(0, 0), (1, 1), (2, 2), (2, 3), (3, 4)]   # service index -> store index

    def edge(path, delay, hot=False):
        return (f'<path d="{path}" fill="none" stroke="{BORDER}" stroke-width="1.5"/>'
                f'<path class="flow" d="{path}" fill="none" stroke="{EMBER2}" '
                f'stroke-opacity="{.9 if hot else .55}" stroke-width="1.5" '
                f'style="animation-delay:-{n(delay)}s"/>')

    seg_in = f"M{client[0] + client[1]} {mid} H{alb[0]} M{alb[0] + alb[1]} {mid} H{gw[0]}"
    d.add(f'<g class="fade" style="animation-delay:.5s">', edge(seg_in, 0, hot=True))
    fan = {}
    for i, (_, _, cy, _) in enumerate(services):
        fan[i] = f"M{gw[0] + gw[1]} {mid} C{sx - 36} {mid} {gw[0] + gw[1] + 36} {cy} {sx} {cy}"
        d.add(edge(fan[i], i * 0.2))
    out = {}
    for si, ti in links:
        cy, ty = services[si][2], stores[ti][2]
        out[(si, ti)] = (f"M{sx + sw} {cy} H{tx}" if cy == ty else
                         f"M{sx + sw} {cy} C{sx + sw + 40} {cy} {tx - 40} {ty} {tx} {ty}")
        d.add(edge(out[(si, ti)], ti * 0.15))
    d.add("</g>")

    # the Fargate boundary
    d.add(f'<g class="fade" style="animation-delay:.3s">'
          f'<rect x="410" y="188" width="504" height="412" rx="20" fill="#fff" fill-opacity=".018" '
          f'stroke="{FAINT}" stroke-dasharray="5 7"/>',
          d.text("AWS ECS · FARGATE", 430, 216, 12.5, "m7", MUTED, track=2.2), "</g>")

    d.add(_node(d, client[0], mid, client[1], 76, "React client", "Redux · REST", delay=.1),
          _node(d, alb[0], mid, alb[1], 76, "ALB", "load balancer", delay=.18),
          _node(d, gw[0], mid, gw[1], 96, "API Gateway", "auth · routing", hot=True, delay=.26))
    for i, (name, sub, cy, h) in enumerate(services):
        d.add(_node(d, sx, cy, sw, h, name, sub, hot=name == "Agent", delay=.34 + i * .07))
    for i, (name, sub, cy) in enumerate(stores):
        d.add(_node(d, tx, cy, tw, 54, name, sub, delay=.6 + i * .07))

    # requests travelling client -> gateway -> service -> store
    for k, (si, ti) in enumerate(links):
        route = (f"M{client[0] + client[1]} {mid} H{gw[0] + gw[1]} " + fan[si][fan[si].index("C"):]
                 + f" H{sx + sw} " + out[(si, ti)].split(" ", 2)[2])
        route = route.replace(f"H{sx + sw} H", "H")
        dur, begin = 4.2, 1.2 + k * 0.84
        d.add(f'<circle r="5" fill="{EMBER3}" opacity="0">'
              f'<animateMotion dur="{dur}s" begin="{n(begin)}s" repeatCount="indefinite" path="{route}"/>'
              f'<animate attributeName="opacity" dur="{dur}s" begin="{n(begin)}s" repeatCount="indefinite" '
              f'values="0;1;1;0" keyTimes="0;.06;.92;1"/></circle>')

    note = ["Every service ships as its own", "container from ECR and scales", "on its own behind one gateway."]
    d.add(f'<g class="fade" style="animation-delay:.8s">'
          f'<path d="M{X} 496 V564" stroke="{EMBER2}" stroke-width="2" stroke-linecap="round"/>')
    for i, line in enumerate(note):
        d.add(d.text(line, X + 16, 510 + i * 24, 16, "d5", MUTED))
    d.add("</g>")

    # agents and model providers
    y = 632
    d.add(f'<g class="rise" style="animation-delay:.9s">', d.text("AGENTS", X, y + 20, 12.5, "m7", MUTED, track=2.2))
    cx = X + 84
    for name in ("chat", "coding", "web search", "pdf", "pdf-rag", "ppt", "image", "vision"):
        svg, w = d.chip(name, cx, y, 13.5, "m4", SOFT, PANEL, BORDER, pad=11, h=30)
        d.add(svg)
        cx += w + 7
    d.add(d.label("Gemini · Groq · DeepSeek · OpenRouter", W - X, y + 20, 13.5, W - X - cx - 20,
                  fill=MUTED, track=0.4, anchor="end"), "</g>")
    return d.render()


# --------------------------------------------------------------------------
# project cards
# --------------------------------------------------------------------------
CW, CH = 592, 372


def _motif_pipeline(d, x, y):
    """Four agents handing work down the line."""
    d.css.append("@keyframes seq{0%,4%{opacity:0}8%,24%{opacity:1}30%,100%{opacity:0}}")
    out = [f'<path class="flow" d="M{x + 76} {y + 8} V{y + 168}" stroke="{EMBER2}" stroke-opacity=".6" '
           f'stroke-width="1.5" fill="none"/>']
    for i, name in enumerate(("plan", "research", "analyze", "generate")):
        ny = y + i * 44
        out.append(
            f'<rect x="{x}" y="{ny}" width="152" height="32" rx="10" fill="{PANEL}" stroke="{BORDER}"/>'
            f'<rect x="{x}" y="{ny}" width="152" height="32" rx="10" fill="{EMBER2}" fill-opacity=".12" '
            f'stroke="{EMBER2}" stroke-width="1.5" opacity="{1 if i == 0 else 0}" '
            f'style="animation:seq 5.2s linear {n(i * 1.3)}s infinite"/>'
            + d.text(name, x + 76, ny + 21, 13.5, "m4", SOFT, anchor="middle"))
    return "".join(out)


def _motif_editor(d, x, y):
    """A small editor typing out a solution."""
    d.css.append("@keyframes type{0%{transform:scaleX(0)}12%,88%{transform:scaleX(1)}100%{transform:scaleX(1);opacity:0}}"
                 ".ln{transform-box:fill-box;transform-origin:left center;animation:type 6s ease-out infinite both}")
    out = [f'<rect x="{x}" y="{y}" width="160" height="168" rx="12" fill="{PANEL}" stroke="{BORDER}"/>',
           f'<path d="M{x} {y + 28} H{x + 160}" stroke="{BORDER}"/>']
    for i, c in enumerate((EMBER1, EMBER3, GREEN)):
        out.append(f'<circle cx="{x + 16 + i * 14}" cy="{y + 14}" r="4" fill="{c}" fill-opacity=".85"/>')
    lines = [(0, 62, EMBER2), (14, 96, SOFT), (28, 70, MUTED), (28, 104, MUTED), (14, 52, SOFT),
             (0, 34, EMBER2), (0, 84, GREEN)]
    for i, (indent, w, color) in enumerate(lines):
        out.append(f'<rect class="ln" x="{x + 16 + indent}" y="{y + 44 + i * 17}" width="{w}" height="7" '
                   f'rx="3.5" fill="{color}" fill-opacity=".8" style="animation-delay:{n(i * .42)}s"/>')
    return "".join(out)


def _motif_eye(d, x, y):
    """An eye that keeps watching."""
    d.css.append("@keyframes look{0%,100%{transform:translateX(-20px)}50%{transform:translateX(20px)}}"
                 "@keyframes lid{0%,92%,100%{transform:scaleY(1)}96%{transform:scaleY(.08)}}"
                 ".eye{transform-box:fill-box;transform-origin:center;animation:lid 5s ease-in-out infinite}")
    cx, cy = x + 80, y + 84
    almond = f"M{cx - 78} {cy} Q{cx} {cy - 74} {cx + 78} {cy} Q{cx} {cy + 74} {cx - 78} {cy}Z"
    clip = d.uid("ey")
    d.defs.append(f'<clipPath id="{clip}"><path d="{almond}"/></clipPath>')
    return (f'<g class="eye"><path d="{almond}" fill="{PANEL}" stroke="{EMBER2}" stroke-width="2"/>'
            f'<g clip-path="url(#{clip})"><g style="animation:look 4s ease-in-out infinite">'
            f'<circle cx="{cx}" cy="{cy}" r="27" fill="{EMBER2}" fill-opacity=".18" stroke="{EMBER2}" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="11" fill="{EMBER3}"/></g></g></g>'
            f'<circle cx="{cx - 52}" cy="{y + 164}" r="4" fill="{GREEN}"/>'
            f'<circle class="ping" cx="{cx - 52}" cy="{y + 164}" r="4" fill="{GREEN}"/>'
            + d.text("PRESENT", cx - 40, y + 169, 12.5, "m7", MUTED, track=2))


def _motif_sonar(d, x, y):
    """A sensor pinging outward until it finds something."""
    d.css.append("@keyframes wave{0%{opacity:0}25%{opacity:.9}100%{opacity:0}}")
    ox, oy = x + 8, y + 160
    out = [f'<circle cx="{ox}" cy="{oy}" r="6" fill="{EMBER2}"/>']
    for i, r in enumerate((44, 78, 112, 146)):
        out.append(f'<path d="M{ox + r} {oy} A{r} {r} 0 0 0 {ox} {oy - r}" fill="none" stroke="{EMBER2}" '
                   f'stroke-width="2" stroke-linecap="round" opacity="{n(.75 - i * .15)}" '
                   f'style="animation:wave 2.4s ease-out {n(i * .32)}s infinite"/>')
    bx, by = ox + 96, oy - 86
    out.append(f'<circle cx="{bx}" cy="{by}" r="7" fill="{EMBER3}"/>'
               f'<circle class="ping" cx="{bx}" cy="{by}" r="7" fill="{EMBER3}" style="animation-delay:1.1s"/>'
               + d.text("elephant · 0.93", bx - 38, by - 18, 12.5, "m4", SOFT))
    return "".join(out)


PROJECTS = [
    {
        "file": "card-cortexa.svg", "url": "https://github.com/Dhruv-Sh-git/CORTEXA",
        "kicker": "AGENTIC RAG · LIVE", "name": "CORTEXA", "motif": _motif_pipeline,
        "body": "An autonomous PM agent. Planner, research, analyzer and generator agents "
                "reason over your own documents.",
        "chips": ["LangGraph", "FastAPI", "Qdrant", "Postgres", "Next.js"],
    },
    {
        "file": "card-interview.svg", "url": "https://github.com/Dhruv-Sh-git/Interview-AI",
        "kicker": "AI INTERVIEWER", "name": "Interview AI", "motif": _motif_editor,
        "body": "Runs DSA and system-design interviews: questions built from the résumé, "
                "a live code workspace, a scored report.",
        "chips": ["Next.js", "TypeScript", "Tailwind"],
    },
    {
        "file": "card-afk.svg", "url": "https://github.com/Dhruv-Sh-git/Hackaway_AFK_Guardian",
        "kicker": "1ST PLACE · HACKAWAY 2025", "name": "AFK Guardian", "motif": _motif_eye,
        "body": "Real-time presence tracking from eye, voice and input signals, with a live "
                "dashboard. Built in a 16-hour hackathon.",
        "chips": ["React", "Flask", "MediaPipe", "Python"],
    },
    {
        "file": "card-farm.svg", "url": "https://github.com/Dhruv-Sh-git/Farm-Automation",
        "kicker": "EDGE AI · RASPBERRY PI", "name": "Farm Guard", "motif": _motif_sonar,
        "body": "An ultrasonic sensor wakes the camera, YOLO names the animal, and a matching "
                "deterrent sound plays. All on a Pi 4.",
        "chips": ["Python", "YOLOv5", "OpenCV", "Raspberry Pi"],
    },
]


def card(p):
    d = Doc(CW, CH, f"{p['name']}: {p['body']} Built with {', '.join(p['chips'])}.")
    d.backdrop(glow=(0.95, 0.0), radius=24, glow_strength=0.2)
    X = 36
    d.add(f'<g class="rise">{d.label(p["kicker"], X, 62, 12.5, 330, "m7", EMBER2, track=2.2)}',
          d.text(p["name"], X, 112, 38, "d7", TEXT, track=-0.6), "</g>",
          f'<g class="rise" style="animation-delay:.15s">')
    for i, line in enumerate(wrap(p["body"], 17.5, "d5", 336)):
        d.add(d.text(line, X, 152 + i * 27, 17.5, "d5", SOFT))
    d.add("</g>", f'<g class="fade" style="animation-delay:.35s">{p["motif"](d, 400, 44)}</g>')
    cx = X
    d.add(f'<g class="rise" style="animation-delay:.3s">')
    for name in p["chips"]:
        svg, w = d.chip(name, cx, CH - 68, 13.5, "m4", SOFT, PANEL2, BORDER, pad=12, h=32)
        d.add(svg)
        cx += w + 8
    d.add("</g>",
          f'<path d="M{CW - 58} {CH - 44} l12 -12 m-9 0 h9 v9" fill="none" stroke="{EMBER2}" stroke-width="2.4" '
          f'stroke-linecap="round" stroke-linejoin="round"/>')
    return d.render()


# --------------------------------------------------------------------------
# toolbox
# --------------------------------------------------------------------------
TOOLBOX = [
    ("LANGUAGES", ["C++", "Python", "TypeScript", "JavaScript", "Go", "SQL"]),
    ("BACKEND + AI", ["Node.js", "Express", "FastAPI", "LangGraph", "LangChain", "RAG", "Qdrant"]),
    ("FRONTEND", ["React", "Next.js", "Redux", "Tailwind CSS"]),
    ("CLOUD + DATA", ["AWS ECS", "ECR", "S3", "Docker", "Redis", "PostgreSQL", "MongoDB"]),
]


def toolbox(data):
    row = 66
    d = Doc(W, 60 + row * len(TOOLBOX) + 6, "Toolbox. " + ". ".join(
        f"{k.title()}: {', '.join(v)}" for k, v in TOOLBOX) + ".")
    d.backdrop(glow=(0.5, 1.1), glow_strength=0.16)
    for r, (label, items) in enumerate(TOOLBOX):
        y = 40 + r * row
        d.add(f'<g class="rise" style="animation-delay:{n(r * .12)}s">',
              d.text(label, 56, y + 28, 13, "m7", MUTED, track=2.2))
        if r:
            d.add(f'<path d="M56 {y - 11} H{W - 56}" stroke="{BORDER}"/>')
        cx = 250
        for i, name in enumerate(items):
            svg, w = d.chip(name, cx, y, 17, "d5", TEXT, PANEL2, EMBER2 if (r, i) in ((0, 0), (1, 3), (3, 0)) else BORDER,
                            pad=18, h=44)
            d.add(svg)
            cx += w + 10
        d.add("</g>")
    return d.render()


# --------------------------------------------------------------------------
# buttons and footer
# --------------------------------------------------------------------------
BUTTONS = [
    ("btn-portfolio.svg", "Portfolio", "https://dhruv-sh-git.github.io/", True),
    ("btn-resume.svg", "Résumé", "https://dhruv-sh-git.github.io/DhruvResume_Tech.pdf", False),
    ("btn-linkedin.svg", "LinkedIn", "https://www.linkedin.com/in/dhruv-shashwat-9393392a6/", False),
    ("btn-email.svg", "Email", "mailto:dhruvshaswat25@gmail.com", False),
    ("btn-leetcode.svg", "LeetCode", "https://leetcode.com/u/dhruv-bit/", False),
    ("btn-codeforces.svg", "Codeforces", "https://codeforces.com/profile/Dr3w", False),
]


def button(label, primary):
    size, h, pad = 19, 56, 26
    w = round(measure(label, size, "d7") + pad * 2 + 26)
    d = Doc(w, h, label)
    if primary:
        fill = d.ember((0, 0, w, 0))
        d.add(f'<rect width="{w}" height="{h}" rx="{h / 2}" fill="url(#{fill})"/>')
        ink = "#160903"
    else:
        d.add(f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{h / 2 - .75}" fill="{PANEL}" '
              f'stroke="#3A4252" stroke-width="1.5"/>')
        ink = TEXT
    ax = w - pad - 12
    d.add(d.text(label, pad, h / 2 + 6.5, size, "d7", ink),
          f'<path d="M{ax} {h / 2 + 6} l11 -11 m-8.5 0 h8.5 v8.5" fill="none" stroke="{ink if primary else EMBER2}" '
          f'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    return d.render()


def footer(data):
    d = Doc(W, 190, "Work in silence. Think in depth. Let outcomes talk.")
    d.backdrop(glow=(0.5, 1.25), glow_strength=0.3)
    parts = ["Work in silence.", "Think in depth.", "Let outcomes talk."]
    size, gap = 40, 18
    widths = [measure(p, size, "d7", -0.8) for p in parts]
    x = (W - sum(widths) - gap * (len(parts) - 1)) / 2
    for i, (p, w) in enumerate(zip(parts, widths)):
        body = d.ember_text(p, x, 98, size, "d7", track=-0.8) if i == 2 else d.text(p, x, 98, size, "d7", TEXT, track=-0.8)
        d.add(f'<g class="rise" style="animation-delay:{n(.15 + i * .45)}s">{body}</g>')
        x += w + gap
    d.add(f'<g class="fade" style="animation-delay:1.6s">',
          d.text("THIS PAGE REBUILDS ITSELF FROM LIVE DATA EVERY 6 HOURS", W / 2, 146, 12.5, "m4", FAINT,
                 anchor="middle", track=2.4), "</g>")
    return d.render()


# --------------------------------------------------------------------------
def everything(data):
    up = upstream(data)
    out = {
        "hero.svg": hero(data),
        "head-oss.svg": section("01", "Open source", f"{up['merged']} merged · {up['open']} in review · "
                                                     f"{len(up['repos'])} repos"),
        "head-builds.svg": section("02", "Things I’ve built", "systems, not tutorials"),
        "head-record.svg": section("03", "Track record", "work · wins · contests"),
        "head-toolbox.svg": section("04", "Toolbox", "what I reach for"),
        "agentflow.svg": agentflow(data),
        "toolbox.svg": toolbox(data),
        "footer.svg": footer(data),
    }
    for p in PROJECTS:
        out[p["file"]] = card(p)
    for name, label, _, primary in BUTTONS:
        out[name] = button(label, primary)
    return out
