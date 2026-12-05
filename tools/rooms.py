"""The seven rooms. Each room is one stretch of wall: a title block, the painting under its light,
and beside it a device playing a slow, four-step demo of the project, with numbered steps underneath.
At the end of each loop the painting dims and an infrared pass draws the system's blueprint over it."""
import math, random

from lib import *
from exhibits import (T, STEPS, HOLD, COPPER, on, g, laptop, tablet, phone, stepper,
                      kaaval_screen, codejury_screen, setu_screen, flood_screen, resq_screen, ram_screen, qalloc_screen)

IR_A, SCAN_A, SCAN_B, IR_B = 21.0, 21.6, 23.6, 28.4

WINGS = {
    "putty": dict(ink=INK, mute=GRAPHITE, frame="walnut", dark=False),
    "black": dict(ink="#f2f0ea", mute="#9c9a94", frame="walnut", dark=True),
    "new": dict(ink=INK, mute="#5f6368", frame="none", dark=False),
}


def P_of(x, y, w, h):
    return lambda fx, fy: (x + fx * w, y + fy * h)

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



def det_box(x, y, w, h, color):
    c = 12
    p = f'M{x:.1f},{y + c:.1f} v{-c} h{c} M{x + w - c:.1f},{y:.1f} h{c} v{c} M{x + w:.1f},{y + h - c:.1f} v{c} h{-c} M{x + c:.1f},{y + h:.1f} h{-c} v{-c}'
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{color}" fill-opacity=".10"/>'
            f'<path d="{p}" stroke="{color}" stroke-width="2.6" fill="none" stroke-linecap="round"/>')



def setu_bp(t, px, py, pw, ph, P):
    return bp_rows(t, P, pw, [(.08, [(.04, "Webcam", None), (.365, "Hand landmarks", None), (.69, "Classifier", "40 signs, 510k params")]),
                              (.35, [(.365, "Decide", "translate, clarify, refuse")]),
                              (.55, [(.365, "Spoken English", None)]),
                              (.80, [(.04, "Speech", None), (.365, "ISL gloss", None), (.69, "3D avatar", "into the call via OBS")])],
                   links=[((0, 2), (1, 0)), ((1, 0), (2, 0))])



def flood_defs(t, pw, ph):
    return ('<filter id="ripple" x="0" y="0" width="100%" height="100%">'
            '<feTurbulence type="fractalNoise" baseFrequency=".008 .06" numOctaves="2" seed="7" result="n">'
            '<animate attributeName="baseFrequency" dur="6s" repeatCount="indefinite" values=".008 .06;.010 .075;.008 .06"/></feTurbulence>'
            '<feDisplacementMap in="SourceGraphic" in2="n" scale="16" xChannelSelector="R" yChannelSelector="G"/></filter>'
            '<linearGradient id="waterbody" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#77705a" stop-opacity=".62"/>'
            '<stop offset=".45" stop-color="#4f4b3b" stop-opacity=".78"/><stop offset="1" stop-color="#2f2c22" stop-opacity=".9"/></linearGradient>')



def flood_bp(t, px, py, pw, ph, P):
    o, bw = [], pw * .40
    nodes = [(.05, .07, "1A: GEFS ensemble", "31 runs, 72 hours"), (.55, .07, "1B: downscale", "terrain, sensors"),
             (.30, .36, "2: shallow-water GNN", "solver as fallback"),
             (.05, .65, "3: risk ranking", "per building"), (.55, .65, "4: scene and alert", "CAP 1.2, six languages")]
    for fx, fy, n, s in nodes:
        o.append(bp_box(t, *P(fx, fy), bw, 54, n, s))
    a, b, c, d, e = (P(fx, fy) for fx, fy, *_ in nodes)
    o.append(bp_arrow(a[0] + bw + 2, a[1] + 27, b[0] - 2, b[1] + 27))
    o.append(bp_arrow(b[0] + bw * .4, b[1] + 54, c[0] + bw * .8, c[1] - 2))
    o.append(bp_arrow(c[0] + bw * .2, c[1] + 54, d[0] + bw * .6, d[1] - 2))
    o.append(bp_arrow(d[0] + bw + 2, d[1] + 27, e[0] - 2, e[1] + 27))
    return "".join(o)



def resq_bp(t, px, py, pw, ph, P):
    return bp_rows(t, P, pw, [(.07, [(.04, "Flutter app", "one-tap SOS, silent panic"), (.365, "GPS fix", "WGS84"), (.69, "DIGIPIN", "10 characters")]),
                              (.40, [(.69, "Cloud Firestore", "one officer per incident")]),
                              (.72, [(.04, "Family circle", None), (.365, "Coast Guard", "fisherman mode"), (.69, "Officer", "live map, ETA")])],
                   links=[((0, 2), (1, 0)), ((1, 0), (2, 2))])



def ram_bp(t, px, py, pw, ph, P):
    o, bw = [], pw * .84
    steps = [("Usage trace", None), ("Transformer", "next-app probabilities"), ("PPO agent", "RAM pressure, battery"), ("Hot, warm, cold", "three-tier cache"), ("React dashboard", None)]
    for i, (n, s) in enumerate(steps):
        x, y = P(.08, .06 + i * .19)
        o.append(bp_box(t, x, y, bw, 52, n, s))
        if i:
            o.append(bp_arrow(x + bw / 2, y - ph * .19 + 52 + 2, x + bw / 2, y - 2))
    return "".join(o)



def qalloc_bp(t, px, py, pw, ph, P):
    return bp_rows(t, P, pw, [(.08, [(.04, "QAOA circuit", "cost and mixer layers"), (.365, "Learned allocator", "hardware-aware"), (.69, "Chip layout", "real coupling map")]),
                              (.40, [(.69, "Resynthesis", "equivalent rewrite")]),
                              (.72, [(.365, "Shorter circuit", "fewer gates"), (.69, "Quantum hardware", None)])],
                   links=[((0, 2), (1, 0)), ((1, 0), (2, 1))])



def track_light(t, cx, py, pw):
    """A short gallery track above the painting, two spots, and a soft wash on the wall."""
    lid = t.uid("tl")
    t.defs.append(f'<radialGradient id="{lid}" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
    on = t.once([(0, "opacity:0"), (100, "opacity:1")], 1.6, .2)
    ty, half = py - 58, pw * .32
    heads = "".join(f'<g transform="rotate({ang} {cx + dx:.0f} {ty + 4})"><rect x="{cx + dx - 2:.0f}" y="{ty}" width="4" height="10" fill="#2a2a2a"/>'
                    f'<rect x="{cx + dx - 9:.0f}" y="{ty + 9}" width="18" height="22" rx="5" fill="#161616"/><ellipse cx="{cx + dx:.0f}" cy="{ty + 31}" rx="7" ry="2" fill="#fffbe8"/></g>'
                    for dx, ang in [(-half * .6, 14), (half * .6, -14)])
    return (f'<g class="{on}"><ellipse cx="{cx}" cy="{py + 10}" rx="{pw * .62:.0f}" ry="{pw * .3:.0f}" fill="url(#{lid})" opacity=".55"/></g>'
            f'<rect x="{cx - half:.0f}" y="{ty - 4}" width="{2 * half:.0f}" height="5" rx="2.5" fill="#1d1d1d"/>{heads}')


def bp_rows(t, P, pw, rows, links=()):
    o, bw, bh = [], pw * .29, 50
    pos = {}
    for r, (fy, items) in enumerate(rows):
        for i, (fx, n, s) in enumerate(items):
            x, y = P(fx, fy)
            pos[r, i] = (x, y)
            o.append(bp_box(t, x, y, bw, bh, n, s, size=12.5))
            if i:
                px_, _ = pos[r, i - 1]
                o.append(bp_arrow(px_ + bw + 2, y + bh / 2, x - 2, y + bh / 2))
    for (r1, i1), (r2, i2) in links:
        (x1, y1), (x2, y2) = pos[r1, i1], pos[r2, i2]
        o.append(bp_arrow(x1 + bw / 2, y1 + bh, x2 + bw / 2, y2 - 2))
    return "".join(o)


# ── the infrared pass: flat, slow, on the painting itself ─────────────────
def infrared(t, px, py, pw, ph, blueprint):
    t.defs.append(ir_filter("ir"))
    dim = t.keyframes([(0, "opacity:0"), (IR_A, "opacity:0"), (IR_A + .7, "opacity:.55"), (IR_B, "opacity:.55"), (IR_B + .8, "opacity:0"), (T, "opacity:0")], timing="ease-in-out")
    a, b, c = SCAN_A / T, SCAN_B / T, (IR_B + .8) / T
    t.defs.append(f'<clipPath id="irc"><rect x="{px}" y="{py}" width="0" height="{ph}"><animate attributeName="width" dur="{T}s" repeatCount="indefinite" calcMode="spline" '
                  f'values="0;0;{pw};{pw};0" keyTimes="0;{a:.4f};{b:.4f};{c:.4f};1" keySplines="0 0 1 1;.45 0 .25 1;0 0 1 1;0 0 1 1"/></rect></clipPath>')
    t.defs.append('<filter id="scanglow" x="-400%" y="0" width="900%" height="100%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    scan = (f'<rect x="{px - 2}" y="{py}" width="4" height="{ph}" fill="{LIME}" filter="url(#scanglow)">'
            f'<animate attributeName="x" dur="{T}s" repeatCount="indefinite" calcMode="spline" values="{px - 2};{px - 2};{px + pw - 2};{px + pw - 2}" '
            f'keyTimes="0;{a:.4f};{b:.4f};1" keySplines="0 0 1 1;.45 0 .25 1;0 0 1 1"/></rect>')
    ir = t.window(IR_A + .3, IR_B + .8, .5, 0)
    sv = t.window(SCAN_A, SCAN_B + .3, .2, 0)
    bpv = t.window(SCAN_A + 1.0, IR_B + .6, .8, 0)
    tag = pill(t, px + 14, py + ph - 24, "Infrared: the system under the paint", pip=LIME, size=13)
    return (f'<rect class="{dim}" x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#000"/>'
            f'<g class="{ir}"><g clip-path="url(#irc)"><g transform="translate({px},{py})" filter="url(#ir)" opacity=".85"><use href="#P"/></g></g>'
            f'<g class="{sv}">{scan}</g></g><g class="{bpv}">{blueprint}{tag}</g>')


def sheen(t, px, py, pw, ph):
    t.defs.append('<linearGradient id="sheen" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".14"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    k = t.keyframes([(0, f"transform:translateX({-pw * .6:.0f}px) skewX(-20deg)"), (.4, f"transform:translateX({-pw * .6:.0f}px) skewX(-20deg)"),
                     (3.0, f"transform:translateX({pw * 1.2:.0f}px) skewX(-20deg)"), (T, f"transform:translateX({pw * 1.2:.0f}px) skewX(-20deg)")], timing="ease-in-out")
    return f'<g class="{k}"><rect x="{px}" y="{py - 20}" width="{pw * .35:.0f}" height="{ph + 40}" fill="url(#sheen)"/></g>'


def glow_on(t, x, y, a, b, color=LIME, r=26):
    ring = t.keyframes([(0, "opacity:0;transform:scale(.5)"), (1.0, "opacity:.9;transform:scale(1)"), (2.0, "opacity:0;transform:scale(1.6)")], dur=2.0, timing="ease-out")
    return g(on(t, a, b, rise=0), f'<circle class="{ring}" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{color}" stroke-width="3"/><circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{color}"/>')


# ── room layout ───────────────────────────────────────────────────────────
def title_block(t, x, y, w, info, wing):
    ink, mute = WINGS[wing]["ink"], WINGS[wing]["mute"]
    o = [t.text(x, y + 50, info["title"], 60, "display", ink)]
    o.append(t.text(x, y + 92, info["tagline"], 26, "display", ink))
    s, n = t.para(x, y + 130, info["body"], 18.5, "sans", ink, w, 27)
    o.append(s)
    yy = y + 130 + n * 27 + 6
    o.append(t.text(x, yy, info["meta"], 14.5, "sans", mute))
    yy += 22
    tail = info.get("credit", "")
    if tail:
        o.append(t.text(x, yy, tail, 14.5, "sans", mute))
    if info.get("link"):
        lx = x + (measure(tail, 14.5, "sans") + 22 if tail else 0)
        lw = measure(info["link"], 14.5, "sans-m")
        o.append(t.text(lx, yy, info["link"], 14.5, "sans-m", ink) + f'<rect x="{lx}" y="{yy + 5}" width="{lw * .965:.0f}" height="1.4" fill="{ink}"/>')
    return "".join(o), yy - y + 10


def build_room(cfg):
    wing = cfg["wing"]; S = WINGS[wing]
    t = Tile(cfg["name"], 100, loop=T)
    tb, tbh = title_block(t, 96, 120, 760, cfg["info"], wing)
    ex_y = 120 + tbh + 70
    pw = cfg["pw"]
    uri, (iw, ih) = jpeg(cfg["src"], cfg.get("px_w", 900), cfg.get("crop"), cfg.get("q", 70))
    ph = round(pw * ih / iw)
    dev_w, dev_h = cfg["device_size"]
    gap = cfg.get("gap", 56)
    total = pw + gap + dev_w
    x0 = (W - total) / 2
    if cfg["side"] == "left":
        px, dx = x0, x0 + pw + gap
    else:
        dx, px = x0, x0 + dev_w + gap
    row_h = max(ph, dev_h)
    py = ex_y + (row_h - ph) / 2
    dy = ex_y + (row_h - dev_h) / 2
    plaque_y = py + ph + 34
    step_y = max(plaque_y + (70 if S["frame"] != "none" else 46), dy + dev_h + 40) + 26
    H = int(step_y + 110)
    t.h = H
    t.defs.append(f'<image id="P" width="{pw}" height="{ph}" href="{uri}" xlink:href="{uri}" preserveAspectRatio="none"/>')
    t.defs.append(f'<clipPath id="pclip"><rect x="{px}" y="{py}" width="{pw}" height="{ph}"/></clipPath>')
    if cfg.get("defs"):
        t.defs.append(cfg["defs"](t, pw, ph))
    P = P_of(px, py, pw, ph)
    t.add(page_wall(t, H))
    t.add(route_line(t, 0, H, stations=[(82, cfg["room"])]))
    t.add(room_plate(t, 96, 52, cfg["room"], cfg["gallery"], S["dark"]))
    t.add(mini_plan(t, W - 96 - 115, 48, cfg["here"], scale=1.15, dark=S["dark"]))
    t.add(tb)
    if wing == "new":
        t.add(track_light(t, px + pw / 2, py, pw))
        cap = cfg["caption"]
        t.add(t.text(px, py + ph + 30, cap[0], 14, "sans-m", INK) + t.text(px, py + ph + 50, cap[1], 14, "sans", "#5f6368"))
    else:
        t.add(picture_light(t, px + pw / 2, py - 18, pw, dark=S["dark"], cone_h=ph * .9))
        s, _ = brass_plaque(t, px + pw / 2, plaque_y, cfg["plaque"])
        t.add(s)
    t.add(frame(px, py, pw, ph, S["frame"]))
    reveal = t.once([(0, "opacity:0"), (100, "opacity:1")], 1.6, .3)
    t.add(f'<g class="{reveal}"><g transform="translate({px},{py})"><use href="#P"/></g></g>')
    t.add(f'<g clip-path="url(#pclip)">{sheen(t, px, py, pw, ph)}{cfg["overlay"](t, px, py, pw, ph, P)}'
          f'{infrared(t, px, py, pw, ph, cfg["blueprint"](t, px, py, pw, ph, P))}</g>')
    kind = cfg["device"]
    if kind == "laptop":
        d, _ = laptop(t, dx, dy, dev_w, cfg["screen"])
    elif kind == "tablet":
        d, _ = tablet(t, dx, dy, dev_w, dev_h, cfg["screen"])
    else:
        d, _ = phone(t, dx, dy, dev_w, cfg["screen"], dark=cfg.get("dark_screen", False))
    t.add(d)
    t.add(stepper(t, 96, step_y, W - 192, cfg["steps"], dark=S["dark"]))
    return t.save(cfg["alt"])


# ── what happens on each painting while the device tells the story ───────
def kaaval_overlay(t, px, py, pw, ph, P):
    return glow_on(t, *P(.80, .785), STEPS[1], STEPS[2]) + glow_on(t, *P(.875, .395), STEPS[0] + 2, STEPS[1], r=22)


def codejury_overlay(t, px, py, pw, ph, P):
    return (glow_on(t, *P(.415, .50), STEPS[1], STEPS[2]) + glow_on(t, *P(.795, .43), STEPS[2], STEPS[2] + 2.2, COPPER)
            + glow_on(t, *P(.295, .355), STEPS[2] + 2.2, STEPS[3] + 4.6))


def setu_overlay(t, px, py, pw, ph, P):
    out = []
    t.defs.append('<linearGradient id="shaft" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6dc" stop-opacity=".26"/><stop offset="1" stop-color="#fff6dc" stop-opacity="0"/></linearGradient>')
    for off, wid, dur in [(0, .10, 9), (.12, .06, 11), (.22, .08, 13)]:
        a1, a2 = P(1.02, .22 + off), P(1.02, .22 + off + wid)
        b1, b2 = P(.38, .46 + off), P(.38, .46 + off + wid * 1.8)
        drift = t.keyframes([(0, "opacity:.5;transform:translate(0px,0px)"), (dur / 2, "opacity:1;transform:translate(-12px,5px)"), (dur, "opacity:.5;transform:translate(0px,0px)")], dur=dur, timing="ease-in-out")
        out.append(f'<polygon class="{drift}" points="{a1[0]:.0f},{a1[1]:.0f} {a2[0]:.0f},{a2[1]:.0f} {b2[0]:.0f},{b2[1]:.0f} {b1[0]:.0f},{b1[1]:.0f}" fill="url(#shaft)"/>')
    out.append(g(on(t, STEPS[1] + .6, STEPS[2], rise=0, scale=1.4), det_box(*P(.615, .385), pw * .095, ph * .075, LIME)))
    out.append(g(on(t, STEPS[3] + .6, STEPS[3] + 4.8, rise=0, scale=1.4), det_box(*P(.29, .49), pw * .09, ph * .085, COPPER)))
    return "".join(out)


WATER_TOP = .60


def flood_overlay(t, px, py, pw, ph, P):
    out = []
    rnd = random.Random(11)
    wt = py + WATER_TOP * ph
    low = f"transform:translateY({ph * .44:.0f}px)"
    rise = t.keyframes([(0, low), (STEPS[1] + .4, low), (STEPS[2] + 2.0, "transform:translateY(0px)"), (IR_B + .6, "transform:translateY(0px)"), (HOLD, low), (T, low)], timing="cubic-bezier(.35,.1,.25,1)")
    t.defs.append(f'<clipPath id="waterclip"><rect x="{px}" y="{wt:.1f}" width="{pw}" height="{ph * .8:.0f}"/></clipPath>')
    reflection = f'<g clip-path="url(#waterclip)" opacity=".32"><g filter="url(#ripple)"><use href="#P" transform="translate({px},{2 * wt - py:.1f}) scale(1,-1)"/></g></g>'
    waves = "M" + " ".join(f"{px + i * 20:.0f},{wt + 2 * math.sin(i):.1f}" for i in range(0, int(pw / 20) + 3))
    wv = t.keyframes([(0, "transform:translateX(0px)"), (3.2, "transform:translateX(-40px)")], dur=3.2, timing="linear")
    ripples = []
    for i in range(12):
        x, y = P(rnd.uniform(.03, .97), rnd.uniform(WATER_TOP + .03, .97))
        sc = .5 + 1.2 * (y - wt) / (py + ph - wt)
        rp = t.keyframes([(0, "opacity:.8;transform:scale(.2)"), (1.8, "opacity:0;transform:scale(1)"), (2.2, "opacity:0;transform:scale(1)")], dur=2.2, timing="ease-out",
                         extra_css=f"animation-delay:-{rnd.uniform(0, 2.2):.2f}s")
        ripples.append(f'<ellipse class="{rp}" cx="{x:.1f}" cy="{y:.1f}" rx="{12 * sc:.1f}" ry="{3 * sc:.1f}" fill="none" stroke="#dff2ff" stroke-width="1.1"/>')
    out.append(f'<g class="{rise}">{reflection}<rect x="{px}" y="{wt:.1f}" width="{pw}" height="{ph * .8:.0f}" fill="url(#waterbody)"/>'
               f'<g clip-path="url(#waterclip)">{"".join(ripples)}</g><g class="{wv}"><path d="{waves}" stroke="#e8f6ff" stroke-width="1.5" fill="none" stroke-opacity=".85"/></g></g>')
    for i in range(55):
        x, y = P(rnd.uniform(-.05, 1.0), rnd.uniform(-.1, .9))
        fall = t.keyframes([(0, "transform:translate(0px,0px);opacity:0"), (.1, "opacity:.5"), (.9, "opacity:.5"), (1.0, "transform:translate(-18px,100px);opacity:0")],
                           dur=1.0, timing="linear", extra_css=f"animation-delay:-{rnd.uniform(0, 1):.2f}s")
        out.append(f'<line class="{fall}" x1="{x:.1f}" y1="{y:.1f}" x2="{x - 3:.1f}" y2="{y + 14:.1f}" stroke="#eef6ff" stroke-width="1"/>')
    return "".join(out)


TARGET, SHIP = (.585, .64), (.728, .385)


def resq_overlay(t, px, py, pw, ph, P):
    out = []
    sx, sy = P(.675, .12)
    for i in range(4):
        st = STEPS[0] + .6 + i * .7
        ring = t.keyframes([(0, "opacity:0;transform:scale(.1)"), (st, "opacity:0;transform:scale(.1)"), (st + .05, "opacity:.95;transform:scale(.1)"),
                            (st + 2.4, "opacity:0;transform:scale(1)"), (T, "opacity:0;transform:scale(1)")], timing="ease-out")
        out.append(f'<ellipse class="{ring}" cx="{sx:.1f}" cy="{sy:.1f}" rx="{pw * .45:.0f}" ry="{ph * .16:.0f}" fill="none" stroke="{LIME}" stroke-width="2.4"/>')
    cur = TARGET
    for li, a in enumerate([STEPS[1] + .2, STEPS[1] + 1.8, STEPS[1] + 3.4]):
        cx_, cy_ = int(cur[0] * 4), int(cur[1] * 4)
        cell = P(cx_ / 4, cy_ / 4)
        ccx, ccy = P((cx_ + .5) / 4, (cy_ + .5) / 4)
        grid = "".join(f'<line x1="{P(i / 4, 0)[0]:.1f}" y1="{py}" x2="{P(i / 4, 0)[0]:.1f}" y2="{py + ph}" stroke="#fff" stroke-opacity=".6"/>'
                       f'<line x1="{px}" y1="{P(0, i / 4)[1]:.1f}" x2="{px + pw}" y2="{P(0, i / 4)[1]:.1f}" stroke="#fff" stroke-opacity=".6"/>' for i in range(1, 4))
        hi = f'<rect x="{cell[0]:.1f}" y="{cell[1]:.1f}" width="{pw / 4:.1f}" height="{ph / 4:.1f}" fill="{LIME}" fill-opacity=".22" stroke="{LIME}" stroke-width="2.5"/>'
        b = a + 1.6 if li < 2 else STEPS[2] - .2
        zoom = t.keyframes([(0, "opacity:0;transform:scale(1)"), (a, "opacity:0;transform:scale(1)"), (a + .3, "opacity:1;transform:scale(1)"), (b - .4, "opacity:1;transform:scale(1)"),
                            (b, f"opacity:0;transform:scale({4 if li < 2 else 1.3})"), (T, "opacity:0;transform:scale(1)")], timing="cubic-bezier(.5,0,.2,1)",
                           origin=f"{ccx:.0f}px {ccy:.0f}px", box="view-box")
        out.append(f'<g class="{zoom}"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#000" fill-opacity=".16"/>{grid}{hi}</g>')
        cur = (cur[0] * 4 - cx_, cur[1] * 4 - cy_)
    tx, ty = P(*TARGET)
    pin = (f'<path d="M{tx},{ty - 34} C{tx - 13},{ty - 34} {tx - 16},{ty - 20} {tx - 16},{ty - 16} C{tx - 16},{ty - 6} {tx},{ty + 4} {tx},{ty + 4} C{tx},{ty + 4} {tx + 16},{ty - 6} {tx + 16},{ty - 16} '
           f'C{tx + 16},{ty - 20} {tx + 13},{ty - 34} {tx},{ty - 34} Z" fill="{LIME}" stroke="#000" stroke-width="1.4"/><circle cx="{tx}" cy="{ty - 18}" r="5.5" fill="#000"/>')
    out.append(g(on(t, STEPS[2] + .2, IR_A, rise=30), pin))
    shx, shy = P(*SHIP)
    L = 420
    draw = t.keyframes([(0, f"stroke-dashoffset:{L}"), (STEPS[2] + 1.0, f"stroke-dashoffset:{L}"), (STEPS[2] + 4.0, "stroke-dashoffset:0"), (T, "stroke-dashoffset:0")], timing="ease-in-out")
    out.append(g(on(t, STEPS[2] + 1.0, IR_A, rise=0), f'<path class="{draw}" d="M{shx:.1f},{shy:.1f} Q{(shx + tx) / 2 + 60:.1f},{(shy + ty) / 2:.1f} {tx:.1f},{ty - 6:.1f}" '
                                                       f'stroke="{LIME}" stroke-width="2.6" fill="none" stroke-dasharray="{L}" stroke-linecap="round"/><circle cx="{shx:.1f}" cy="{shy:.1f}" r="5" fill="{LIME}"/>'))
    return "".join(out)


def ram_overlay(t, px, py, pw, ph, P):
    lx, ly = P(.13, .245)
    t.defs.append('<radialGradient id="flame"><stop offset="0" stop-color="#fff2c4" stop-opacity=".95"/><stop offset=".35" stop-color="#ffd27a" stop-opacity=".45"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>')
    flick = t.keyframes([(0, "opacity:.65;transform:scale(1)"), (.6, "opacity:.9;transform:scale(1.08)"), (1.0, "opacity:.7;transform:scale(.96)"),
                         (1.8, "opacity:.95;transform:scale(1.1)"), (2.6, "opacity:.6;transform:scale(.98)"), (3.2, "opacity:.65;transform:scale(1)")], dur=3.2, timing="ease-in-out")
    return f'<circle class="{flick}" cx="{lx:.1f}" cy="{ly:.1f}" r="40" fill="url(#flame)"/>' + glow_on(t, lx, ly + 16, STEPS[1], STEPS[2], r=20)


def qalloc_overlay(t, px, py, pw, ph, P):
    cx, cy = P(.505, .665)
    t.defs.append('<radialGradient id="candle"><stop offset="0" stop-color="#fff4cf" stop-opacity=".85"/><stop offset=".3" stop-color="#ffd98a" stop-opacity=".35"/><stop offset="1" stop-color="#ffb24a" stop-opacity="0"/></radialGradient>')
    flick = t.keyframes([(0, "opacity:.6;transform:scale(1)"), (.7, "opacity:.85;transform:scale(1.07)"), (1.2, "opacity:.66;transform:scale(.97)"),
                         (2.0, "opacity:.9;transform:scale(1.1)"), (2.8, "opacity:.6;transform:scale(1)")], dur=2.8, timing="ease-in-out")
    return f'<circle class="{flick}" cx="{cx:.1f}" cy="{cy:.1f}" r="70" fill="url(#candle)"/>' + glow_on(t, *P(.487, .19), STEPS[3], STEPS[3] + 4.8, r=22)


LAPTOP, TABLET, PHONE = (580, 390), (560, 404), (280, 571)
ROOMS = {}
ROOMS["room-1-kaaval"] = dict(
    name="room-1-kaaval", room="1", gallery=("Gallery I", "The Inspectors"), wing="putty", here="1", side="left",
    src="museum-gisze.jpg", pw=390, px_w=840, q=70, device="laptop", device_size=LAPTOP, screen=kaaval_screen,
    plaque=[("Hans Holbein the Younger", 12.5, "sans-m"), ("The Merchant Georg Gisze, 1532", 16, "display")],
    steps=["Sign in with a passkey", "Every request is signed", "A stolen cookie is replayed", "Refused, logged and explained"],
    info=dict(title="KAAVAL", tagline="A stolen cookie is worthless here.",
              body="Phishing kits steal the session cookie after you log in. KAAVAL binds every session to a key your browser can never export, and checks a fresh signature on every request, so a stolen cookie gets nowhere.",
              meta="2026. Python, FastAPI, Web Crypto, WebAuthn.", credit="Team of four: Ajay (browser SDK), Rohith, Adhi and Sai.", link="github.com/Ajay-1011-git/KAAVAL"),
    overlay=kaaval_overlay, blueprint=kaaval_bp,
    alt="Room 1, KAAVAL. A laptop shows a passkey sign-in, signed requests, a stolen cookie being refused, and the incident explained, beside Holbein's merchant sealing his letters.")

ROOMS["room-2-codejury"] = dict(
    name="room-2-codejury", room="2", gallery=("Gallery I", "The Inspectors"), wing="putty", here="2", side="right",
    src="museum-syndics.jpg", pw=420, px_w=900, device="laptop", device_size=LAPTOP, screen=codejury_screen,
    plaque=[("Rembrandt van Rijn", 12.5, "sans-m"), ("The Syndics of the Drapers' Guild, 1662", 16, "display")],
    steps=["A test fails", "The fixer writes a patch", "The critic objects, the judge rules", "The sandbox decides"],
    info=dict(title="CodeJury", tagline="Three models argue. The sandbox decides.",
              body="A jury of models repairs Python bugs: a trained fixer proposes a patch, a critic attacks it, a judge rules, and nothing counts until it passes in an isolated sandbox. The selected judge passes 28 of 28 held-out checks.",
              meta="2026. Python, fine-tuned language models, an ARM64 sandbox, SQLite.", credit="Built with Sarvesh.", link="github.com/Ajay-1011-git/CodeJury"),
    overlay=codejury_overlay, blueprint=codejury_bp,
    alt="Room 2, CodeJury. A failing test, a fixer's patch, a critic and a judge, and a sandbox run that passes, beside Rembrandt's cloth inspectors.")

ROOMS["room-3-setu"] = dict(
    name="room-3-setu", room="3", gallery=("Gallery II", "Hands and Water"), wing="black", here="3", side="left",
    src="museum-matthew.jpg", pw=400, px_w=840, device="laptop", device_size=LAPTOP, screen=setu_screen,
    plaque=[("Caravaggio", 12.5, "sans-m"), ("The Calling of Saint Matthew, 1600", 16, "display")],
    steps=["Setu joins the call", "Signs become speech", "Speech becomes signs", "Unsure? It asks"],
    info=dict(title="Setu", tagline="An interpreter that joins your video call.",
              body="Setu sits in an ordinary call as a participant, turning Indian Sign Language into speech and speech into signs on a 3D avatar. When it is unsure of a sign, it asks instead of guessing. 40 signs at 76.1% held-out accuracy.",
              meta="2026. Python, hand landmarks, a learned sign classifier, a 3D avatar, OBS.", credit="Solo build for hack '26.", link="github.com/Ajay-1011-git/Gestura"),
    overlay=setu_overlay, blueprint=setu_bp,
    alt="Room 3, Setu. A video call where Setu joins, voices a signer, signs for a speaker, and asks when unsure, beside Caravaggio's pointing hands.")

ROOMS["room-4-flood"] = dict(
    name="room-4-flood", room="4", gallery=("Gallery II", "Hands and Water"), wing="black", here="4", side="right",
    src="museum-rainy-day.jpg", pw=420, px_w=900, q=70, defs=flood_defs, device="tablet", device_size=TABLET, screen=flood_screen,
    plaque=[("Gustave Caillebotte", 12.5, "sans-m"), ("Paris Street; Rainy Day, 1877", 16, "display")],
    steps=["31 forecasts arrive", "Water is simulated on campus", "Buildings ranked by risk", "A warning in six languages"],
    info=dict(title="Hyperlocal flood prediction", tagline="Seventy-two hours of warning, street by street.",
              body="A 31-member global weather forecast is carried down to a metre-scale simulation of the VIT Vellore campus, stepped by a shallow-water GNN on 7,458 mesh nodes, then turned into risk rankings and a government-format alert. Missing data is flagged, never invented.",
              meta="2026. Python, FastAPI, NOAA GEFS, CartoDEM, a shallow-water GNN, React Three Fiber.", credit="By Ajay M.", link="github.com/Ajay-1011-git/Hyper-Local-Flood-prediction"),
    overlay=flood_overlay, blueprint=flood_bp,
    alt="Room 4, flood prediction. A tablet shows rainfall forecasts, water spreading across campus, buildings ranked by risk and a warning, while Caillebotte's rainy Paris street floods.")

ROOMS["room-5-resqpin"] = dict(
    name="room-5-resqpin", room="5", gallery=("Gallery II", "Hands and Water"), wing="black", here="5", side="left",
    src="museum-medusa.jpg", pw=580, px_w=1100, q=68, device="phone", device_size=PHONE, screen=resq_screen, dark_screen=True,
    plaque=[("Théodore Géricault", 12.5, "sans-m"), ("The Raft of the Medusa, 1819", 16, "display")],
    steps=["One tap sends an SOS", "GPS becomes a DIGIPIN", "One officer is assigned", "Family follows live"],
    info=dict(title="ResQPIN", tagline="An SOS nobody can misread.",
              body="One tap sends an SOS with a 10-character DIGIPIN instead of raw coordinates. Firestore assigns exactly one officer, and the victim, the officer and the family follow each other on one live map. A silent panic mode fires from the volume button.",
              meta="Dart, Flutter, Firebase, Google Maps, Kotlin.", link="github.com/Ajay-1011-git/resQPIN"),
    overlay=resq_overlay, blueprint=resq_bp,
    alt="Room 5, ResQPIN. A phone sends an SOS, turns GPS into a DIGIPIN, assigns an officer and alerts the family, while the raft's survivors are located and a ship is routed to them.")

ROOMS["room-6-ramwise"] = dict(
    name="room-6-ramwise", room="6", gallery=("Gallery III", "The New Wing"), wing="new", here="6", side="left",
    src="museum-mnemosyne.jpg", pw=250, px_w=520, crop=(.09, .05, .91, .935), gap=150, device="phone", device_size=PHONE, screen=ram_screen,
    caption=("Dante Gabriel Rossetti", "Mnemosyne, 1881"),
    steps=["It learns your routine", "It predicts the next app", "It keeps that app warm", "Apps open faster"],
    info=dict(title="RAMWise", tagline="Your next app, already in memory.",
              body="Android evicts apps with plain LRU. RAMWise predicts the next app with a Transformer and lets a PPO agent place apps across hot, warm and cold tiers. In its benchmark, launches are 65.5% faster and the hit rate rises from 0.55 to 0.88.",
              meta="2026. Python, a Transformer, PPO reinforcement learning, React.", credit="Made during an internship at KnackForge Soft Solutions.", link="github.com/Ajay-1011-git/RAMWise"),
    overlay=ram_overlay, blueprint=ram_bp,
    alt="Room 6, RAMWise. A phone learns a morning routine, predicts the next app, preloads it and opens it faster, beside Mnemosyne, goddess of memory.")

ROOMS["room-7-qalloc"] = dict(
    name="room-7-qalloc", room="7", gallery=("Gallery III", "The New Wing"), wing="new", here="7", side="right",
    src="museum-airpump.jpg", pw=420, px_w=900, device="laptop", device_size=LAPTOP, screen=qalloc_screen,
    caption=("Joseph Wright of Derby", "An Experiment on a Bird in the Air Pump, 1768"),
    steps=["A QAOA circuit comes in", "Qubits placed on the chip", "Rewritten into a shorter circuit", "Compiled for the hardware"],
    info=dict(title="QALLOC", tagline="Quantum circuits, placed well and cut short.",
              body="A quantum compiler for QAOA circuits. It learns where to place each logical qubit on a real chip, taking the chip's wiring into account, then rewrites the circuit into an equivalent that is cheaper to run.",
              meta="2026. Python, machine learning, quantum circuits.", credit="Research supervised by Prof. M. Bhuvaneswari, VIT."),
    overlay=qalloc_overlay, blueprint=qalloc_bp,
    alt="Room 7, QALLOC. A compiler takes a QAOA circuit, places its qubits on a chip and rewrites it shorter, beside Wright's air-pump experiment by candlelight.")
