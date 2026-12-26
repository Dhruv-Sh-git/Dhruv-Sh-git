"""The profile artwork. Each function returns one SVG document as a string."""

import math
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from kit import (BG, BORDER, EMBER1, EMBER2, EMBER3, FAINT, GREEN, MUTED, PANEL, PANEL2, SOFT, TEXT,
                 Doc, elbow, fit, measure, n, rrect, typed, wrap)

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
# intro
# --------------------------------------------------------------------------
INTRO = ("I’m an ECE undergrad at BIT Mesra, class of 2027,", "and I work on ", "backend and AI-agent systems", ".")


# How long the masked visitor holds the panel before the lightning takes him.
DOOM = 1.5


def _doom(d, cx):
    """A hooded figure in a weathered steel mask and a green cloak, lit from the upper left. He fills
    the panel as the image loads, a bolt hits him at DOOM seconds and he flickers out. Invisible when
    nothing animates."""
    H = d.h
    (cloth, shade, steel, side, void, glow, rivet, disc, soft, softer, weave, brushed, mclip, gclip, iris, hem) = (
        d.uid(p) for p in ("dk", "dh", "ds", "dd", "dv", "dg", "dr", "dc", "b", "b", "tx", "tx", "mc", "gc", "di", "dm"))
    mask = ("M-39 70 C-40 51 -25 41 0 41 C25 41 40 51 39 70 L39 110 C38 128 33 146 22 161 "
            "C14 171 6 176 0 176 C-6 176 -14 171 -22 161 C-33 146 -38 128 -39 110Z")
    hood = ("M-76 220 C-94 150 -90 62 -51 23 C-34 7 -14 2 0 2 C14 2 34 7 51 23 C90 62 94 150 76 220 "
            "C56 206 -56 206 -76 220Z")
    opening = ("M-50 192 C-63 140 -59 67 -31 41 C-19 30 -8 27 0 27 C8 27 19 30 31 41 C59 67 63 140 50 192 "
               "C30 204 -30 204 -50 192Z")
    shoulders = f"M-70 200 C-98 204 -124 220 -136 {H} L136 {H} C124 220 98 204 70 200Z"
    d.defs.append(
        f'<linearGradient id="{cloth}" gradientUnits="userSpaceOnUse" x1="-110" y1="10" x2="120" y2="{H}">'
        f'<stop offset="0" stop-color="#1C9A5C"/><stop offset=".38" stop-color="#0B6B3B"/>'
        f'<stop offset=".75" stop-color="#06402A"/><stop offset="1" stop-color="#03231A"/></linearGradient>'
        f'<linearGradient id="{shade}" gradientUnits="userSpaceOnUse" x1="0" y1="190" x2="0" y2="{H}">'
        f'<stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset=".5" stop-color="#000" stop-opacity=".12"/>'
        f'<stop offset="1" stop-color="#000" stop-opacity=".5"/></linearGradient>'
        f'<linearGradient id="{steel}" gradientUnits="userSpaceOnUse" x1="-36" y1="44" x2="30" y2="172">'
        f'<stop offset="0" stop-color="#E9EEF3"/><stop offset=".3" stop-color="#B3BDC8"/>'
        f'<stop offset=".62" stop-color="#7F8997"/><stop offset="1" stop-color="#454D5A"/></linearGradient>'
        f'<linearGradient id="{side}" gradientUnits="userSpaceOnUse" x1="-40" y1="0" x2="40" y2="0">'
        f'<stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".6" stop-color="#000" stop-opacity=".08"/><stop offset="1" stop-color="#000" stop-opacity=".5"/>'
        f'</linearGradient>'
        f'<radialGradient id="{void}" gradientUnits="userSpaceOnUse" cx="0" cy="120" r="90">'
        f'<stop offset="0" stop-color="#07130D"/><stop offset="1" stop-color="#010302"/></radialGradient>'
        f'<radialGradient id="{glow}" gradientUnits="userSpaceOnUse" cx="{n(cx)}" cy="{n(H * .42)}" r="{n(d.w * .4)}">'
        f'<stop offset="0" stop-color="{EMBER2}" stop-opacity=".3"/><stop offset=".45" stop-color="{EMBER1}" '
        f'stop-opacity=".1"/><stop offset="1" stop-color="{EMBER1}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{rivet}" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#F4F7FA"/>'
        f'<stop offset=".5" stop-color="#8E98A8"/><stop offset="1" stop-color="#2E343E"/></radialGradient>'
        f'<radialGradient id="{disc}" cx=".35" cy=".3" r=".85"><stop offset="0" stop-color="#F4F7FA"/>'
        f'<stop offset=".45" stop-color="#A9B3BF"/><stop offset="1" stop-color="#3A414C"/></radialGradient>'
        f'<radialGradient id="{iris}"><stop offset="0" stop-color="#F2FFF8"/><stop offset=".35" stop-color="{EMBER2}"/>'
        f'<stop offset="1" stop-color="{EMBER1}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="{hem}" gradientUnits="userSpaceOnUse" x1="-60" y1="30" x2="60" y2="190">'
        f'<stop offset="0" stop-color="#3DCB86"/><stop offset=".5" stop-color="#0F7443"/>'
        f'<stop offset="1" stop-color="#063A22"/></linearGradient>'
        f'<filter id="{soft}" filterUnits="userSpaceOnUse" x="-220" y="-30" width="440" height="330"><feGaussianBlur stdDeviation="2.2"/></filter>'
        f'<filter id="{softer}" filterUnits="userSpaceOnUse" x="-220" y="-30" width="440" height="330"><feGaussianBlur stdDeviation="6"/></filter>'
        # woven cloth and brushed steel: noise turned into faint dark and light specks
        f'<filter id="{weave}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" '
        f'baseFrequency=".7 1.3" numOctaves="2" seed="7"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  '
        f'0 0 0 -1.5 .95"/></filter>'
        f'<filter id="{brushed}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" '
        f'baseFrequency=".035 1.1" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  '
        f'0 0 0 -1.6 .9"/></filter>'
        f'<clipPath id="{mclip}"><path d="{mask}"/></clipPath>'
        f'<clipPath id="{gclip}"><path d="{hood}"/><path d="{shoulders}"/></clipPath>')
    end = DOOM + .45
    steps = ((0, 0), (.22, 1), (DOOM, 1), (DOOM + .07, .12), (DOOM + .15, .9), (DOOM + .26, .25), (DOOM + .34, .55), (end, 0))
    d.css.append("@keyframes doom{" + "".join(f"{n(100 * t / end)}%{{opacity:{a}}}" for t, a in steps) + "}"
                 "@keyframes glare{0%,100%{opacity:.7}50%{opacity:1}}")
    dark, seam = "#020403", "#2B313B"

    def fold(path, w, a, color="#000"):
        return (f'<path d="{path}" fill="none" stroke="{color}" stroke-opacity="{a}" stroke-width="{w}" '
                f'stroke-linecap="round" filter="url(#{soft})"/>')

    def eye(s):
        """One eye slot, sunk under the brow, and the light in it; s is -1 for the left, 1 for the right."""
        slot = f"M{8 * s} 92.5 L{31 * s} 87.5 L{30.5 * s} 99.5 L{10 * s} 103Z"
        return (f'<path d="{slot}" fill="{dark}"/>'
                f'<path d="M{8 * s} 92.5 L{31 * s} 87.5" fill="none" stroke="#000" stroke-opacity=".7" stroke-width="2.4"/>'
                f'<path d="M{10 * s} 103 L{30.5 * s} 99.5" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width=".7"/>'
                f'<g class="fade" style="animation-delay:.45s"><g style="animation:glare .6s ease-in-out 1s infinite">'
                f'<ellipse cx="{20 * s}" cy="96" rx="15" ry="8" fill="{EMBER2}" opacity=".32" filter="url(#{soft})"/>'
                f'<ellipse cx="{20 * s}" cy="96" rx="7.5" ry="4.2" fill="url(#{iris})"/>'
                f'<ellipse cx="{20 * s}" cy="96" rx="2.6" ry="1.7" fill="#fff"/></g></g>')

    def stud(x, y, r=1.7):
        return (f'<circle cx="{x + .5}" cy="{y + .7}" r="{r + .5}" fill="#000" opacity=".45"/>'
                f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{rivet})"/>')

    studs = "".join(stud(x, y) for x, y in ((-33, 56), (33, 56), (-34, 112), (34, 112), (-19, 156), (19, 156),
                                             (-13, 47), (13, 47)))
    slits = "".join(f'<rect x="{x - 1.3}" y="140" width="2.6" height="13" rx="1.1" fill="{dark}"/>'
                    f'<path d="M{x + 1.6} 140.5 V152.5" stroke="#fff" stroke-opacity=".28" stroke-width=".6"/>'
                    for x in (-15, -10, -5, 0, 5, 10, 15))
    garment = (
        f'<path d="{shoulders}" fill="url(#{cloth})"/>'
        f'<path d="{shoulders}" fill="url(#{shade})"/>'
        f'<path d="{hood}" fill="url(#{cloth})"/>'
        f'<g clip-path="url(#{gclip})">'
        # folds: where the hood gathers at the neck and the cloak hangs off the shoulders
        + fold("M-66 58 C-84 110 -82 168 -70 212", 9, .4) + fold("M-58 46 C-75 100 -75 160 -63 204", 4, .2, "#7DFFC0")
        + fold("M70 60 C86 112 84 170 72 212", 12, .5) + fold("M-28 12 C-47 22 -62 44 -69 70", 5, .22, "#7DFFC0")
        + fold("M28 12 C47 22 62 44 69 70", 8, .4)
        + fold(f"M-60 214 C-84 224 -100 242 -106 {H}", 7, .4) + fold(f"M-74 208 C-100 214 -118 232 -126 {H}", 3, .2, "#7DFFC0")
        + fold(f"M60 214 C84 224 100 242 106 {H}", 9, .5)
        + fold(f"M-12 222 C-20 236 -30 250 -40 {H}", 7, .45) + fold(f"M12 222 C20 236 30 250 40 {H}", 7, .5)
        + fold(f"M0 224 V{H}", 10, .6)
        + fold("M-76 220 C-56 206 56 206 76 220", 10, .55)
        + f'<rect x="-150" y="0" width="300" height="{H}" filter="url(#{weave})" opacity=".5"/></g>'
        # the inside of the hood, its hem catching the light, and the storm light along its far edge
        f'<path d="{opening}" fill="url(#{void})"/>'
        f'<path d="{opening}" fill="none" stroke="url(#{hem})" stroke-width="2.4"/>'
        f'<g clip-path="url(#{gclip})"><path d="M14 2 C34 7 51 23 C90 62 94 150 80 214" fill="none" stroke="#BFFFE0" '
        f'stroke-opacity=".55" stroke-width="3" filter="url(#{soft})"/>'
        f'<path d="M84 204 C104 210 124 224 134 {H}" fill="none" stroke="#BFFFE0" stroke-opacity=".3" stroke-width="3" '
        f'filter="url(#{soft})"/></g>')
    clasp = (
        f'<path d="M-40 214 Q0 234 40 214" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="4.5" '
        f'transform="translate(0 2)"/>'
        f'<path d="M-40 214 Q0 234 40 214" fill="none" stroke="#9AA4B1" stroke-width="2.6"/>'
        f'<path d="M-40 214 Q0 234 40 214" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width=".7" '
        f'transform="translate(0 -.8)"/>'
        + "".join(f'<circle cx="{x + 1}" cy="216" r="10" fill="#000" opacity=".5" filter="url(#{soft})"/>'
                  f'<circle cx="{x}" cy="214" r="8.5" fill="url(#{disc})" stroke="{seam}" stroke-width=".8"/>'
                  f'<circle cx="{x}" cy="214" r="4.6" fill="none" stroke="{seam}" stroke-opacity=".7" stroke-width=".8"/>'
                  f'<circle cx="{x - 2.4}" cy="211.2" r="1.6" fill="#fff" opacity=".8"/>' for x in (-40, 40)))
    plate = (
        # the shadow the mask throws back into the hood, then the plate and its thickness
        f'<path d="{mask}" fill="#000" opacity=".8" transform="translate(3 5)" filter="url(#{soft})"/>'
        f'<path d="{mask}" fill="#1B2028" transform="translate(1.4 1.8)"/>'
        f'<path d="{mask}" fill="url(#{steel})"/>'
        f'<g clip-path="url(#{mclip})">'
        f'<rect x="-45" y="36" width="90" height="145" filter="url(#{brushed})" opacity=".55"/>'
        f'<rect x="-45" y="36" width="90" height="145" fill="url(#{side})"/>'
        # cheek and jaw planes
        f'<path d="M-39 108 L-15 120 L-11 141 L-22 161Z" fill="#fff" opacity=".1"/>'
        f'<path d="M39 108 L15 120 L11 141 L22 161Z" fill="#000" opacity=".22"/>'
        f'<path d="M-11 157 L11 157 L8 176 L-8 176Z" fill="#000" opacity=".18"/>'
        # the hood's shadow over the forehead, and the light it lets through
        f'<ellipse cx="2" cy="36" rx="46" ry="22" fill="#000" opacity=".6" filter="url(#{softer})"/>'
        f'<ellipse cx="-17" cy="65" rx="13" ry="6" fill="#fff" opacity=".5" filter="url(#{soft})" '
        f'transform="rotate(-16 -17 65)"/>'
        f'<ellipse cx="-26" cy="124" rx="5" ry="13" fill="#fff" opacity=".22" filter="url(#{soft})"/>'
        f'<path d="M24 160 C33 146 38 128 39 110" fill="none" stroke="{EMBER2}" stroke-opacity=".4" stroke-width="3" '
        f'filter="url(#{soft})"/>'
        # brow ridge with the shadow it drops over the eyes
        f'<path d="M-39 82 L-7 91 L0 87 L7 91 L39 82 L39 96 L-39 96Z" fill="#000" opacity=".4" filter="url(#{soft})"/>'
        f'<path d="M-39 75 L-7 84.5 L0 80.5 L7 84.5 L39 75 L39 81.5 L7 91 L0 87 L-7 91 L-39 81.5Z" fill="#C3CCD6"/>'
        f'<path d="M0 80.5 L7 84.5 L39 75 L39 81.5 L7 91 L0 87Z" fill="#000" opacity=".3"/>'
        f'<path d="M-39 75 L-7 84.5 L0 80.5 L7 84.5 L39 75" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width=".8"/>'
        f'<path d="M-39 81.5 L-7 91 L0 87 L7 91 L39 81.5" fill="none" stroke="#000" stroke-opacity=".6" stroke-width="1"/>'
        # seams, dents and scratches
        f'<path d="M-39 110 L-15 120 L-11 141 M39 110 L15 120 L11 141 M-11 141 L-22 161 M11 141 L22 161" fill="none" '
        f'stroke="#000" stroke-opacity=".4" stroke-width=".9"/>'
        f'<path d="M-39.6 110.8 L-15.6 120.8 L-11.6 141.8" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width=".6"/>'
        f'<path d="M-28 52 L-17 60 M-23 51 L-19 55 M20 62 L30 57 M-31 132 L-25 147 M24 126 L28 136 M-6 60 L3 66 '
        f'M12 166 L17 160" fill="none" stroke="#000" stroke-opacity=".3" stroke-width=".5"/>'
        f'<path d="M-27.5 52.7 L-16.5 60.7 M20.3 62.8 L30.3 57.8 M-30.4 132.6 L-24.4 147.6" fill="none" stroke="#fff" '
        f'stroke-opacity=".35" stroke-width=".4"/></g>'
        # nose: lit on one side, in shadow on the other
        f'<path d="M0 87 L8.5 124 L0 130 L-8.5 124Z" fill="#000" opacity=".4" transform="translate(2 2.5)" '
        f'filter="url(#{soft})"/>'
        f'<path d="M0 87 L-8.5 124 L0 130Z" fill="#CFD7DF"/><path d="M0 87 L8.5 124 L0 130Z" fill="#5C6573"/>'
        f'<path d="M0 87 L0 130" stroke="#fff" stroke-opacity=".6" stroke-width=".7"/>'
        f'<path d="M-4 124.5 L0 127.5 L4 124.5" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="1"/>'
        # mouth: slits cut through the plate
        f'<rect x="-20" y="136.5" width="40" height="20" rx="2.5" fill="#000" opacity=".2"/>'
        f'<rect x="-20" y="136.5" width="40" height="20" rx="2.5" fill="none" stroke="#000" stroke-opacity=".4" '
        f'stroke-width=".7"/>'
        + slits + studs + eye(-1) + eye(1) +
        # edge light
        f'<path d="M-39 110 L-39 70 C-40 51 -25 41 0 41" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width=".9"/>'
        f'<path d="{mask}" fill="none" stroke="#11151B" stroke-opacity=".7" stroke-width=".8"/>')
    d.add(f'<g clip-path="url(#{d.clip})"><g opacity="0" style="animation:doom {n(end)}s linear both">'
          f'<rect width="{d.w}" height="{H}" fill="{BG}"/><rect width="{d.w}" height="{H}" fill="url(#{glow})"/>'
          f'<g transform="translate({n(cx)} 0)">{garment}{plate}{clasp}</g></g></g>',
          d.bolt(cx + 70, -12, cx + 4, 10, delay=DOOM - .04, forks=3, rough=.3, width=1.5, flash=.55))


def intro(data):
    up, lc, cf = upstream(data), data["leetcode"], data["codeforces"]
    H = 262
    T = DOOM  # everything below waits for the masked visitor to leave
    d = Doc(W, H, f"{INTRO[0]} {INTRO[1]}{INTRO[2]}{INTRO[3]}")
    d.backdrop(glow=(0.82, 0.0), glow_strength=0.24, spark_delay=T, zap_delay=T)
    X, track = 56, -0.8
    size = 42
    while measure(INTRO[0], size, "d7", track) > W - 2 * X:
        size -= 0.5
    y1, y2, y3 = 92, 92 + size * 1.3, 92 + size * 1.3 + 62
    x = X + measure(INTRO[1], size, "d7", track)
    pw = measure(INTRO[2], size, "d7", track)
    # the storm: one bolt lands on the ember phrase as the profile appears, the rest keep rolling in behind
    d.add(d.bolt(x + pw * .62, -12, x + pw * .5, y2 - size * .78, delay=T + .35, every=11, forks=3, width=1.25, flash=.16),
          d.bolt(W * .9, -12, W * .82, H * .7, delay=T + .1, every=7.3, forks=2, rough=.24, flash=.05),
          d.bolt(W * .16, -12, W * .24, H * .42, delay=T + .62, every=9.1, forks=2, width=.8),
          d.bolt(W * .99, H * .3, W * .7, H * 1.02, delay=T + 3.4, every=8.3, forks=2, width=.7),
          d.bolt(W * .44, -12, W * .37, H * .3, delay=T + 5.2, every=12.7, forks=1, width=.7),
          d.embers(26, 20, W - 20, H + 4, H * .9, delay=T + .5))
    d.add(d.words(INTRO[0], X, y1, size, "d7", TEXT, track=track, delay=T + .2, step=.05),
          f'<g class="slam" style="animation-delay:{n(T + .55)}s">', d.text(INTRO[1], X, y2, size, "d7", TEXT, track=track))
    d.add(d.ember_text(INTRO[2], x, y2, size, "d7", track=track))
    d.add(d.text(INTRO[3], x + pw, y2, size, "d7", TEXT, track=track), "</g>")
    # where the bolt lands
    d.css.append("@keyframes ring{0%{opacity:0;transform:scale(.2)}1.2%{opacity:.9}8%,100%{opacity:0;transform:scale(3.4)}}")
    d.add(f'<circle cx="{n(x + pw * .5)}" cy="{n(y2 - size * .4)}" r="26" fill="none" stroke="{EMBER3}" '
          f'stroke-width="2" opacity="0" style="transform-box:fill-box;transform-origin:center;'
          f'animation:ring 11s ease-out {n(T + .4)}s infinite both"/>')
    phrases = [f"{up['merged']} pull requests merged upstream, {up['open']} more in review",
               f"LeetCode {lc['badge']} · {lc['rating']}",
               f"Codeforces {cf['rank'].title()} · {cf['rating']}",
               "1000+ DSA problems solved across platforms"]
    d.add(f'<g class="fade" style="animation-delay:{n(T + 1)}s">{d.text("›", X, y3, 19, "m7", EMBER2)}',
          typed(d, phrases, X + 22, y3, 19, "m4", SOFT, begin=T), "</g>",
          d.sheen(delay=T + 1.1, every=9))
    _doom(d, W / 2)
    return d.render()


def badge(label, value, delay=0.0):
    """Two-part flat badge, drawn at 2x to sit beside the profile view counter."""
    size, h, pad, track = 20, 56, 18, 2.4
    lw = round(measure(label, size, "d7", track) - track + pad * 2)
    vw = round(measure(value, size, "d7", track) - track + pad * 2)
    d = Doc(lw + vw, h, f"{label}: {value}")
    d.clip = d.uid("c")
    d.defs.append(f'<clipPath id="{d.clip}"><rect width="{lw + vw}" height="{h}"/></clipPath>')
    d.add(f'<rect width="{lw}" height="{h}" fill="#555"/>',
          f'<rect x="{lw}" width="{vw}" height="{h}" fill="{EMBER1}"/>',
          f'<g class="slide" style="animation-delay:{n(delay)}s">'
          f'{d.text(label, pad, h / 2 + 7, size, "d7", "#fff", track=track)}</g>',
          d.odometer(value, lw + pad, h / 2 + 7, size, "d7", "#fff", delay=delay + .2, track=track),
          f'<path d="M{lw} 0 V{h}" stroke="#fff" stroke-width="3" opacity="0" '
          f'style="animation:strike .65s linear {n(delay + .15)}s both"/>',
          d.sheen(delay=delay + .9, every=5.5, band=70, strength=.45))
    return d.render()


def badges(data):
    lc, cf = data["leetcode"], data["codeforces"]
    return {
        "badge-leetcode.svg": badge(f"LEETCODE {lc['badge'].upper()}", str(lc["rating"])),
        "badge-codeforces.svg": badge(f"CODEFORCES {cf['rank'].upper()}", str(cf["rating"]), .15),
        "badge-solved.svg": badge("PROBLEMS SOLVED", "1000+", .3),
    }


# --------------------------------------------------------------------------
# section headers
# --------------------------------------------------------------------------
def section(title, note=""):
    d = Doc(W, 76, f"{title}. {note}".strip())
    d.backdrop(glow=(0.02, 0.5), radius=20, grid=False, glow_strength=0.24)
    line = d.ember((36, 0, 300, 0))
    d.add(d.bolt(-10, 40, W + 10, 36, delay=.1, every=13, forks=3, rough=.035, width=.9, flash=.1),
          f'<g class="slam" style="animation-delay:.25s">{d.text(title, 36, 49, 28, "d7", TEXT, track=-0.4)}</g>',
          f'<path class="draw" pathLength="1" d="M36 75 H300" stroke="url(#{line})" stroke-width="2.5" '
          f'stroke-linecap="round" fill="none" style="animation-delay:.2s"/>',
          d.sheen(delay=.7, every=7))
    if note:
        d.add(f'<g class="fade" style="animation-delay:.3s">'
              f'{d.label(note, W - 36, 47, 14.5, 620, fill=MUTED, track=1, anchor="end")}</g>')
    return d.render()


# --------------------------------------------------------------------------
# open source rows
# --------------------------------------------------------------------------
def slug(owner, repo):
    return "oss-" + "".join(c if c.isalnum() else "-" for c in f"{owner}-{repo}".lower()) + ".svg"


def _arrow(x, y):
    return (f'<path class="nudge" d="M{x} {y + 6} l12 -12 m-9 0 h9 v9" fill="none" stroke="{EMBER2}" '
            f'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')


def oss_row(data, owner, repo, counts, last, index):
    d = Doc(W, 74, f"{owner}/{repo}: {counts['merged']} merged. Latest: {last['title']}")
    d.backdrop(glow=(1.0, 0.5), radius=18, grid=False, glow_strength=0.12, spark_delay=index * .35)
    ember = d.ember()
    wait = index * .09
    d.add(d.bolt(W - 150 - d.rng.uniform(0, 60), -8, W - 190 - d.rng.uniform(0, 60), 82, delay=.25 + wait,
                 every=9 + index * 1.3, forks=1, rough=.3, width=.7, flash=.07))
    cy, x = 37, 26
    avatar = data["avatars"].get(owner)
    clip = d.uid("av")
    d.defs.append(f'<clipPath id="{clip}"><rect x="{x}" y="{cy - 17}" width="34" height="34" rx="8"/></clipPath>')
    d.add(f'<g class="slide" style="animation-delay:{n(wait)}s">'
          f'<rect x="{x}" y="{cy - 17}" width="34" height="34" rx="8" fill="#fff"/>')
    if avatar:
        d.add(f'<image href="{avatar}" x="{x}" y="{cy - 17}" width="34" height="34" clip-path="url(#{clip})"/>')
    else:
        d.add(d.text(owner[0].upper(), x + 17, cy + 8, 22, "d7", BG, anchor="middle"))
    name_x = x + 50
    d.add(d.text(owner, name_x, cy + 7, 20, "d7", TEXT))
    ox = name_x + measure(owner, 20, "d7")
    repo_text = fit(" / " + repo, 17, "m4", 400 - (ox - name_x))
    d.add(d.text(repo_text, ox, cy + 6.5, 17, "m4", MUTED))
    # latest merge
    tx, right = 500, W - 76
    count = str(counts["merged"])
    cw = measure(count, 30, "d7") + measure(" merged", 13.5, "m4", 1) + 8
    title_x = tx + measure(f"#{last['number']}  ", 15.5, "m7")
    d.add(d.text(f"#{last['number']}", tx, cy + 6, 15.5, "m7", EMBER2),
          d.text(fit(last["title"], 15.5, "m4", right - cw - 30 - title_x), title_x, cy + 6, 15.5, "m4", SOFT),
          d.text("merged", right, cy + 7, 13.5, "m4", MUTED, anchor="end", track=1), "</g>",
          d.odometer(count, right - measure(" merged", 13.5, "m4", 1) - 8 - measure(count, 30, "d7"), cy + 11, 30,
                     "d7", EMBER2, delay=.3 + wait),
          _arrow(W - 50, cy), d.sheen(delay=.9 + index * .14, every=8))
    return d.render()


def oss_review(data, up, waiting):
    """One row naming the best-known projects with pull requests still open."""
    d = Doc(W, 74, f"{up['open']} more pull requests in review, including "
                   + ", ".join("/".join(k) for k in waiting[:5]) + ".")
    d.backdrop(glow=(0.0, 0.5), radius=18, grid=False, glow_strength=0.12, spark_delay=3)
    cy = 37
    head = f"{up['open']} more in review"
    d.add(d.bolt(W * .5, -8, W * .46, 82, delay=1, every=10.5, forks=1, rough=.3, width=.7, flash=.07),
          f'<g class="slide" style="animation-delay:.8s"><circle cx="42" cy="{cy}" r="6" fill="{EMBER3}"/>'
          f'<circle class="ping" cx="42" cy="{cy}" r="6" fill="{EMBER3}"/>',
          d.text(head, 66, cy + 7, 20, "d7", TEXT), "</g>")
    cx = 66 + measure(head, 20, "d7") + 26
    shown = 0
    d.add('<g class="fade" style="animation-delay:1.1s">')
    for owner, repo in waiting:
        name = f"{owner}/{repo}"
        w = measure(name, 14, "m4") + 24
        if cx + w > W - 150:
            break
        svg, w = d.chip(name, cx, cy - 16, 14, "m4", SOFT, PANEL2, BORDER, pad=12, h=32)
        d.add(svg)
        cx += w + 8
        shown += 1
    if len(waiting) > shown:
        d.add(d.text(f"+{len(waiting) - shown} more", cx + 6, cy + 5, 14, "m4", MUTED))
    d.add("</g>", _arrow(W - 50, cy), d.sheen(delay=2.2, every=8))
    return d.render()


def oss(data):
    """Row images for the open-source section, plus the order they go in."""
    up = upstream(data)
    merged = sorted(((k, v) for k, v in up["repos"].items() if v["merged"]),
                    key=lambda kv: (-kv[1]["merged"], kv[0][1].lower()))
    out = {}
    for i, ((owner, repo), counts) in enumerate(merged):
        last = max((p for p in up["prs"] if p["merged"] and (p["owner"], p["repo"]) == (owner, repo)),
                   key=lambda p: p["when"])
        out[slug(owner, repo)] = oss_row(data, owner, repo, counts, last, i)
    waiting = sorted((k for k, v in up["repos"].items() if not v["merged"]),
                     key=lambda k: -data["stars"].get("/".join(k), 0))
    if waiting:
        out["oss-in-review.svg"] = oss_review(data, up, waiting)
    return out


# --------------------------------------------------------------------------
# experience
# --------------------------------------------------------------------------
EXPERIENCE = [
    ("2026", "HireNeuron", "Software developer intern, May to July",
     "React modules against 20+ REST APIs, admin impersonation with role-based access, "
     "live sync across 15+ data tables."),
    ("2025", "Hackaway 2025", "1st place", "AFK Guardian, a real-time productivity monitor, built in 16 hours."),
    ("2025", "NXP AIM 2025", "Regional finalist", "Top 50 teams in India in NXP’s AI in Mobility competition."),
    ("2024 –", "Robolution, BIT Mesra", "Web master",
     "Leading a team of 10+ developers on the robotics club’s site. Workshops and hackathons for 150+ students."),
]


def experience(data):
    rows, y = [], 58
    for year, name, role, detail in EXPERIENCE:
        lines = wrap(detail, 17, "d5", 880)
        rows.append((y, year, name, role, lines))
        y += 44 + len(lines) * 25 + 30
    d = Doc(W, y - 18, "Experience. " + " ".join(f"{name}, {role}: {detail}" for _, name, role, detail in EXPERIENCE))
    d.backdrop(glow=(0.0, 0.0), glow_strength=0.2)
    rail = 222
    line = d.ember((0, rows[0][0], 0, rows[-1][0]))
    track = f"M{rail} {rows[0][0] - 6} V{rows[-1][0] - 6}"
    d.add(d.bolt(rail + 60, -12, rail, rows[0][0] - 6, delay=.15, every=12, forks=2, rough=.3, flash=.1),
          d.bolt(W * .86, -12, W * .8, d.h * .55, delay=4.5, every=9.4, forks=3, width=.8, flash=.04),
          d.embers(16, 20, W - 20, d.h + 4, d.h * .5),
          f'<path class="draw" pathLength="1" d="{track}" fill="none" '
          f'stroke="url(#{line})" stroke-width="2.5" stroke-linecap="round" style="animation-delay:.3s"/>',
          d.comet(track, 3.2, 1.5, tail=.16, width=3))
    for i, (ry, year, name, role, lines) in enumerate(rows):
        d.add(f'<circle class="ping" cx="{rail}" cy="{ry - 6}" r="7" fill="{EMBER2}" opacity="0" '
              f'style="animation-delay:{n(.4 + i * .8)}s"/>',
              f'<g class="pop" style="animation-delay:{n(.35 + i * .22)}s">'
              f'<circle cx="{rail}" cy="{ry - 6}" r="7" fill="{BG}" stroke="{EMBER2}" stroke-width="2.5"/></g>',
              f'<g class="slide" style="animation-delay:{n(.4 + i * .22)}s">',
              d.text(year, rail - 34, ry, 17, "m7", EMBER2, anchor="end", track=0.5),
              d.text(name, rail + 36, ry + 1, 24, "d7", TEXT, track=-0.3))
        chip, _ = d.chip(role, rail + 36 + measure(name, 24, "d7", -0.3) + 16, ry - 21, 13.5, "m4", SOFT,
                         PANEL2, BORDER, pad=12, h=30)
        d.add(chip)
        for k, text in enumerate(lines):
            d.add(d.text(text, rail + 36, ry + 34 + k * 25, 17, "d5", MUTED))
        d.add("</g>")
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
    d.add(d.bolt(X + 250, -12, X + 180, 76, delay=.2, every=14, forks=3, rough=.26, width=1.1, flash=.12),
          d.bolt(W * .93, -12, W * .88, 170, delay=6, every=10.2, forks=2, width=.8),
          d.embers(18, 20, W - 20, 704, 300),
          f'<g class="slam" style="animation-delay:.3s">{d.text("AgentflowAI", X, 110, 48, "d7", TEXT, track=-1)}',
          d.text("A multi-agent AI platform, split into microservices and deployed on AWS ECS Fargate.",
                 X, 148, 20, "d5", SOFT), "</g>")
    link, lw = d.chip("repo  ↗", 0, 0, 14.5, "m7", TEXT, PANEL2, EMBER2, pad=18, h=40)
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
        "kicker": "EDGE AI · RASPBERRY PI", "name": "Farm Automation", "motif": _motif_sonar,
        "body": "An ultrasonic sensor wakes the camera, YOLO names the animal, and a matching "
                "deterrent sound plays. All on a Pi 4.",
        "chips": ["Python", "YOLOv5", "OpenCV", "Raspberry Pi"],
    },
]


def card(p, index=0):
    d = Doc(CW, CH, f"{p['name']}: {p['body']} Built with {', '.join(p['chips'])}.")
    d.backdrop(glow=(0.95, 0.0), radius=24, glow_strength=0.2, spark_delay=index * .9)
    X = 36
    d.add(d.bolt(CW - 70 - index * 22, -10, CW - 150 + index * 14, 150, delay=.2 + index * .18, every=8.5 + index * 1.7,
                 forks=2, rough=.26, flash=.1),
          d.embers(9, 20, CW - 20, CH + 4, CH * .7),
          f'<g class="slide" style="animation-delay:{n(.1 + index * .1)}s">'
          f'{d.label(p["kicker"], X, 62, 12.5, 330, "m7", EMBER2, track=2.2)}</g>',
          f'<g class="slam" style="animation-delay:{n(.3 + index * .1)}s">'
          f'{d.text(p["name"], X, 112, 38, "d7", TEXT, track=-0.6)}</g>',
          f'<g class="rise" style="animation-delay:.15s">')
    for i, line in enumerate(wrap(p["body"], 17.5, "d5", 336)):
        d.add(d.text(line, X, 152 + i * 27, 17.5, "d5", SOFT))
    d.add("</g>", f'<g class="fade" style="animation-delay:.35s">{p["motif"](d, 400, 44)}</g>')
    cx = X
    d.add("<g>")
    d.add("</g>")
    for k, name in enumerate(p["chips"]):
        svg, w = d.chip(name, cx, CH - 68, 13.5, "m4", SOFT, PANEL2, BORDER, pad=12, h=32)
        d.add(f'<g class="pop" style="animation-delay:{n(.6 + k * .09)}s">{svg}</g>')
        cx += w + 8
    d.add(_arrow(CW - 58, CH - 50), d.sheen(delay=1.2 + index * .3, every=10))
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


def button(label, primary, index=0):
    size, h, pad = 19, 56, 26
    w = round(measure(label, size, "d7") + pad * 2 + 26)
    d = Doc(w, h, label)
    d.clip = d.uid("c")
    d.defs.append(f'<clipPath id="{d.clip}"><rect width="{w}" height="{h}" rx="{h / 2}"/></clipPath>')
    wait = .1 + index * .09
    d.add(f'<g class="pop" style="animation-delay:{n(wait)}s">')
    if primary:
        fill = d.ember((0, 0, w, 0))
        d.add(f'<rect width="{w}" height="{h}" rx="{h / 2}" fill="url(#{fill})"/>')
        ink = "#04140B"
    else:
        d.add(f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{h / 2 - .75}" fill="{PANEL}" '
              f'stroke="#3A4252" stroke-width="1.5"/>')
        ink = TEXT
    ax = w - pad - 12
    d.add(d.text(label, pad, h / 2 + 6.5, size, "d7", ink),
          f'<path class="nudge" d="M{ax} {h / 2 + 6} l11 -11 m-8.5 0 h8.5 v8.5" fill="none" '
          f'stroke="{ink if primary else EMBER2}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" '
          f'style="animation-delay:{n(index * .2)}s"/>')
    if not primary:
        d.add(d.comet(rrect(.75, .75, w - 1.5, h - 1.5, h / 2), 3.6, wait + .6 + index * .5, tail=.16))
    d.add(d.sheen(delay=wait + .5, every=6, band=60, strength=.5 if primary else .14), "</g>")
    return d.render()


def footer(data):
    d = Doc(W, 150, "Work in silence. Think in depth. Let outcomes talk.")
    d.backdrop(glow=(0.5, 1.25), glow_strength=0.3)
    parts = ["Work in silence.", "Think in depth.", "Let outcomes talk."]
    size, gap = 40, 18
    widths = [measure(p, size, "d7", -0.8) for p in parts]
    x = (W - sum(widths) - gap * (len(parts) - 1)) / 2
    words = []
    for i, (p, w) in enumerate(zip(parts, widths)):
        at = .25 + i * .5
        # each line lands with its own strike
        d.add(d.bolt(x + w * d.rng.uniform(.3, .7), -12, x + w / 2, 54, delay=at, every=9 + i * 2.3, forks=2,
                     rough=.3, width=1.1 if i == 2 else .85, flash=.16 if i == 2 else .08))
        body = d.ember_text(p, x, 89, size, "d7", track=-0.8) if i == 2 else d.text(p, x, 89, size, "d7", TEXT, track=-0.8)
        words.append(f'<g class="slam" style="animation-delay:{n(at + .08)}s">{body}</g>')
        x += w + gap
    d.add(d.bolt(40, -12, 110, 160, delay=4, every=7.7, forks=3, width=.8),
          d.bolt(W - 50, -12, W - 130, 160, delay=5.6, every=8.9, forks=3, width=.8),
          d.embers(30, 20, W - 20, 154, 140), *words, d.sheen(delay=2, every=8))
    return d.render()


# --------------------------------------------------------------------------
# LeetCode heatmap and languages
# --------------------------------------------------------------------------
def _streak(days, first, last):
    best = run = 0
    day = first
    while day <= last:
        run = run + 1 if days.get(day.isoformat()) else 0
        best = max(best, run)
        day += timedelta(days=1)
    return best


def stats(data):
    lc, langs = data["leetcode"], data["languages"]
    days = lc["days"]
    last = datetime.now(timezone.utc).date()
    last += timedelta(days=(5 - last.weekday()) % 7)                 # run to the end of that week (Saturday)
    first = last - timedelta(days=53 * 7 - 1)                        # a Sunday, 53 weeks back
    active = sum(1 for k, v in days.items() if v and first.isoformat() <= k)
    d = Doc(W, 318, f"LeetCode: {lc['solved']} problems solved, {active} active days in the last year. "
                    "Languages behind the logic: " + ", ".join(f"{k} {v:.0f}%" for k, v in langs) + ".")
    d.backdrop(glow=(0.5, 1.2), glow_strength=0.16)
    X, split = 56, 842
    d.add(d.bolt(split + 120, -12, split + 60, 150, delay=.2, every=11.5, forks=3, rough=.26, flash=.1),
          d.bolt(W * .3, -12, W * .34, 120, delay=5, every=9.7, forks=2, width=.75),
          d.embers(22, 20, W - 20, d.h + 4, d.h * .6))

    # -- LeetCode ----------------------------------------------------------
    right = split - 34
    solved = f"{lc['solved']} solved"
    d.add(f'<g class="slam" style="animation-delay:.3s">{d.text("LeetCode", X, 76, 28, "d7", TEXT, track=-0.4)}</g>',
          d.odometer(solved, X, 112, 15.5, "m7", SOFT, delay=.5),
          f'<g class="rise" style="animation-delay:.35s">',
          d.text(f"{lc['badge']} · {lc['rating']}", right, 74, 16, "m7", EMBER2, anchor="end"),
          d.text(f"{lc['easy']} easy · {lc['medium']} medium · {lc['hard']} hard",
                 X + measure(solved, 15.5, "m7") + 18, 112, 15.5, "m4", MUTED),
          d.text(f"{active} active days · best streak {_streak(days, first, last)}", right, 112, 15.5, "m4",
                 MUTED, anchor="end"), "</g>")
    pitch = (right - X) / 53
    cell, top = pitch - 2.6, 140
    month = None
    for w in range(53):
        col = []
        for r in range(7):
            day = first + timedelta(days=w * 7 + r)
            count = days.get(day.isoformat(), 0)
            if count == 0:
                fill = f'fill="{PANEL2}"'
            elif count < 3:
                fill = f'fill="{EMBER1}" fill-opacity=".5"'
            elif count < 6:
                fill = f'fill="{EMBER2}" fill-opacity=".8"'
            elif count < 10:
                fill = f'fill="{EMBER2}"'
            else:
                fill = f'fill="{EMBER3}"'
            col.append(f'<rect x="{n(X + w * pitch)}" y="{n(top + r * pitch)}" width="{n(cell)}" '
                       f'height="{n(cell)}" rx="2.6" {fill}/>')
        d.add(f'<g class="drop" style="animation-delay:{n(.4 + w * .022)}s">{"".join(col)}</g>')
        start = first + timedelta(days=w * 7)
        if start.month != month and start.day <= 7 and w < 51:
            d.add(d.text(start.strftime("%b"), X + w * pitch, top + 7 * pitch + 20, 13, "m4", MUTED))
        month = start.month

    # -- languages ---------------------------------------------------------
    d.add(f'<path d="M{split} 52 V{d.h - 52}" stroke="{BORDER}"/>')
    lx = split + 34
    title = "Languages behind the logic"
    size = 21
    while measure(title, size, "d7", -0.3) > W - 56 - lx:
        size -= 0.5
    d.add(f'<g class="rise" style="animation-delay:.1s">{d.text(title, lx, 76, size, "d7", TEXT, track=-0.3)}</g>')
    colors = [EMBER1, EMBER2, EMBER3, TEXT, MUTED, FAINT]
    cx, cy, r = lx + 50, 196, 41
    circ = 2 * math.pi * r
    total = sum(v for _, v in langs) or 1
    at = 0.0
    d.add(f'<g class="fade" style="animation-delay:.3s"><g transform="rotate(-90 {cx} {cy})">')
    for (name, share), color in zip(langs, colors):
        length = circ * share / total
        d.add(f'<circle class="arc" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="18" '
              f'stroke-dasharray="{n(max(length - 2.5, 0.5))} {n(circ)}" stroke-dashoffset="{n(-at)}" '
              f'style="animation-delay:{n(.5 + 1.1 * at / circ)}s"/>')
        at += length
    d.add("</g></g>")
    for i, ((name, share), color) in enumerate(zip(langs, colors)):
        y = 138 + i * 24
        d.add(f'<g class="slide" style="animation-delay:{n(.6 + i * .12)}s">'
              f'<rect x="{lx + 122}" y="{y - 9}" width="10" height="10" rx="3" fill="{color}"/>',
              d.text(name, lx + 140, y, 14.5, "m4", SOFT),
              d.text(f"{100 * share / total:.0f}%", W - 56, y, 14.5, "m7", TEXT, anchor="end"), "</g>")
    d.add(d.sheen(delay=1.8, every=9))
    return d.render()


# --------------------------------------------------------------------------
def everything(data):
    up = upstream(data)
    out = {
        "intro.svg": intro(data),
        "head-oss.svg": section("Open source", f"{up['merged']} merged · {up['open']} in review · "
                                               f"{len(up['repos'])} repos"),
        "head-projects.svg": section("Projects"),
        "head-experience.svg": section("Experience"),
        "agentflow.svg": agentflow(data),
        "stats.svg": stats(data),
        "experience.svg": experience(data),
        "footer.svg": footer(data),
        **badges(data),
        **oss(data),
    }
    for i, p in enumerate(PROJECTS):
        out[p["file"]] = card(p, i)
    for i, (name, label, _, primary) in enumerate(BUTTONS):
        out[name] = button(label, primary, i)
    return out
