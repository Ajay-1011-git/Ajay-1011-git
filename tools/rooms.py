"""The seven rooms. Each is a wall elevation: painting, its light, an animated layer of the
project told on top of the painting, and an infrared pass that reveals the system underneath."""
import math, random

from lib import *

T = 18.0
IR_START, IR_SWEEP, IR_END = 11.2, 3.6, 17.6

WINGS = {
    # wall, grain?, floor, text ink, muted ink, frame style, light warmth
    "putty": dict(wall=PUTTY, grain=True, floor="wood", ink=INK, mute=GRAPHITE, frame="walnut", dark=False),
    "black": dict(wall="#0d0d0c", grain=True, floor="dark", ink="#f2f0ea", mute="#9c9a94", frame="walnut", dark=True),
    "new": dict(wall=PLATE, grain=False, floor="concrete", ink=INK, mute="#5f6368", frame="none", dark=False),
}


def P_of(x, y, w, h):
    return lambda fx, fy: (x + fx * w, y + fy * h)


def bp_box(t, x, y, w, h, label, sub=None, size=14):
    out = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{min(h / 2, 10):.1f}" fill="#0b0f05" fill-opacity=".55" stroke="{LIME}" stroke-width="1.6"/>']
    ty = y + h / 2 + (size * .35 if not sub else -2)
    out.append(t.text(x + w / 2, ty, label, size, "sans-m", LIME, "middle"))
    if sub:
        out.append(t.text(x + w / 2, ty + 16, sub, 11.5, "sans", LIME, "middle", extra='fill-opacity=".75"'))
    return "".join(out)


def bp_arrow(x1, y1, x2, y2, dashed=False):
    a = math.atan2(y2 - y1, x2 - x1)
    hx, hy = x2 - 9 * math.cos(a), y2 - 9 * math.sin(a)
    l, r = (hx + 5 * math.cos(a + 1.57), hy + 5 * math.sin(a + 1.57)), (hx + 5 * math.cos(a - 1.57), hy + 5 * math.sin(a - 1.57))
    da = ' stroke-dasharray="4 4"' if dashed else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="{LIME}" stroke-width="1.5"{da}/>'
            f'<path d="M{x2:.1f},{y2:.1f} L{l[0]:.1f},{l[1]:.1f} L{r[0]:.1f},{r[1]:.1f} Z" fill="{LIME}"/>')


def ir_layer(t, px, py, pw, ph, blueprint, base_use='<use href="#P"/>'):
    """Infrared sweep: a scan line crosses the painting and leaves the system drawing behind it."""
    t.defs.append(ir_filter("ir"))
    a, b, c = IR_START / T, (IR_START + IR_SWEEP) / T, IR_END / T
    t.defs.append(f'<clipPath id="irc"><rect x="{px}" y="{py}" width="0" height="{ph}">'
                  f'<animate attributeName="width" dur="{T}s" repeatCount="indefinite" calcMode="spline" '
                  f'values="0;0;{pw};{pw};0" keyTimes="0;{a:.4f};{b:.4f};{c + .015:.4f};1" '
                  f'keySplines="0 0 1 1;.45 0 .25 1;0 0 1 1;0 0 1 1"/></rect></clipPath>')
    fade = t.window(IR_START - .05, IR_END, .25, 0)
    scan = (f'<rect x="{px - 2}" y="{py}" width="4" height="{ph}" fill="{LIME}" filter="url(#scanglow)">'
            f'<animate attributeName="x" dur="{T}s" repeatCount="indefinite" calcMode="spline" '
            f'values="{px - 2};{px - 2};{px + pw - 2};{px + pw - 2}" keyTimes="0;{a:.4f};{b:.4f};1" keySplines="0 0 1 1;.45 0 .25 1;0 0 1 1"/></rect>')
    scan_vis = t.window(IR_START, IR_START + IR_SWEEP + .25, .2, 0)
    t.defs.append('<filter id="scanglow" x="-400%" y="0" width="900%" height="100%"><feGaussianBlur stdDeviation="5" result="b"/>'
                  '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    tag_vis = t.window(IR_START + 1.2, IR_END, .4, 6)
    tag = pill(t, px + 16, py + ph - 26, "Infrared: the system under the paint", pip=LIME, size=13)
    return (f'<g class="{fade}"><g clip-path="url(#irc)"><g filter="url(#ir)">{base_use}</g>{blueprint}</g>'
            f'<g class="{scan_vis}">{scan}</g><g class="{tag_vis}">{tag}</g></g>')


def wall_text(t, x, y, w, info, wing):
    ink, mute = WINGS[wing]["ink"], WINGS[wing]["mute"]
    out = []
    size = 58 if measure(info["title"], 58, "display") <= w else 44
    lines = wrap(info["title"], size, "display", w)
    for i, l in enumerate(lines):
        out.append(t.text(x, y + size * .82 + i * size * .95, l, size, "display", ink))
    yy = y + size * .82 + (len(lines) - 1) * size * .95 + 34
    out.append(t.text(x, yy, info["meta"], 15.5, "sans-m", mute))
    yy += 22
    s, n = t.para(x, yy, info["medium"], 15.5, "sans", mute, w, 21)
    out.append(s); yy += n * 21 + 22
    s, n = t.para(x, yy + 6, info["body"], 20, "sans", ink, w, 28.5)
    out.append(s); yy += n * 28.5 + 14
    if info.get("fact"):
        out.append(f'<rect x="{x}" y="{yy}" width="3" height="{len(wrap(info["fact"], 17, "sans-m", w - 18)) * 24 + 4}" fill="{LIME if wing != "new" else INK}"/>')
        s, n = t.para(x + 16, yy + 18, info["fact"], 17, "sans-m", ink, w - 18, 24)
        out.append(s); yy += n * 24 + 26
    s, n = t.para(x, yy + 8, info["credit"], 15.5, "sans", mute, w, 21)
    out.append(s); yy += n * 21 + 18
    if info.get("link"):
        lw = measure(info["link"], 15.5, "sans-m")
        out.append(t.text(x, yy + 8, info["link"], 15.5, "sans-m", ink))
        out.append(f'<rect x="{x}" y="{yy + 14}" width="{lw * .965:.0f}" height="1.5" fill="{ink}"/>')
        yy += 26
    return "".join(out), yy - y


def build_room(cfg):
    wing = cfg["wing"]; S = WINGS[wing]
    pw = cfg["pw"]
    if cfg.get("src"):
        uri, (iw, ih) = jpeg(cfg["src"], cfg.get("px_w", 1000), cfg.get("crop"), cfg.get("q", 72))
        ph = round(pw * ih / iw)
    else:
        uri, ph = None, cfg["ph"]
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
    H = int(max(py + ph + 40 + plaque_h, top + wh) + 120)
    floor_h = 64
    t.h = H
    if uri:
        t.defs.append(f'<image id="P" width="{pw}" height="{ph}" href="{uri}" xlink:href="{uri}" preserveAspectRatio="none"/>')
    if cfg.get("defs"):
        t.defs.append(cfg["defs"](t, pw, ph))
    t.defs.append(f'<clipPath id="pclip"><rect x="{px}" y="{py}" width="{pw}" height="{ph}"/></clipPath>')
    P = P_of(px, py, pw, ph)

    t.add(wall(t, S["wall"], H, grain=S["grain"]))
    if wing == "new":  # ceiling track and a soft spot
        t.add(f'<rect x="0" y="0" width="{W}" height="10" fill="#d6d8dc"/><rect x="0" y="10" width="{W}" height="1" fill="#c9cbcf"/>')
    t.add(room_plate(t, 96, 52, cfg["room"], cfg["gallery"], S["dark"]))
    t.add(mini_plan(t, W - 96 - 115, 48, cfg["here"], scale=1.15, dark=S["dark"]))
    # light
    if wing == "new":
        t.add(track_light(t, px + pw / 2, py, pw))
    else:
        t.add(picture_light(t, px + pw / 2, py - 18, pw, dark=S["dark"], cone_h=ph * .9))
    t.add(frame(px, py, pw, ph, S["frame"]))
    reveal = t.once([(0, "opacity:0;transform:scale(.985)"), (100, "opacity:1;transform:none")], 1.4, .35)
    base = cfg["base"](t, pw, ph) if callable(cfg.get("base")) else cfg.get("base", '<use href="#P"/>')
    t.add(f'<g class="{reveal}"><g transform="translate({px},{py})">{base}</g></g>')
    # project layer on top of the painting
    t.add(f'<g clip-path="url(#pclip)">{cfg["overlay"](t, px, py, pw, ph, P)}</g>')
    bp = cfg["blueprint"](t, px, py, pw, ph, P)
    t.add(ir_layer(t, px, py, pw, ph, bp, base_use=f'<g transform="translate({px},{py})">{cfg.get("ir_base", base) if not callable(cfg.get("ir_base")) else cfg["ir_base"](t, pw, ph)}</g>'))
    if wing == "new" and cfg.get("caption"):
        cap = cfg["caption"]
        t.add(t.text(px, py + ph + 34, cap[0], 14, "sans-m", INK) + t.text(px, py + ph + 54, cap[1], 14, "sans", "#5f6368"))
    elif wing != "new":
        s, h = brass_plaque(t, px + pw / 2, py + ph + 40, cfg["plaque"])
        t.add(s)
    if cfg.get("after"):
        t.add(cfg["after"](t, px, py, pw, ph, P, H))
    t.add(ws)
    t.add(floor(t, H - floor_h, floor_h, S["floor"]))
    return t.save(cfg["alt"])


def track_light(t, cx, py, pw):
    lid = t.uid("tl")
    t.defs.append(f'<linearGradient id="{lid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    on = t.once([(0, "opacity:0"), (100, "opacity:1")], 1.6, .2)
    return (f'<g class="{on}"><path d="M{cx - 10},{34} L{cx - pw * .55:.0f},{py + 40} L{cx + pw * .55:.0f},{py + 40} L{cx + 10},{34} Z" fill="url(#{lid})" opacity=".5"/></g>'
            f'<rect x="{cx - 2}" y="10" width="4" height="10" fill="#222"/><rect x="{cx - 13}" y="18" width="26" height="18" rx="4" fill="#111"/>'
            f'<ellipse cx="{cx}" cy="36" rx="10" ry="2.5" fill="#fffbe8"/>')


# ═════════════════════════════ Room 1 · KAAVAL ═════════════════════════════
def kaaval_overlay(t, px, py, pw, ph, P):
    out = []
    hx, hy = P(.775, .80)
    out.append(annotate(t, hx, hy, *P(.08, .935), "Every request signed with the session key", .8, 4.4))
    # the seal pressing into the letter
    sx, sy = P(.80, .785)
    stamp = t.keyframes([(0, "opacity:0;transform:scale(2.2)"), (1.7, "opacity:0;transform:scale(2.2)"), (2.15, "opacity:1;transform:scale(1)"),
                         (4.3, "opacity:1;transform:scale(1)"), (4.7, "opacity:0;transform:scale(1)"), (T, "opacity:0;transform:scale(1)")], timing=EASE)
    out.append(f'<g transform="translate({sx:.1f},{sy:.1f})"><g class="{stamp}"><circle r="15" fill="{LIME}" fill-opacity=".92"/>'
               f'<circle r="10" fill="none" stroke="#000" stroke-opacity=".6" stroke-width="1.4"/><path d="M-4,0 l3,3 l6,-7" stroke="#000" stroke-width="2" fill="none"/></g></g>')
    out.append(annotate(t, *P(.875, .395), *P(.30, .275), "Its key can never leave the browser", 4.8, 8.4, side="start"))
    # a forged letter slides in, gets checked and turns to ash
    gx, gy = P(.60, .655)
    slide = t.keyframes([(0, "opacity:0;transform:translate(160px,-10px) rotate(8deg)"), (8.2, "opacity:0;transform:translate(160px,-10px) rotate(8deg)"),
                         (8.3, "opacity:1;transform:translate(160px,-10px) rotate(8deg)"), (9.0, "opacity:1;transform:translate(0,0) rotate(-6deg)"),
                         (10.2, "opacity:1;transform:translate(0,0) rotate(-6deg)"), (10.6, "opacity:0;transform:translate(0,-6px) rotate(-6deg) scale(.96)"),
                         (T, "opacity:0;transform:translate(160px,-10px)")], timing=EASE)
    letter = (f'<rect x="-46" y="-30" width="92" height="60" rx="3" fill="#f3ead6" fill-opacity=".18" stroke="#f0a070" stroke-width="2" stroke-dasharray="5 4"/>'
              f'<path d="M-46,-30 L0,4 L46,-30" stroke="#f0a070" stroke-width="1.6" fill="none" stroke-dasharray="5 4"/>')
    out.append(f'<g transform="translate({gx:.1f},{gy:.1f})"><g class="{slide}">{letter}</g></g>')
    xmark = t.window(9.2, 10.4, .2, 0, scale=.5)
    out.append(f'<g class="{xmark}" transform="translate({gx:.1f},{gy:.1f})"><circle r="17" fill="#000" fill-opacity=".7"/>'
               f'<path d="M-6,-6 L6,6 M6,-6 L-6,6" stroke="#f0a070" stroke-width="2.6" stroke-linecap="round"/></g>')
    rnd = random.Random(4)
    for i in range(14):
        dx, dy = rnd.uniform(-44, 44), rnd.uniform(-26, 26)
        ash = t.keyframes([(0, "opacity:0;transform:translate(0,0)"), (10.3, "opacity:0;transform:translate(0,0)"), (10.45, "opacity:.9;transform:translate(0,0)"),
                           (12.0, f"opacity:0;transform:translate({rnd.uniform(-20, 20):.0f}px,{rnd.uniform(-70, -40):.0f}px)"), (T, "opacity:0")], timing="ease-out")
        out.append(f'<rect class="{ash}" x="{gx + dx:.1f}" y="{gy + dy:.1f}" width="{rnd.uniform(2, 5):.1f}" height="{rnd.uniform(2, 5):.1f}" fill="#d9c7a4"/>')
    k = t.window(9.0, 11.0, .4, 8)
    out.append(f'<g class="{k}">' + pill(t, *P(.08, .515), "Stolen cookie, no key: refused", pip="#f0a070") + "</g>")
    return "".join(out)


def kaaval_bp(t, px, py, pw, ph, P):
    o = []
    bw, bh = pw * .40, 46
    b1 = P(.06, .07); b2 = P(.54, .07)
    o.append(bp_box(t, *b1, bw, bh, "Browser SDK", "WebAuthn, Web Crypto"))
    o.append(bp_box(t, *b2, bw, bh, "Session key pair", "P-256, non-exportable"))
    o.append(bp_arrow(b2[0], b2[1] + bh / 2, b1[0] + bw + 2, b1[1] + bh / 2))
    g = P(.25, .33)
    o.append(bp_box(t, *g, pw * .5, 58, "Gateway", "nonce, sequence, freshness, signature"))
    o.append(bp_arrow(b1[0] + bw / 2, b1[1] + bh, b1[0] + bw / 2, g[1] - 2))
    a = P(.06, .62); r = P(.56, .62)
    o.append(bp_box(t, *a, pw * .36, 44, "Your app"))
    o.append(bp_box(t, *r, pw * .38, 44, "Refused and logged"))
    o.append(bp_arrow(g[0] + pw * .12, g[1] + 58, a[0] + pw * .18, a[1] - 2))
    o.append(bp_arrow(g[0] + pw * .38, g[1] + 58, r[0] + pw * .19, r[1] - 2, dashed=True))
    rd = P(.06, .80); db = P(.56, .80)
    o.append(bp_box(t, *rd, pw * .36, 44, "Radar"))
    o.append(bp_box(t, *db, pw * .38, 44, "Dashboard and narrator"))
    o.append(bp_arrow(r[0] + pw * .19, r[1] + 44, db[0] + pw * .19, db[1] - 2))
    o.append(bp_arrow(r[0] + 10, r[1] + 44, rd[0] + pw * .30, rd[1] - 2, dashed=True))
    return "".join(o)


# ═════════════════════════════ Room 2 · CodeJury ═══════════════════════════
def codejury_overlay(t, px, py, pw, ph, P):
    out = []
    # code card resting on the tablecloth
    cx, cy = P(.03, .755)
    cw, ch = pw * .60, 98
    rise = t.keyframes([(0, "opacity:0;transform:translateY(14px)"), (.6, "opacity:0;transform:translateY(14px)"), (1.3, "opacity:1;transform:none"),
                        (10.9, "opacity:1;transform:none"), (11.3, "opacity:0;transform:none"), (T, "opacity:0")], timing=EASE)
    code = [("def mean(xs):", None), ("    return sum(xs) / len(xs)", "bug"), ("    return sum(xs) / len(xs) if xs else 0.0", "fix")]
    body = [f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cw:.1f}" height="{ch}" rx="12" fill="#000" fill-opacity=".86"/>',
            t.text(cx + 16, cy + 24, "jury/case_0412.py", 12, "sans-m", "#9c9a94")]
    body.append(t.text(cx + 16, cy + 50, code[0][0], 14, "type", "#f2f0ea"))
    bug = t.window(1.0, 8.9, .3, 0)
    fix = t.window(8.9, 11.3, .3, 0)
    body.append(f'<g class="{bug}">' + t.text(cx + 16, cy + 72, code[1][0], 14, "type", "#f2f0ea") + "</g>")
    hl = t.window(3.9, 8.9, .3, 0)
    body.append(f'<g class="{hl}"><rect x="{cx + 16 + measure("    return sum(xs) / ", 14, "type"):.1f}" y="{cy + 76}" width="{measure("len(xs)", 14, "type"):.1f}" height="2" fill="#f0a070"/>'
                + t.text(cx + cw - 14, cy + 72, "n = 0", 12, "sans-m", "#f0a070", "end") + "</g>")
    body.append(f'<g class="{fix}">' + t.text(cx + 16, cy + 72, code[2][0], 14, "type", LIME) + "</g>")
    out.append(f'<g class="{rise}">{"".join(body)}</g>')
    # the jury, speaking in turn
    out.append(annotate(t, *P(.415, .505), *P(.05, .10), "Fixer: here is a patch", 1.2, 4.6))
    out.append(annotate(t, *P(.795, .43), *P(.97, .10), "Critic: it breaks on an empty list", 3.9, 7.6, side="end"))
    out.append(annotate(t, *P(.295, .355), *P(.05, .215), "Judge: revise it, then run the sandbox", 6.6, 10.4))
    # verdict stamp
    sx, sy = cx + cw - 64, cy - 4
    thump = t.keyframes([(0, "opacity:0;transform:rotate(-9deg) scale(1.7)"), (9.3, "opacity:0;transform:rotate(-9deg) scale(1.7)"),
                         (9.6, "opacity:1;transform:rotate(-9deg) scale(1)"), (11.0, "opacity:1;transform:rotate(-9deg) scale(1)"),
                         (11.3, "opacity:0;transform:rotate(-9deg) scale(1)"), (T, "opacity:0;transform:rotate(-9deg) scale(1.7)")], timing=EASE)
    sw = measure("Passed sandbox", 14, "sans-m") + 26
    out.append(f'<g transform="translate({sx:.1f},{sy:.1f})"><g class="{thump}"><rect x="{-sw / 2:.1f}" y="-17" width="{sw:.1f}" height="34" rx="17" fill="{LIME}"/>'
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
    x1, y1 = P(.375, .12)
    o.append(f'<path d="M{x1 + bw / 2:.1f},{y1 - 2:.1f} C{x1 + bw / 2:.1f},{y1 - 26:.1f} {P(.05, 0)[0] + bw / 2:.1f},{y1 - 26:.1f} {P(.05, 0)[0] + bw / 2:.1f},{y1 - 4:.1f}" fill="none" stroke="{LIME}" stroke-width="1.4" stroke-dasharray="4 4"/>')
    o.append(t.text(*P(.215, .055), "objection", 11.5, "sans", LIME, "middle"))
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


ROOMS = {}

ROOMS["room-1-kaaval"] = dict(
    name="room-1-kaaval", room="1", gallery=("Gallery I", "The Inspectors"), wing="putty", here="1", side="left",
    src="museum-gisze.jpg", pw=520, px_w=900, q=68,
    plaque=[("Hans Holbein the Younger", 12.5, "sans-m"), ("The Merchant Georg Gisze, 1532", 16, "display")],
    info=dict(title="KAAVAL", meta="2026", medium="Python, FastAPI, Web Crypto, WebAuthn",
              body="A stolen session cookie should be worthless. KAAVAL binds every login to a key pair the browser creates and can never export, then asks for a fresh signature on every request, with a single-use nonce, a rising sequence number and a short freshness window. A cookie lifted off the wire has no key behind it, so the gateway refuses it.",
              fact="The merchant keeps his letters sealed. KAAVAL seals every request.",
              credit="Team of four: Ajay (browser SDK), Rohith, Adhi and Sai.",
              link="github.com/Ajay-1011-git/KAAVAL"),
    overlay=kaaval_overlay, blueprint=kaaval_bp,
    alt="Room 1, KAAVAL. Holbein's merchant seals a letter; a forged one without a key is refused and turns to ash.")

ROOMS["room-2-codejury"] = dict(
    name="room-2-codejury", room="2", gallery=("Gallery I", "The Inspectors"), wing="putty", here="2", side="right",
    src="museum-syndics.jpg", pw=660, px_w=1200,
    plaque=[("Rembrandt van Rijn", 12.5, "sans-m"), ("The Syndics of the Drapers' Guild, 1662", 16, "display")],
    info=dict(title="CodeJury", meta="2026", medium="Python, fine-tuned language models, isolated ARM64 sandbox, SQLite",
              body="A jury of models that repairs Python bugs. A trained fixer proposes a patch, a critic attacks it and a judge rules. Nothing counts until it has run in an isolated sandbox, and every argument is kept as evidence.",
              fact="The selected judge passes 28 of 28 held-out checks.",
              credit="Built with Sarvesh.",
              link="github.com/Ajay-1011-git/CodeJury"),
    overlay=codejury_overlay, blueprint=codejury_bp,
    alt="Room 2, CodeJury. Rembrandt's cloth inspectors argue over a Python patch until it passes the sandbox.")


# ═════════════════════════════ Room 3 · Setu ═══════════════════════════════
def det_box(t, x, y, w, h, color, cls):
    c = 12
    p = (f'M{x},{y + c} v{-c} h{c} M{x + w - c},{y} h{c} v{c} M{x + w},{y + h - c} v{c} h{-c} M{x + c},{y + h} h{-c} v{-c}')
    return (f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" fill-opacity=".08"/>'
            f'<path d="{p}" stroke="{color}" stroke-width="2.4" fill="none" stroke-linecap="round"/></g>')


def landmarks(t, pts, color, cls):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{color}"/>' for x, y in pts)
    return f'<g class="{cls}"><path d="{d}" stroke="{color}" stroke-width="1.3" fill="none" stroke-opacity=".8"/>{dots}</g>'


def subtitle(t, cx, y, s, cls):
    w = measure(s, 17, "sans-m") + 40
    return (f'<g class="{cls}"><rect x="{cx - w / 2:.1f}" y="{y - 21}" width="{w:.1f}" height="38" rx="10" fill="#000" fill-opacity=".74"/>'
            + t.text(cx, y + 4, s, 17, "sans-m", "#ffffff", "middle") + "</g>")


def setu_overlay(t, px, py, pw, ph, P):
    out = []
    # the light from the right, sweeping slowly along Caravaggio's beam
    poly = " ".join(f"{P(a, b)[0]:.1f},{P(a, b)[1]:.1f}" for a, b in [(.40, .45), (1.0, .25), (1.0, .66), (.40, .66)])
    t.defs.append(f'<clipPath id="beam"><polygon points="{poly}"/></clipPath>')
    t.defs.append('<linearGradient id="beamg" x1="0" x2="1"><stop offset="0" stop-color="#fff6dc" stop-opacity="0"/>'
                  '<stop offset=".5" stop-color="#fff6dc" stop-opacity=".22"/><stop offset="1" stop-color="#fff6dc" stop-opacity="0"/></linearGradient>')
    sweep = t.keyframes([(0, "transform:translateX(0)"), (7, f"transform:translateX({-pw * .75:.0f}px)"), (9, f"transform:translateX({-pw * .75:.0f}px)")], dur=9, timing="ease-in-out")
    bx, by = P(1.0, .2)
    out.append(f'<g clip-path="url(#beam)"><g class="{sweep}"><rect x="{bx - 40:.0f}" y="{by:.0f}" width="{pw * .32:.0f}" height="{ph * .5:.0f}" fill="url(#beamg)" transform="rotate(-18 {bx:.0f} {by:.0f})"/></g></g>')
    # sign one: the hand that points, read with confidence
    ax, ay = P(.615, .385)
    a = t.window(.8, 5.2, .4, 0, scale=1.15)
    out.append(det_box(t, ax, ay, pw * .095, ph * .075, LIME, a))
    lm = [P(.70, .435), P(.682, .425), P(.664, .418), P(.647, .412), P(.63, .408)]
    out.append(landmarks(t, lm, LIME, t.window(1.1, 5.2, .3, 0)))
    k = t.window(1.5, 5.2, .5, 8)
    out.append(f'<g class="{k}">' + pill(t, *P(.60, .30), "Sign read: you", pip=LIME) + "</g>")
    out.append(subtitle(t, *P(.5, .905), "“You.”", t.window(2.3, 5.2, .4, 6)))
    # sign two: Matthew's gesture, not certain, so Setu asks
    bx2, by2 = P(.29, .49)
    b = t.window(5.6, 10.8, .4, 0, scale=1.15)
    out.append(det_box(t, bx2, by2, pw * .09, ph * .085, "#f0a070", b))
    lm2 = [P(.345, .565), P(.33, .55), P(.318, .538), P(.31, .525)]
    out.append(landmarks(t, lm2, "#f0a070", t.window(5.9, 10.8, .3, 0)))
    k2 = t.window(6.3, 10.8, .5, 8)
    out.append(f'<g class="{k2}">' + pill(t, *P(.03, .40), "Not sure, so it asks instead of guessing", pip="#f0a070") + "</g>")
    out.append(subtitle(t, *P(.5, .905), "Did you mean “me”?", t.window(7.2, 10.9, .4, 6)))
    return "".join(out)


def setu_bp(t, px, py, pw, ph, P):
    o = []
    bw = pw * .27
    row1 = [(.04, "Webcam", None), (.365, "Hand landmarks", None), (.69, "Classifier", "40 signs, 510k params")]
    for fx, n, s in row1:
        o.append(bp_box(t, *P(fx, .08), bw, 50, n, s))
    for (a, *_), (b, *_) in zip(row1, row1[1:]):
        x1, y1 = P(a, .08); x2, _ = P(b, .08)
        o.append(bp_arrow(x1 + bw + 2, y1 + 25, x2 - 2, y1 + 25))
    d = P(.20, .32)
    o.append(bp_box(t, *d, pw * .60, 54, "Decide", "translate, clarify or refuse"))
    cx, cy = P(.69, .08)
    o.append(bp_arrow(cx + bw / 2, cy + 50, d[0] + pw * .45, d[1] - 2))
    sp = P(.20, .50)
    o.append(bp_box(t, *sp, pw * .60, 46, "Spoken English"))
    o.append(bp_arrow(d[0] + pw * .30, d[1] + 54, sp[0] + pw * .30, sp[1] - 2))
    row3 = [(.04, "Speech", None), (.365, "ISL gloss", None), (.69, "3D avatar", "into the call via OBS")]
    for fx, n, s in row3:
        o.append(bp_box(t, *P(fx, .72), bw, 50, n, s))
    for (a, *_), (b, *_) in zip(row3, row3[1:]):
        x1, y1 = P(a, .72); x2, _ = P(b, .72)
        o.append(bp_arrow(x1 + bw + 2, y1 + 25, x2 - 2, y1 + 25))
    return "".join(o)


# ═════════════════════════════ Room 4 · Flood ══════════════════════════════
WATER = "#9fd8ff"


def flood_defs(t, pw, ph):
    return ('<filter id="ripple" x="0" y="0" width="100%" height="100%">'
            '<feTurbulence type="fractalNoise" baseFrequency=".011 .016" numOctaves="2" seed="7" result="n">'
            '<animate attributeName="baseFrequency" dur="14s" repeatCount="indefinite" values=".011 .016;.013 .019;.011 .016"/></feTurbulence>'
            '<feDisplacementMap in="SourceGraphic" in2="n" scale="5" xChannelSelector="R" yChannelSelector="G">'
            '<animate attributeName="scale" dur="7s" repeatCount="indefinite" values="3;11;3" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
            '</feDisplacementMap></filter>')


def flood_overlay(t, px, py, pw, ph, P):
    out = []
    rnd = random.Random(11)
    # rain
    for i in range(46):
        x, y = P(rnd.uniform(-.05, 1.0), rnd.uniform(-.1, .9))
        fall = t.keyframes([(0, "transform:translate(0,0);opacity:0"), (.1, "opacity:.5"), (.8, "opacity:.5"), (.9, "transform:translate(-26px,120px);opacity:0")],
                           dur=.9, timing="linear", extra_css=f"animation-delay:-{rnd.uniform(0, .9):.2f}s")
        out.append(f'<line class="{fall}" x1="{x:.1f}" y1="{y:.1f}" x2="{x - 4:.1f}" y2="{y + 16:.1f}" stroke="#eef6ff" stroke-width="1"/>')
    # the computational mesh, drawn left to right
    cols, rows = 15, 7
    pts = {}
    for i in range(cols):
        for j in range(rows):
            fx = .05 + i * .9 / (cols - 1) + rnd.uniform(-.018, .018)
            fy = .40 + j * .50 / (rows - 1) + rnd.uniform(-.02, .02)
            pts[i, j] = P(fx, fy)
    edges = []
    for i in range(cols):
        for j in range(rows):
            if i + 1 < cols: edges.append(((i, j), (i + 1, j)))
            if j + 1 < rows: edges.append(((i, j), (i, j + 1)))
            if i + 1 < cols and j + 1 < rows:
                edges.append(((i, j), (i + 1, j + 1)) if (i + j) % 2 == 0 else ((i + 1, j), (i, j + 1)))
    bands = {}
    for a, b in edges:
        bands.setdefault(min(a[0], b[0]), []).append((a, b))
    for c, es in sorted(bands.items()):
        k = t.window(2.4 + c * .11, 11.0, .5, 0)
        d = "".join(f"M{pts[a][0]:.1f},{pts[a][1]:.1f} L{pts[b][0]:.1f},{pts[b][1]:.1f} " for a, b in es)
        out.append(f'<path class="{k}" d="{d}" stroke="{LIME}" stroke-width=".9" stroke-opacity=".7" fill="none"/>')
    # water spreading node to node from where the rain first gathers
    src = (2, 1)
    for (i, j), (x, y) in pts.items():
        hop = max(abs(i - src[0]), abs(j - src[1])) + abs(i - src[0]) * .35
        r = 2.4 + 4.2 * j / (rows - 1)
        k = t.window(4.4 + hop * .32, 11.0, .45, 0, scale=.1)
        out.append(f'<circle class="{k}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{WATER}" fill-opacity=".85"/>')
    # 72-hour timeline
    x0, yb = P(.05, .955); x1, _ = P(.70, .955)
    tl = t.window(4.0, 11.1, .4, 0)
    ticks = "".join(f'<line x1="{x0 + (x1 - x0) * f:.1f}" y1="{yb - 5}" x2="{x0 + (x1 - x0) * f:.1f}" y2="{yb + 5}" stroke="#fff" stroke-width="1.2"/>'
                    + t.text(x0 + (x1 - x0) * f, yb - 10, lab, 11.5, "sans-m", "#fff", "middle") for f, lab in [(0, "Now"), (1 / 3, "24 h"), (2 / 3, "48 h"), (1, "72 h")])
    head = t.keyframes([(0, "transform:translateX(0)"), (4.6, "transform:translateX(0)"), (10.6, f"transform:translateX({x1 - x0:.0f}px)"), (T, f"transform:translateX({x1 - x0:.0f}px)")], timing="linear")
    out.append(f'<g class="{tl}"><rect x="{x0 - 14:.1f}" y="{yb - 30:.1f}" width="{x1 - x0 + 28:.1f}" height="44" rx="10" fill="#000" fill-opacity=".55"/>'
               f'<line x1="{x0:.1f}" y1="{yb}" x2="{x1:.1f}" y2="{yb}" stroke="#fff" stroke-opacity=".6"/>{ticks}'
               f'<g class="{head}"><circle cx="{x0:.1f}" cy="{yb}" r="6" fill="{LIME}"/></g></g>')
    # depth gauge
    gx, gy0 = P(.95, .42); _, gy1 = P(.95, .90)
    rise = t.keyframes([(0, "transform:scaleY(0)"), (4.6, "transform:scaleY(0)"), (10.6, "transform:scaleY(.82)"), (11.0, "transform:scaleY(.82)"), (11.4, "transform:scaleY(0)"), (T, "transform:scaleY(0)")],
                       timing="ease-in-out", origin="50% 100%")
    gv = t.window(4.0, 11.2, .4, 0)
    out.append(f'<g class="{gv}"><rect x="{gx - 7:.1f}" y="{gy0:.1f}" width="14" height="{gy1 - gy0:.1f}" rx="7" fill="#000" fill-opacity=".55" stroke="#fff" stroke-opacity=".6"/>'
               f'<rect class="{rise}" x="{gx - 4:.1f}" y="{gy0 + 3:.1f}" width="8" height="{gy1 - gy0 - 6:.1f}" rx="4" fill="{WATER}"/>'
               + t.text(gx, gy0 - 10, "depth", 11.5, "sans-m", "#fff", "middle") + "</g>")
    out.append(annotate(t, *P(.55, .14), *P(.97, .07), "31-member GEFS ensemble, 72 hours out", .8, 4.2, side="end"))
    out.append(annotate(t, *pts[4, 2], *P(.03, .30), "Campus mesh: 7,458 nodes, 14,737 edges", 2.8, 6.4))
    out.append(annotate(t, *pts[10, 4], *P(.97, .30), "A shallow-water GNN steps the flood forward", 5.8, 9.2, side="end"))
    k = t.window(8.8, 11.1, .4, 8)
    out.append(f'<g class="{k}">' + pill(t, *P(.03, .07), "Risk ranked, CAP alert in six languages", pip=LIME) + "</g>")
    return "".join(out)


def flood_bp(t, px, py, pw, ph, P):
    o = []
    bw = pw * .40
    nodes = [(.05, .07, "Stage 1A: GEFS ensemble", "31 members, 72 hours"), (.55, .07, "Stage 1B: downscale", "CartoDEM terrain, ESP32 sensors"),
             (.30, .36, "Stage 2: shallow-water GNN", "solver as training data and fallback"),
             (.05, .65, "Stage 3: risk", "hazard x exposure x vulnerability"), (.55, .65, "Stage 4: 3D scene and alert", "CAP 1.2, six languages")]
    for fx, fy, n, s in nodes:
        o.append(bp_box(t, *P(fx, fy), bw, 54, n, s))
    a = P(.05, .07); b = P(.55, .07); c = P(.30, .36); d = P(.05, .65); e = P(.55, .65)
    o.append(bp_arrow(a[0] + bw + 2, a[1] + 27, b[0] - 2, b[1] + 27))
    o.append(bp_arrow(b[0] + bw * .4, b[1] + 54, c[0] + bw * .8, c[1] - 2))
    o.append(bp_arrow(c[0] + bw * .2, c[1] + 54, d[0] + bw * .6, d[1] - 2))
    o.append(bp_arrow(d[0] + bw + 2, d[1] + 27, e[0] - 2, e[1] + 27))
    return "".join(o)


# ═════════════════════════════ Room 5 · RAMWise ════════════════════════════
GLYPHS = [
    '<circle r="5" fill="none" stroke="{c}" stroke-width="2"/>', '<path d="M-5,4 L0,-5 L5,4 Z" fill="{c}"/>',
    '<path d="M-5,4 v-4 M0,4 v-9 M5,4 v-6" stroke="{c}" stroke-width="2.2" stroke-linecap="round"/>',
    '<path d="M-6,0 q3,-6 6,0 t6,0" stroke="{c}" stroke-width="2" fill="none"/>', '<rect x="-4.5" y="-4.5" width="9" height="9" rx="2" fill="{c}"/>',
    '<path d="M-5,-3 h10 M-5,1 h10 M-5,5 h6" stroke="{c}" stroke-width="2" stroke-linecap="round"/>', '<circle r="2.5" fill="{c}"/><circle r="6" fill="none" stroke="{c}" stroke-width="1.4"/>']
APPS = [(INK, PAPER), (LIME, INK), (PAPER, INK), (INK, LIME), (CHALK, INK), (LIME, INK), (INK, PAPER)]
TIERS = [("Hot", "Opens in 0.1 s"), ("Warm", "Opens in 0.4 s"), ("Cold", "Opens in 1.8 s")]
SLOTS = [0, 0, 1, 0, 2, 1, 2]


def ram_overlay(t, px, py, pw, ph, P):
    out = []
    lx, ly = P(.13, .245)
    t.defs.append('<radialGradient id="flame"><stop offset="0" stop-color="#fff2c4" stop-opacity=".95"/><stop offset=".35" stop-color="#ffd27a" stop-opacity=".45"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>')
    flick = t.keyframes([(0, "opacity:.65;transform:scale(1)"), (.4, "opacity:.9;transform:scale(1.08)"), (.7, "opacity:.7;transform:scale(.96)"),
                         (1.3, "opacity:.95;transform:scale(1.1)"), (1.8, "opacity:.6;transform:scale(.98)"), (2.4, "opacity:.65;transform:scale(1)")], dur=2.4, timing="ease-in-out")
    out.append(f'<circle class="{flick}" cx="{lx:.1f}" cy="{ly:.1f}" r="46" fill="url(#flame)"/>')
    out.append(annotate(t, lx, ly + 18, *P(.06, .60), "Memory's lamp", .8, 4.4))
    return "".join(out)


def ram_after(t, px, py, pw, ph, P, H):
    """Floating tiers beside the painting, and the apps that orbit her lamp before being placed."""
    out = []
    sx, sw = px + pw + 54, 236
    ys = [py + 150, py + 330, py + 510]
    for (n, s), y in zip(TIERS, ys):
        out.append(f'<rect x="{sx}" y="{y}" width="{sw}" height="54" rx="27" fill="{CHALK}" stroke="{PLATE}"/>')
        out.append(t.text(sx + 22, y + 34, n, 18, "sans-m", INK) + t.text(sx + 22, y + 78, s, 13, "sans", "#5f6368"))
    cx, cy = P(.5, .27)
    rx, ry = pw * .62, 46
    slot_count = [0, 0, 0]
    for i, ((bg, fg), g) in enumerate(zip(APPS, GLYPHS)):
        frames = [(0, "opacity:0;transform:translate(0,0) scale(.6)")]
        ph0 = i / len(APPS) * 2 * math.pi
        steps = 10
        for s in range(steps + 1):
            tt = .8 + s * (4.6 - .8) / steps
            a = ph0 + s * .55
            x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
            frames.append((tt, f"opacity:{0 if s == 0 else 1};transform:translate({x - cx:.0f}px,{y - cy:.0f}px)"))
        tier = SLOTS[i]
        k = slot_count[tier]; slot_count[tier] += 1
        tx, ty = sx + 104 + k * 40, ys[tier] + 27
        frames += [(5.0 + i * .12, f"opacity:1;transform:translate({x - cx:.0f}px,{y - cy:.0f}px)"),
                   (5.9 + i * .12, f"opacity:1;transform:translate({tx - cx:.0f}px,{ty - cy:.0f}px)"),
                   (10.9, f"opacity:1;transform:translate({tx - cx:.0f}px,{ty - cy:.0f}px)"),
                   (11.3, f"opacity:0;transform:translate({tx - cx:.0f}px,{ty - cy:.0f}px)"), (T, "opacity:0;transform:translate(0,0)")]
        k = t.keyframes(frames, timing=EASE)
        out.append(f'<g class="{k}"><g transform="translate({cx:.1f},{cy:.1f})"><rect x="-15" y="-15" width="30" height="30" rx="9" fill="{bg}" stroke="{INK}" stroke-opacity=".15"/>'
                   f'{g.format(c=fg)}</g></g>')
    out.append(f'<g class="{t.window(1.2, 4.8, .5, 8)}">' + pill(t, sx - 6, py + 76, "Transformer predicts the next app", pip=LIME) + "</g>")
    out.append(f'<g class="{t.window(5.2, 8.8, .5, 8)}">' + pill(t, sx - 6, py + 76, "PPO agent chooses the tier", pip=LIME) + "</g>")
    out.append(f'<g class="{t.window(8.6, 11.2, .5, 8)}">' + pill(t, sx - 6, py + 76, "Hit rate 0.55 to 0.88 vs LRU", pip=LIME) + "</g>")
    return "".join(out)


def ram_bp(t, px, py, pw, ph, P):
    o = []
    bw = pw * .84
    steps = [("Usage trace", None), ("Transformer", "next-app probabilities"), ("PPO agent", "RAM pressure, battery"), ("Hot, warm, cold", "three-tier cache"), ("React dashboard", None)]
    for i, (n, s) in enumerate(steps):
        x, y = P(.08, .06 + i * .19)
        o.append(bp_box(t, x, y, bw, 52, n, s))
        if i:
            o.append(bp_arrow(x + bw / 2, y - ph * .19 + 52 + 2, x + bw / 2, y - 2))
    return "".join(o)


# ═════════════════════════════ Room 6 · QALLOC ═════════════════════════════
LATTICE = [(x, y) for y in (.18, .50, .82) for x in [.10 + i * .1 for i in range(9)]] + [(.10 + i * .4, .34) for i in range(3)] + [(.30 + i * .4, .66) for i in range(2)]


def lattice_svg(pw, ph, glow=True):
    pts = [(fx * pw, fy * ph) for fx, fy in LATTICE]
    rows = [pts[0:9], pts[9:18], pts[18:27]]
    e = []
    for r in rows:
        e += list(zip(r, r[1:]))
    for i, (bx, by) in enumerate(pts[27:30]):
        e += [((bx, rows[0][0][1] + 0), (bx, by)), ((bx, by), (bx, rows[1][0][1]))]
    for bx, by in pts[30:32]:
        e += [((bx, rows[1][0][1]), (bx, by)), ((bx, by), (bx, rows[2][0][1]))]
    d = "".join(f"M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f} " for a, b in e)
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#0b0f05" stroke="{LIME}" stroke-width="1.6"/>' for x, y in pts)
    f = ' filter="url(#latglow)"' if glow else ""
    return f'<g{f}><path d="{d}" stroke="{LIME}" stroke-width="1.4" stroke-opacity=".8" fill="none"/>{dots}</g>', pts


SHEET_A = "M-16,-12 C{a1},-16 {a2},-8 {w16},-12 L{w20},{h46} C{c1},{h58} {c2},{h34} {c3},{h50} C{c4},{h62} {c5},{h36} -20,{h44} Z"
SHEET_B = "M-16,-12 C{a1},-16 {a2},-8 {w16},-12 L{w20},{l1} C{d1},{l2} {d2},{l3} {d3},{h50} C{c4},{h62} {c5},{h36} -20,{h44} Z"


def qalloc_defs(t, pw, ph):
    return ('<linearGradient id="sheet" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbfbfa"/><stop offset=".55" stop-color="#ecebe8"/><stop offset="1" stop-color="#d6d5d1"/></linearGradient>'
            '<linearGradient id="flap" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e4e3df"/><stop offset="1" stop-color="#c4c3be"/></linearGradient>'
            '<filter id="latglow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def qalloc_base(t, pw, ph):
    lat, pts = lattice_svg(pw, ph)
    q = []
    targets = [pts[16], pts[17], pts[31], pts[24], pts[25]]
    rnd = random.Random(3)
    for i, (x, y) in enumerate(targets):
        sx, sy = rnd.uniform(.1, .9) * pw, rnd.uniform(.1, .9) * ph
        k = t.keyframes([(0, f"transform:translate({sx - x:.0f}px,{sy - y:.0f}px)"), (4.6, f"transform:translate({sx - x:.0f}px,{sy - y:.0f}px)"),
                         (6.2 + i * .1, "transform:translate(0,0)"), (9.5, "transform:translate(0,0)"), (10.5, f"transform:translate({sx - x:.0f}px,{sy - y:.0f}px)"),
                         (T, f"transform:translate({sx - x:.0f}px,{sy - y:.0f}px)")], timing=EASE)
        q.append(f'<g class="{k}"><circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="{LIME}"/>' + t.text(x, y + 4.5, f"q{i}", 11.5, "sans-m", INK, "middle") + "</g>")
    v = dict(a1=pw * .3, a2=pw * .7, w16=pw + 16, w20=pw + 20, h46=ph + 46, c1=pw * .8, h58=ph + 58, c2=pw * .62, h34=ph + 34, c3=pw * .45,
             h50=ph + 50, c4=pw * .28, h62=ph + 62, c5=pw * .12, h36=ph + 36, h44=ph + 44,
             l1=ph * .18, d1=pw * .80, l2=ph * .42, d2=pw * .55, l3=ph * .74, d3=pw * .45)
    fmt = lambda s: s.format(**{k: f"{val:.0f}" for k, val in v.items()})
    A, B = fmt(SHEET_A), fmt(SHEET_B)
    kt = f"0;{4.0 / T:.3f};{5.0 / T:.3f};{8.8 / T:.3f};{9.8 / T:.3f};1"
    morph = (f'<animate attributeName="d" dur="{T}s" repeatCount="indefinite" values="{A};{A};{B};{B};{A};{A}" keyTimes="{kt}" '
             f'calcMode="spline" keySplines="0 0 1 1;.4 0 .2 1;0 0 1 1;.4 0 .2 1;0 0 1 1"/>')
    flapA = f"M{pw + 20:.0f},{ph + 46:.0f} L{pw + 20:.0f},{ph + 46:.0f} L{pw * .45:.0f},{ph + 50:.0f} Z"
    flapB = f"M{pw + 20:.0f},{ph * .18:.0f} L{pw * .98:.0f},{ph * .62:.0f} L{pw * .45:.0f},{ph + 50:.0f} Z"
    fmorph = (f'<animate attributeName="d" dur="{T}s" repeatCount="indefinite" values="{flapA};{flapA};{flapB};{flapB};{flapA};{flapA}" keyTimes="{kt}" '
              f'calcMode="spline" keySplines="0 0 1 1;.4 0 .2 1;0 0 1 1;.4 0 .2 1;0 0 1 1"/>')
    folds = "".join(f'<path d="M{pw * f:.0f},-10 C{pw * (f + .03):.0f},{ph * .35:.0f} {pw * (f - .04):.0f},{ph * .7:.0f} {pw * (f + .02):.0f},{ph + 44:.0f}" '
                    f'stroke="#000" stroke-opacity="{o}" stroke-width="{sw}" fill="none"/>' for f, o, sw in [(.16, .07, 10), (.33, .05, 16), (.52, .08, 8), (.66, .05, 18), (.84, .07, 9)])
    lights = "".join(f'<path d="M{pw * f:.0f},-10 C{pw * (f + .03):.0f},{ph * .35:.0f} {pw * (f - .04):.0f},{ph * .7:.0f} {pw * (f + .02):.0f},{ph + 44:.0f}" '
                     f'stroke="#fff" stroke-opacity=".7" stroke-width="3" fill="none"/>' for f in (.24, .44, .75))
    sway = t.keyframes([(0, "transform:skewX(0deg)"), (3, "transform:skewX(.5deg)"), (6, "transform:skewX(-.4deg)"), (9, "transform:skewX(0deg)")], dur=9, timing="ease-in-out", origin="50% 0%")
    return (f'<rect width="{pw}" height="{ph}" fill="#070906"/>{lat}{"".join(q)}'
            f'<g class="{sway}"><clipPath id="sheetclip"><path d="{A}">{morph}</path></clipPath>'
            f'<path d="{A}" fill="url(#sheet)">{morph}</path><g clip-path="url(#sheetclip)">{folds}{lights}</g>'
            f'<path d="{flapA}" fill="url(#flap)" stroke="#bdbcb7" stroke-width="1">{fmorph}</path></g>')


def qalloc_ir_base(t, pw, ph):
    return (f'<rect width="{pw}" height="{ph}" fill="#9c9c9a"/>'
            + "".join(f'<path d="M{pw * f:.0f},0 C{pw * (f + .03):.0f},{ph * .35:.0f} {pw * (f - .04):.0f},{ph * .7:.0f} {pw * (f + .02):.0f},{ph}" stroke="#000" stroke-opacity=".12" stroke-width="14" fill="none"/>' for f in (.16, .33, .52, .66, .84)))


def qalloc_overlay(t, px, py, pw, ph, P):
    k = t.window(5.2, 9.2, .5, 8)
    return f'<g class="{k}">' + pill(t, *P(.25, .08), "Qubits finding their places on the chip", pip=LIME) + "</g>"


def qalloc_bp(t, px, py, pw, ph, P):
    lat, _ = lattice_svg(pw, ph, glow=False)
    o = [f'<g transform="translate({px},{py})" opacity=".55">{lat}</g>']
    bw = pw * .27
    steps = [(.04, "Circuit", "logical qubits"), (.365, "Learned allocator", "placement policy"), (.69, "Chip layout", "real coupling map")]
    for fx, n, s in steps:
        o.append(bp_box(t, *P(fx, .40), bw, 54, n, s))
    for (a, *_), (b, *_) in zip(steps, steps[1:]):
        x1, y1 = P(a, .40); x2, _ = P(b, .40)
        o.append(bp_arrow(x1 + bw + 2, y1 + 27, x2 - 2, y1 + 27))
    return "".join(o)


def qalloc_after(t, px, py, pw, ph, P, H):
    out = []
    # conservator's tag tied to the corner
    tx, ty = px + 26, py - 6
    sway = t.keyframes([(0, "transform:rotate(-7deg)"), (2.5, "transform:rotate(-2deg)"), (5, "transform:rotate(-7deg)")], dur=5, timing="ease-in-out", origin="50% 0%")
    out.append(f'<g transform="translate({tx},{ty})"><g class="{sway}"><path d="M0,0 L0,34" stroke="#8a7a5c" stroke-width="1.2"/>'
               f'<path d="M-62,34 h124 v70 h-124 z" fill="#f6f0e2" stroke="#d8ccb0"/><circle cx="0" cy="44" r="4" fill="none" stroke="#8a7a5c"/>'
               + t.text(-50, 70, "Private collection", 13, "sans-m", INK) + t.text(-50, 90, "Not on public view", 12, "sans", "#6b6459") + "</g></g>")
    # stanchions and rope in front
    fy = H - 64
    posts = [px - 34, px + pw + 34]
    for x in posts:
        out.append(f'<rect x="{x - 4}" y="{fy - 132}" width="8" height="132" fill="url(#post)"/><ellipse cx="{x}" cy="{fy}" rx="26" ry="6" fill="#8d6f33"/>'
                   f'<circle cx="{x}" cy="{fy - 136}" r="9" fill="url(#post)"/>')
    t.defs.append(f'<linearGradient id="post" x1="0" x2="1"><stop offset="0" stop-color="{BRASS_LO}"/><stop offset=".5" stop-color="{BRASS_HI}"/><stop offset="1" stop-color="{BRASS_LO}"/></linearGradient>')
    x0, x1 = posts
    out.append(f'<path d="M{x0},{fy - 128} Q{(x0 + x1) / 2},{fy - 58} {x1},{fy - 128}" stroke="{OXIDE}" stroke-width="7" fill="none" stroke-linecap="round"/>'
               f'<path d="M{x0},{fy - 130} Q{(x0 + x1) / 2},{fy - 60} {x1},{fy - 130}" stroke="#a65a22" stroke-width="2" fill="none" stroke-opacity=".6"/>')
    return "".join(out)


# ═════════════════════════════ Room 7 · QAOA ═══════════════════════════════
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


def qaoa_overlay(t, px, py, pw, ph, P):
    out = []
    cx, cy = P(.505, .665)
    t.defs.append('<radialGradient id="candle"><stop offset="0" stop-color="#fff4cf" stop-opacity=".85"/><stop offset=".3" stop-color="#ffd98a" stop-opacity=".35"/><stop offset="1" stop-color="#ffb24a" stop-opacity="0"/></radialGradient>')
    flick = t.keyframes([(0, "opacity:.6;transform:scale(1)"), (.5, "opacity:.85;transform:scale(1.07)"), (.9, "opacity:.66;transform:scale(.97)"),
                         (1.5, "opacity:.9;transform:scale(1.1)"), (2.2, "opacity:.6;transform:scale(1)")], dur=2.2, timing="ease-in-out")
    out.append(f'<circle class="{flick}" cx="{cx:.1f}" cy="{cy:.1f}" r="80" fill="url(#candle)"/>')
    out.append(annotate(t, *P(.487, .19), *P(.97, .10), "Everyone waits on the measurement", .8, 4.0, side="end"))
    # a circuit condensing on the dark glass, then rewritten shorter
    x0, y0 = P(.07, .06)
    panel_w = pw * .40
    pan = t.window(3.4, 11.0, .6, 0)
    out.append(f'<g class="{pan}"><rect x="{x0 - 34:.1f}" y="{y0 - 18:.1f}" width="{panel_w + 54:.1f}" height="{3 * 26 + 36}" rx="12" fill="#cfe6ff" fill-opacity=".07" stroke="#eaf6ff" stroke-opacity=".25"/></g>')
    before = [("H", 10, 0, 0), ("H", 10, 1, 1), ("H", 10, 2, 2), ("H", 10, 3, 3),
              ("cx", 40, 0, 1), ("RZ", 64, 1, 1), ("cx", 88, 0, 1), ("cx", 112, 1, 2), ("RZ", 136, 2, 2), ("cx", 160, 1, 2),
              ("cx", 184, 2, 3), ("RZ", 208, 3, 3), ("cx", 232, 2, 3), ("RX", 258, 0, 0), ("RX", 258, 1, 1), ("RX", 258, 2, 2), ("RX", 258, 3, 3)]
    after = [("H", 10, 0, 0), ("H", 10, 1, 1), ("H", 10, 2, 2), ("H", 10, 3, 3),
             ("cx", 40, 0, 1), ("RZ", 64, 1, 1), ("cx", 88, 1, 2), ("RZ", 112, 2, 2), ("cx", 136, 2, 3), ("RZ", 160, 3, 3),
             ("RX", 186, 0, 0), ("RX", 186, 1, 1), ("RX", 186, 2, 2), ("RX", 186, 3, 3)]
    bvis = t.window(3.8, 7.6, .7, 0)
    out.append(f'<g class="{bvis}">{circuit(t, x0, y0, panel_w, before)}</g>')
    avis = t.window(7.4, 11.0, .7, 0, scale=None)
    out.append(f'<g class="{avis}">{circuit(t, x0, y0, panel_w * .78, after)}</g>')
    k = t.window(4.0, 7.4, .5, 8)
    out.append(f'<g class="{k}">' + pill(t, *P(.07, .36), "A QAOA circuit, layer by layer", pip=LIME) + "</g>")
    k = t.window(7.6, 11.0, .5, 8)
    out.append(f'<g class="{k}">' + pill(t, *P(.07, .36), "Rewritten: equivalent, with fewer gates", pip=LIME) + "</g>")
    return "".join(out)


def qaoa_bp(t, px, py, pw, ph, P):
    o = []
    bw = pw * .27
    row = [(.04, "Problem graph", None), (.365, "QAOA layers", "cost and mixer"), (.69, "Resynthesis", "equivalent rewrite")]
    for fx, n, s in row:
        o.append(bp_box(t, *P(fx, .14), bw, 54, n, s))
    for (a, *_), (b, *_) in zip(row, row[1:]):
        x1, y1 = P(a, .14); x2, _ = P(b, .14)
        o.append(bp_arrow(x1 + bw + 2, y1 + 27, x2 - 2, y1 + 27))
    sh = P(.365, .50)
    o.append(bp_box(t, *sh, bw, 54, "Shorter circuit", "fewer gates"))
    x3, y3 = P(.69, .14)
    o.append(bp_arrow(x3 + bw / 2, y3 + 54, sh[0] + bw - 10, sh[1] - 2))
    hw = P(.04, .50)
    o.append(bp_box(t, *hw, bw, 54, "Quantum hardware"))
    o.append(bp_arrow(sh[0] - 2, sh[1] + 27, hw[0] + bw + 2, hw[1] + 27))
    return "".join(o)


ROOMS["room-3-setu"] = dict(
    name="room-3-setu", room="3", gallery=("Gallery II", "Hands and Water"), wing="black", here="3", side="left",
    src="museum-matthew.jpg", pw=600, px_w=1100,
    plaque=[("Caravaggio", 12.5, "sans-m"), ("The Calling of Saint Matthew, 1600", 16, "display")],
    info=dict(title="Setu", meta="2026",
              medium="Python, hand landmarks, a learned sign classifier, a 3D avatar, OBS",
              body="An Indian Sign Language interpreter that joins ordinary video calls as a participant. It turns signs into spoken English and speech into signs on a 3D avatar. When a sign is unclear, it asks or refuses instead of guessing.",
              fact="40 signs recognised at 76.1% held-out accuracy. All 26 letters fingerspelled.",
              credit="Solo build for hack '26.",
              link="github.com/Ajay-1011-git/Gestura"),
    overlay=setu_overlay, blueprint=setu_bp,
    alt="Room 3, Setu. Caravaggio's pointing hands are tracked and read as signs; an unclear one gets a question, not a guess.")

ROOMS["room-4-flood"] = dict(
    name="room-4-flood", room="4", gallery=("Gallery II", "Hands and Water"), wing="black", here="4", side="right",
    src="museum-deluge.jpg", pw=600, px_w=1000, q=60, defs=flood_defs,
    base='<g filter="url(#ripple)"><use href="#P"/></g>', ir_base='<use href="#P"/>',
    plaque=[("Leonardo da Vinci", 12.5, "sans-m"), ("A Deluge, about 1517", 16, "display")],
    info=dict(title="Hyperlocal flood prediction", meta="2026",
              medium="Python, FastAPI, NOAA GEFS, CartoDEM, a shallow-water GNN, React Three Fiber",
              body="A 72-hour flood forecast for one site, the VIT Vellore campus. A 31-member global weather ensemble is carried down to a metre-scale simulation of how water moves across the terrain, then into a 3D scene and a government-format alert. Where an input is missing, it says so instead of inventing a number.",
              fact="Simulated on a mesh of 7,458 nodes and 14,737 edges at 2 m spacing.",
              credit="By Ajay M.",
              link="github.com/Ajay-1011-git/Hyper-Local-Flood-prediction"),
    overlay=flood_overlay, blueprint=flood_bp,
    alt="Room 4, flood prediction. Leonardo's deluge starts to flow; a mesh draws over it and water spreads node to node over 72 hours.")

ROOMS["room-5-ramwise"] = dict(
    name="room-5-ramwise", room="5", gallery=("Gallery III", "The New Wing"), wing="new", here="5", side="left",
    src="museum-mnemosyne.jpg", pw=330, px_w=640, crop=(.09, .05, .91, .935), extra_w=270,
    caption=("Dante Gabriel Rossetti", "Mnemosyne, 1881"),
    info=dict(title="RAMWise", meta="2026",
              medium="Python, a Transformer, PPO reinforcement learning, React",
              body="Android evicts apps with plain LRU, whatever you are about to open next. RAMWise predicts the next app with a Transformer and lets a PPO agent place apps across hot, warm and cold tiers.",
              fact="Against LRU in its benchmark: launch latency down 65.5%, cache hit rate from 0.55 to 0.88.",
              credit="Made during an internship at KnackForge Soft Solutions.",
              link="github.com/Ajay-1011-git/RAMWise"),
    overlay=ram_overlay, blueprint=ram_bp, after=ram_after,
    alt="Room 5, RAMWise. App icons orbit the lamp of Mnemosyne, goddess of memory, then settle onto hot, warm and cold shelves.")

ROOMS["room-6-qalloc"] = dict(
    name="room-6-qalloc", room="6", gallery=("Gallery III", "The New Wing"), wing="new", here="6", side="right",
    src=None, pw=560, ph=400, defs=qalloc_defs, base=qalloc_base, ir_base=qalloc_ir_base,
    info=dict(title="QALLOC", meta="2026",
              medium="Python, machine learning, quantum hardware models",
              body="A quantum compiler that learns where to place a circuit's qubits on a real chip, taking into account how that chip is wired, before a single gate runs.",
              fact="In storage. The sheet comes off when the code goes public.",
              credit="Solo work."),
    overlay=qalloc_overlay, blueprint=qalloc_bp, after=qalloc_after,
    alt="Room 6, QALLOC. A canvas under a dust sheet; a corner lifts to show qubits being placed on a chip layout.")

ROOMS["room-7-qaoa"] = dict(
    name="room-7-qaoa", room="7", gallery=("Gallery III", "The New Wing"), wing="new", here="7", side="left",
    src="museum-airpump.jpg", pw=660, px_w=1200,
    caption=("Joseph Wright of Derby", "An Experiment on a Bird in the Air Pump, 1768"),
    info=dict(title="QAOA resynthesis", meta="2026", medium="Python, quantum circuits",
              body="QAOA tackles optimisation problems on quantum hardware, but its circuits grow quickly and noise grows with them. This work rewrites QAOA circuits into equivalent ones that are cheaper to run.",
              fact="Wright's audience waits on one experiment. So does every quantum circuit.",
              credit="Research supervised by Prof. M. Bhuvaneswari, VIT."),
    overlay=qaoa_overlay, blueprint=qaoa_bp,
    alt="Room 7, QAOA resynthesis. By candlelight, a quantum circuit condenses on the glass and is rewritten shorter.")
