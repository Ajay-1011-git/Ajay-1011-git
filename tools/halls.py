"""Everything that isn't a room: entrance, ticket, plan, corridor, doorways, archive, shop, exit.
Every tile paints its slice of one continuous wall (page_wall) and carries the visitor's route line,
so the images read as one long walk with no cuts."""
import math, random

from lib import *
from lib import _mix

WORD = "Ajay M."


def wordmark(t, baseline):
    size = 1290 / (measure(WORD, 100, "display", ls=-3.5) / 100)
    rise = t.once([(0, "opacity:0;transform:translateY(140px)"), (35, "opacity:1"), (100, "opacity:1;transform:none")], 1.8, .15)
    return f'<g class="{rise}">' + t.text(600, baseline, WORD, round(size), "display", INK, "middle", ls=-.035 * size) + "</g>"


# ═════════════════════════════ Entrance hall ═══════════════════════════════
ENTRANCE_H = 760
COL_H, COL_TOP = 640, 26


def columns(t):
    """Two gilded angels on Corinthian columns, one each side of the name. The photo is toned to the
    museum's stone with the gilding kept, mirrored for the right side, and fades into the wall at its foot."""
    import base64
    from PIL import Image
    import os
    path = os.path.join(SRC, "angel-column.webp")
    iw, ih = Image.open(path).size
    cw = COL_H * iw / ih
    uri = "data:image/webp;base64," + base64.b64encode(open(path, "rb").read()).decode()
    t.defs.append(f'<image id="col" width="{cw:.1f}" height="{COL_H}" href="{uri}" xlink:href="{uri}"/>')
    t.defs.append(f'<linearGradient id="colfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".72" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
                  f'<mask id="colmask" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{ENTRANCE_H}"><rect x="0" y="{COL_TOP}" width="{W}" height="{COL_H}" fill="url(#colfade)"/></mask>'
                  '<radialGradient id="halo"><stop offset="0" stop-color="#fff6d8" stop-opacity=".75"/><stop offset=".5" stop-color="#f3dfa0" stop-opacity=".22"/><stop offset="1" stop-color="#f3dfa0" stop-opacity="0"/></radialGradient>'
                  '<filter id="colshadow" x="-20%" y="-5%" width="140%" height="110%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#3a3528" flood-opacity=".28"/></filter>')
    out = []
    for side, cx, delay in (("L", 128, .2), ("R", W - 128, .45)):
        x = cx - cw / 2
        rise = t.once([(0, "opacity:0;transform:translateY(60px)"), (100, "opacity:1;transform:none")], 2.4, delay)
        glow = t.keyframes([(0, "opacity:.55;transform:scale(.96)"), (4.5, "opacity:1;transform:scale(1.04)"), (9, "opacity:.55;transform:scale(.96)")], dur=9, timing="ease-in-out",
                           extra_css=f"animation-delay:-{3 if side == 'R' else 0}s")
        use = (f'<use href="#col" xlink:href="#col" transform="translate({x:.1f},{COL_TOP})"/>' if side == "L" else
               f'<use href="#col" xlink:href="#col" transform="translate({x + cw:.1f},{COL_TOP}) scale(-1,1)"/>')
        out.append(f'<g class="{rise}"><circle class="{glow}" cx="{cx}" cy="{COL_TOP + COL_H * .2:.0f}" r="{cw * .78:.0f}" fill="url(#halo)"/>'
                   f'<g mask="url(#colmask)" filter="url(#colshadow)">{use}</g></g>')
    return "".join(out)
WORD_BASE = ENTRANCE_H + 60     # the wordmark sits across the join with the next image


def entrance():
    H = ENTRANCE_H
    t = Tile("entrance", H, loop=4)
    t.add(page_wall(t, H))
    t.add(f'<circle cx="600" cy="84" r="22" fill="none" stroke="{INK}" stroke-width="1.5"/>' + t.text(600, 94, "A", 26, "display", INK, "middle"))
    t.add(columns(t))
    s = "Now showing seven works"
    w = measure(s, 15, "sans-m") + 46
    pulse = t.keyframes([(0, "opacity:1"), (1, "opacity:.25"), (2, "opacity:1")], dur=2, timing="ease-in-out")
    c1 = t.once([(0, "opacity:0;transform:translateY(10px)"), (100, "opacity:1;transform:none")], 1.0, 1.3)
    t.add(f'<g class="{c1}"><rect x="{600 - w / 2:.1f}" y="152" width="{w:.1f}" height="36" rx="18" fill="{CHALK}" stroke="{VELLUM}"/>'
          f'<circle class="{pulse}" cx="{600 - w / 2 + 20:.1f}" cy="170" r="5.5" fill="{LIME}" stroke="{INK}" stroke-width="1"/>'
          + t.text(600 - w / 2 + 34, 175.5, s, 15, "sans-m", INK) + "</g>")
    c2 = t.once([(0, "opacity:0;transform:translateY(16px)"), (100, "opacity:1;transform:none")], 1.2, .8)
    t.add(f'<g class="{c2}">' + t.text(600, 270, "Machine-learning systems,", 56, "display", INK, "middle")
          + t.text(600, 332, "hung beside the old masters.", 56, "display", INK, "middle") + "</g>")
    c3 = t.once([(0, "opacity:0;transform:translateY(12px)"), (100, "opacity:1;transform:none")], 1.0, 1.05)
    t.add(f'<g class="{c3}">' + t.text(600, 392, "Ajay M. studies computer science at VIT Vellore, class of 2028,", 18, "sans", GRAPHITE, "middle")
          + t.text(600, 418, "and works on graph learning, quantum compilation and trustworthy AI.", 18, "sans", GRAPHITE, "middle") + "</g>")
    t.add(wordmark(t, WORD_BASE))
    return t.save("Ajay M., between two gilded angels on Corinthian columns. Machine-learning systems, hung beside the old masters. Now showing seven works.")


# ═════════════════════════════ Admission ticket ════════════════════════════
def ticket():
    H = 400
    t = Tile("ticket", H)
    t.add(page_wall(t, H))
    t.add(wordmark(t, WORD_BASE - ENTRANCE_H))
    x, y, w, h, stub = 270, 150, 660, 190, 170
    t.add(route_line(t, y + h / 2, H, stations=[(y + h / 2, "start")]))
    t.add(t.text(ROUTE_X + 18, y + h / 2 + 32, "Start", 13, "sans-m", OXIDE))
    t.defs.append(f'<mask id="notch"><rect x="{x - 10}" y="{y - 10}" width="{w + 20}" height="{h + 20}" fill="#fff"/>'
                  f'<circle cx="{x + w - stub}" cy="{y}" r="11" fill="#000"/><circle cx="{x + w - stub}" cy="{y + h}" r="11" fill="#000"/>'
                  f'<circle cx="{x}" cy="{y + h / 2}" r="11" fill="#000"/><circle cx="{x + w}" cy="{y + h / 2}" r="11" fill="#000"/></mask>')
    t.defs.append('<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="1.2" numOctaves="2" seed="9" result="n"/>'
                  '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .10 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>')
    drop = t.once([(0, "opacity:0;transform:translateY(-30px) rotate(-4deg)"), (100, "opacity:1;transform:rotate(-1.6deg)")], 1.3, .6)
    body = [f'<g mask="url(#notch)"><rect x="{x + 3}" y="{y + 5}" width="{w}" height="{h}" fill="#000" fill-opacity=".12"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f3eee2"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" filter="url(#paper)"/>'
            f'<rect x="{x + 14}" y="{y + 14}" width="{w - stub - 28}" height="{h - 28}" fill="none" stroke="{OXIDE}" stroke-opacity=".55"/></g>',
            f'<line x1="{x + w - stub}" y1="{y + 14}" x2="{x + w - stub}" y2="{y + h - 14}" stroke="{OXIDE}" stroke-dasharray="2 6" stroke-width="2" stroke-linecap="round"/>',
            t.text(x + 38, y + 72, "Admit one", 50, "display", INK), t.text(x + 40, y + 108, "Ajay M., permanent collection", 17, "sans-m", INK),
            t.text(x + 40, y + 134, "Galleries I to III, the archive and the shop.", 15, "sans", GRAPHITE),
            t.text(x + 40, y + 156, "Open every day. No booking needed.", 15, "sans", GRAPHITE)]
    sx = x + w - stub / 2
    body += [t.text(sx, y + 64, "Visitor", 15, "sans-m", INK, "middle"), t.text(sx, y + 112, "No.", 48, "display", INK, "middle"),
             t.text(sx, y + 146, "stamped at the exit", 13, "sans", GRAPHITE, "middle")]
    t.defs.append('<path id="ring" d="M-38,0 a38,38 0 1,1 76,0 a38,38 0 1,1 -76,0"/>')
    thump = t.once([(0, "opacity:0;transform:scale(1.6) rotate(-14deg)"), (100, "opacity:.8;transform:rotate(-14deg)")], .45, 1.6, timing="cubic-bezier(.3,1.5,.6,1)")
    t.used["sans-m"].update("Ajay M. collection, Vellore 2026")
    stamp = (f'<g transform="translate({x + w - stub - 96},{y + h - 62})"><g class="{thump}">'
             f'<circle r="50" fill="none" stroke="{OXIDE}" stroke-width="3"/><circle r="28" fill="none" stroke="{OXIDE}" stroke-width="1.5"/>'
             f'<text font-family="MuseumSans" font-weight="500" font-size="11.5" fill="{OXIDE}" letter-spacing="1.2"><textPath href="#ring">Ajay M. collection, Vellore</textPath></text>'
             + t.text(0, 6, "2026", 15, "sans-m", OXIDE, "middle") + "</g></g>")
    t.add(f'<g class="{drop}">{"".join(body)}{stamp}</g>')
    return t.save("Admission ticket: admit one to the Ajay M. permanent collection. Visitor number stamped at the exit.")


# ═════════════════════════════ Floor plan ══════════════════════════════════
ROOM_NAMES = {"1": "KAAVAL", "2": "CodeJury", "3": "Setu", "4": "Flood prediction", "5": "ResQPIN", "6": "RAMWise", "7": "QALLOC"}
PLAN_NAMES = {"4": "Flood"}


def floorplan():
    H = 640
    t = Tile("floorplan", H, loop=6)
    t.add(page_wall(t, H))
    t.add(route_line(t, 0, H))
    sx, sy, sw, sh = 70, 50, 1060, 540
    t.add(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{BONE}"/><rect x="{sx + 10}" y="{sy + 10}" width="{sw - 20}" height="{sh - 20}" fill="none" stroke="{INK}" stroke-opacity=".25"/>')
    t.add(t.text(sx + 44, sy + 74, "Floor plan", 44, "display", INK))
    t.add(t.text(sx + 46, sy + 104, "Ground floor. Follow the dashed line.", 15, "sans", GRAPHITE))
    k, ox, oy = 6.4, sx + 44, sy + 140
    X = lambda u: ox + u * k
    Y = lambda v: oy + v * k
    t.defs.append(f'<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="{BONE}"/><line x1="0" y1="0" x2="0" y2="6" stroke="{INK}" stroke-width="1.6"/></pattern>')
    tint = {"1": PUTTY, "2": PUTTY, "3": "#2a2a28", "4": "#2a2a28", "5": "#2a2a28", "6": PLATE, "7": PLATE}
    for key, (x0, y0, x1, y1, lab) in PLAN.items():
        t.add(f'<rect x="{X(x0):.1f}" y="{Y(y0):.1f}" width="{(x1 - x0) * k:.1f}" height="{(y1 - y0) * k:.1f}" fill="{tint.get(key, "#efeee9")}" fill-opacity=".55" stroke="{INK}" stroke-width="2"/>')
    t.add(f'<path d="M{X(12)},{Y(0)} H{X(70)} M{X(12)},{Y(56)} H{X(70)} M{X(12)},{Y(0)} V{Y(18)} M{X(12)},{Y(38)} V{Y(56)} M{X(0)},{Y(18)} V{Y(38)}" stroke="url(#hatch)" stroke-width="9" fill="none"/>')
    t.add(f'<path d="M{X(0)},{Y(18)} H{X(12)} M{X(0)},{Y(38)} H{X(12)}" stroke="url(#hatch)" stroke-width="9"/>')
    t.add(f'<path d="M{X(70)},{Y(0)} H{X(100)} V{Y(56)} H{X(70)}" stroke="{INK}" stroke-width="1.2" fill="none"/>'
          f'<path d="M{X(70) + 4},{Y(0) + 4} H{X(100) - 4} V{Y(56) - 4} H{X(70)}" stroke="{INK}" stroke-width="1.2" fill="none" stroke-dasharray="14 4"/>')
    for (u, v, d) in [(18, 24, "h"), (24, 20, "v"), (36, 20, "v"), (47, 20, "v"), (58.5, 20, "v"), (70, 8, "v"), (96, 28, "h"), (70, 53.5, "v"), (40, 53.5, "v"), (12, 28, "v"), (20, 56, "h")]:
        if d == "h":
            t.add(f'<rect x="{X(u) - 13:.1f}" y="{Y(v) - 6:.1f}" width="26" height="12" fill="{BONE}"/>'
                  f'<path d="M{X(u) - 12:.1f},{Y(v):.1f} A24,24 0 0,1 {X(u) + 12:.1f},{Y(v) - 21:.1f}" stroke="{INK}" stroke-width=".9" fill="none"/>')
        else:
            t.add(f'<rect x="{X(u) - 6:.1f}" y="{Y(v) - 13:.1f}" width="12" height="26" fill="{BONE}"/>'
                  f'<path d="M{X(u):.1f},{Y(v) - 12:.1f} A24,24 0 0,1 {X(u) + 21:.1f},{Y(v) + 12:.1f}" stroke="{INK}" stroke-width=".9" fill="none"/>')
    for key, (x0, y0, x1, y1, lab) in PLAN.items():
        cx, cy = X((x0 + x1) / 2), Y((y0 + y1) / 2)
        if key in ROOM_NAMES:
            dark = key in ("3", "4", "5")
            t.add(f'<circle cx="{cx:.1f}" cy="{cy - 8:.1f}" r="14" fill="{PAPER if dark else INK}"/>' + t.text(cx, cy - 2.5, key, 15, "sans-m", INK if dark else PAPER, "middle"))
            t.add(t.text(cx, cy + 24, PLAN_NAMES.get(key, ROOM_NAMES[key]), 12.5, "sans-m", PAPER if dark else INK, "middle"))
        else:
            ly = Y(34) if key == "entrance" else cy - 4
            t.add(t.text(cx, ly, lab, 13, "sans-m", INK, "middle"))
    d = "M" + " L".join(f"{X(u):.1f},{Y(v):.1f}" for u, v in ROUTE)
    flow = t.keyframes([(0, "stroke-dashoffset:0"), (6, "stroke-dashoffset:-60")], dur=6, timing="linear")
    t.add(f'<path class="{flow}" d="{d}" stroke="{OXIDE}" stroke-width="2.2" fill="none" stroke-dasharray="7 5" stroke-linejoin="round"/>')
    ex, ey = X(ROUTE[0][0]), Y(ROUTE[0][1])
    pulse = t.keyframes([(0, "opacity:.9;transform:scale(1)"), (1.4, "opacity:0;transform:scale(3)"), (2.4, "opacity:0;transform:scale(3)")], dur=2.4, timing="ease-out")
    t.add(f'<circle class="{pulse}" cx="{ex:.1f}" cy="{ey:.1f}" r="9" fill="none" stroke="{INK}" stroke-width="1.5"/>'
          f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="8" fill="{LIME}" stroke="{INK}" stroke-width="1.5"/>')
    t.add(pill(t, X(0) - 4, Y(38) + 26, "You are here", pip=LIME, size=13))
    t.add(f'<g transform="translate({X(100) + 30},{sy + 60})"><circle r="20" fill="none" stroke="{INK}"/><path d="M0,-17 L6,4 L0,0 L-6,4 Z" fill="{INK}"/>' + t.text(0, -26, "N", 13, "sans-m", INK, "middle") + "</g>")
    t.add(t.text(X(100), Y(56) + 30, "Not to scale", 13, "sans", GRAPHITE, "end"))
    lx, yy = X(100) + 46, oy + 4
    for g, name, rooms in [("Gallery I", "The Inspectors", ["1", "2"]), ("Gallery II", "Hands and Water", ["3", "4", "5"]), ("Gallery III", "The New Wing", ["6", "7"])]:
        t.add(t.text(lx, yy, g, 17, "display", INK) + t.text(lx + measure(g, 17, "display") + 10, yy, name, 14, "sans", GRAPHITE))
        yy += 28
        for r in rooms:
            t.add(f'<circle cx="{lx + 10}" cy="{yy - 5}" r="10" fill="{INK}"/>' + t.text(lx + 10, yy - .5, r, 12, "sans-m", PAPER, "middle") + t.text(lx + 30, yy, ROOM_NAMES[r], 15, "sans-m", INK))
            yy += 28
        yy += 14
    t.add(t.text(lx, yy + 4, "Then the archive, the shop", 14, "sans", GRAPHITE) + t.text(lx, yy + 24, "and the exit.", 14, "sans", GRAPHITE))
    return t.save("Floor plan: Gallery I rooms 1 and 2, Gallery II rooms 3 to 5, the new wing rooms 6 and 7, then archive, shop and exit.")


# ═════════════════════════════ Corridor ════════════════════════════════════
THUMBS = [("1", "museum-gisze.jpg", None), ("2", "museum-syndics.jpg", None), ("3", "museum-matthew.jpg", None), ("4", "museum-rainy-day.jpg", None),
          ("5", "museum-medusa.jpg", None), ("6", "museum-mnemosyne.jpg", (.09, .05, .91, .935)), ("7", "museum-airpump.jpg", None)]


def corridor():
    H = 430
    t = Tile("corridor", H, loop=84)
    t.add(page_wall(t, H))
    t.add(route_line(t, 0, H, stations=[(70, "C")]))
    t.add(room_plate(t, 96, 40, "C", ("Corridor", "The collection at a glance")))
    step, base_y, maxh, maxw = 250, 330, 170, 190
    items = []
    for num, src, crop in THUMBS:
        uri, (iw, ih) = jpeg(src, 320, crop, 64)
        r = min(maxw / iw, maxh / ih)
        w, h = iw * r, ih * r
        t.defs.append(f'<image id="th{num}" width="{w:.0f}" height="{h:.0f}" href="{uri}" xlink:href="{uri}" preserveAspectRatio="none"/>')
        items.append((num, w, h))
    band = []
    for rep in range(3):
        for i, (num, w, h) in enumerate(items):
            cx = 160 + (rep * len(items) + i) * step
            x, y = cx - w / 2, base_y - h
            framed = num not in "67"
            band.append(f'<ellipse cx="{cx:.1f}" cy="{y + h * .3:.1f}" rx="{w * .8:.1f}" ry="{h * .7:.1f}" fill="#fff4d6" fill-opacity=".12"/>'
                        + (f'<rect x="{x - 8:.1f}" y="{y - 8:.1f}" width="{w + 16:.1f}" height="{h + 16:.1f}" fill="#1c130c"/>'
                           f'<rect x="{x - 2:.1f}" y="{y - 2:.1f}" width="{w + 4:.1f}" height="{h + 4:.1f}" fill="none" stroke="{BRASS}" stroke-width="1.5"/>' if framed else "")
                        + f'<use href="#th{num}" x="{x:.1f}" y="{y:.1f}"/><rect x="{cx - 34:.1f}" y="{y - 30:.1f}" width="68" height="7" rx="3.5" fill="{BRASS}"/>'
                        f'<circle cx="{cx:.1f}" cy="{base_y + 34}" r="12" fill="{INK}"/>')
            band.append(t.text(cx, base_y + 39, num, 13, "sans-m", PAPER, "middle") + t.text(cx + 20, base_y + 39, ROOM_NAMES[num], 14, "sans-m", INK))
    L = len(items) * step
    drift = t.keyframes([(0, "transform:translateX(0px)"), (84, f"transform:translateX({-L}px)")], dur=84, timing="linear")
    t.add(f'<g class="{drift}">{"".join(band)}</g>')
    return t.save("Corridor: the seven works drift past on one long wall.")


# ═════════════════════════════ Gallery doorways ════════════════════════════
def doorway(name, roman, title, rooms, glimpse, crop, kind):
    """Lettering on the wall you are leaving; the opening shows the gallery ahead and runs into it."""
    H = 470
    t = Tile(name, H)
    top, bot = WING[name]
    t.add(page_wall(t, H))
    t.add(route_line(t, 0, H))
    ink = INK if lum(top) > .45 else "#f2f0ea"
    mute = GRAPHITE if lum(top) > .45 else "#9c9a94"
    dx, dw, dy = 640, 340, 120
    gid = t.uid("door")
    inside_top = _mix(bot, "#000000", .25) if lum(bot) > .45 else _mix(bot, "#ffffff", .06)
    t.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{inside_top}"/><stop offset=".55" stop-color="{bot}"/><stop offset="1" stop-color="{bot}"/></linearGradient>')
    jamb = _mix(top, "#ffffff", .45) if lum(top) > .45 else "#262624"
    jid = t.uid("jamb")
    t.defs.append(f'<linearGradient id="{jid}" gradientUnits="userSpaceOnUse" x1="0" y1="{dy}" x2="0" y2="{H}"><stop offset="0" stop-color="{jamb}"/>'
                  f'<stop offset=".45" stop-color="{jamb}"/><stop offset="1" stop-color="{bot}"/></linearGradient>')
    t.add(f'<path d="M{dx - 8},{H} V{dy - 8} H{dx + dw + 8} V{H}" fill="none" stroke="url(#{jid})" stroke-width="16"/>')
    t.add(f'<rect x="{dx}" y="{dy}" width="{dw}" height="{H - dy}" fill="url(#{gid})"/>')
    uri, (iw, ih) = jpeg(glimpse, 300, crop, 70)
    h = 120 if kind != "glass" else 150
    w = iw * h / ih
    gx, gy = dx + dw / 2 - w / 2, dy + 70
    t.defs.append('<radialGradient id="glimpse"><stop offset="0" stop-color="#fff4d6" stop-opacity=".22"/><stop offset="1" stop-color="#fff4d6" stop-opacity="0"/></radialGradient>')
    t.add(f'<ellipse cx="{dx + dw / 2}" cy="{gy + h / 2}" rx="{w}" ry="{h}" fill="url(#glimpse)"/>')
    if kind != "glass":
        t.add(f'<rect x="{gx - 6:.0f}" y="{gy - 6}" width="{w + 12:.0f}" height="{h + 12}" fill="#1c130c"/>')
    t.add(f'<image x="{gx:.0f}" y="{gy}" width="{w:.0f}" height="{h}" href="{uri}" xlink:href="{uri}"/>')
    if kind == "glass":
        left = t.once([(0, "transform:translateX(0px)"), (100, f"transform:translateX({-dw / 2 + 18:.0f}px)")], 1.8, .6)
        right = t.once([(0, "transform:translateX(0px)"), (100, f"transform:translateX({dw / 2 - 18:.0f}px)")], 1.8, .6)
        pane = lambda x: (f'<rect x="{x}" y="{dy}" width="{dw / 2:.0f}" height="{H - dy}" fill="#ffffff" fill-opacity=".30" stroke="#9aa0a6" stroke-width="2"/>'
                          f'<line x1="{x + 14}" y1="{dy + 20}" x2="{x + 60}" y2="{dy + 70}" stroke="#fff" stroke-width="3" stroke-opacity=".8"/>'
                          f'<rect x="{x + dw / 4 - 18:.0f}" y="{dy + (H - dy) / 2:.0f}" width="36" height="4" rx="2" fill="#5f6368"/>')
        t.add(f'<g class="{left}">{pane(dx)}</g><g class="{right}">{pane(dx + dw / 2)}</g>')
    t.add(t.text(96, 200, roman, 96, "display", ink))
    t.add(t.text(100, 246, title, 24, "sans-m", ink))
    t.add(t.text(100, 276, rooms, 17, "sans", mute))
    return t.save(f"{roman}: {title}. {rooms}.")


# ═════════════════════════════ Archive ═════════════════════════════════════
ARCHIVE = [
    ("A-01", "CopyZero", "AI grading against custom rubrics, layered plagiarism checks and blockchain snapshots of every submission.", "JavaScript", "CopyZero"),
    ("A-02", "Hand gestures", "Real-time hand gesture recognition with MediaPipe and TensorFlow Lite, from a plain webcam.", "Python, TensorFlow Lite", "Handgesture-recogniton"),
    ("A-03", "SentinelCommerce", "Five cloud-architecture demos on a real AWS account, built to cost a genuine $0.", "Python, AWS CDK", "SentinelCommerce"),
    ("A-04", "Cureva", "Clinical-trial intelligence: plain-English questions answered over a trial knowledge graph.", "Python", "Cureva"),
    ("A-05", "Kalibr", "AI resume tailoring, job search and application tracking.", "React, FastAPI, Celery", "Kalibr"),
    ("A-06", "SwiftType", "A typing-speed test with live WPM, test modes, charts and leaderboards.", "React, Tailwind CSS", "Swift-Type"),
    ("A-07", "check-comp", "A single file that tells you whether a Linux PC is fit for heavy compute.", "Python", "check-comp"),
    ("A-08", "2D platformer", "A Unity side-scroller with combat, enemy AI and parallax backgrounds.", "C#, Unity", "2d-platformer"),
]
CARD_H = 360
CAB_L, CAB_R, SIDE = 63, 1137, 14            # the card cabinet, in page coordinates
WOOD = ('<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a5230"/><stop offset=".45" stop-color="#5a3a1f"/><stop offset="1" stop-color="#3a2512"/></linearGradient>'
        '<linearGradient id="woodside" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3a2512"/><stop offset=".5" stop-color="#6b4626"/><stop offset="1" stop-color="#3a2512"/></linearGradient>'
        '<linearGradient id="cavity" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#140c06"/><stop offset="1" stop-color="#2a1a0d"/></linearGradient>'
        f'<linearGradient id="br" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BRASS_HI}"/><stop offset=".55" stop-color="{BRASS}"/><stop offset="1" stop-color="{BRASS_LO}"/></linearGradient>')


def archive_head():
    H = 460
    t = Tile("archive", H)
    t.defs.append(WOOD)
    t.add(page_wall(t, H))
    t.add(route_line(t, 0, H, stations=[(170, "A")]))
    t.add(room_plate(t, 96, 140, "A", ("Archive", "In storage: earlier and smaller works")))
    t.add(t.text(W - 96, 170, "Each card opens its repository.", 15, "sans", GRAPHITE, "end"))
    top = 262
    # crown moulding, frieze with the brass label, then the dark body the drawers sit in
    t.add(f'<rect x="{CAB_L - 14}" y="{top}" width="{CAB_R - CAB_L + 28}" height="14" rx="2" fill="#7b5532"/>'
          f'<rect x="{CAB_L - 6}" y="{top + 14}" width="{CAB_R - CAB_L + 12}" height="10" fill="#4a2f18"/>'
          f'<rect x="{CAB_L}" y="{top + 24}" width="{CAB_R - CAB_L}" height="{H - top - 24}" fill="url(#cavity)"/>'
          f'<rect x="{CAB_L}" y="{top + 24}" width="{CAB_R - CAB_L}" height="96" fill="url(#wood)"/>'
          f'<rect x="{CAB_L + 18}" y="{top + 38}" width="{CAB_R - CAB_L - 36}" height="68" fill="none" stroke="#1d1208" stroke-opacity=".45"/>'
          f'<rect x="{CAB_L}" y="{top + 24}" width="{SIDE}" height="{H - top - 24}" fill="url(#woodside)"/><rect x="{CAB_R - SIDE}" y="{top + 24}" width="{SIDE}" height="{H - top - 24}" fill="url(#woodside)"/>')
    t.add(f'<rect x="{W / 2 - 120}" y="{top + 44}" width="240" height="56" rx="3" fill="url(#br)"/><rect x="{W / 2 - 110}" y="{top + 52}" width="220" height="40" fill="#fbf7ec"/>'
          + t.text(W / 2, top + 79, "Card catalogue", 21, "type", INK, "middle"))
    return t.save("Archive: the top of a wooden card catalogue cabinet. Each card below opens its repository.")


def archive_card(code, title, desc, lang, repo, left):
    """One drawer of the cabinet, pulled open, its card lifted halfway out. Two drawers to a row at half
    width, so everything here is drawn at twice the page scale."""
    H = CARD_H
    t = Tile(f"card-{code.lower()}", H)
    t.defs.append(WOOD + '<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="4" result="n"/>'
                  '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .08 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>'
                  '<linearGradient id="cardshade" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient>')
    t.add(page_wall(t, H))
    if left:
        t.add(route_line(t, 0, H, scale=2))
    s = 2
    x0, x1 = (CAB_L * s, W) if left else (0, W - (W - CAB_R * s + W) + 0)
    if not left:
        x1 = CAB_R * s - W
    # cabinet body and frame
    t.add(f'<rect x="{x0}" y="0" width="{x1 - x0}" height="{H}" fill="url(#cavity)"/>')
    side = (f'<rect x="{x0}" y="0" width="{SIDE * s}" height="{H}" fill="url(#woodside)"/>' if left else
            f'<rect x="{x1 - SIDE * s}" y="0" width="{SIDE * s}" height="{H}" fill="url(#woodside)"/>')
    mid = (f'<rect x="{W - 10}" y="0" width="10" height="{H}" fill="#4a2f18"/>' if left else f'<rect x="0" y="0" width="10" height="{H}" fill="#4a2f18"/>')
    # the card, lifted out of its drawer
    cx0, cx1 = (x0 + SIDE * s + 34, W - 44) if left else (44, x1 - SIDE * s - 34)
    cw, cy = cx1 - cx0, 30
    front = H - 104
    rise = t.once([(0, "transform:translateY(150px)"), (100, "transform:none")], 1.6, .4 + (0 if left else .25))
    body = (f'<rect x="{cx0}" y="{cy}" width="{cw}" height="{H}" fill="#fbf7ec"/><rect x="{cx0}" y="{cy}" width="{cw}" height="{H}" fill="#000" filter="url(#paper)"/>'
            f'<line x1="{cx0}" y1="{cy + 76}" x2="{cx1}" y2="{cy + 76}" stroke="#d9534f" stroke-width="2.5"/>'
            + "".join(f'<line x1="{cx0}" y1="{cy + 76 + i * 38}" x2="{cx1}" y2="{cy + 76 + i * 38}" stroke="#8fb3d9" stroke-width="1.2"/>' for i in range(1, 7))
            + t.text(cx0 + 34, cy + 56, title, 50, "type", INK) + t.text(cx1 - 34, cy + 52, code, 28, "type", "#9a3a2a", "end")
            + "".join(t.text(cx0 + 34, cy + 106 + i * 38, l, 30, "type", "#2b2b2b") for i, l in enumerate(wrap(desc, 30, "type", cw - 68)[:3]))
            + t.text(cx1 - 34, cy + 106 + 3 * 38, lang, 26, "type", "#6b6459", "end")
            + f'<rect x="{cx0}" y="{cy}" width="{cw}" height="{H}" fill="url(#cardshade)"/>')
    t.add(f'<g class="{rise}">{body}</g>')
    # the drawer front hides the bottom of the card
    fx0, fx1 = (x0 + SIDE * s, W - 10) if left else (10, x1 - SIDE * s)
    t.add(f'<rect x="{fx0}" y="{front}" width="{fx1 - fx0}" height="{H - front}" fill="url(#wood)"/><rect x="{fx0}" y="{front}" width="{fx1 - fx0}" height="5" fill="#8a6038"/>'
          f'<rect x="{fx0 + 18}" y="{front + 18}" width="{fx1 - fx0 - 36}" height="{H - front - 30}" fill="none" stroke="#1d1208" stroke-opacity=".45" stroke-width="2"/>')
    mx = (fx0 + fx1) / 2
    t.add(f'<rect x="{mx - 84}" y="{front + 24}" width="168" height="46" rx="3" fill="url(#br)"/><rect x="{mx - 74}" y="{front + 31}" width="148" height="32" fill="#fbf7ec"/>'
          + t.text(mx, front + 55, code, 24, "type", INK, "middle")
          + f'<path d="M{mx - 40},{front + 80} q40,16 80,0" stroke="url(#br)" stroke-width="8" fill="none" stroke-linecap="round"/>')
    t.add(side + mid)
    return t.save(f"Archive card {code}: {title}. {desc}")


# ═════════════════════════════ Shop and exit ═══════════════════════════════
PC_H = 400


def shop_head():
    H = 280
    t = Tile("shop", H)
    t.defs.append(WOOD)
    t.add(page_wall(t, H))
    t.add(f'<rect x="{CAB_L - 10}" y="0" width="{CAB_R - CAB_L + 20}" height="18" fill="#6b4626"/><rect x="{CAB_L - 10}" y="18" width="{CAB_R - CAB_L + 20}" height="6" fill="#3a2512"/>'
          f'<rect x="{CAB_L + 10}" y="24" width="26" height="22" fill="#3a2512"/><rect x="{CAB_R - 36}" y="24" width="26" height="22" fill="#3a2512"/>'
          f'<ellipse cx="{W / 2}" cy="50" rx="{(CAB_R - CAB_L) / 2:.0f}" ry="8" fill="#000" fill-opacity=".12"/>')
    t.add(route_line(t, 0, H, stations=[(110, "S")]))
    t.add(room_plate(t, 96, 80, "S", ("Shop", "Take a postcard on your way out")))
    for i in range(3):
        x = 660 + i * 150
        rot = (-3, 2, -1)[i]
        t.add(f'<g transform="rotate({rot} {x + 60} 120)"><rect x="{x}" y="80" width="120" height="84" fill="#fbf7ec" stroke="#d8cfba"/>'
              f'<rect x="{x + 84}" y="88" width="26" height="30" fill="{(OXIDE, LIME, INK)[i]}"/></g>')
    t.add(f'<rect x="640" y="174" width="470" height="6" rx="3" fill="{BRASS}"/>')
    return t.save("Museum shop: postcards.")


def postcard(name, title, line, src, crop, left):
    H = PC_H
    t = Tile(name, H)
    t.defs.append('<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="6" result="n"/>'
                  '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .08 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>')
    t.add(page_wall(t, H))
    if left:
        t.add(route_line(t, 0, H, scale=3))
    x, y, w, h = (170, 30, W - 210, H - 60) if left else (40, 30, W - 210, H - 60)
    t.add(f'<rect x="{x + 5}" y="{y + 7}" width="{w}" height="{h}" fill="#000" fill-opacity=".1"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f6f1e5"/>'
          f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" filter="url(#paper)"/>')
    t.add(f'<line x1="{x + w * .52}" y1="{y + 40}" x2="{x + w * .52}" y2="{y + h - 40}" stroke="#bdb5a3" stroke-width="2"/>')
    t.add(t.text(x + 50, y + 150, title, 92, "display", INK))
    lw = measure(line, 34, "sans-m")
    size = 34 if lw < w * .44 else 34 * w * .44 / lw
    t.add(t.text(x + 54, y + 214, line, round(size, 1), "sans-m", INK))
    t.add(t.text(x + 54, y + 270, "Greetings from Vellore.", 30, "sans", GRAPHITE))
    uri, _ = jpeg(src, 260, crop, 72)
    sw, sh = 150, 180
    sx0 = x + w - 200
    t.defs.append(f'<clipPath id="st"><rect x="{sx0}" y="{y + 40}" width="{sw}" height="{sh}"/></clipPath>')
    perf = "".join(f'<circle cx="{sx0 + i * 15}" cy="{y + 40 + j}" r="5" fill="#f6f1e5"/>' for i in range(11) for j in (0, sh)) + \
        "".join(f'<circle cx="{sx0 + j}" cy="{y + 40 + i * 15}" r="5" fill="#f6f1e5"/>' for i in range(13) for j in (0, sw))
    t.add(f'<rect x="{sx0 - 6}" y="{y + 34}" width="{sw + 12}" height="{sh + 12}" fill="#fff"/>'
          f'<image x="{sx0}" y="{y + 40}" width="{sw}" height="{sh}" href="{uri}" xlink:href="{uri}" preserveAspectRatio="xMidYMid slice" clip-path="url(#st)"/>{perf}')
    t.add(f'<g transform="translate({x + w - 280},{y + 120}) rotate(-12)"><circle r="56" fill="none" stroke="{OXIDE}" stroke-width="3" stroke-opacity=".75"/>'
          f'<circle r="44" fill="none" stroke="{OXIDE}" stroke-width="1.5" stroke-opacity=".75"/>' + t.text(0, -6, "Vellore", 18, "sans-m", OXIDE, "middle", extra='fill-opacity=".8"')
          + t.text(0, 18, "2026", 18, "sans-m", OXIDE, "middle", extra='fill-opacity=".8"')
          + "".join(f'<path d="M70,{-14 + i * 10} q20,-6 40,0 t40,0" stroke="{OXIDE}" stroke-opacity=".6" stroke-width="2" fill="none"/>' for i in range(4)) + "</g>")
    for i in range(3):
        t.add(f'<line x1="{x + w * .56}" y1="{y + h - 130 + i * 44}" x2="{x + w - 50}" y2="{y + h - 130 + i * 44}" stroke="#bdb5a3" stroke-width="2"/>')
    t.add(t.text(x + w * .56 + 6, y + h - 140, "Ajay M.", 34, "display", INK))
    return t.save(f"Postcard: {title}, {line}")


def exit_band():
    H = 470
    t = Tile("exit", H)
    t.add(page_wall(t, H, grain=False))
    t.add(route_line(t, 0, 150, stations=[(150, "exit")]))
    rise = t.once([(0, "opacity:0;transform:translateY(16px)"), (100, "opacity:1;transform:none")], 1.2, .3)
    t.add(f'<g class="{rise}">' + t.text(96, 272, "Thank you for visiting.", 66, "display", "#f2f0ea") + "</g>")
    t.add(t.text(98, 316, "The paintings are public-domain works reproduced from Wikimedia Commons.", 16, "sans", "#9c9a94"))
    t.add(t.text(98, 340, "Everything around them is drawn in code.", 16, "sans", "#9c9a94"))
    s = "Visit the portfolio"
    w = measure(s, 17, "sans-m") + 40
    t.add(f'<rect x="98" y="372" width="{w:.0f}" height="44" rx="22" fill="{LIME}"/>' + t.text(118, 400, s, 17, "sans-m", INK))
    t.add(t.text(1104, 400, "© 2026 Ajay M.", 14, "sans", "#6f6d68", "end"))
    t.add(f'<rect x="1040" y="230" width="64" height="100" rx="3" fill="none" stroke="#3a3a38" stroke-width="2"/>'
          f'<rect x="1046" y="236" width="52" height="88" fill="#0f2a14"/>' + t.text(1072, 290, "Exit", 15, "sans-m", "#7dff9a", "middle"))
    return t.save("Thank you for visiting. Visit the portfolio.")
