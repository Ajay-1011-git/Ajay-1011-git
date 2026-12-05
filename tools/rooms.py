"""The seven rooms. Each is one stretch of wall: a painting under its light, the project told on top
of the painting, then an exploded view. The painting dims, tilts back and separates into three
layers (paint, infrared, and the system's blueprint) before settling back onto the wall."""
import math, random

from lib import *

T = 18.0
END = 10.2                         # project story ends here
DIM_A, EXP_A, EXP_B = 10.2, 10.5, 11.7
SCAN_A, SCAN_B = 11.8, 13.4
COL_A, COL_B, DIM_B = 15.9, 17.1, 17.5
SK, SX, SY = -14, .80, .56          # the tilt: shear, then flatten

WINGS = {
    "putty": dict(ink=INK, mute=GRAPHITE, frame="walnut", dark=False, grain=True),
    "black": dict(ink="#f2f0ea", mute="#9c9a94", frame="walnut", dark=True, grain=True),
    "new": dict(ink=INK, mute="#5f6368", frame="none", dark=False, grain=True),
}


def P_of(x, y, w, h):
    return lambda fx, fy: (x + fx * w, y + fy * h)


# ── blueprint drawing ────────────────────────────────────────────────────
def bp_box(t, x, y, w, h, label, sub=None, size=14):
    out = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{min(h / 2, 10):.1f}" fill="#0b0f05" fill-opacity=".72" stroke="{LIME}" stroke-width="1.7"/>']
    ty = y + h / 2 + (size * .35 if not sub else -2)
    out.append(t.text(x + w / 2, ty, label, size, "sans-m", LIME, "middle"))
    if sub:
        out.append(t.text(x + w / 2, ty + 16, sub, 11.5, "sans", LIME, "middle", extra='fill-opacity=".8"'))
    return "".join(out)


def bp_arrow(x1, y1, x2, y2, dashed=False):
    a = math.atan2(y2 - y1, x2 - x1)
    hx, hy = x2 - 9 * math.cos(a), y2 - 9 * math.sin(a)
    l, r = (hx + 5 * math.cos(a + 1.57), hy + 5 * math.sin(a + 1.57)), (hx + 5 * math.cos(a - 1.57), hy + 5 * math.sin(a - 1.57))
    da = ' stroke-dasharray="4 4"' if dashed else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="{LIME}" stroke-width="1.6"{da}/>'
            f'<path d="M{x2:.1f},{y2:.1f} L{l[0]:.1f},{l[1]:.1f} L{r[0]:.1f},{r[1]:.1f} Z" fill="{LIME}"/>')


def bp_rows(t, P, pw, rows, links=()):
    """rows: list of (fy, [(fx, label, sub), ...]). Arrows join boxes left to right; links join (row, item) pairs downward."""
    o, bw, bh = [], pw * .27, 52
    pos = {}
    for r, (fy, items) in enumerate(rows):
        for i, (fx, n, s) in enumerate(items):
            x, y = P(fx, fy)
            pos[r, i] = (x, y)
            o.append(bp_box(t, x, y, bw, bh, n, s))
            if i:
                px_, _ = pos[r, i - 1]
                o.append(bp_arrow(px_ + bw + 2, y + bh / 2, x - 2, y + bh / 2))
    for (r1, i1), (r2, i2) in links:
        (x1, y1), (x2, y2) = pos[r1, i1], pos[r2, i2]
        o.append(bp_arrow(x1 + bw / 2, y1 + bh, x2 + bw / 2, y2 - 2))
    return "".join(o)


# ── wall text ─────────────────────────────────────────────────────────────
def wall_text(t, x, y, w, info, wing):
    ink, mute = WINGS[wing]["ink"], WINGS[wing]["mute"]
    out = []
    size = 58 if measure(info["title"], 58, "display") <= w else 44
    lines = wrap(info["title"], size, "display", w)
    for i, l in enumerate(lines):
        out.append(t.text(x, y + size * .82 + i * size * .95, l, size, "display", ink))
    yy = y + size * .82 + (len(lines) - 1) * size * .95 + 34
    if info.get("meta"):
        out.append(t.text(x, yy, info["meta"], 15.5, "sans-m", mute)); yy += 22
    s, n = t.para(x, yy, info["medium"], 15.5, "sans", mute, w, 21)
    out.append(s); yy += n * 21 + 22
    s, n = t.para(x, yy + 6, info["body"], 20, "sans", ink, w, 28.5)
    out.append(s); yy += n * 28.5 + 14
    if info.get("fact"):
        nf = len(wrap(info["fact"], 17, "sans-m", w - 18))
        out.append(f'<rect x="{x}" y="{yy}" width="3" height="{nf * 24 + 4}" fill="{LIME if wing != "new" else INK}"/>')
        s, n = t.para(x + 16, yy + 18, info["fact"], 17, "sans-m", ink, w - 18, 24)
        out.append(s); yy += n * 24 + 26
    if info.get("credit"):
        s, n = t.para(x, yy + 8, info["credit"], 15.5, "sans", mute, w, 21)
        out.append(s); yy += n * 21 + 18
    if info.get("link"):
        lw = measure(info["link"], 15.5, "sans-m")
        out.append(t.text(x, yy + 8, info["link"], 15.5, "sans-m", ink))
        out.append(f'<rect x="{x}" y="{yy + 14}" width="{lw * .965:.0f}" height="1.5" fill="{ink}"/>')
        yy += 26
    return "".join(out), yy - y


def track_light(t, cx, py, pw):
    lid = t.uid("tl")
    t.defs.append(f'<linearGradient id="{lid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    on = t.once([(0, "opacity:0"), (100, "opacity:1")], 1.6, .2)
    return (f'<g class="{on}"><path d="M{cx - 10},34 L{cx - pw * .55:.0f},{py + 40} L{cx + pw * .55:.0f},{py + 40} L{cx + 10},34 Z" fill="url(#{lid})" opacity=".42"/></g>'
            f'<rect x="{cx - 2}" y="0" width="4" height="20" fill="#222"/><rect x="{cx - 13}" y="18" width="26" height="18" rx="4" fill="#111"/>'
            f'<ellipse cx="{cx}" cy="36" rx="10" ry="2.5" fill="#fffbe8"/>')


# ── the exploded view ────────────────────────────────────────────────────
def tilt_frames(dy):
    f0 = "transform:translateY(0px) skewX(0deg) scale(1,1)"
    f1 = f"transform:translateY({dy:.0f}px) skewX({SK}deg) scale({SX},{SY})"
    return [(0, f0), (EXP_A, f0), (EXP_B, f1), (COL_A, f1), (COL_B, f0), (T, f0)]


def tilt_point(x, y, cx, cy, dy):
    rx, ry = (x - cx) * SX, (y - cy) * SY
    rx += math.tan(math.radians(SK)) * ry
    return cx + rx, cy + ry + dy


def stack(t, px, py, pw, ph, l0, l1, l2):
    cx, cy = px + pw / 2, py + ph / 2
    lift = ph * .17
    org = f"{cx:.0f}px {cy:.0f}px"
    k0 = t.keyframes(tilt_frames(lift), timing=EASE, origin=org, box="view-box")
    k1 = t.keyframes(tilt_frames(0), timing=EASE, origin=org, box="view-box")
    k2 = t.keyframes(tilt_frames(-lift), timing=EASE, origin=org, box="view-box")
    dim = t.keyframes([(0, "opacity:0"), (DIM_A, "opacity:0"), (EXP_A + .3, "opacity:.62"), (COL_A + .6, "opacity:.62"), (DIM_B, "opacity:0"), (T, "opacity:0")], timing="ease-in-out")
    o1 = t.keyframes([(0, "opacity:0"), (EXP_A + .1, "opacity:0"), (EXP_A + .8, "opacity:.96"), (COL_A + .5, "opacity:.96"), (COL_A + 1.0, "opacity:0"), (T, "opacity:0")], timing="ease-in-out")
    o2 = t.keyframes([(0, "opacity:0;transform:translateY(-14px)"), (SCAN_A + .5, "opacity:0;transform:translateY(-14px)"), (SCAN_B, "opacity:1;transform:none"),
                      (COL_A + .3, "opacity:1;transform:none"), (COL_A + .8, "opacity:0;transform:none"), (T, "opacity:0;transform:translateY(-14px)")], timing=EASE)
    a, b, c = SCAN_A / T, SCAN_B / T, (COL_A + 1.0) / T
    t.defs.append(f'<clipPath id="irc"><rect x="{px}" y="{py}" width="0" height="{ph}"><animate attributeName="width" dur="{T}s" repeatCount="indefinite" calcMode="spline" '
                  f'values="0;0;{pw};{pw};0" keyTimes="0;{a:.4f};{b:.4f};{c:.4f};1" keySplines="0 0 1 1;.45 0 .25 1;0 0 1 1;0 0 1 1"/></rect></clipPath>')
    scan = (f'<rect x="{px - 2}" y="{py}" width="4" height="{ph}" fill="{LIME}" filter="url(#scanglow)">'
            f'<animate attributeName="x" dur="{T}s" repeatCount="indefinite" calcMode="spline" values="{px - 2};{px - 2};{px + pw - 2};{px + pw - 2}" '
            f'keyTimes="0;{a:.4f};{b:.4f};1" keySplines="0 0 1 1;.45 0 .25 1;0 0 1 1"/></rect>')
    t.defs.append('<filter id="scanglow" x="-400%" y="0" width="900%" height="100%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    scan_vis = t.window(SCAN_A, SCAN_B + .3, .2, 0)
    t.defs.append(ir_filter("ir"))
    sh = t.window(EXP_A + .2, COL_A + .8, .8, 0)
    t.defs.append('<radialGradient id="stackshadow"><stop offset="0" stop-color="#000" stop-opacity=".38"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')
    shadow = f'<g class="{sh}"><ellipse cx="{cx:.0f}" cy="{cy + ph * SY / 2 + lift + 26:.0f}" rx="{pw * .62:.0f}" ry="{ph * .10:.0f}" fill="url(#stackshadow)"/></g>'
    corners = [(px, py), (px + pw, py), (px + pw, py + ph), (px, py + ph)]
    guides = "".join(f'<line x1="{tilt_point(x, y, cx, cy, lift)[0]:.1f}" y1="{tilt_point(x, y, cx, cy, lift)[1]:.1f}" '
                     f'x2="{tilt_point(x, y, cx, cy, -lift)[0]:.1f}" y2="{tilt_point(x, y, cx, cy, -lift)[1]:.1f}" stroke="{LIME}" stroke-opacity=".55" stroke-dasharray="3 4"/>' for x, y in corners)
    gv = t.window(EXP_B - .1, COL_A + .1, .4, 0)
    tagv = t.window(SCAN_A + .4, COL_A, .4, 6)
    tag = pill(t, px + pw / 2, py + ph + 14, "Infrared: the system under the paint", pip=LIME, size=13, anchor="middle")
    return (shadow +
            f'<g class="{k0}">{l0}<rect class="{dim}" x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#000"/></g>' +
            f'<g class="{k1}"><g class="{o1}"><g clip-path="url(#irc)">{l1}</g><g class="{scan_vis}">{scan}</g>'
            f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="none" stroke="{LIME}" stroke-opacity=".7" stroke-width="1.5"/></g></g>' +
            f'<g class="{gv}">{guides}</g>' +
            f'<g class="{k2}"><g class="{o2}">{l2}</g></g>' +
            f'<g class="{tagv}">{tag}</g>')


def sheen(t, px, py, pw, ph):
    """A slow highlight that crosses the varnish once per loop."""
    t.defs.append('<linearGradient id="sheen" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    k = t.keyframes([(0, f"transform:translateX({-pw * .6:.0f}px) skewX(-20deg)"), (.4, f"transform:translateX({-pw * .6:.0f}px) skewX(-20deg)"),
                     (2.0, f"transform:translateX({pw * 1.2:.0f}px) skewX(-20deg)"), (T, f"transform:translateX({pw * 1.2:.0f}px) skewX(-20deg)")], timing="ease-in-out")
    return f'<g class="{k}"><rect x="{px}" y="{py - 20}" width="{pw * .35:.0f}" height="{ph + 40}" fill="url(#sheen)"/></g>'


def build_room(cfg):
    wing = cfg["wing"]; S = WINGS[wing]
    pw = cfg["pw"]
    uri, (iw, ih) = jpeg(cfg["src"], cfg.get("px_w", 1000), cfg.get("crop"), cfg.get("q", 70))
    ph = round(pw * ih / iw)
    side = cfg["side"]
    top = 214
    px = 96 if side == "left" else W - 96 - pw
    py = top
    text_x = px + pw + 76 if side == "left" else 96
    text_w = W - text_x - 96 if side == "left" else px - 76 - 96
    extra = cfg.get("extra_w", 0)
    if extra and side == "left":
        text_x += extra; text_w -= extra
    t = Tile(cfg["name"], 100, loop=T)
    ws, wh = wall_text(t, text_x, top + 6, text_w, cfg["info"], wing)
    plaque_h = 0 if S["frame"] == "none" else 70
    H = int(max(py + ph + 46 + plaque_h, top + wh) + 70)
    t.h = H
    t.defs.append(f'<image id="P" width="{pw}" height="{ph}" href="{uri}" xlink:href="{uri}" preserveAspectRatio="none"/>')
    t.defs.append(f'<clipPath id="pclip"><rect x="{px}" y="{py}" width="{pw}" height="{ph}"/></clipPath>')
    if cfg.get("defs"):
        t.defs.append(cfg["defs"](t, pw, ph))
    P = P_of(px, py, pw, ph)

    t.add(page_wall(t, H, grain=S["grain"]))
    t.add(route_line(t, 0, H, stations=[(82, cfg["room"])]))
    t.add(room_plate(t, 96, 52, cfg["room"], cfg["gallery"], S["dark"]))
    t.add(mini_plan(t, W - 96 - 115, 48, cfg["here"], scale=1.15, dark=S["dark"]))
    if wing == "new":
        t.add(track_light(t, px + pw / 2, py, pw))
        cap = cfg["caption"]
        t.add(t.text(px, py + ph + 34, cap[0], 14, "sans-m", INK) + t.text(px, py + ph + 54, cap[1], 14, "sans", "#5f6368"))
    else:
        t.add(picture_light(t, px + pw / 2, py - 18, pw, dark=S["dark"], cone_h=ph * .9))
        s, _ = brass_plaque(t, px + pw / 2, py + ph + 40, cfg["plaque"])
        t.add(s)
    reveal = t.once([(0, "opacity:0;transform:scale(.97)"), (100, "opacity:1;transform:none")], 1.6, .3)
    l0 = (frame(px, py, pw, ph, S["frame"]) + f'<g class="{reveal}"><g transform="translate({px},{py})"><use href="#P"/></g></g>'
          + f'<g clip-path="url(#pclip)">{sheen(t, px, py, pw, ph)}{cfg["overlay"](t, px, py, pw, ph, P)}</g>')
    l1 = f'<g transform="translate({px},{py})" filter="url(#ir)"><use href="#P"/></g>'
    l2 = cfg["blueprint"](t, px, py, pw, ph, P)
    t.add(stack(t, px, py, pw, ph, l0, l1, l2))
    if cfg.get("after"):
        t.add(cfg["after"](t, px, py, pw, ph, P, H))
    t.add(ws)
    return t.save(cfg["alt"])


# ── shared motion pieces ─────────────────────────────────────────────────
def drop_in(t, x, y, at, hold_to, body, z=2.4, shadow_rx=18):
    """Something falls from above the canvas toward it, with a shadow that tightens as it lands."""
    k = t.keyframes([(0, f"opacity:0;transform:translateY(-60px) scale({z})"), (at, f"opacity:0;transform:translateY(-60px) scale({z})"),
                     (at + .1, f"opacity:1;transform:translateY(-60px) scale({z})"), (at + .55, "opacity:1;transform:translateY(4px) scale(.96)"),
                     (at + .7, "opacity:1;transform:translateY(0px) scale(1)"), (hold_to, "opacity:1;transform:translateY(0px) scale(1)"),
                     (hold_to + .3, "opacity:0;transform:translateY(0px) scale(1)"), (T, f"opacity:0;transform:translateY(-60px) scale({z})")], timing=EASE)
    s = t.keyframes([(0, "opacity:0;transform:scale(2.2)"), (at, "opacity:0;transform:scale(2.2)"), (at + .55, "opacity:.45;transform:scale(1)"),
                     (hold_to, "opacity:.45;transform:scale(1)"), (hold_to + .3, "opacity:0;transform:scale(1)"), (T, "opacity:0;transform:scale(2.2)")], timing=EASE)
    ring = t.keyframes([(0, "opacity:0;transform:scale(.3)"), (at + .5, "opacity:0;transform:scale(.3)"), (at + .55, "opacity:.9;transform:scale(.3)"),
                        (at + 1.4, "opacity:0;transform:scale(2.6)"), (T, "opacity:0;transform:scale(2.6)")], timing="ease-out")
    return (f'<g transform="translate({x:.1f},{y:.1f})"><ellipse class="{s}" cx="0" cy="6" rx="{shadow_rx}" ry="{shadow_rx * .32:.1f}" fill="#000"/>'
            f'<ellipse class="{ring}" cx="0" cy="6" rx="{shadow_rx * 1.2:.0f}" ry="{shadow_rx * .4:.1f}" fill="none" stroke="{LIME}" stroke-width="2"/>'
            f'<g class="{k}">{body}</g></g>')


def flip_in(t, at, out, origin="50% 50%"):
    """A panel that swings in around its vertical axis (a 3D turn drawn with an affine squeeze)."""
    a = "translateY(16px) skewY(-12deg) scaleX(.05)"
    b = "translateY(0px) skewY(0deg) scaleX(1)"
    return t.keyframes([(0, f"opacity:0;transform:{a}"), (at, f"opacity:0;transform:{a}"), (at + .1, f"opacity:1;transform:{a}"), (at + .8, f"opacity:1;transform:{b}"),
                        (out, f"opacity:1;transform:{b}"), (out + .35, f"opacity:0;transform:{b}"), (T, f"opacity:0;transform:{a}")], timing=EASE, origin=origin)


# ═════════════════════════════ Room 1 · KAAVAL ═════════════════════════════
KEY = ('<g stroke="#000" stroke-width="1.2"><circle cx="-12" cy="0" r="9" fill="{c}"/><circle cx="-12" cy="0" r="3.5" fill="#000"/>'
       '<rect x="-4" y="-3" width="26" height="6" rx="2" fill="{c}"/><rect x="14" y="3" width="4" height="7" fill="{c}"/><rect x="7" y="3" width="4" height="5" fill="{c}"/></g>')


def kaaval_overlay(t, px, py, pw, ph, P):
    out = []
    hx, hy = P(.775, .80)
    out.append(annotate(t, hx, hy, *P(.08, .935), "Every request signed with the session key", .8, 4.0))
    seal = (f'<circle r="15" fill="{LIME}"/><circle r="10" fill="none" stroke="#000" stroke-opacity=".6" stroke-width="1.4"/>'
            f'<path d="M-4,0 l3,3 l6,-7" stroke="#000" stroke-width="2" fill="none"/>')
    out.append(drop_in(t, *P(.80, .785), 1.3, 4.0, seal, z=2.6))
    kx, ky = P(.86, .29)
    turn = t.keyframes([(0, "transform:scaleX(1)"), (.8, "transform:scaleX(.12)"), (1.6, "transform:scaleX(-1)"), (2.4, "transform:scaleX(.12)"), (3.2, "transform:scaleX(1)")], dur=3.2, timing="ease-in-out")
    bob = t.keyframes([(0, "transform:translateY(0px)"), (1.6, "transform:translateY(-7px)"), (3.2, "transform:translateY(0px)")], dur=3.2, timing="ease-in-out")
    kv = t.window(4.2, 7.3, .5, 0, scale=.4)
    t.defs.append('<filter id="keyglow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    out.append(f'<g class="{kv}"><g transform="translate({kx:.1f},{ky:.1f})"><ellipse cx="0" cy="30" rx="22" ry="5" fill="#000" fill-opacity=".35"/>'
               f'<g class="{bob}"><g class="{turn}"><g filter="url(#keyglow)">{KEY.format(c=LIME)}</g></g></g></g></g>')
    out.append(annotate(t, *P(.875, .395), *P(.30, .275), "Its key can never leave the browser", 4.4, 7.3))
    gx, gy = P(.58, .655)
    swing = flip_in(t, 7.2, 9.0)
    letter = (f'<rect x="-46" y="-30" width="92" height="60" rx="3" fill="#f3ead6" fill-opacity=".22" stroke="#f0a070" stroke-width="2" stroke-dasharray="5 4" {lift_filter(t)}/>'
              f'<path d="M-46,-30 L0,4 L46,-30" stroke="#f0a070" stroke-width="1.6" fill="none" stroke-dasharray="5 4"/>')
    out.append(f'<g transform="translate({gx:.1f},{gy:.1f})"><g class="{swing}">{letter}</g></g>')
    xm = t.window(8.0, 9.1, .2, 0, scale=1.8)
    out.append(f'<g class="{xm}"><g transform="translate({gx:.1f},{gy:.1f})"><circle r="17" fill="#000" fill-opacity=".75"/>'
               f'<path d="M-6,-6 L6,6 M6,-6 L-6,6" stroke="#f0a070" stroke-width="2.6" stroke-linecap="round"/></g></g>')
    rnd = random.Random(4)
    for i in range(22):
        dx, dy = rnd.uniform(-44, 44), rnd.uniform(-28, 28)
        ash = t.keyframes([(0, "opacity:0;transform:translate(0px,0px) scale(1)"), (9.0, "opacity:0;transform:translate(0px,0px) scale(1)"), (9.05, "opacity:.95;transform:translate(0px,0px) scale(1)"),
                           (10.1, f"opacity:0;transform:translate({dx * 2.6:.0f}px,{dy * 2.6 - 30:.0f}px) scale({rnd.uniform(2, 3.4):.1f})"), (T, "opacity:0;transform:translate(0px,0px) scale(1)")],
                          timing="cubic-bezier(.1,.6,.3,1)")
        out.append(f'<rect class="{ash}" x="{gx + dx:.1f}" y="{gy + dy:.1f}" width="{rnd.uniform(2, 5):.1f}" height="{rnd.uniform(2, 5):.1f}" fill="{rnd.choice(["#d9c7a4", "#f0a070", "#f3ead6"])}"/>')
    k = t.window(7.9, 10.2, .4, 6, scale=1.15)
    out.append(f'<g class="{k}">' + pill(t, *P(.08, .515), "Stolen cookie, no key: refused", pip="#f0a070") + "</g>")
    return "".join(out)


def kaaval_bp(t, px, py, pw, ph, P):
    o = []
    bw, bh = pw * .40, 48
    b1 = P(.06, .07); b2 = P(.54, .07)
    o.append(bp_box(t, *b1, bw, bh, "Browser SDK", "WebAuthn, Web Crypto"))
    o.append(bp_box(t, *b2, bw, bh, "Session key pair", "P-256, non-exportable"))
    o.append(bp_arrow(b2[0], b2[1] + bh / 2, b1[0] + bw + 2, b1[1] + bh / 2))
    g = P(.25, .33)
    o.append(bp_box(t, *g, pw * .5, 58, "Gateway", "nonce, sequence, freshness, signature"))
    o.append(bp_arrow(b1[0] + bw / 2, b1[1] + bh, b1[0] + bw / 2, g[1] - 2))
    a = P(.06, .60); r = P(.56, .60)
    o.append(bp_box(t, *a, pw * .36, 46, "Your app"))
    o.append(bp_box(t, *r, pw * .38, 46, "Refused and logged"))
    o.append(bp_arrow(g[0] + pw * .12, g[1] + 58, a[0] + pw * .18, a[1] - 2))
    o.append(bp_arrow(g[0] + pw * .38, g[1] + 58, r[0] + pw * .19, r[1] - 2, dashed=True))
    rd = P(.06, .80); db = P(.56, .80)
    o.append(bp_box(t, *rd, pw * .36, 46, "Radar and Guardian"))
    o.append(bp_box(t, *db, pw * .38, 46, "Chronicle dashboard"))
    o.append(bp_arrow(r[0] + pw * .19, r[1] + 46, db[0] + pw * .19, db[1] - 2))
    o.append(bp_arrow(r[0] + 10, r[1] + 46, rd[0] + pw * .30, rd[1] - 2, dashed=True))
    return "".join(o)


# ═════════════════════════════ Room 2 · CodeJury ═══════════════════════════
def codejury_overlay(t, px, py, pw, ph, P):
    out = []
    cx, cy = P(.03, .74)
    cw, ch = pw * .60, 100
    swing = flip_in(t, .7, END - .2, origin="0% 50%")
    shake = t.keyframes([(0, "transform:translate(0px,0px)"), (9.05, "transform:translate(0px,0px)"), (9.12, "transform:translate(-5px,2px)"), (9.2, "transform:translate(4px,-2px)"),
                         (9.28, "transform:translate(-2px,1px)"), (9.36, "transform:translate(0px,0px)"), (T, "transform:translate(0px,0px)")], timing="linear")
    body = [f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cw:.1f}" height="{ch}" rx="12" fill="#000" fill-opacity=".86" {lift_filter(t)}/>',
            t.text(cx + 16, cy + 24, "jury/case_0412.py", 12, "sans-m", "#9c9a94"),
            t.text(cx + 16, cy + 50, "def mean(xs):", 14, "type", "#f2f0ea")]
    bug, fix = t.window(.9, 8.6, .3, 0), t.window(8.6, END, .3, 0, scale=1.08)
    body.append(f'<g class="{bug}">' + t.text(cx + 16, cy + 74, "    return sum(xs) / len(xs)", 14, "type", "#f2f0ea") + "</g>")
    hl = t.window(3.8, 8.6, .3, 0)
    body.append(f'<g class="{hl}"><rect x="{cx + 16 + measure("    return sum(xs) / ", 14, "type"):.1f}" y="{cy + 78}" width="{measure("len(xs)", 14, "type"):.1f}" height="2" fill="#f0a070"/>'
                + t.text(cx + cw - 14, cy + 74, "n = 0", 12, "sans-m", "#f0a070", "end") + "</g>")
    body.append(f'<g class="{fix}">' + t.text(cx + 16, cy + 74, "    return sum(xs) / len(xs) if xs else 0.0", 14, "type", LIME) + "</g>")
    out.append(f'<g class="{swing}"><g class="{shake}">{"".join(body)}</g></g>')
    out.append(annotate(t, *P(.415, .505), *P(.05, .10), "Fixer: here is a patch", 1.2, 4.4))
    out.append(annotate(t, *P(.795, .43), *P(.97, .10), "Critic: it breaks on an empty list", 3.7, 7.0, side="end"))
    out.append(annotate(t, *P(.295, .355), *P(.05, .215), "Judge: revise it, then run the sandbox", 6.2, 9.4))
    sx, sy = cx + cw - 64, cy - 4
    slam = t.keyframes([(0, "opacity:0;transform:rotate(-9deg) scale(2.6)"), (8.7, "opacity:0;transform:rotate(-9deg) scale(2.6)"), (8.75, "opacity:1;transform:rotate(-9deg) scale(2.6)"),
                        (9.05, "opacity:1;transform:rotate(-9deg) scale(1)"), (END - .1, "opacity:1;transform:rotate(-9deg) scale(1)"), (END + .2, "opacity:0;transform:rotate(-9deg) scale(1)"),
                        (T, "opacity:0;transform:rotate(-9deg) scale(2.6)")], timing="cubic-bezier(.6,0,.9,.6)")
    ring = t.keyframes([(0, "opacity:0;transform:scale(.6)"), (9.05, "opacity:.9;transform:scale(.6)"), (9.9, "opacity:0;transform:scale(1.9)"), (T, "opacity:0;transform:scale(1.9)")], timing="ease-out")
    sw = measure("Passed sandbox", 14, "sans-m") + 26
    out.append(f'<g transform="translate({sx:.1f},{sy:.1f})"><rect class="{ring}" x="{-sw / 2:.1f}" y="-17" width="{sw:.1f}" height="34" rx="17" fill="none" stroke="{LIME}" stroke-width="2"/>'
               f'<g class="{slam}"><rect x="{-sw / 2:.1f}" y="-17" width="{sw:.1f}" height="34" rx="17" fill="{LIME}" {lift_filter(t)}/>'
               + t.text(0, 5, "Passed sandbox", 14, "sans-m", INK, "middle") + "</g></g>")
    return "".join(out)


def codejury_bp(t, px, py, pw, ph, P):
    o = []
    names = [("Fixer A", "trained"), ("Critic", "attacks the patch"), ("Judge", "28 of 28 held out")]
    bw, bh = pw * .25, 50
    xs = [.05, .375, .70]
    for (n, s), fx in zip(names, xs):
        o.append(bp_box(t, *P(fx, .12), bw, bh, n, s))
    for a, b in zip(xs, xs[1:]):
        x1, y1 = P(a, .12); x2, _ = P(b, .12)
        o.append(bp_arrow(x1 + bw + 2, y1 + bh / 2, x2 - 2, y1 + bh / 2))
    sb = P(.38, .46)
    o.append(bp_box(t, *sb, pw * .30, 54, "Sandbox", "isolated ARM64"))
    jx, jy = P(.70, .12)
    o.append(bp_arrow(jx + bw / 2, jy + bh, sb[0] + pw * .27, sb[1] - 2))
    ev = P(.05, .74); ui = P(.62, .74)
    o.append(bp_box(t, *ev, pw * .30, 50, "Evidence store", "SQLite"))
    o.append(bp_box(t, *ui, pw * .32, 50, "Browser interface"))
    o.append(bp_arrow(sb[0] + 20, sb[1] + 54, ev[0] + pw * .2, ev[1] - 2))
    o.append(bp_arrow(ev[0] + pw * .30 + 2, ev[1] + 25, ui[0] - 2, ui[1] + 25))
    return "".join(o)


# ═════════════════════════════ Room 3 · Setu ═══════════════════════════════
def det_box(x, y, w, h, color):
    c = 12
    p = f'M{x:.1f},{y + c:.1f} v{-c} h{c} M{x + w - c:.1f},{y:.1f} h{c} v{c} M{x + w:.1f},{y + h - c:.1f} v{c} h{-c} M{x + c:.1f},{y + h:.1f} h{-c} v{-c}'
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{color}" fill-opacity=".10"/>'
            f'<path d="{p}" stroke="{color}" stroke-width="2.6" fill="none" stroke-linecap="round"/>')


def subtitle(t, cx, y, s, cls):
    w = measure(s, 17, "sans-m") + 40
    return (f'<g class="{cls}"><rect x="{cx - w / 2:.1f}" y="{y - 21}" width="{w:.1f}" height="38" rx="10" fill="#000" fill-opacity=".78" {lift_filter(t)}/>'
            + t.text(cx, y + 4, s, 17, "sans-m", "#ffffff", "middle") + "</g>")


def hand_read(t, box, pts, color, start, end, label, pip, label_at, sub_at, sub_text):
    out = []
    bx, by, bw, bh = box
    lock = t.keyframes([(0, "opacity:0;transform:scale(1.8)"), (start, "opacity:0;transform:scale(1.8)"), (start + .45, "opacity:1;transform:scale(1)"),
                        (end - .3, "opacity:1;transform:scale(1)"), (end, "opacity:0;transform:scale(1)"), (T, "opacity:0;transform:scale(1.8)")], timing=EASE)
    out.append(f'<g class="{lock}">{det_box(bx, by, bw, bh, color)}</g>')
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<g class="{t.window(start + .4, end, .3, 0)}"><path d="{d}" stroke="{color}" stroke-width="1.3" fill="none" stroke-opacity=".85"/></g>')
    for i, (x, y) in enumerate(pts):
        k = t.window(start + .3 + i * .12, end, .25, 0, scale=2.2)
        out.append(f'<circle class="{k}" cx="{x:.1f}" cy="{y:.1f}" r="{3.4 - i * .3:.1f}" fill="{color}"/>')
    k = t.window(start + .7, end, .5, 6, scale=1.18)
    out.append(f'<g class="{k}">' + pill(t, *label_at, label, pip=pip) + "</g>")
    out.append(subtitle(t, *sub_at, sub_text, t.window(start + 1.3, end + .1, .45, 14)))
    return "".join(out)


def setu_overlay(t, px, py, pw, ph, P):
    out = []
    t.defs.append('<linearGradient id="shaft" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6dc" stop-opacity=".28"/><stop offset="1" stop-color="#fff6dc" stop-opacity="0"/></linearGradient>')
    for off, wid, dur in [(0, .10, 7), (.12, .06, 9), (.22, .08, 11)]:
        a1, a2 = P(1.02, .22 + off), P(1.02, .22 + off + wid)
        b1, b2 = P(.38, .46 + off), P(.38, .46 + off + wid * 1.8)
        drift = t.keyframes([(0, "opacity:.5;transform:translate(0px,0px)"), (dur / 2, "opacity:1;transform:translate(-14px,6px)"), (dur, "opacity:.5;transform:translate(0px,0px)")], dur=dur, timing="ease-in-out")
        out.append(f'<polygon class="{drift}" points="{a1[0]:.0f},{a1[1]:.0f} {a2[0]:.0f},{a2[1]:.0f} {b2[0]:.0f},{b2[1]:.0f} {b1[0]:.0f},{b1[1]:.0f}" fill="url(#shaft)"/>')
    rnd = random.Random(8)
    for i in range(18):
        x, y = P(rnd.uniform(.45, .98), rnd.uniform(.28, .55))
        mote = t.keyframes([(0, "opacity:0;transform:translate(0px,0px)"), (2, "opacity:.8"), (5, f"opacity:0;transform:translate({rnd.uniform(-30, -10):.0f}px,{rnd.uniform(4, 16):.0f}px)")],
                           dur=5, timing="linear", extra_css=f"animation-delay:-{rnd.uniform(0, 5):.1f}s")
        out.append(f'<circle class="{mote}" cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.8, 1.8):.1f}" fill="#fff4d6"/>')
    out.append(hand_read(t, (*P(.615, .385), pw * .095, ph * .075), [P(.70, .435), P(.682, .425), P(.664, .418), P(.647, .412), P(.63, .408)],
                         LIME, .8, 4.8, "Sign read: you", LIME, P(.60, .29), P(.5, .905), "“You.”"))
    out.append(hand_read(t, (*P(.29, .49), pw * .09, ph * .085), [P(.345, .565), P(.33, .55), P(.318, .538), P(.31, .525)],
                         "#f0a070", 5.0, 9.9, "Not sure, so it asks instead of guessing", "#f0a070", P(.03, .40), P(.5, .905), "Did you mean “me”?"))
    return "".join(out)


def setu_bp(t, px, py, pw, ph, P):
    return bp_rows(t, P, pw, [(.08, [(.04, "Webcam", None), (.365, "Hand landmarks", None), (.69, "Classifier", "40 signs, 510k params")]),
                              (.35, [(.365, "Decide", "translate, clarify, refuse")]),
                              (.55, [(.365, "Spoken English", None)]),
                              (.80, [(.04, "Speech", None), (.365, "ISL gloss", None), (.69, "3D avatar", "into the call via OBS")])],
                   links=[((0, 2), (1, 0)), ((1, 0), (2, 0))])


# ═════════════════════════════ Room 4 · Flood ══════════════════════════════
WATER_TOP = .61
VP = (.455, .405)


def flood_defs(t, pw, ph):
    return ('<filter id="ripple" x="0" y="0" width="100%" height="100%">'
            '<feTurbulence type="fractalNoise" baseFrequency=".008 .06" numOctaves="2" seed="7" result="n">'
            '<animate attributeName="baseFrequency" dur="6s" repeatCount="indefinite" values=".008 .06;.010 .075;.008 .06"/></feTurbulence>'
            '<feDisplacementMap in="SourceGraphic" in2="n" scale="16" xChannelSelector="R" yChannelSelector="G"/></filter>'
            '<linearGradient id="waterbody" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#77705a" stop-opacity=".62"/>'
            '<stop offset=".45" stop-color="#4f4b3b" stop-opacity=".78"/><stop offset="1" stop-color="#2f2c22" stop-opacity=".9"/></linearGradient>')


def flood_overlay(t, px, py, pw, ph, P):
    out = []
    rnd = random.Random(11)
    vx, vy = P(*VP)
    mesh = []
    for j in range(16):
        fy = VP[1] + (1.0 - VP[1]) / (1 + j * .5)
        if fy >= .43:
            mesh.append(f'M{px:.0f},{py + fy * ph:.1f} H{px + pw:.0f}')
    for i in range(-10, 21):
        x2, y2 = P(-1.2 + i * .14, 1.02)
        mesh.append(f'M{x2:.1f},{y2:.1f} L{x2 + (vx - x2) * .9:.1f},{y2 + (vy - y2) * .9:.1f}')
    t.defs.append(f'<clipPath id="ground"><rect x="{px}" y="{py + ph * .42:.1f}" width="{pw}" height="{ph * .6:.1f}"/></clipPath>')
    mv = t.keyframes([(0, "opacity:0;transform:scaleY(.2)"), (1.2, "opacity:0;transform:scaleY(.2)"), (2.4, "opacity:.75;transform:scaleY(1)"),
                      (END, "opacity:.75;transform:scaleY(1)"), (END + .4, "opacity:0;transform:scaleY(1)"), (T, "opacity:0;transform:scaleY(.2)")],
                     timing=EASE, origin=f"{vx:.0f}px {vy:.0f}px", box="view-box")
    out.append(f'<g clip-path="url(#ground)"><g class="{mv}"><path d="{" ".join(mesh)}" stroke="{LIME}" stroke-width=".9" fill="none"/></g></g>')
    for j in range(2, 14, 2):
        fy = VP[1] + (1.0 - VP[1]) / (1 + j * .5)
        for i in range(-6, 16, 2):
            bx = -1.2 + i * .14 + 1.2
            fx = VP[0] + (bx - VP[0]) * (fy - VP[1]) / (1.02 - VP[1])
            if 0 <= fx <= 1 and fy > .44:
                x, y = P(fx, fy)
                r = 1.2 + 3.4 * (fy - VP[1]) / (1 - VP[1])
                k = t.window(3.6 + (14 - j) * .32, END, .4, 0, scale=.2)
                out.append(f'<circle class="{k}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#9fd8ff"/>')
    wt = py + WATER_TOP * ph
    low = f"transform:translateY({ph * .40:.0f}px)"
    rise = t.keyframes([(0, low), (3.4, low), (9.8, "transform:translateY(0px)"), (COL_A + .6, "transform:translateY(0px)"), (DIM_B, low), (T, low)], timing="cubic-bezier(.35,.1,.25,1)")
    t.defs.append(f'<clipPath id="waterclip"><rect x="{px}" y="{wt:.1f}" width="{pw}" height="{ph * .8:.0f}"/></clipPath>')
    reflection = f'<g clip-path="url(#waterclip)" opacity=".32"><g filter="url(#ripple)"><use href="#P" transform="translate({px},{2 * wt - py:.1f}) scale(1,-1)"/></g></g>'
    waves = "M" + " ".join(f"{px + i * 20:.0f},{wt + 2 * math.sin(i):.1f}" for i in range(0, int(pw / 20) + 3))
    wv = t.keyframes([(0, "transform:translateX(0px)"), (2.4, "transform:translateX(-40px)")], dur=2.4, timing="linear")
    ripples = []
    for i in range(16):
        fx, fy = rnd.uniform(.03, .97), rnd.uniform(WATER_TOP + .03, .97)
        x, y = P(fx, fy)
        sc = .5 + 1.4 * (fy - WATER_TOP) / (1 - WATER_TOP)
        rp = t.keyframes([(0, "opacity:.8;transform:scale(.2)"), (1.3, "opacity:0;transform:scale(1)"), (1.6, "opacity:0;transform:scale(1)")],
                         dur=1.6, timing="ease-out", extra_css=f"animation-delay:-{rnd.uniform(0, 1.6):.2f}s")
        ripples.append(f'<ellipse class="{rp}" cx="{x:.1f}" cy="{y:.1f}" rx="{14 * sc:.1f}" ry="{3.4 * sc:.1f}" fill="none" stroke="#dff2ff" stroke-width="1.1"/>')
    out.append(f'<g class="{rise}">{reflection}<rect x="{px}" y="{wt:.1f}" width="{pw}" height="{ph * .8:.0f}" fill="url(#waterbody)"/>'
               f'<g clip-path="url(#waterclip)">{"".join(ripples)}</g>'
               f'<g class="{wv}"><path d="{waves}" stroke="#e8f6ff" stroke-width="1.6" fill="none" stroke-opacity=".85"/></g>'
               f'<rect x="{px}" y="{wt - 1:.1f}" width="{pw}" height="5" fill="#ffffff" fill-opacity=".12"/></g>')
    for i in range(70):
        x, y = P(rnd.uniform(-.05, 1.0), rnd.uniform(-.1, .9))
        ln = rnd.uniform(10, 20)
        fall = t.keyframes([(0, "transform:translate(0px,0px);opacity:0"), (.08, "opacity:.55"), (.7, "opacity:.55"), (.8, "transform:translate(-22px,110px);opacity:0")],
                           dur=.8, timing="linear", extra_css=f"animation-delay:-{rnd.uniform(0, .8):.2f}s")
        out.append(f'<line class="{fall}" x1="{x:.1f}" y1="{y:.1f}" x2="{x - ln * .2:.1f}" y2="{y + ln:.1f}" stroke="#eef6ff" stroke-width="1"/>')
    x0, yb = P(.05, .075); x1, _ = P(.60, .075)
    tl = t.window(3.0, END, .4, 0)
    ticks = "".join(f'<line x1="{x0 + (x1 - x0) * f:.1f}" y1="{yb - 5}" x2="{x0 + (x1 - x0) * f:.1f}" y2="{yb + 5}" stroke="#fff" stroke-width="1.2"/>'
                    + t.text(x0 + (x1 - x0) * f, yb + 19, lab, 11.5, "sans-m", "#fff", "middle") for f, lab in [(0, "Now"), (1 / 3, "24 h"), (2 / 3, "48 h"), (1, "72 h")])
    head = t.keyframes([(0, "transform:translateX(0px)"), (3.4, "transform:translateX(0px)"), (9.8, f"transform:translateX({x1 - x0:.0f}px)"), (T, f"transform:translateX({x1 - x0:.0f}px)")], timing="linear")
    out.append(f'<g class="{tl}"><rect x="{x0 - 16:.1f}" y="{yb - 16:.1f}" width="{x1 - x0 + 32:.1f}" height="44" rx="12" fill="#000" fill-opacity=".5" {lift_filter(t)}/>'
               f'<line x1="{x0:.1f}" y1="{yb}" x2="{x1:.1f}" y2="{yb}" stroke="#fff" stroke-opacity=".6"/>{ticks}'
               f'<g class="{head}"><circle cx="{x0:.1f}" cy="{yb}" r="6" fill="{LIME}"/></g></g>')
    gx, gy0 = P(.475, .52); _, gy1 = P(.475, .95)
    fill = t.keyframes([(0, "transform:scaleY(0)"), (3.4, "transform:scaleY(0)"), (9.8, "transform:scaleY(.86)"), (END, "transform:scaleY(.86)"), (END + .4, "transform:scaleY(0)"), (T, "transform:scaleY(0)")],
                       timing="cubic-bezier(.35,.1,.25,1)", origin="50% 100%")
    gv = t.window(3.0, END, .4, 0)
    out.append(f'<g class="{gv}"><rect x="{gx - 8:.1f}" y="{gy0:.1f}" width="16" height="{gy1 - gy0:.1f}" rx="8" fill="#000" fill-opacity=".55" stroke="#fff" stroke-opacity=".7" {lift_filter(t)}/>'
               f'<rect class="{fill}" x="{gx - 5:.1f}" y="{gy0 + 3:.1f}" width="10" height="{gy1 - gy0 - 6:.1f}" rx="5" fill="#9fd8ff"/>'
               + t.text(gx, gy0 - 10, "depth", 11.5, "sans-m", "#fff", "middle") + "</g>")
    out.append(annotate(t, *P(.30, .16), *P(.97, .20), "31-member GEFS ensemble, 72 hours out", .8, 3.6, side="end"))
    out.append(annotate(t, *P(.22, .60), *P(.03, .30), "Terrain mesh: 7,458 nodes, 14,737 edges", 2.4, 5.6))
    out.append(annotate(t, *P(.30, .80), *P(.97, .30), "A shallow-water GNN steps the flood forward", 5.4, 8.4, side="end"))
    nx, ny = P(.5, .19)
    nw = 330
    drop = t.keyframes([(0, "opacity:0;transform:translateY(-40px) scale(.92)"), (8.4, "opacity:0;transform:translateY(-40px) scale(.92)"),
                        (9.0, "opacity:1;transform:translateY(0px) scale(1)"), (END, "opacity:1;transform:translateY(0px) scale(1)"),
                        (END + .35, "opacity:0;transform:translateY(-12px) scale(1)"), (T, "opacity:0;transform:translateY(-40px) scale(.92)")], timing=EASE)
    out.append(f'<g class="{drop}"><rect x="{nx - nw / 2:.0f}" y="{ny - 30:.0f}" width="{nw}" height="62" rx="16" fill="{CHALK}" fill-opacity=".96" {lift_filter(t)}/>'
               f'<rect x="{nx - nw / 2 + 14:.0f}" y="{ny - 16:.0f}" width="34" height="34" rx="9" fill="{LIME}"/>'
               f'<path d="M{nx - nw / 2 + 31:.0f},{ny - 9:.0f} q-9,12 0,20 q9,-8 0,-20 z" fill="{INK}"/>'
               + t.text(nx - nw / 2 + 60, ny - 4, "Flood warning issued", 15, "sans-m", INK)
               + t.text(nx - nw / 2 + 60, ny + 16, "CAP 1.2, in six Indian languages", 13, "sans", GRAPHITE) + "</g>")
    return "".join(out)


def flood_bp(t, px, py, pw, ph, P):
    o, bw = [], pw * .40
    nodes = [(.05, .07, "Stage 1A: GEFS ensemble", "31 members, 72 hours"), (.55, .07, "Stage 1B: downscale", "CartoDEM terrain, ESP32 sensors"),
             (.30, .36, "Stage 2: shallow-water GNN", "solver as training data and fallback"),
             (.05, .65, "Stage 3: risk", "hazard x exposure x vulnerability"), (.55, .65, "Stage 4: 3D scene and alert", "CAP 1.2, six languages")]
    for fx, fy, n, s in nodes:
        o.append(bp_box(t, *P(fx, fy), bw, 54, n, s))
    a, b, c, d, e = (P(fx, fy) for fx, fy, *_ in nodes)
    o.append(bp_arrow(a[0] + bw + 2, a[1] + 27, b[0] - 2, b[1] + 27))
    o.append(bp_arrow(b[0] + bw * .4, b[1] + 54, c[0] + bw * .8, c[1] - 2))
    o.append(bp_arrow(c[0] + bw * .2, c[1] + 54, d[0] + bw * .6, d[1] - 2))
    o.append(bp_arrow(d[0] + bw + 2, d[1] + 27, e[0] - 2, e[1] + 27))
    return "".join(o)


# ═════════════════════════════ Room 5 · ResQPIN ════════════════════════════
DIGI = "4PJ9KT2C7M"
TARGET = (.585, .64)
SHIP = (.728, .385)


def resq_overlay(t, px, py, pw, ph, P):
    out = []
    sx, sy = P(.675, .12)
    for i in range(4):
        st = .7 + i * .45
        ring = t.keyframes([(0, "opacity:0;transform:scale(.1)"), (st, "opacity:0;transform:scale(.1)"), (st + .05, "opacity:.95;transform:scale(.1)"),
                            (st + 1.8, "opacity:0;transform:scale(1)"), (T, "opacity:0;transform:scale(1)")], timing="ease-out")
        out.append(f'<ellipse class="{ring}" cx="{sx:.1f}" cy="{sy:.1f}" rx="{pw * .45:.0f}" ry="{ph * .16:.0f}" fill="none" stroke="{LIME}" stroke-width="2.4"/>')
    out.append(annotate(t, sx, sy, *P(.06, .07), "SOS sent with one tap", .7, 3.3))
    fx, fy = TARGET
    levels = [(3.1, DIGI[:3]), (4.5, DIGI[:6]), (5.9, DIGI)]
    cur = (fx, fy)
    for li, (st, code) in enumerate(levels):
        cx_, cy_ = int(cur[0] * 4), int(cur[1] * 4)
        cell = P(cx_ / 4, cy_ / 4)
        ccx, ccy = P((cx_ + .5) / 4, (cy_ + .5) / 4)
        grid = "".join(f'<line x1="{P(i / 4, 0)[0]:.1f}" y1="{py}" x2="{P(i / 4, 0)[0]:.1f}" y2="{py + ph}" stroke="#fff" stroke-opacity=".6"/>' for i in range(1, 4)) + \
            "".join(f'<line x1="{px}" y1="{P(0, i / 4)[1]:.1f}" x2="{px + pw}" y2="{P(0, i / 4)[1]:.1f}" stroke="#fff" stroke-opacity=".6"/>' for i in range(1, 4))
        hi = f'<rect x="{cell[0]:.1f}" y="{cell[1]:.1f}" width="{pw / 4:.1f}" height="{ph / 4:.1f}" fill="{LIME}" fill-opacity=".22" stroke="{LIME}" stroke-width="2.5"/>'
        end = st + 1.4 if li < 2 else 7.6
        zoom = t.keyframes([(0, "opacity:0;transform:scale(1)"), (st, "opacity:0;transform:scale(1)"), (st + .35, "opacity:1;transform:scale(1)"),
                            (end - .5, "opacity:1;transform:scale(1)"), (end, f"opacity:0;transform:scale({4 if li < 2 else 1.4})"), (T, "opacity:0;transform:scale(1)")],
                           timing="cubic-bezier(.5,0,.2,1)", origin=f"{ccx:.0f}px {ccy:.0f}px", box="view-box")
        out.append(f'<g class="{zoom}"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#000" fill-opacity=".18"/>{grid}{hi}</g>')
        cur = (cur[0] * 4 - cx_, cur[1] * 4 - cy_)
    for li, (st, code) in enumerate(levels):
        end = st + 1.4 if li < 2 else END
        shown = "-".join(x for x in (code[:3], code[3:6], code[6:]) if x)
        k = t.window(st + .2, end, .3, 0, scale=1.12)
        w = measure("DIGIPIN  " + shown, 16, "sans-m") + 34
        x0, y0 = P(.5, .92)
        out.append(f'<g class="{k}"><rect x="{x0 - w / 2:.1f}" y="{y0 - 19:.1f}" width="{w:.1f}" height="38" rx="19" fill="#000" fill-opacity=".85" {lift_filter(t)}/>'
                   + t.text(x0 - w / 2 + 17, y0 + 6, "DIGIPIN", 16, "sans-m", "#9c9a94") + t.text(x0 - w / 2 + 17 + measure("DIGIPIN  ", 16, "sans-m"), y0 + 6, shown, 16, "sans-m", LIME) + "</g>")
    tx, ty = P(*TARGET)
    pin = (f'<path d="M0,-34 C-13,-34 -16,-20 -16,-16 C-16,-6 0,4 0,4 C0,4 16,-6 16,-16 C16,-20 13,-34 0,-34 Z" fill="{LIME}" stroke="#000" stroke-width="1.4"/>'
           f'<circle cx="0" cy="-18" r="5.5" fill="#000"/>')
    out.append(drop_in(t, tx, ty, 7.4, END, pin, z=2.2, shadow_rx=14))
    shx, shy = P(*SHIP)
    route = f"M{shx:.1f},{shy:.1f} Q{(shx + tx) / 2 + 60:.1f},{(shy + ty) / 2:.1f} {tx:.1f},{ty - 6:.1f}"
    L = 420
    draw = t.keyframes([(0, f"stroke-dashoffset:{L}"), (8.0, f"stroke-dashoffset:{L}"), (9.2, "stroke-dashoffset:0"), (T, "stroke-dashoffset:0")], timing=EASE)
    rv = t.window(8.0, END, .3, 0)
    out.append(f'<g class="{rv}"><path class="{draw}" d="{route}" stroke="{LIME}" stroke-width="2.4" fill="none" stroke-dasharray="{L}" stroke-linecap="round"/>'
               f'<circle cx="{shx:.1f}" cy="{shy:.1f}" r="5" fill="{LIME}"/></g>')
    out.append(annotate(t, shx, shy, *P(.97, .30), "Responder, victim and family share one live map", 8.2, END, side="end"))
    return "".join(out)


def resq_bp(t, px, py, pw, ph, P):
    return bp_rows(t, P, pw, [(.07, [(.04, "Flutter app", "one-tap SOS, silent panic"), (.365, "GPS fix", "WGS84"), (.69, "DIGIPIN", "10 characters")]),
                              (.40, [(.69, "Cloud Firestore", "one officer per incident")]),
                              (.72, [(.04, "Family circle", None), (.365, "Coast Guard", "fisherman mode"), (.69, "Officer", "live map, ETA")])],
                   links=[((0, 2), (1, 0)), ((1, 0), (2, 2))])


# ═════════════════════════════ Room 6 · RAMWise ════════════════════════════
GLYPHS = [
    '<circle r="5" fill="none" stroke="{c}" stroke-width="2"/>', '<path d="M-5,4 L0,-5 L5,4 Z" fill="{c}"/>',
    '<path d="M-5,4 v-4 M0,4 v-9 M5,4 v-6" stroke="{c}" stroke-width="2.2" stroke-linecap="round"/>',
    '<path d="M-6,0 q3,-6 6,0 t6,0" stroke="{c}" stroke-width="2" fill="none"/>', '<rect x="-4.5" y="-4.5" width="9" height="9" rx="2" fill="{c}"/>',
    '<path d="M-5,-3 h10 M-5,1 h10 M-5,5 h6" stroke="{c}" stroke-width="2" stroke-linecap="round"/>', '<circle r="2.5" fill="{c}"/><circle r="6" fill="none" stroke="{c}" stroke-width="1.4"/>']
APPS = [(INK, PAPER), (LIME, INK), (PAPER, INK), (INK, LIME), (CHALK, INK), (LIME, INK), (INK, PAPER)]
TIERS = [("Hot", "opens in 0.1 s"), ("Warm", "opens in 0.4 s"), ("Cold", "opens in 1.8 s")]
SLOTS = [0, 0, 1, 0, 2, 1, 2]


def ram_overlay(t, px, py, pw, ph, P):
    lx, ly = P(.13, .245)
    t.defs.append('<radialGradient id="flame"><stop offset="0" stop-color="#fff2c4" stop-opacity=".95"/><stop offset=".35" stop-color="#ffd27a" stop-opacity=".45"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>')
    flick = t.keyframes([(0, "opacity:.65;transform:scale(1)"), (.4, "opacity:.9;transform:scale(1.08)"), (.7, "opacity:.7;transform:scale(.96)"),
                         (1.3, "opacity:.95;transform:scale(1.1)"), (1.8, "opacity:.6;transform:scale(.98)"), (2.4, "opacity:.65;transform:scale(1)")], dur=2.4, timing="ease-in-out")
    return f'<circle class="{flick}" cx="{lx:.1f}" cy="{ly:.1f}" r="46" fill="url(#flame)"/>' + annotate(t, lx, ly + 18, *P(.06, .60), "Memory's lamp", .8, 4.2)


def tray(t, x, y, w, label, sub):
    d = 16
    return (f'<ellipse cx="{x + w / 2 + 8}" cy="{y + 62}" rx="{w * .55:.0f}" ry="8" fill="#000" fill-opacity=".10"/>'
            f'<polygon points="{x + d},{y} {x + w + d},{y} {x + w},{y + 22} {x},{y + 22}" fill="{PAPER}" stroke="#d3d5d8"/>'
            f'<rect x="{x}" y="{y + 22}" width="{w}" height="14" fill="#cfd1d5"/><polygon points="{x + w},{y + 22} {x + w + d},{y} {x + w + d},{y + 14} {x + w},{y + 36}" fill="#bfc1c6"/>'
            + t.text(x, y - 14, label, 18, "sans-m", INK) + t.text(x + measure(label, 18, "sans-m") + 10, y - 14, sub, 13, "sans", "#5f6368"))


def ram_after(t, px, py, pw, ph, P, H):
    out = []
    sx, sw = px + pw + 56, 214
    ys = [py + 170, py + 350, py + 530]
    float_ = t.keyframes([(0, "transform:translateY(0px)"), (3, "transform:translateY(-6px)"), (6, "transform:translateY(0px)")], dur=6, timing="ease-in-out")
    out.append(f'<g class="{float_}">' + "".join(tray(t, sx, y, sw, n, s) for (n, s), y in zip(TIERS, ys)) + "</g>")
    cx, cy = P(.5, .27)
    rx, ry = pw * .66, 54
    slot_count = [0, 0, 0]
    for i, ((bg, fg), g) in enumerate(zip(APPS, GLYPHS)):
        ph0 = i / len(APPS) * 2 * math.pi
        frames = [(0, "opacity:0;transform:translate(0px,0px) scale(.6)")]
        for s in range(15):
            tt = .8 + s * 4.0 / 14
            a = ph0 + s * .5
            z = math.sin(a)
            x, y = cx + rx * math.cos(a), cy + ry * z
            sc = .72 + .38 * (z + 1) / 2
            op = (.45 + .55 * (z + 1) / 2) if s else 0
            frames.append((tt, f"opacity:{op:.2f};transform:translate({x - cx:.0f}px,{y - cy:.0f}px) scale({sc:.2f})"))
        tier = SLOTS[i]
        k = slot_count[tier]; slot_count[tier] += 1
        tx, ty = sx + 34 + k * 44 + 8, ys[tier] + 8
        t0 = 5.0 + i * .14
        frames += [(t0, f"opacity:1;transform:translate({x - cx:.0f}px,{y - cy:.0f}px) scale({sc:.2f})"),
                   (t0 + .6, f"opacity:1;transform:translate({tx - cx:.0f}px,{ty - cy - 40:.0f}px) scale(1.25)"),
                   (t0 + .9, f"opacity:1;transform:translate({tx - cx:.0f}px,{ty - cy + 2:.0f}px) scale(.95)"),
                   (t0 + 1.05, f"opacity:1;transform:translate({tx - cx:.0f}px,{ty - cy:.0f}px) scale(1)"),
                   (END + .6, f"opacity:1;transform:translate({tx - cx:.0f}px,{ty - cy:.0f}px) scale(1)"),
                   (END + 1.0, f"opacity:0;transform:translate({tx - cx:.0f}px,{ty - cy:.0f}px) scale(1)"), (T, "opacity:0;transform:translate(0px,0px) scale(.6)")]
        k = t.keyframes(frames, timing=EASE)
        out.append(f'<g class="{k}"><g transform="translate({cx:.1f},{cy:.1f})"><rect x="-15" y="-15" width="30" height="30" rx="9" fill="{bg}" stroke="{INK}" stroke-opacity=".15" {lift_filter(t)}/>'
                   f'{g.format(c=fg)}</g></g>')
    for a, b, s in [(1.2, 4.8, "Transformer predicts the next app"), (5.2, 8.6, "PPO agent chooses the tier"), (8.4, END + .6, "Hit rate 0.55 to 0.88 vs LRU")]:
        out.append(f'<g class="{t.window(a, b, .5, 6, scale=1.15)}">' + pill(t, sx - 6, py + 86, s, pip=LIME) + "</g>")
    return "".join(out)


def ram_bp(t, px, py, pw, ph, P):
    o, bw = [], pw * .84
    steps = [("Usage trace", None), ("Transformer", "next-app probabilities"), ("PPO agent", "RAM pressure, battery"), ("Hot, warm, cold", "three-tier cache"), ("React dashboard", None)]
    for i, (n, s) in enumerate(steps):
        x, y = P(.08, .06 + i * .19)
        o.append(bp_box(t, x, y, bw, 52, n, s))
        if i:
            o.append(bp_arrow(x + bw / 2, y - ph * .19 + 52 + 2, x + bw / 2, y - 2))
    return "".join(o)


# ═════════════════════════════ Room 7 · QALLOC ═════════════════════════════
def iso(u, v, ox, oy, s):
    """Chip coordinates to an isometric view: it lies flat, seen from above and to one side."""
    return ox + (u - v) * s * .866, oy + (u + v) * s * .5


HEX = [(u, 0) for u in range(9)] + [(u, 4) for u in range(9)] + [(u, 8) for u in range(9)] + [(0, 2), (4, 2), (8, 2), (2, 6), (6, 6)]


def chip(t, ox, oy, s, start, end):
    out = []
    U = 8.6
    corners = [iso(-.3, -.3, ox, oy, s), iso(U, -.3, ox, oy, s), iso(U, U, ox, oy, s), iso(-.3, U, ox, oy, s)]
    top = " ".join(f"{x:.1f},{y:.1f}" for x, y in corners)
    th = 9
    left = f"{corners[3][0]:.1f},{corners[3][1]:.1f} {corners[2][0]:.1f},{corners[2][1]:.1f} {corners[2][0]:.1f},{corners[2][1] + th:.1f} {corners[3][0]:.1f},{corners[3][1] + th:.1f}"
    right = f"{corners[1][0]:.1f},{corners[1][1]:.1f} {corners[2][0]:.1f},{corners[2][1]:.1f} {corners[2][0]:.1f},{corners[2][1] + th:.1f} {corners[1][0]:.1f},{corners[1][1] + th:.1f}"
    edges = []
    for r in (0, 4, 8):
        a, b = iso(0, r, ox, oy, s), iso(8, r, ox, oy, s)
        edges.append(f"M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f}")
    for u, v in [(0, 2), (4, 2), (8, 2), (2, 6), (6, 6)]:
        a, b = iso(u, v - 2, ox, oy, s), iso(u, v + 2, ox, oy, s)
        edges.append(f"M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f}")
    nodes = "".join(f'<circle cx="{iso(u, v, ox, oy, s)[0]:.1f}" cy="{iso(u, v, ox, oy, s)[1]:.1f}" r="3.2" fill="#0b1118" stroke="{LIME}" stroke-width="1.3"/>' for u, v in HEX)
    rise = t.keyframes([(0, "opacity:0;transform:translateY(30px)"), (start, "opacity:0;transform:translateY(30px)"), (start + .9, "opacity:1;transform:translateY(0px)"),
                        (end, "opacity:1;transform:translateY(0px)"), (end + .4, "opacity:0;transform:translateY(-10px)"), (T, "opacity:0;transform:translateY(30px)")], timing=EASE)
    out.append(f'<g class="{rise}"><ellipse cx="{ox:.0f}" cy="{oy + U * s * .5 + 30:.0f}" rx="{U * s * .8:.0f}" ry="{s * 1.2:.0f}" fill="#000" fill-opacity=".35"/>'
               f'<polygon points="{left}" fill="#1a2a12"/><polygon points="{right}" fill="#243a18"/>'
               f'<polygon points="{top}" fill="#0b1118" fill-opacity=".92" stroke="{LIME}" stroke-opacity=".7"/>'
               f'<path d="{" ".join(edges)}" stroke="{LIME}" stroke-opacity=".75" stroke-width="1.3" fill="none"/>{nodes}</g>')
    for i, (u, v) in enumerate([(4, 0), (5, 0), (4, 2), (4, 4), (3, 4)]):
        x, y = iso(u, v, ox, oy, s)
        body = f'<circle cx="0" cy="-2" r="8.5" fill="{LIME}" stroke="#000" stroke-width="1"/>' + t.text(0, 2, f"q{i}", 9.5, "sans-m", INK, "middle")
        out.append(drop_in(t, x, y, start + 1.2 + i * .28, end, body, z=2.0, shadow_rx=8))
    return "".join(out)


def circuit(t, x, y, w, gates, n=4, sp=26):
    o = []
    for i in range(n):
        o.append(f'<line x1="{x}" y1="{y + i * sp}" x2="{x + w}" y2="{y + i * sp}" stroke="#eaf6ff" stroke-opacity=".55" stroke-width="1.2"/>')
        o.append(t.text(x - 8, y + i * sp + 4, f"q{i}", 11, "sans-m", "#eaf6ff", "end", extra='fill-opacity=".7"'))
    for kind, col, a, b in gates:
        gx = x + col
        if kind == "cx":
            o.append(f'<line x1="{gx}" y1="{y + a * sp}" x2="{gx}" y2="{y + b * sp}" stroke="#eaf6ff" stroke-width="1.4"/>'
                     f'<circle cx="{gx}" cy="{y + a * sp}" r="3.6" fill="#eaf6ff"/><circle cx="{gx}" cy="{y + b * sp}" r="7" fill="none" stroke="#eaf6ff" stroke-width="1.4"/>'
                     f'<line x1="{gx - 7}" y1="{y + b * sp}" x2="{gx + 7}" y2="{y + b * sp}" stroke="#eaf6ff" stroke-width="1.4"/>')
        else:
            o.append(f'<rect x="{gx - 11}" y="{y + a * sp - 10}" width="22" height="20" rx="4" fill="#0b1118" stroke="#eaf6ff" stroke-width="1.2"/>'
                     + t.text(gx, y + a * sp + 4, kind, 10, "sans-m", "#eaf6ff", "middle"))
    return "".join(o)


def qalloc_overlay(t, px, py, pw, ph, P):
    out = []
    cx, cy = P(.505, .665)
    t.defs.append('<radialGradient id="candle"><stop offset="0" stop-color="#fff4cf" stop-opacity=".85"/><stop offset=".3" stop-color="#ffd98a" stop-opacity=".35"/><stop offset="1" stop-color="#ffb24a" stop-opacity="0"/></radialGradient>')
    flick = t.keyframes([(0, "opacity:.6;transform:scale(1)"), (.5, "opacity:.85;transform:scale(1.07)"), (.9, "opacity:.66;transform:scale(.97)"),
                         (1.5, "opacity:.9;transform:scale(1.1)"), (2.2, "opacity:.6;transform:scale(1)")], dur=2.2, timing="ease-in-out")
    out.append(f'<circle class="{flick}" cx="{cx:.1f}" cy="{cy:.1f}" r="80" fill="url(#candle)"/>')
    ox, oy = P(.27, .02)
    out.append(chip(t, ox, oy, 17.5, .8, 5.0))
    k = t.window(1.6, 5.0, .5, 6, scale=1.15)
    out.append(f'<g class="{k}">' + pill(t, *P(.03, .42), "Learns where each qubit should sit on the chip", pip=LIME) + "</g>")
    x0, y0 = P(.07, .07)
    panel_w = pw * .40
    swing = flip_in(t, 5.1, END - .2, origin="0% 50%")
    before = [("H", 10, 0, 0), ("H", 10, 1, 1), ("H", 10, 2, 2), ("H", 10, 3, 3),
              ("cx", 40, 0, 1), ("RZ", 64, 1, 1), ("cx", 88, 0, 1), ("cx", 112, 1, 2), ("RZ", 136, 2, 2), ("cx", 160, 1, 2),
              ("cx", 184, 2, 3), ("RZ", 208, 3, 3), ("cx", 232, 2, 3), ("RX", 258, 0, 0), ("RX", 258, 1, 1), ("RX", 258, 2, 2), ("RX", 258, 3, 3)]
    after = [("H", 10, 0, 0), ("H", 10, 1, 1), ("H", 10, 2, 2), ("H", 10, 3, 3),
             ("cx", 40, 0, 1), ("RZ", 64, 1, 1), ("cx", 88, 1, 2), ("RZ", 112, 2, 2), ("cx", 136, 2, 3), ("RZ", 160, 3, 3),
             ("RX", 186, 0, 0), ("RX", 186, 1, 1), ("RX", 186, 2, 2), ("RX", 186, 3, 3)]
    bvis, avis = t.window(5.3, 7.7, .6, 0), t.window(7.5, END, .6, 0, scale=1.05)
    out.append(f'<g class="{swing}"><rect x="{x0 - 34:.1f}" y="{y0 - 18:.1f}" width="{panel_w + 54:.1f}" height="{3 * 26 + 36}" rx="12" fill="#0b1118" fill-opacity=".72" stroke="#eaf6ff" stroke-opacity=".25" {lift_filter(t)}/>'
               f'<g class="{bvis}">{circuit(t, x0, y0, panel_w, before)}</g><g class="{avis}">{circuit(t, x0, y0, panel_w * .78, after)}</g></g>')
    k = t.window(7.6, END, .5, 6, scale=1.15)
    out.append(f'<g class="{k}">' + pill(t, *P(.03, .42), "Rewrites QAOA circuits into cheaper equivalents", pip=LIME) + "</g>")
    return "".join(out)


def qalloc_bp(t, px, py, pw, ph, P):
    return bp_rows(t, P, pw, [(.08, [(.04, "QAOA circuit", "cost and mixer layers"), (.365, "Learned allocator", "hardware-aware"), (.69, "Chip layout", "real coupling map")]),
                              (.40, [(.69, "Resynthesis", "equivalent rewrite")]),
                              (.72, [(.365, "Shorter circuit", "fewer gates"), (.69, "Quantum hardware", None)])],
                   links=[((0, 2), (1, 0)), ((1, 0), (2, 1))])


ROOMS = {}
ROOMS["room-1-kaaval"] = dict(
    name="room-1-kaaval", room="1", gallery=("Gallery I", "The Inspectors"), wing="putty", here="1", side="left",
    src="museum-gisze.jpg", pw=520, px_w=900, q=68,
    plaque=[("Hans Holbein the Younger", 12.5, "sans-m"), ("The Merchant Georg Gisze, 1532", 16, "display")],
    info=dict(title="KAAVAL", meta="2026", medium="Python, FastAPI, Web Crypto, WebAuthn",
              body="A stolen session cookie should be worthless. KAAVAL binds every login to a key pair the browser creates and can never export, then asks for a fresh signature on every request, with a single-use nonce, a rising sequence number and a short freshness window. A cookie lifted off the wire has no key behind it, so the gateway refuses it.",
              fact="The merchant keeps his letters sealed. KAAVAL seals every request.",
              credit="Team of four: Ajay (browser SDK), Rohith, Adhi and Sai.", link="github.com/Ajay-1011-git/KAAVAL"),
    overlay=kaaval_overlay, blueprint=kaaval_bp,
    alt="Room 1, KAAVAL. Holbein's merchant seals a letter; a forged one without a key is refused and bursts apart.")

ROOMS["room-2-codejury"] = dict(
    name="room-2-codejury", room="2", gallery=("Gallery I", "The Inspectors"), wing="putty", here="2", side="right",
    src="museum-syndics.jpg", pw=660, px_w=1200,
    plaque=[("Rembrandt van Rijn", 12.5, "sans-m"), ("The Syndics of the Drapers' Guild, 1662", 16, "display")],
    info=dict(title="CodeJury", meta="2026", medium="Python, fine-tuned language models, isolated ARM64 sandbox, SQLite",
              body="A jury of models that repairs Python bugs. A trained fixer proposes a patch, a critic attacks it and a judge rules. Nothing counts until it has run in an isolated sandbox, and every argument is kept as evidence.",
              fact="The selected judge passes 28 of 28 held-out checks.", credit="Built with Sarvesh.", link="github.com/Ajay-1011-git/CodeJury"),
    overlay=codejury_overlay, blueprint=codejury_bp,
    alt="Room 2, CodeJury. Rembrandt's cloth inspectors argue over a Python patch until it passes the sandbox.")

ROOMS["room-3-setu"] = dict(
    name="room-3-setu", room="3", gallery=("Gallery II", "Hands and Water"), wing="black", here="3", side="left",
    src="museum-matthew.jpg", pw=600, px_w=1100,
    plaque=[("Caravaggio", 12.5, "sans-m"), ("The Calling of Saint Matthew, 1600", 16, "display")],
    info=dict(title="Setu", meta="2026", medium="Python, hand landmarks, a learned sign classifier, a 3D avatar, OBS",
              body="An Indian Sign Language interpreter that joins ordinary video calls as a participant. It turns signs into spoken English and speech into signs on a 3D avatar. When a sign is unclear, it asks or refuses instead of guessing.",
              fact="40 signs recognised at 76.1% held-out accuracy. All 26 letters fingerspelled.", credit="Solo build for hack '26.", link="github.com/Ajay-1011-git/Gestura"),
    overlay=setu_overlay, blueprint=setu_bp,
    alt="Room 3, Setu. In Caravaggio's beam of light, pointing hands are tracked and read as signs; an unclear one gets a question, not a guess.")

ROOMS["room-4-flood"] = dict(
    name="room-4-flood", room="4", gallery=("Gallery II", "Hands and Water"), wing="black", here="4", side="right",
    src="museum-rainy-day.jpg", pw=640, px_w=1150, q=68, defs=flood_defs,
    plaque=[("Gustave Caillebotte", 12.5, "sans-m"), ("Paris Street; Rainy Day, 1877", 16, "display")],
    info=dict(title="Hyperlocal flood prediction", meta="2026", medium="Python, FastAPI, NOAA GEFS, CartoDEM, a shallow-water GNN, React Three Fiber",
              body="A 72-hour flood forecast for one site, the VIT Vellore campus. A 31-member global weather ensemble is carried down to a metre-scale simulation of how water moves across the terrain, then into a 3D scene and a government-format alert. Where an input is missing, it says so instead of inventing a number.",
              fact="Simulated on a mesh of 7,458 nodes and 14,737 edges at 2 m spacing.", credit="By Ajay M.", link="github.com/Ajay-1011-git/Hyper-Local-Flood-prediction"),
    overlay=flood_overlay, blueprint=flood_bp,
    alt="Room 4, flood prediction. Caillebotte's rainy Paris street floods: a mesh is laid on the cobbles and the water rises over 72 hours.")

ROOMS["room-5-resqpin"] = dict(
    name="room-5-resqpin", room="5", gallery=("Gallery II", "Hands and Water"), wing="black", here="5", side="left",
    src="museum-medusa.jpg", pw=640, px_w=1150, q=68,
    plaque=[("Théodore Géricault", 12.5, "sans-m"), ("The Raft of the Medusa, 1819", 16, "display")],
    info=dict(title="ResQPIN", meta="Flutter app", medium="Dart, Flutter, Firebase, Kotlin",
              body="Emergency SOS that sends a location nobody can misread. ResQPIN turns GPS into India Post's 10-character DIGIPIN, then puts the victim, the assigned officer and their family on one live map. A silent panic mode fires from the volume button without waking the screen.",
              fact="Fisherman mode adds marine weather, cyclone alerts and Coast Guard SOS, for people far from any street address.", link="github.com/Ajay-1011-git/resQPIN"),
    overlay=resq_overlay, blueprint=resq_bp,
    alt="Room 5, ResQPIN. The raft's survivors signal; a DIGIPIN grid zooms in on them, a pin drops and the distant ship is routed to it.")

ROOMS["room-6-ramwise"] = dict(
    name="room-6-ramwise", room="6", gallery=("Gallery III", "The New Wing"), wing="new", here="6", side="left",
    src="museum-mnemosyne.jpg", pw=330, px_w=640, crop=(.09, .05, .91, .935), extra_w=270,
    caption=("Dante Gabriel Rossetti", "Mnemosyne, 1881"),
    info=dict(title="RAMWise", meta="2026", medium="Python, a Transformer, PPO reinforcement learning, React",
              body="Android evicts apps with plain LRU, whatever you are about to open next. RAMWise predicts the next app with a Transformer and lets a PPO agent place apps across hot, warm and cold tiers.",
              fact="Against LRU in its benchmark: launch latency down 65.5%, cache hit rate from 0.55 to 0.88.",
              credit="Made during an internship at KnackForge Soft Solutions.", link="github.com/Ajay-1011-git/RAMWise"),
    overlay=ram_overlay, blueprint=ram_bp, after=ram_after,
    alt="Room 6, RAMWise. App icons orbit the lamp of Mnemosyne, goddess of memory, then land on hot, warm and cold trays.")

ROOMS["room-7-qalloc"] = dict(
    name="room-7-qalloc", room="7", gallery=("Gallery III", "The New Wing"), wing="new", here="7", side="right",
    src="museum-airpump.jpg", pw=660, px_w=1200,
    caption=("Joseph Wright of Derby", "An Experiment on a Bird in the Air Pump, 1768"),
    info=dict(title="QALLOC", meta="2026", medium="Python, machine learning, quantum circuits",
              body="A quantum compiler for QAOA circuits. It learns where to place each logical qubit on a real chip, taking the chip's wiring into account, then rewrites the circuit into an equivalent that is cheaper to run.",
              fact="Wright's audience waits on one experiment. So does every quantum circuit.",
              credit="Research supervised by Prof. M. Bhuvaneswari, VIT."),
    overlay=qalloc_overlay, blueprint=qalloc_bp,
    alt="Room 7, QALLOC. By candlelight, a quantum chip rises above the experiment, qubits drop onto it, and a QAOA circuit is rewritten shorter.")
