"""Shared pieces for the museum README: fonts, text, timing, and the building itself."""
import base64, io, math, os, random

from fontTools.subset import Subsetter, Options
from fontTools.ttLib import TTFont
from PIL import Image, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "assets")
SRC = os.path.join(ROOT, "src")
os.makedirs(OUT, exist_ok=True)

W = 1200

# ── palette ──────────────────────────────────────────────────────────────
# old wing (after the Structured reference)
PUTTY, PUTTY_DK, BONE, VELLUM, GRAPHITE, INK = "#c4c3b6", "#b4b3a5", "#e7e5e4", "#dfdcd5", "#595855", "#000000"
# new wing (after the Twomuch reference)
PLATE, CHALK, CONCRETE, PAPER = "#e5e7eb", "#f4f4f4", "#dedede", "#ffffff"
LIME = "#e2ff70"
OXIDE = "#68340e"
BRASS_HI, BRASS, BRASS_LO = "#f1dca4", "#b8934a", "#6f5420"
EASE = "cubic-bezier(.22,.8,.24,1)"

# ── fonts ────────────────────────────────────────────────────────────────
FONTS = {
    "display": ("gloock-latin-400-normal.woff2", "MuseumDisplay", 400),
    "sans": ("schibsted-grotesk-latin-400-normal.woff2", "MuseumSans", 400),
    "sans-m": ("schibsted-grotesk-latin-500-normal.woff2", "MuseumSans", 500),
    "type": ("courier-prime-latin-400-normal.woff2", "MuseumType", 400),
}
FALLBACK = {"display": "Georgia,'Times New Roman',serif", "sans": "'Helvetica Neue',Arial,sans-serif",
            "sans-m": "'Helvetica Neue',Arial,sans-serif", "type": "'Courier New',monospace"}
_metric = {k: TTFont(os.path.join(HERE, "fonts", v[0])) for k, v in FONTS.items()}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def track(size, face):
    if face == "display":
        return -0.035 * size if size >= 120 else (-0.02 * size if size >= 40 else -0.01 * size)
    if face == "type":
        return 0
    return -0.03 * size if size <= 14 else -0.024 * size  # the compressed, poster-like grotesk


def measure(s, size, face="sans", ls=None):
    f = _metric[face]
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    adv = sum(hmtx[cmap[ord(c)]][0] if ord(c) in cmap else upm * .55 for c in s) / upm * size
    ls = track(size, face) if ls is None else ls
    return adv + ls * max(0, len(s) - 1)


def wrap(s, size, face, width):
    out = []
    for para in s.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if measure(t, size, face) > width and cur:
                out.append(cur); cur = w
            else:
                cur = t
        out.append(cur)
    return out


class Tile:
    """One SVG image. Collects text usage (for font subsetting), keyframes and defs."""

    def __init__(self, name, h, bg=None, loop=18.0):
        self.name, self.h, self.bg, self.T = name, h, bg, loop
        self.y0 = PAGE.get(name, 0)
        self.used = {k: set() for k in FONTS}
        self.css, self.defs, self.body = [], [], []
        self.n = 0

    # text ---------------------------------------------------------------
    def text(self, x, y, s, size, face="sans", fill=INK, anchor="start", ls=None, extra="", cls=""):
        if face == "type":
            s = s.replace(" ", "\u00a0")
        self.used[face].update(s)
        fam, wt = FONTS[face][1], FONTS[face][2]
        ls = track(size, face) if ls is None else ls
        c = f' class="{cls}"' if cls else ""
        return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam},{FALLBACK[face]}" font-weight="{wt}" '
                f'font-size="{size}" letter-spacing="{ls:.2f}" fill="{fill}" text-anchor="{anchor}"{c} {extra}>{esc(s)}</text>')

    def para(self, x, y, s, size, face, fill, width, lh, anchor="start"):
        lines = wrap(s, size, face, width)
        return "".join(self.text(x, y + i * lh, l, size, face, fill, anchor) for i, l in enumerate(lines)), len(lines)

    # motion -------------------------------------------------------------
    def uid(self, p="k"):
        self.n += 1
        return f"{p}{self.n}"

    def window(self, start, end, fade=.5, rise=10, scale=None, peak=1):
        """Visible from start to end (seconds in the loop), eased in and out. Returns a class name."""
        T = self.T
        a, b = start / T * 100, min(end, start + fade) / T * 100
        c, d = max(start, end - fade) / T * 100, min(end, T) / T * 100
        tf0 = f"translateY({rise}px)" if rise else ""
        if scale:
            tf0 = (tf0 + f" scale({scale})").strip()
        tf0 = tf0 or "none"
        k = self.uid()
        self.css.append(
            f"@keyframes {k}{{0%,{a:.2f}%{{opacity:0;transform:{tf0}}}{b:.2f}%,{c:.2f}%{{opacity:{peak};transform:none}}"
            f"{d:.2f}%,100%{{opacity:0;transform:{tf0}}}}}"
            f".{k}{{opacity:0;transform-box:fill-box;transform-origin:50% 50%;animation:{k} {T}s {EASE} infinite}}")
        return k

    def keyframes(self, frames, dur=None, timing="linear", origin="50% 50%", extra_css="", box="fill-box"):
        """frames: list of (time_seconds, css_declarations). Returns a class name."""
        T = dur or self.T
        k = self.uid()
        parts = "".join(f"{t / T * 100:.2f}%{{{d}}}" for t, d in frames)
        self.css.append(f"@keyframes {k}{{{parts}}}.{k}{{transform-box:{box};transform-origin:{origin};"
                        f"animation:{k} {T}s {timing} infinite;{extra_css}}}")
        return k

    def once(self, frames, dur, delay=0, timing=EASE, origin="50% 50%"):
        k = self.uid()
        parts = "".join(f"{p}%{{{d}}}" for p, d in frames)
        self.css.append(f"@keyframes {k}{{{parts}}}.{k}{{transform-box:fill-box;transform-origin:{origin};"
                        f"animation:{k} {dur}s {timing} {delay}s both}}")
        return k

    # output -------------------------------------------------------------
    def font_css(self):
        out = []
        for k, (path, fam, wt) in FONTS.items():
            if not self.used[k]:
                continue
            f = TTFont(os.path.join(HERE, "fonts", path))
            opt = Options(); opt.flavor = "woff2"; opt.layout_features = ["kern", "liga"]
            sub = Subsetter(opt); sub.populate(text="".join(self.used[k]) + " "); sub.subset(f)
            buf = io.BytesIO(); f.flavor = "woff2"; f.save(buf)
            out.append(f'@font-face{{font-family:"{fam}";font-weight:{wt};'
                       f'src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format("woff2")}}')
        return "".join(out)

    def save(self, alt=""):
        css = self.font_css() + "".join(self.css) + \
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        bg = f'<rect width="{W}" height="{self.h}" fill="{self.bg}"/>' if self.bg else ""
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
               f'width="{W}" height="{self.h}" viewBox="0 0 {W} {self.h}" role="img"><title>{esc(alt)}</title>'
               f'<style>{css}</style><defs>{"".join(self.defs)}</defs>{bg}{"".join(self.body)}</svg>')
        path = os.path.join(OUT, f"{self.name}.svg")
        with open(path, "w") as fh:
            fh.write(svg)
        return path, len(svg)

    def add(self, *s):
        self.body.extend(s)


# ── the page as one continuous space ─────────────────────────────────────
PAGE = {}      # tile name -> global y of its top (filled by build.py)
PAGE_H = {}    # tile name -> height (from the previous pass)
WING = {}      # tile name -> (colour at top, colour at bottom)
RAMP = {}      # tile name -> (start, end) of the colour change, as fractions of the tile height
ROUTE_X = 28


def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def _mix(a, b, u):
    a, b = _hex(a), _hex(b)
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * u) for x, y in zip(a, b))


def lum(c):
    r, g, b = _hex(c)
    return (.2126 * r + .7152 * g + .0722 * b) / 255


def page_wall(t, h, grain=True, scale=1.0):
    """Wall colour for this slice of the page. Transitions happen inside a tile, so tiles meet with no seam."""
    top, bot = WING.get(t.name, (PUTTY, PUTTY))
    gid = t.uid("wall")
    a, b = RAMP.get(t.name, (.15, .85))

    def ease(u):
        u = max(0.0, min(1.0, (u - a) / (b - a)))
        return u * u * (3 - 2 * u)
    stops = "".join(f'<stop offset="{u:.3f}" stop-color="{_mix(top, bot, ease(u))}"/>' for u in [i / 16 for i in range(17)])
    t.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>')
    out = [f'<rect width="{W}" height="{h}" fill="url(#{gid})"/>']
    if grain:
        t.defs.append(grain_filter("grain", opacity=.13))
        out.append(f'<rect width="{W}" height="{h}" fill="#000" filter="url(#grain)"/>')
    return "".join(out)


def route_line(t, y_from, y_to, scale=1.0, stations=(), x=None):
    """The visitor's dashed path, running down the left edge through every image."""
    x = (x if x is not None else ROUTE_X) * scale
    top, bot = WING.get(t.name, (PUTTY, PUTTY))
    gid = t.uid("rl")
    col = lambda c: OXIDE if lum(c) > .45 else "#d9a27a"
    t.defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{t.h}">'
                  f'<stop offset="0" stop-color="{col(top)}"/><stop offset=".35" stop-color="{col(top)}"/>'
                  f'<stop offset=".65" stop-color="{col(bot)}"/><stop offset="1" stop-color="{col(bot)}"/></linearGradient>')
    dash, gap = 10 * scale, 8 * scale
    period = dash + gap
    # phase the dashes by the tile's global position so they line up across images
    phase = (t.y0 * scale) % period
    flow = t.keyframes([(0, f"stroke-dashoffset:{phase:.1f}"), (1.5, f"stroke-dashoffset:{phase - period:.1f}")], dur=1.5, timing="linear")
    out = [f'<line class="{flow}" x1="{x}" y1="{y_from}" x2="{x}" y2="{y_to}" stroke="url(#{gid})" stroke-width="{2.4 * scale}" stroke-dasharray="{dash} {gap}"/>']
    for sy, label in stations:
        c = col(top if sy < t.h / 2 else bot)
        out.append(f'<circle cx="{x}" cy="{sy}" r="{9 * scale}" fill="{c}"/><circle cx="{x}" cy="{sy}" r="{4 * scale}" fill="{LIME}"/>')
    return "".join(out)


# ── images ───────────────────────────────────────────────────────────────
def jpeg(src, width, crop=None, quality=74, bright=None):
    im = Image.open(os.path.join(SRC, src)).convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    r = width / im.size[0]
    im = im.resize((width, round(im.size[1] * r)), Image.LANCZOS)
    if bright:
        im = ImageEnhance.Brightness(im).enhance(bright)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(), im.size


# ── environment ──────────────────────────────────────────────────────────
def grain_filter(fid, base=.85, opacity=.18, seed=3):
    """Plaster grain: fine noise multiplied into the wall colour."""
    return (f'<filter id="{fid}" x="0" y="0" width="100%" height="100%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="{base}" numOctaves="2" seed="{seed}" result="n"/>'
            f'<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 {opacity} 0"/>'
            f'<feComposite in2="SourceGraphic" operator="in"/></filter>')


def wall(t, color, h, grain=True, gid="grain", wash=True):
    out = [f'<rect width="{W}" height="{h}" fill="{color}"/>']
    if wash:  # very soft vignette so the wall feels lit, not flat
        t.defs.append(f'<radialGradient id="wash" cx=".5" cy=".38" r=".75"><stop offset="0" stop-color="#fff" stop-opacity=".10"/>'
                      f'<stop offset="1" stop-color="#000" stop-opacity=".14"/></radialGradient>')
        out.append(f'<rect width="{W}" height="{h}" fill="url(#wash)"/>')
    if grain:
        t.defs.append(grain_filter(gid))
        out.append(f'<rect width="{W}" height="{h}" fill="#000" filter="url(#{gid})"/>')
    return "".join(out)


def floor(t, y, h, kind="wood"):
    """Floor strip with skirting. kind: wood (Gallery I), dark (Gallery II), concrete (new wing)."""
    out = []
    if kind == "wood":
        t.defs.append('<linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a3d24"/><stop offset="1" stop-color="#2e1d10"/></linearGradient>')
        out.append(f'<rect x="0" y="{y}" width="{W}" height="{h}" fill="url(#fl)"/>')
        rnd = random.Random(5)
        x = -rnd.uniform(0, 90)
        for row in range(3):
            yy = y + 10 + row * (h - 10) / 3
            out.append(f'<line x1="0" y1="{yy:.1f}" x2="{W}" y2="{yy:.1f}" stroke="#1d1208" stroke-opacity=".5"/>')
            xx = x + row * 47
            while xx < W:
                out.append(f'<line x1="{xx:.1f}" y1="{yy:.1f}" x2="{xx:.1f}" y2="{yy + (h - 10) / 3:.1f}" stroke="#1d1208" stroke-opacity=".45"/>')
                xx += rnd.uniform(110, 190)
        out.append(f'<rect x="0" y="{y - 14}" width="{W}" height="14" fill="#ece8dc"/><rect x="0" y="{y - 14}" width="{W}" height="2" fill="#fff" fill-opacity=".6"/>')
    elif kind == "dark":
        t.defs.append('<linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a1714"/><stop offset="1" stop-color="#050505"/></linearGradient>')
        out.append(f'<rect x="0" y="{y}" width="{W}" height="{h}" fill="url(#fl)"/>')
        out.append(f'<rect x="0" y="{y - 12}" width="{W}" height="12" fill="#121212"/><rect x="0" y="{y-12}" width="{W}" height="1" fill="#2a2a2a"/>')
    else:  # concrete, with a soft reflection
        t.defs.append(f'<linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d3d5d8"/><stop offset="1" stop-color="#c4c6ca"/></linearGradient>')
        out.append(f'<rect x="0" y="{y}" width="{W}" height="{h}" fill="url(#fl)"/>')
        out.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#b9bbbf"/>')
    return "".join(out)


def picture_light(t, cx, y, w, warm=True, cone_h=None, dark=False):
    """Brass picture light on a short arm, with the soft pool of light it throws on the wall and canvas."""
    lid = t.uid("pl")
    col = "#fff4d6" if warm else "#ffffff"
    op = .30 if dark else .22
    ch = cone_h or 260
    t.defs.append(f'<radialGradient id="{lid}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
                  f'<stop offset=".55" stop-color="{col}" stop-opacity="{op * .35:.3f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
    t.defs.append(f'<linearGradient id="{lid}b" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{BRASS_HI}"/><stop offset=".5" stop-color="{BRASS}"/><stop offset="1" stop-color="{BRASS_LO}"/></linearGradient>')
    on = t.once([(0, "opacity:0"), (40, "opacity:.4"), (55, "opacity:.15"), (100, "opacity:1")], 1.6, .2)
    return (f'<g class="{on}"><ellipse cx="{cx}" cy="{y + ch * .38:.0f}" rx="{w * .78:.0f}" ry="{ch * .72:.0f}" fill="url(#{lid})"/></g>'
            f'<path d="M{cx},{y - 34} v14" stroke="{BRASS_LO}" stroke-width="3"/>'
            f'<rect x="{cx - 9}" y="{y - 38}" width="18" height="8" rx="2" fill="url(#{lid}b)"/>'
            f'<rect x="{cx - w * .28:.0f}" y="{y - 22}" width="{w * .56:.0f}" height="12" rx="6" fill="url(#{lid}b)"/>'
            f'<rect x="{cx - w * .28 + 6:.0f}" y="{y - 12}" width="{w * .56 - 12:.0f}" height="2" fill="{col}" fill-opacity=".9"/>')


def frame(x, y, w, h, style="walnut"):
    """Slim frame: dark walnut with a gold fillet (old wing)."""
    if style == "none":
        return ""
    b = 16
    return (f'<rect x="{x - b}" y="{y - b}" width="{w + 2 * b}" height="{h + 2 * b}" fill="#1c130c"/>'
            f'<rect x="{x - b + 2}" y="{y - b + 2}" width="{w + 2 * b - 4}" height="{h + 2 * b - 4}" fill="none" stroke="#3b2816" stroke-width="2"/>'
            f'<rect x="{x - 4}" y="{y - 4}" width="{w + 8}" height="{h + 8}" fill="none" stroke="{BRASS}" stroke-width="2.5"/>'
            f'<rect x="{x - b}" y="{y + h + b}" width="{w + 2 * b}" height="10" fill="#000" fill-opacity=".18"/>')


def brass_plaque(t, cx, y, lines, w=None):
    """Small engraved brass plaque crediting the old master."""
    pid = t.uid("bp")
    t.defs.append(f'<linearGradient id="{pid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BRASS_HI}"/>'
                  f'<stop offset=".45" stop-color="{BRASS}"/><stop offset=".7" stop-color="#d9bd7c"/><stop offset="1" stop-color="{BRASS_LO}"/></linearGradient>')
    w = w or max(measure(l, s, f) for l, s, f in lines) + 44
    h = 20 + sum(s * 1.35 for _, s, _ in lines)
    out = [f'<rect x="{cx - w / 2:.0f}" y="{y}" width="{w:.0f}" height="{h:.0f}" rx="3" fill="url(#{pid})"/>',
           f'<rect x="{cx - w / 2 + 3:.0f}" y="{y + 3}" width="{w - 6:.0f}" height="{h - 6:.0f}" rx="2" fill="none" stroke="#5a4316" stroke-opacity=".5"/>']
    for sx in (cx - w / 2 + 9, cx + w / 2 - 9):
        out.append(f'<circle cx="{sx:.0f}" cy="{y + h / 2:.0f}" r="2.6" fill="{BRASS_LO}"/><circle cx="{sx - .6:.1f}" cy="{y + h / 2 - .6:.1f}" r="1" fill="{BRASS_HI}"/>')
    yy = y + 10
    for s, size, face in lines:
        yy += size * 1.1
        out.append(t.text(cx, yy + .8, s, size, face, "#fff3cf", "middle", extra='fill-opacity=".55"'))
        out.append(t.text(cx, yy, s, size, face, "#3a2a0c", "middle"))
        yy += size * .25
    return "".join(out), h


def lift_filter(t):
    if not any('id="lift"' in d for d in t.defs):
        t.defs.append('<filter id="lift" x="-30%" y="-40%" width="160%" height="220%"><feDropShadow dx="0" dy="7" stdDeviation="6" flood-color="#000" flood-opacity=".38"/></filter>')
    return 'filter="url(#lift)"'


def pill(t, x, y, s, cls="", dark=True, pip=None, size=15, anchor="start"):
    """Twomuch-style tooltip pill: black capsule, white text, optional lime pip."""
    tw = measure(s, size, "sans-m")
    padl = 26 if pip else 14
    w = tw + padl + 14
    x0 = x if anchor == "start" else (x - w / 2 if anchor == "middle" else x - w)
    fill, ink = (INK, PAPER) if dark else (CHALK, INK)
    pipsvg = f'<circle cx="{x0 + 14:.1f}" cy="{y}" r="4.5" fill="{pip}"/>' if pip else ""
    c = f' class="{cls}"' if cls else ""
    return (f'<g{c}><rect x="{x0:.1f}" y="{y - 15}" width="{w:.1f}" height="30" rx="15" fill="{fill}" {lift_filter(t)}/>{pipsvg}'
            + t.text(x0 + padl, y + 5, s, size, "sans-m", ink) + '</g>')


def hotspot(t, x, y, start, end, color=LIME):
    ring = t.keyframes([(0, "opacity:0;transform:scale(.4)")] + [
        (start, "opacity:0;transform:scale(.4)"), (start + .05, "opacity:1;transform:scale(.4)"),
        (start + 1.2, "opacity:0;transform:scale(2.4)"), (start + 1.25, "opacity:0;transform:scale(.4)"),
        (start + 1.3, "opacity:1;transform:scale(.4)"), (start + 2.5, "opacity:0;transform:scale(2.4)"),
        (t.T, "opacity:0;transform:scale(.4)")], timing="ease-out")
    dot = t.window(start, end, .3, 0, scale=.2)
    return (f'<g transform="translate({x:.1f},{y:.1f})"><circle class="{ring}" r="16" fill="none" stroke="{color}" stroke-width="2.5"/>'
            f'<g class="{dot}"><circle r="7" fill="{color}"/><circle r="11" fill="none" stroke="#000" stroke-opacity=".55" stroke-width="1.5"/></g></g>')


def leader(t, x1, y1, x2, y2, start, end, color=PAPER):
    k = t.window(start, end, .5, 0)
    L = math.hypot(x2 - x1, y2 - y1)
    d = t.keyframes([(0, f"stroke-dashoffset:{L:.0f}"), (start, f"stroke-dashoffset:{L:.0f}"),
                     (start + .6, "stroke-dashoffset:0"), (t.T, "stroke-dashoffset:0")], timing="ease-out")
    return (f'<g class="{k}"><line class="{d}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" '
            f'stroke-width="1.6" stroke-dasharray="{L:.0f}"/></g>')


def annotate(t, hx, hy, px, py, s, start, end, side="start", pip=LIME, dark=True):
    """Hotspot, leader line and label pill, all on one timing window."""
    k = t.window(start + .25, end, .55, 6, scale=1.18)
    return (hotspot(t, hx, hy, start, end) + leader(t, hx, hy, px, py, start + .15, end)
            + f'<g class="{k}">' + pill(t, px + (6 if side == "start" else -6), py, s, pip=pip, anchor=side, dark=dark) + '</g>')


# ── floor plan geometry (plan units: 100 x 56) ──────────────────────────
PLAN = {
    "entrance": (0, 18, 12, 38, "Entrance"),
    "corridor": (12, 24, 70, 32, "Corridor"),
    "1": (12, 0, 24, 24, "1"), "2": (24, 0, 36, 24, "2"),
    "3": (36, 0, 47, 24, "3"), "4": (47, 0, 58.5, 24, "4"), "5": (58.5, 0, 70, 24, "5"),
    "6": (70, 0, 100, 28, "6"), "7": (70, 28, 100, 56, "7"),
    "archive": (40, 32, 70, 56, "Archive"), "shop": (12, 32, 40, 56, "Shop and exit"),
}
ROUTE = [(6, 28), (18, 28), (18, 21.5), (30, 21.5), (41.5, 21.5), (52.7, 21.5), (66, 21.5), (66, 8), (78, 8), (96, 10), (96, 40), (96, 53.5), (27, 53.5), (20, 56)]


def mini_plan(t, x, y, here, scale=1.15, dark=False):
    """Small 'you are here' plan for the corner of each room."""
    ink = "#f5f5f5" if dark else INK
    out = [f'<g transform="translate({x},{y}) scale({scale})">']
    for k, (x0, y0, x1, y1, _) in PLAN.items():
        fill = LIME if k == here else "none"
        op = 1 if k == here else .55
        out.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{fill}" stroke="{ink}" stroke-opacity="{op}" stroke-width=".9"/>')
    x0, y0, x1, y1, _ = PLAN[here]
    pulse = t.keyframes([(0, "opacity:1;transform:scale(1)"), (1.2, "opacity:0;transform:scale(2.6)"), (2.4, "opacity:0;transform:scale(2.6)")], dur=2.4, timing="ease-out")
    out.append(f'<circle class="{pulse}" cx="{(x0 + x1) / 2}" cy="{(y0 + y1) / 2}" r="3" fill="none" stroke="{INK}" stroke-width="1"/>'
               f'<circle cx="{(x0 + x1) / 2}" cy="{(y0 + y1) / 2}" r="2.4" fill="{INK}"/></g>')
    out.append(t.text(x, y + 56 * scale + 20, "You are here", 13, "sans-m", ink))
    return "".join(out)


def room_plate(t, x, y, room, gallery, dark=False):
    """Room number lettered on the wall, joined to the visitor's route line."""
    ink = "#f2f0ea" if dark else INK
    sub = "#9a9a96" if dark else GRAPHITE
    return (f'<line x1="{ROUTE_X + 10}" y1="{y + 30}" x2="{x - 14}" y2="{y + 30}" stroke="{ink}" stroke-opacity=".35"/>' +
            t.text(x, y + 52, room, 64, "display", ink) +
            t.text(x + measure(room, 64, "display") + 14, y + 28, gallery[0], 16, "sans-m", ink) +
            t.text(x + measure(room, 64, "display") + 14, y + 50, gallery[1], 16, "sans", sub))


def ir_filter(fid):
    """Infrared reflectogram look: desaturated, dark, slightly cold."""
    return (f'<filter id="{fid}"><feColorMatrix type="saturate" values="0"/>'
            f'<feComponentTransfer><feFuncR type="linear" slope=".62" intercept="-.04"/><feFuncG type="linear" slope=".64" intercept="-.035"/>'
            f'<feFuncB type="linear" slope=".7" intercept="-.02"/></feComponentTransfer></filter>')
