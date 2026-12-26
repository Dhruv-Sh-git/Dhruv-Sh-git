"""Small SVG toolkit for the profile artwork.

Text is drawn as glyph outlines taken from the fonts in .github/fonts, so every
image looks the same on any machine (an SVG shown through <img> cannot load web
fonts) and every width is known while laying out.
"""

import math
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

FONT_DIR = Path(__file__).resolve().parents[1] / "fonts"
FONT_FILES = {
    "d7": "SpaceGrotesk-700.ttf",   # display bold
    "d5": "SpaceGrotesk-500.ttf",   # display medium
    "m4": "JetBrainsMono-400.ttf",  # mono regular
    "m7": "JetBrainsMono-700.ttf",  # mono bold
}
FALLBACK = {"d7": ("m7", "d5"), "d5": ("m4", "d7"), "m4": ("d5",), "m7": ("d7", "m4")}

# palette
BG = "#0A0C11"
PANEL = "#11141B"
PANEL2 = "#161A23"
BORDER = "#232936"
TEXT = "#F3F5F9"
SOFT = "#C4CBD6"
MUTED = "#8E98A8"
FAINT = "#5A6474"
# green and silver; the names are left over from the orange theme
EMBER1 = "#0C8A4B"
EMBER2 = "#22D47E"
EMBER3 = "#D6DEE6"
GREEN = "#3FB950"

EASE = "cubic-bezier(.2,.7,.2,1)"

BASE_CSS = f"""
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@keyframes roll{{from{{transform:translateY(var(--d))}}to{{transform:none}}}}
@keyframes ping{{0%{{transform:scale(1);opacity:.85}}100%{{transform:scale(3.2);opacity:0}}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
@keyframes flow{{to{{stroke-dashoffset:-24}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.rise{{animation:rise .8s {EASE} both}}
.fade{{animation:fade .9s ease both}}
.draw{{stroke-dasharray:1;animation:draw 1.1s {EASE} both}}
.roll{{animation:roll 1.5s cubic-bezier(.16,.84,.24,1) both}}
.ping{{transform-box:fill-box;transform-origin:center;animation:ping 2s ease-out infinite}}
.flow{{stroke-dasharray:4 8;animation:flow 1.1s linear infinite}}
@keyframes slide{{from{{opacity:0;transform:translateX(-46px)}}to{{opacity:1;transform:none}}}}
@keyframes slam{{0%{{opacity:0;transform:scale(1.35)}}60%{{opacity:1;transform:scale(.97)}}100%{{opacity:1;transform:none}}}}
@keyframes pop{{0%{{opacity:0;transform:scale(0)}}70%{{opacity:1;transform:scale(1.2)}}100%{{opacity:1;transform:none}}}}
@keyframes drop{{from{{opacity:0;transform:translateY(-16px)}}to{{opacity:1;transform:none}}}}
@keyframes zap{{0%{{stroke-dashoffset:1;opacity:1}}75%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}
@keyframes orbit{{from{{stroke-dashoffset:var(--o);opacity:var(--a)}}to{{stroke-dashoffset:var(--e);opacity:var(--a)}}}}
@keyframes strike{{0%{{opacity:0}}8%{{opacity:1}}20%{{opacity:.2}}30%{{opacity:1}}50%{{opacity:.45}}70%{{opacity:.8}}100%{{opacity:0}}}}
@keyframes float{{0%{{opacity:0;transform:none}}15%{{opacity:var(--a)}}100%{{opacity:0;transform:translate(var(--x),var(--y))}}}}
@keyframes nudge{{0%,100%{{transform:none}}50%{{transform:translate(3px,-3px)}}}}
@keyframes arc{{from{{stroke-dasharray:0 999}}}}
.slide{{animation:slide .8s {EASE} both}}
.slam{{transform-box:fill-box;transform-origin:center;animation:slam .55s cubic-bezier(.2,.9,.3,1) both}}
.pop{{transform-box:fill-box;transform-origin:center;animation:pop .5s {EASE} both}}
.drop{{animation:drop .5s {EASE} both}}
.zap{{stroke-dasharray:1;animation:zap 1.5s {EASE} both}}
.arc{{animation:arc 1.2s {EASE} both}}
.nudge{{animation:nudge 1.6s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


class Face:
    def __init__(self, path):
        self.tt = TTFont(path)
        self.cmap = self.tt.getBestCmap()
        self.glyphs = self.tt.getGlyphSet()
        self.hmtx = self.tt["hmtx"]
        assert self.tt["head"].unitsPerEm == 1000, path


_faces = {}


def face(key):
    if key not in _faces:
        _faces[key] = Face(FONT_DIR / FONT_FILES[key])
    return _faces[key]


def _locate(ch, font):
    """(font key, glyph name) for a character, falling back to the other fonts."""
    for key in (font, *FALLBACK[font]):
        name = face(key).cmap.get(ord(ch))
        if name:
            # Space Grotesk draws D with slab serifs by default; ss04 is the plain form.
            if key[0] == "d" and name + ".ss04" in face(key).glyphs:
                name += ".ss04"
            return key, name
    raise KeyError(f"no glyph for {ch!r} (U+{ord(ch):04X})")


def measure(s, size, font="d5", track=0.0):
    units = 0
    for ch in s:
        key, name = _locate(ch, font)
        units += face(key).hmtx[name][0]
    return units * size / 1000 + track * len(s)


def fit(s, size, font, width, track=0.0):
    """Shorten s with an ellipsis until it fits in width."""
    if measure(s, size, font, track) <= width:
        return s
    while s and measure(s + "…", size, font, track) > width:
        s = s[:-1]
    return s.rstrip(" -_/·") + "…"


def wrap(s, size, font, width):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and measure(trial, size, font) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def n(v):
    """Short number formatting for SVG attributes."""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


class Doc:
    def __init__(self, w, h, label):
        self.w, self.h, self.alt = w, h, label
        self._glyph_ids = {}
        self._glyph_defs = []
        self.defs = []
        self.css = [BASE_CSS]
        self.body = []
        self._seq = 0
        self.rng = random.Random(label)
        self.clip = None

    # -- plumbing ---------------------------------------------------------
    def uid(self, prefix="u"):
        self._seq += 1
        return f"{prefix}{self._seq}"

    def add(self, *parts):
        self.body.extend(parts)

    def _glyph(self, key, name):
        gid = self._glyph_ids.get((key, name))
        if gid is None:
            gid = f"g{len(self._glyph_ids)}"
            self._glyph_ids[(key, name)] = gid
            pen = SVGPathPen(face(key).glyphs, ntos=lambda v: n(v))
            face(key).glyphs[name].draw(pen)
            self._glyph_defs.append(f'<path id="{gid}" d="{pen.getCommands()}"/>')
        return gid

    # -- text -------------------------------------------------------------
    def text(self, s, x, y, size, font="d5", fill=TEXT, anchor="start", track=0.0, attrs=""):
        """Text as glyph outlines. y is the baseline. Returns an SVG string."""
        width = measure(s, size, font, track)
        if anchor == "middle":
            x -= width / 2
        elif anchor == "end":
            x -= width
        k = size / 1000
        step = track / k
        uses, pen_x = [], 0.0
        for ch in s:
            key, name = _locate(ch, font)
            adv = face(key).hmtx[name][0]
            if not ch.isspace():
                uses.append(f'<use href="#{self._glyph(key, name)}" x="{n(pen_x)}"/>')
            pen_x += adv + step
        return (f'<g transform="translate({n(x)} {n(y)}) scale({n(k * 1000)}e-3 -{n(k * 1000)}e-3)" '
                f'fill="{fill}" {attrs}>{"".join(uses)}</g>')

    def odometer(self, s, x, y, size, font="d7", fill=TEXT, delay=0.0, track=0.0):
        """Digits that roll into place. Rests on the final number if nothing animates."""
        out, pen_x, line = [], x, size * 1.08
        for i, ch in enumerate(s):
            w = measure(ch, size, font)
            if ch.isdigit():
                cid = self.uid("o")
                self.defs.append(
                    f'<clipPath id="{cid}"><rect x="{n(pen_x - 2)}" y="{n(y - size * 0.86)}" '
                    f'width="{n(w + 4)}" height="{n(size * 1.04)}"/></clipPath>')
                spins = 5 + i * 2
                strip = [self.text(ch, pen_x, y, size, font, fill)]
                for j in range(1, spins + 1):
                    d = str(self.rng.randrange(10))
                    dx = (w - measure(d, size, font)) / 2
                    strip.append(self.text(d, pen_x + dx, y + j * line, size, font, fill))
                out.append(
                    f'<g clip-path="url(#{cid})"><g class="roll" style="--d:{n(-spins * line)}px;'
                    f'animation-delay:{n(delay + i * 0.09)}s">{"".join(strip)}</g></g>')
            else:
                out.append(f'<g class="fade" style="animation-delay:{n(delay + 0.5)}s">'
                           f'{self.text(ch, pen_x, y, size, font, fill)}</g>')
            pen_x += w + track
        return "".join(out)

    # -- shapes -----------------------------------------------------------
    def chip(self, label, x, y, size=15, font="m4", fill=SOFT, bg=PANEL2, stroke=BORDER, pad=12, h=None):
        """Pill with a label. y is the top edge. Returns (svg, width)."""
        h = h or size * 2
        w = measure(label, size, font) + pad * 2
        svg = (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(h / 2)}" '
               f'fill="{bg}" stroke="{stroke}"/>'
               + self.text(label, x + pad, y + h / 2 + size * 0.35, size, font, fill))
        return svg, w

    def backdrop(self, glow=(0.84, 0.1), radius=28, grid=True, glow_strength=0.2, spark=True, spark_delay=0.0, zap_delay=0.0):
        """Rounded dark panel with a dot grid and an ember glow. Returns the clip id.

        The border lights up once as the image loads, then a spark keeps circling it.
        """
        clip, glow_id, dots, fade, mask = (self.uid(p) for p in ("c", "gl", "dt", "fd", "mk"))
        gx, gy = glow[0] * self.w, glow[1] * self.h
        self.defs.append(
            f'<clipPath id="{clip}"><rect width="{self.w}" height="{self.h}" rx="{radius}"/></clipPath>'
            f'<radialGradient id="{glow_id}" gradientUnits="userSpaceOnUse" cx="{n(gx)}" cy="{n(gy)}" '
            f'r="{n(self.w * 0.5)}"><stop offset="0" stop-color="{EMBER1}" stop-opacity="{glow_strength}"/>'
            f'<stop offset=".45" stop-color="{EMBER2}" stop-opacity="{n(glow_strength * 0.3)}"/>'
            f'<stop offset="1" stop-color="{EMBER2}" stop-opacity="0"/></radialGradient>'
            f'<pattern id="{dots}" width="28" height="28" patternUnits="userSpaceOnUse">'
            f'<circle cx="14" cy="14" r="1.15" fill="#fff"/></pattern>'
            f'<radialGradient id="{fade}" gradientUnits="userSpaceOnUse" cx="{n(gx)}" cy="{n(gy)}" '
            f'r="{n(self.w * 0.62)}"><stop offset="0" stop-color="#fff" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity=".02"/></radialGradient>'
            f'<mask id="{mask}"><rect width="{self.w}" height="{self.h}" fill="url(#{fade})"/></mask>')
        self.add(f'<rect width="{self.w}" height="{self.h}" rx="{radius}" fill="{BG}"/>',
                 f'<g clip-path="url(#{clip})">')
        if grid:
            self.add(f'<rect width="{self.w}" height="{self.h}" fill="url(#{dots})" mask="url(#{mask})"/>')
        self.add(f'<rect width="{self.w}" height="{self.h}" fill="url(#{glow_id})"/></g>',
                 f'<rect x=".5" y=".5" width="{self.w - 1}" height="{self.h - 1}" rx="{radius}" '
                 f'fill="none" stroke="{BORDER}"/>')
        self.clip = clip
        edge = rrect(.5, .5, self.w - 1, self.h - 1, radius)
        self.add(f'<path class="zap" pathLength="1" d="{edge}" fill="none" stroke="url(#{self.ember((0, 0, self.w, 0))})" '
                 f'stroke-width="2" opacity="0" style="animation-delay:{n(zap_delay)}s"/>')
        if spark:
            self.add(self.comet(edge, max(5, (self.w + self.h) / 130), 1.4 + spark_delay))
        return clip

    # -- motion -----------------------------------------------------------
    def comet(self, path, dur, delay=0.0, tail=0.07, width=2.0):
        """A spark with a fading tail that runs along a path, forever."""
        out = []
        for length, alpha, color, wd in ((tail, .18, EMBER2, width * 1.6), (tail * .5, .5, EMBER3, width),
                                         (tail * .14, 1, "#fff", width)):
            out.append(
                f'<path pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{n(wd)}" '
                f'stroke-linecap="round" stroke-dasharray="{n(length)} {n(1 - length)}" opacity="0" '
                f'style="--o:{n(length)};--e:{n(length - 1)};--a:{alpha};'
                f'animation:orbit {n(dur)}s linear {n(delay)}s infinite"/>')
        return "".join(out)

    def _strike(self, delay, every):
        """Inline style for a lightning flicker: once after delay, or again every `every` seconds."""
        if not every:
            return f'opacity="0" style="animation:strike .65s linear {n(delay)}s both"'
        name = self.uid("st")
        k = 65 / every
        steps = ((0, 0), (.08, 1), (.2, .2), (.3, 1), (.5, .45), (.7, .8), (1, 0))
        self.css.append(f"@keyframes {name}{{" + "".join(f"{n(t * k)}%{{opacity:{a}}}" for t, a in steps)
                        + "100%{opacity:0}}")
        return f'opacity="0" style="animation:{name} {n(every)}s linear {n(delay)}s infinite both"'

    def bolt(self, x1, y1, x2, y2, delay=0.0, every=0.0, forks=2, rough=0.2, width=1.0, flash=0.0):
        """Lightning from one point to another. It strikes after delay and, if every is set, keeps
        coming back. flash lights the whole panel with it. Invisible when nothing animates."""
        rng = self.rng
        main = jag(rng, x1, y1, x2, y2, rough)
        span, heading = math.hypot(x2 - x1, y2 - y1), math.atan2(y2 - y1, x2 - x1)
        side = []
        for _ in range(forks):
            ax, ay = main[rng.randrange(3, len(main) - 4)]
            turn = heading + rng.choice((-1, 1)) * rng.uniform(.35, .85)
            reach = span * rng.uniform(.18, .38)
            side.append(jag(rng, ax, ay, ax + math.cos(turn) * reach, ay + math.sin(turn) * reach, rough, 3))

        def d(lines):
            return " ".join("M" + " L".join(f"{n(x)} {n(y)}" for x, y in pts) for pts in lines)

        trunk, twigs = d([main]), d(side)
        out = [f'<g clip-path="url(#{self.clip})"><g fill="none" stroke-linejoin="round" stroke-linecap="round" '
               f'{self._strike(delay, every)}>']
        if flash:
            out.append(f'<rect width="{self.w}" height="{self.h}" fill="#fff" fill-opacity="{n(flash)}" stroke="none"/>')
        out.append(f'<path d="{trunk}" stroke="{EMBER2}" stroke-opacity=".22" stroke-width="{n(11 * width)}"/>'
                   f'<path d="{trunk}" stroke="{EMBER3}" stroke-opacity=".6" stroke-width="{n(4 * width)}"/>')
        if side:
            out.append(f'<path d="{twigs}" stroke="{EMBER2}" stroke-opacity=".3" stroke-width="{n(5 * width)}"/>'
                       f'<path d="{twigs}" stroke="#fff" stroke-opacity=".85" stroke-width="{n(.9 * width)}"/>')
        out.append(f'<path d="{trunk}" stroke="#fff" stroke-width="{n(1.6 * width)}"/></g></g>')
        return "".join(out)

    def embers(self, count, x0, x1, y, rise, delay=0.5):
        """Sparks drifting up from y, forever. Invisible when nothing animates."""
        rng, out = self.rng, [f'<g clip-path="url(#{self.clip})">']
        for _ in range(count):
            dur = rng.uniform(3.5, 8)
            out.append(
                f'<circle cx="{n(rng.uniform(x0, x1))}" cy="{n(y + rng.uniform(-8, 8))}" r="{n(rng.uniform(1, 2.6))}" '
                f'fill="{rng.choice((EMBER1, EMBER2, EMBER3))}" opacity="0" '
                f'style="--x:{n(rng.uniform(-40, 40))}px;--y:{n(-rise * rng.uniform(.55, 1))}px;'
                f'--a:{n(rng.uniform(.45, .95))};animation:float {n(dur)}s ease-out {n(delay + rng.uniform(0, dur))}s infinite"/>')
        return "".join(out) + "</g>"

    def sheen(self, delay=0.6, every=0.0, band=140, strength=0.09):
        """A band of light that crosses the panel after delay, and again every `every` seconds."""
        grad, name = self.uid("sn"), self.uid("sw")
        self.defs.append(
            f'<linearGradient id="{grad}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="#fff" stop-opacity="{n(strength)}"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
        far = self.w + band * 2 + self.h
        cross = 1.1 + self.w / 1500
        if every:
            self.css.append(f"@keyframes {name}{{0%{{transform:none}}{n(100 * cross / every)}%,100%"
                            f"{{transform:translateX({n(far)}px)}}}}")
            anim = f"{name} {n(every)}s ease-in-out {n(delay)}s infinite both"
        else:
            self.css.append(f"@keyframes {name}{{from{{transform:none}}to{{transform:translateX({n(far)}px)}}}}")
            anim = f"{name} {n(cross)}s ease-in-out {n(delay)}s both"
        return (f'<g clip-path="url(#{self.clip})"><g style="animation:{anim}">'
                f'<rect x="{n(-band - self.h * .7)}" y="-10" width="{band}" height="{self.h + 20}" fill="url(#{grad})" '
                f'transform="skewX(-20)"/></g></g>')

    def words(self, s, x, y, size, font="d7", fill=TEXT, track=0.0, delay=0.0, step=0.06, cls="rise"):
        """Text whose words come in one after another."""
        out = []
        for i, word in enumerate(s.split(" ")):
            out.append(f'<g class="{cls}" style="animation-delay:{n(delay + i * step)}s">'
                       f'{self.text(word, x, y, size, font, fill, track=track)}</g>')
            x += measure(word + " ", size, font, track)
        return "".join(out)

    def ember(self, box=None):
        """Ember gradient id. box=(x1, y1, x2, y2) pins it to user space (needed for straight lines)."""
        gid = self.uid("em")
        span = ('x1="0" y1="0" x2="1" y2="0"' if box is None else
                f'gradientUnits="userSpaceOnUse" x1="{n(box[0])}" y1="{n(box[1])}" x2="{n(box[2])}" y2="{n(box[3])}"')
        self.defs.append(
            f'<linearGradient id="{gid}" {span}><stop offset="0" stop-color="{EMBER1}"/>'
            f'<stop offset=".55" stop-color="{EMBER2}"/><stop offset="1" stop-color="{EMBER3}"/></linearGradient>')
        return gid

    def ember_text(self, s, x, y, size, font="d7", track=0.0, sheen=True):
        """Text filled with one ember gradient across the whole word, plus a passing highlight."""
        width = measure(s, size, font, track)
        mask, grad = self.uid("m"), self.ember((x, 0, x + width, 0))
        box = f'x="{n(x - 8)}" y="{n(y - size)}" width="{n(width + 16)}" height="{n(size * 1.35)}"'
        self.defs.append(f'<mask id="{mask}" maskUnits="userSpaceOnUse" {box}>'
                         f'{self.text(s, x, y, size, font, "#fff", track=track)}</mask>')
        out = f'<g mask="url(#{mask})"><rect {box} fill="url(#{grad})"/>'
        if sheen:
            sh = self.uid("sh")
            band = width * 0.22
            self.defs.append(
                f'<linearGradient id="{sh}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{n(band)}" y2="0">'
                f'<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                f'<stop offset=".5" stop-color="#fff" stop-opacity=".75"/>'
                f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
            out += (f'<rect x="0" y="{n(y - size)}" width="{n(band)}" height="{n(size * 1.35)}" '
                    f'fill="url(#{sh})" transform="translate({n(x - band - 20)} 0) skewX(-18)">'
                    f'<animateTransform attributeName="transform" type="translate" additive="replace" '
                    f'values="{n(x - band - 20)} 0;{n(x + width + 20)} 0;{n(x + width + 20)} 0" '
                    f'keyTimes="0;.3;1" dur="6.5s" begin="1.8s" repeatCount="indefinite"/></rect>')
        return out + "</g>"

    def label(self, s, x, y, size, width, font="m4", fill=MUTED, track=1.3, anchor="start"):
        """Tracked small caps label that tightens its tracking, then shortens, to fit width."""
        floor = size * 0.86
        while track > 0.2 and measure(s, size, font, track) > width:
            track -= 0.1
        while size > floor and measure(s, size, font, track) > width:
            size -= 0.25
        return self.text(fit(s, size, font, width, track), x, y, size, font, fill, anchor=anchor, track=track)

    def render(self):
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.alt)}">'
            f'<title>{esc(self.alt)}</title>'
            f'<style>{"".join(self.css)}</style>'
            f'<defs>{"".join(self._glyph_defs)}{"".join(self.defs)}</defs>'
            f'{"".join(self.body)}</svg>\n'
        )


def typed(doc, phrases, x, y, size, font="m4", fill=TEXT, cursor=EMBER2, hold=2.6, begin=0.0):
    """Phrases typed out one after another, forever, starting after begin. Rests on the first phrase."""
    type_cps, erase_cps, gap = 26.0, 70.0, 0.35
    spans = [len(p) / type_cps + hold + len(p) / erase_cps + gap for p in phrases]
    total = sum(spans)
    out, cur_t, cur_x, start = [], [0.0], [x], 0.0
    for i, (p, span) in enumerate(zip(phrases, spans)):
        widths = [measure(p[:k], size, font) for k in range(len(p) + 1)]
        t_type, t_erase = len(p) / type_cps, len(p) / erase_cps
        times, vals = [0.0], [0.0]
        for k in range(1, len(p) + 1):          # typing
            times.append(start + t_type * k / len(p))
            vals.append(widths[k])
        for k in range(len(p) - 1, -1, -1):     # erasing
            times.append(start + t_type + hold + t_erase * (len(p) - k) / len(p))
            vals.append(widths[k])
        cur_t += times[1:]
        cur_x += [x + v for v in vals[1:]]
        times.append(total)
        vals.append(0.0)
        cid = doc.uid("t")
        rest = widths[-1] + 4 if i == 0 else 0
        doc.defs.append(
            f'<clipPath id="{cid}"><rect x="{n(x - 1)}" y="{n(y - size)}" height="{n(size * 1.5)}" '
            f'width="{n(rest)}"><animate attributeName="width" calcMode="discrete" dur="{n(total)}s" begin="{n(begin)}s" '
            f'repeatCount="indefinite" values="{";".join(n(v + (2 if v else 0)) for v in vals)}" '
            f'keyTimes="{";".join(f"{t / total:.4f}" for t in times)}"/></rect></clipPath>')
        out.append(f'<g clip-path="url(#{cid})">{doc.text(p, x, y, size, font, fill)}</g>')
        start += span
    cur_t.append(total)
    cur_x.append(x)
    first = x + measure(phrases[0], size, font) + 5
    out.append(
        f'<rect x="{n(first)}" y="{n(y - size * 0.82)}" width="{n(size * 0.52)}" height="{n(size * 1.02)}" '
        f'fill="{cursor}" style="animation:blink 1.1s step-end infinite">'
        f'<animate attributeName="x" calcMode="discrete" dur="{n(total)}s" begin="{n(begin)}s" repeatCount="indefinite" '
        f'values="{";".join(n(v + 5) for v in cur_x)}" '
        f'keyTimes="{";".join(f"{t / total:.4f}" for t in cur_t)}"/></rect>')
    return "".join(out)


def jag(rng, x1, y1, x2, y2, rough=0.2, depth=4):
    """Points of a jagged line between two ends, by midpoint displacement."""
    pts = [(x1, y1), (x2, y2)]
    amp = math.hypot(x2 - x1, y2 - y1) * rough
    for _ in range(depth):
        nxt = [pts[0]]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay
            seg = math.hypot(dx, dy) or 1
            off = rng.uniform(-amp, amp)
            nxt += [((ax + bx) / 2 - dy / seg * off, (ay + by) / 2 + dx / seg * off), (bx, by)]
        pts, amp = nxt, amp * .5
    return pts


def rrect(x, y, w, h, r):
    """Outline of a rounded rectangle as a path, clockwise from the top left."""
    r = min(r, w / 2, h / 2)
    a = f"A{n(r)} {n(r)} 0 0 1"
    return (f"M{n(x + r)} {n(y)} H{n(x + w - r)} {a} {n(x + w)} {n(y + r)} V{n(y + h - r)} {a} {n(x + w - r)} {n(y + h)} "
            f"H{n(x + r)} {a} {n(x)} {n(y + h - r)} V{n(y + r)} {a} {n(x + r)} {n(y)}Z")


def elbow(x1, y1, x2, y2, r=None):
    """Horizontal run that turns down (or up) into a vertical line at x2."""
    r = r if r is not None else min(abs(x2 - x1), abs(y2 - y1))
    sx = 1 if x2 > x1 else -1
    return f"M{n(x1)} {n(y1)} H{n(x2 - sx * r)} Q{n(x2)} {n(y1)} {n(x2)} {n(y2)}"


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)
