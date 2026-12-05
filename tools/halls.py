"""Everything that isn't a room: entrance, ticket, plan, corridor, doorways, archive, shop, exit."""
import math, random

from lib import *

# ═════════════════════════════ Entrance hall ═══════════════════════════════
def entrance():
    H = 780
    t = Tile("entrance", H, loop=4)
    t.add(wall(t, PUTTY, H))
    # monogram and handle
    t.add(f'<circle cx="112" cy="70" r="22" fill="none" stroke="{INK}" stroke-width="1.5"/>' + t.text(112, 80, "A", 26, "display", INK, "middle"))
    t.add(t.text(1104, 76, "github.com/Ajay-1011-git", 15, "sans", INK, "end"))
    # now showing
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
    # the wordmark, bigger than the room
    word = "Ajay M."
    size = 1290 / (measure(word, 100, "display", ls=-3.5) / 100)
    rise = t.once([(0, "opacity:0;transform:translateY(140px)"), (35, "opacity:1"), (100, "opacity:1;transform:none")], 1.8, .15)
    t.add(f'<g class="{rise}">' + t.text(600, H - 18, word, round(size), "display", INK, "middle", ls=-.035 * size) + "</g>")
    return t.save("Ajay M. Machine-learning systems, hung beside the old masters. Now showing seven works.")


# ═════════════════════════════ Admission ticket ════════════════════════════
def ticket():
    H = 330
    t = Tile("ticket", H)
    t.add(wall(t, PUTTY, H))
    x, y, w, h, stub = 270, 70, 660, 190, 170
    t.defs.append(f'<mask id="notch"><rect x="{x - 10}" y="{y - 10}" width="{w + 20}" height="{h + 20}" fill="#fff"/>'
                  f'<circle cx="{x + w - stub}" cy="{y}" r="11" fill="#000"/><circle cx="{x + w - stub}" cy="{y + h}" r="11" fill="#000"/>'
                  f'<circle cx="{x}" cy="{y + h / 2}" r="11" fill="#000"/><circle cx="{x + w}" cy="{y + h / 2}" r="11" fill="#000"/></mask>')
    t.defs.append('<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="1.2" numOctaves="2" seed="9" result="n"/>'
                  '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .10 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>')
    drop = t.once([(0, "opacity:0;transform:translateY(-30px) rotate(-4deg)"), (100, "opacity:1;transform:rotate(-1.6deg)")], 1.3, .2)
    body = [f'<g mask="url(#notch)"><rect x="{x + 3}" y="{y + 5}" width="{w}" height="{h}" fill="#000" fill-opacity=".12"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f3eee2"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" filter="url(#paper)"/>'
            f'<rect x="{x + 14}" y="{y + 14}" width="{w - stub - 28}" height="{h - 28}" fill="none" stroke="{OXIDE}" stroke-opacity=".55"/></g>',
            f'<line x1="{x + w - stub}" y1="{y + 14}" x2="{x + w - stub}" y2="{y + h - 14}" stroke="{OXIDE}" stroke-dasharray="2 6" stroke-width="2" stroke-linecap="round"/>']
    body.append(t.text(x + 38, y + 72, "Admit one", 50, "display", INK))
    body.append(t.text(x + 40, y + 108, "Ajay M., permanent collection", 17, "sans-m", INK))
    body.append(t.text(x + 40, y + 134, "Galleries I to III, the archive and the shop.", 15, "sans", GRAPHITE))
    body.append(t.text(x + 40, y + 156, "Open every day. No booking needed.", 15, "sans", GRAPHITE))
    sx = x + w - stub / 2
    body.append(t.text(sx, y + 64, "Visitor", 15, "sans-m", INK, "middle"))
    body.append(t.text(sx, y + 112, "No.", 48, "display", INK, "middle"))
    body.append(t.text(sx, y + 146, "printed below", 13, "sans", GRAPHITE, "middle"))
    # ink stamp
    t.defs.append(f'<path id="ring" d="M{-38},0 a38,38 0 1,1 76,0 a38,38 0 1,1 -76,0"/>')
    thump = t.once([(0, "opacity:0;transform:scale(1.6) rotate(-14deg)"), (100, "opacity:.8;transform:rotate(-14deg)")], .45, 1.2, timing="cubic-bezier(.3,1.5,.6,1)")
    t.used["sans-m"].update("Ajay M. collection, Vellore 2026")
    stamp = (f'<g transform="translate({x + w - stub - 96},{y + h - 62})"><g class="{thump}">'
             f'<circle r="50" fill="none" stroke="{OXIDE}" stroke-width="3"/><circle r="28" fill="none" stroke="{OXIDE}" stroke-width="1.5"/>'
             f'<text font-family="MuseumSans" font-weight="500" font-size="11.5" fill="{OXIDE}" letter-spacing="1.2"><textPath href="#ring">Ajay M. collection, Vellore</textPath></text>'
             + t.text(0, 6, "2026", 15, "sans-m", OXIDE, "middle") + "</g></g>")
    t.add(f'<g transform="translate(0,0)"><g class="{drop}">{"".join(body)}{stamp}</g></g>')
    return t.save("Admission ticket: admit one to the Ajay M. permanent collection. Visitor number printed below.")


# ═════════════════════════════ Floor plan ══════════════════════════════════
ROOM_NAMES = {"1": "KAAVAL", "2": "CodeJury", "3": "Setu", "4": "Flood prediction", "5": "RAMWise", "6": "QALLOC", "7": "QAOA resynthesis"}


PLAN_NAMES = {"4": "Flood", "7": "QAOA"}


def floorplan():
    H = 640
    t = Tile("floorplan", H, loop=6)
    t.add(wall(t, PUTTY, H))
    sx, sy, sw, sh = 70, 50, 1060, 540
    t.add(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{BONE}"/><rect x="{sx + 10}" y="{sy + 10}" width="{sw - 20}" height="{sh - 20}" fill="none" stroke="{INK}" stroke-opacity=".25"/>')
    t.add(t.text(sx + 44, sy + 74, "Floor plan", 44, "display", INK))
    t.add(t.text(sx + 46, sy + 104, "Ground floor. Follow the dashed line.", 15, "sans", GRAPHITE))
    k, ox, oy = 6.4, sx + 44, sy + 140
    X = lambda u: ox + u * k
    Y = lambda v: oy + v * k
    t.defs.append(f'<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="{BONE}"/><line x1="0" y1="0" x2="0" y2="6" stroke="{INK}" stroke-width="1.6"/></pattern>')
    # galleries tinted by wing
    tint = {"1": PUTTY, "2": PUTTY, "3": "#2a2a28", "4": "#2a2a28", "5": PLATE, "6": PLATE, "7": PLATE}
    for key, (x0, y0, x1, y1, lab) in PLAN.items():
        fill = tint.get(key, "#efeee9")
        t.add(f'<rect x="{X(x0):.1f}" y="{Y(y0):.1f}" width="{(x1 - x0) * k:.1f}" height="{(y1 - y0) * k:.1f}" fill="{fill}" fill-opacity=".55" stroke="{INK}" stroke-width="2"/>')
    # thick hatched outer walls of the old building, glass for the new wing
    t.add(f'<path d="M{X(12)},{Y(0)} H{X(70)} M{X(12)},{Y(56)} H{X(70)} M{X(12)},{Y(0)} V{Y(18)} M{X(12)},{Y(38)} V{Y(56)} M{X(0)},{Y(18)} V{Y(38)}" stroke="url(#hatch)" stroke-width="9" fill="none"/>')
    t.add(f'<path d="M{X(0)},{Y(18)} H{X(12)} M{X(0)},{Y(38)} H{X(12)}" stroke="url(#hatch)" stroke-width="9"/>')
    t.add(f'<path d="M{X(70)},{Y(0)} H{X(100)} V{Y(56)} H{X(70)}" stroke="{INK}" stroke-width="1.2" fill="none"/>'
          f'<path d="M{X(70) + 4},{Y(0) + 4} H{X(100) - 4} V{Y(56) - 4} H{X(70)}" stroke="{INK}" stroke-width="1.2" fill="none" stroke-dasharray="14 4"/>')
    # doors (gaps with swings)
    for (u, v, d) in [(19, 24, "h"), (26, 20, "v"), (40, 20, "v"), (55, 20, "v"), (70, 8, "v"), (96, 18, "h"), (96, 36, "h"), (70, 53.5, "v"), (40, 53.5, "v"), (12, 28, "v"), (20, 56, "h")]:
        if d == "h":
            t.add(f'<rect x="{X(u) - 13:.1f}" y="{Y(v) - 6:.1f}" width="26" height="12" fill="{BONE}"/>'
                  f'<path d="M{X(u) - 12:.1f},{Y(v):.1f} A24,24 0 0,1 {X(u) + 12:.1f},{Y(v) - 21:.1f}" stroke="{INK}" stroke-width=".9" fill="none"/>')
        else:
            t.add(f'<rect x="{X(u) - 6:.1f}" y="{Y(v) - 13:.1f}" width="12" height="26" fill="{BONE}"/>'
                  f'<path d="M{X(u):.1f},{Y(v) - 12:.1f} A24,24 0 0,1 {X(u) + 21:.1f},{Y(v) + 12:.1f}" stroke="{INK}" stroke-width=".9" fill="none"/>')
    # labels and room numbers
    for key, (x0, y0, x1, y1, lab) in PLAN.items():
        cx, cy = X((x0 + x1) / 2), Y((y0 + y1) / 2)
        if key in ROOM_NAMES:
            dark = key in ("3", "4")
            t.add(f'<circle cx="{cx:.1f}" cy="{cy - 8:.1f}" r="14" fill="{PAPER if dark else INK}"/>' + t.text(cx, cy - 2.5, key, 15, "sans-m", INK if dark else PAPER, "middle"))
            t.add(t.text(cx, cy + 24, PLAN_NAMES.get(key, ROOM_NAMES[key]), 12.5, "sans-m", PAPER if dark else INK, "middle"))
        else:
            ly = Y(34) if key == "entrance" else cy - 4
            t.add(t.text(cx, ly, lab, 13, "sans-m", INK, "middle"))
    # route
    d = "M" + " L".join(f"{X(u):.1f},{Y(v):.1f}" for u, v in ROUTE)
    flow = t.keyframes([(0, "stroke-dashoffset:0"), (6, "stroke-dashoffset:-60")], dur=6, timing="linear")
    t.add(f'<path class="{flow}" d="{d}" stroke="{OXIDE}" stroke-width="2.2" fill="none" stroke-dasharray="7 5" stroke-linejoin="round"/>')
    ex, ey = X(ROUTE[0][0]), Y(ROUTE[0][1])
    pulse = t.keyframes([(0, "opacity:.9;transform:scale(1)"), (1.4, "opacity:0;transform:scale(3)"), (2.4, "opacity:0;transform:scale(3)")], dur=2.4, timing="ease-out")
    t.add(f'<circle class="{pulse}" cx="{ex:.1f}" cy="{ey:.1f}" r="9" fill="none" stroke="{INK}" stroke-width="1.5"/>'
          f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="8" fill="{LIME}" stroke="{INK}" stroke-width="1.5"/>')
    t.add(pill(t, X(0) - 4, Y(38) + 26, "You are here", pip=LIME, size=13))
    # compass and note
    cx, cy = X(100) - 10, Y(0) - 36
    t.add(f'<g transform="translate({cx + 40},{sy + 60})"><circle r="20" fill="none" stroke="{INK}"/><path d="M0,-17 L6,4 L0,0 L-6,4 Z" fill="{INK}"/>' + t.text(0, -26, "N", 13, "sans-m", INK, "middle") + "</g>")
    t.add(t.text(X(100), Y(56) + 30, "Not to scale", 13, "sans", GRAPHITE, "end"))
    # legend
    lx, ly = X(100) + 46, oy + 4
    groups = [("Gallery I", "The Inspectors", ["1", "2"]), ("Gallery II", "Hands and Water", ["3", "4"]), ("Gallery III", "The New Wing", ["5", "6", "7"])]
    yy = ly
    for g, name, rooms in groups:
        t.add(t.text(lx, yy, g, 17, "display", INK) + t.text(lx + measure(g, 17, "display") + 10, yy, name, 14, "sans", GRAPHITE))
        yy += 28
        for r in rooms:
            t.add(f'<circle cx="{lx + 10}" cy="{yy - 5}" r="10" fill="{INK}"/>' + t.text(lx + 10, yy - .5, r, 12, "sans-m", PAPER, "middle")
                  + t.text(lx + 30, yy, ROOM_NAMES[r], 15, "sans-m", INK))
            yy += 28
        yy += 16
    t.add(t.text(lx, yy + 4, "Then the archive, the shop", 14, "sans", GRAPHITE) + t.text(lx, yy + 24, "and the exit.", 14, "sans", GRAPHITE))
    return t.save("Floor plan: entrance, corridor, Gallery I rooms 1 and 2, Gallery II rooms 3 and 4, the new wing rooms 5 to 7, archive, shop and exit.")


# ═════════════════════════════ Corridor ════════════════════════════════════
THUMBS = [("1", "museum-gisze.jpg", None), ("2", "museum-syndics.jpg", None), ("3", "museum-matthew.jpg", None), ("4", "museum-deluge.jpg", None),
          ("5", "museum-mnemosyne.jpg", (.09, .05, .91, .935)), ("6", None, None), ("7", "museum-airpump.jpg", None)]


def corridor():
    H = 470
    t = Tile("corridor", H, loop=84)
    t.add(wall(t, PUTTY, H))
    t.add(room_plate(t, 96, 40, "C", ("Corridor", "The collection at a glance")))
    step, base_y, maxh, maxw = 250, 330, 170, 190
    items = []
    for i, (num, src, crop) in enumerate(THUMBS):
        if src:
            uri, (iw, ih) = jpeg(src, 320, crop, 64)
            r = min(maxw / iw, maxh / ih)
            w, h = iw * r, ih * r
            t.defs.append(f'<image id="th{num}" width="{w:.0f}" height="{h:.0f}" href="{uri}" xlink:href="{uri}" preserveAspectRatio="none"/>')
        else:
            w, h = 180, 130
            t.defs.append(f'<g id="th{num}"><rect width="{w}" height="{h}" fill="#070906"/>'
                          f'<path d="M-6,-6 H{w + 6} L{w + 8},{h + 16} C{w * .7},{h + 22} {w * .4},{h + 10} -8,{h + 18} Z" fill="#f1f0ed"/>'
                          + "".join(f'<path d="M{w * f:.0f},-6 C{w * (f + .03):.0f},{h * .4:.0f} {w * (f - .03):.0f},{h * .7:.0f} {w * f:.0f},{h + 16}" stroke="#000" stroke-opacity=".07" stroke-width="9" fill="none"/>' for f in (.2, .45, .7))
                          + '</g>')
        items.append((num, w, h))
    band = []
    for rep in range(3):
        for i, (num, w, h) in enumerate(items):
            cx = 140 + (rep * len(items) + i) * step
            x, y = cx - w / 2, base_y - h
            band.append(f'<rect x="{x - 8:.1f}" y="{y - 8:.1f}" width="{w + 16:.1f}" height="{h + 16:.1f}" fill="{"#1c130c" if num not in "567" else "none"}"/>'
                        f'<rect x="{x - 2:.1f}" y="{y - 2:.1f}" width="{w + 4:.1f}" height="{h + 4:.1f}" fill="none" stroke="{BRASS if num not in "567" else "none"}" stroke-width="1.5"/>'
                        f'<use href="#th{num}" x="{x:.1f}" y="{y:.1f}"/>'
                        f'<rect x="{cx - 34:.1f}" y="{y - 30:.1f}" width="68" height="7" rx="3.5" fill="{BRASS}"/>'
                        f'<circle cx="{cx:.1f}" cy="{base_y + 34}" r="12" fill="{INK}"/>')
            band.append(t.text(cx, base_y + 39, num, 13, "sans-m", PAPER, "middle"))
            band.append(t.text(cx + 20, base_y + 39, ROOM_NAMES[num], 14, "sans-m", INK))
    L = len(items) * step
    drift = t.keyframes([(0, "transform:translateX(0)"), (84, f"transform:translateX({-L}px)")], dur=84, timing="linear")
    t.add(f'<g class="{drift}">{"".join(band)}</g>')
    t.add(floor(t, H - 50, 50, "wood"))
    return t.save("Corridor: the seven works drift past on one long wall.")


# ═════════════════════════════ Gallery doorways ════════════════════════════
def doorway(name, roman, title, rooms, inside, glimpse, kind):
    H = 400
    t = Tile(name, H)
    t.add(wall(t, PLATE if kind == "glass" else PUTTY, H, grain=kind != "glass"))
    dx, dy, dw, dh = 640, 70, 330, H - 70 - 54
    if kind == "glass":
        t.add(f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" fill="{CHALK}"/>')
        uri, (iw, ih) = jpeg(glimpse, 300, (.09, .05, .91, .935) if "mnemosyne" in glimpse else None, 70)
        h = 150; w = iw * h / ih
        t.add(f'<image x="{dx + dw / 2 - w / 2:.0f}" y="{dy + 60}" width="{w:.0f}" height="{h}" href="{uri}" xlink:href="{uri}"/>')
        t.add(f'<rect x="{dx}" y="{dy + dh - 30}" width="{dw}" height="30" fill="#d3d5d8"/>')
        left = t.once([(0, "transform:none"), (100, f"transform:translateX({-dw / 2 + 18:.0f}px)")], 1.8, .6)
        right = t.once([(0, "transform:none"), (100, f"transform:translateX({dw / 2 - 18:.0f}px)")], 1.8, .6)
        pane = lambda x: (f'<rect x="{x}" y="{dy}" width="{dw / 2:.0f}" height="{dh}" fill="#ffffff" fill-opacity=".42" stroke="#9aa0a6" stroke-width="2"/>'
                          f'<line x1="{x + 14}" y1="{dy + 20}" x2="{x + 60}" y2="{dy + 70}" stroke="#fff" stroke-width="3" stroke-opacity=".8"/>'
                          f'<rect x="{x + dw / 4 - 18:.0f}" y="{dy + dh / 2}" width="36" height="4" rx="2" fill="#5f6368"/>')
        t.add(f'<g class="{left}">{pane(dx)}</g><g class="{right}">{pane(dx + dw / 2)}</g>')
        t.add(f'<rect x="{dx - 6}" y="{dy - 6}" width="{dw + 12}" height="8" fill="#5f6368"/>')
    else:
        interior = inside
        t.add(f'<rect x="{dx - 14}" y="{dy - 14}" width="{dw + 28}" height="{dh + 14}" fill="#ece8dc"/>'
              f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" fill="{interior}"/>')
        uri, (iw, ih) = jpeg(glimpse, 300, None, 70)
        h = 120; w = iw * h / ih
        lit = "#fff4d6"
        t.add(f'<radialGradient id="g1" cx=".5" cy=".3" r=".7"><stop offset="0" stop-color="{lit}" stop-opacity=".25"/><stop offset="1" stop-color="{lit}" stop-opacity="0"/></radialGradient>'
              f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" fill="url(#g1)"/>'
              f'<rect x="{dx + dw / 2 - w / 2 - 6:.0f}" y="{dy + 64}" width="{w + 12:.0f}" height="{h + 12}" fill="#1c130c"/>'
              f'<image x="{dx + dw / 2 - w / 2:.0f}" y="{dy + 70}" width="{w:.0f}" height="{h}" href="{uri}" xlink:href="{uri}"/>'
              f'<rect x="{dx}" y="{dy + dh - 34}" width="{dw}" height="34" fill="{"#2e1d10" if kind == "wood" else "#050505"}"/>')
    t.add(t.text(96, 190, roman, 96, "display", INK))
    t.add(t.text(100, 236, title, 24, "sans-m", INK))
    t.add(t.text(100, 266, rooms, 17, "sans", GRAPHITE))
    t.add(floor(t, H - 54, 54, "concrete" if kind == "glass" else "wood"))
    return t.save(f"{roman}: {title}. {rooms}.")


# ═════════════════════════════ Archive ═════════════════════════════════════
ARCHIVE = [
    ("A-01", "CopyZero", "AI grading against custom rubrics, layered plagiarism checks and blockchain snapshots of every submission.", "JavaScript", "CopyZero"),
    ("A-02", "ResQPIN", "Emergency SOS on India Post's DIGIPIN geocode, with live tracking for officers, victims and families.", "Dart, Flutter, Firebase", "resQPIN"),
    ("A-03", "SentinelCommerce", "Five cloud-architecture demos on a real AWS account, built to cost a genuine $0.", "Python, AWS CDK", "SentinelCommerce"),
    ("A-04", "Cureva", "Clinical-trial intelligence: plain-English questions answered over a trial knowledge graph.", "Python", "Cureva"),
    ("A-05", "Kalibr", "AI resume tailoring, job search and application tracking.", "React, FastAPI, Celery", "Kalibr"),
    ("A-06", "SwiftType", "A typing-speed test with live WPM, test modes, charts and leaderboards.", "React, Tailwind CSS", "Swift-Type"),
    ("A-07", "check-comp", "A single file that tells you whether a Linux PC is fit for heavy compute.", "Python", "check-comp"),
    ("A-08", "2D platformer", "A Unity side-scroller with combat, enemy AI and parallax backgrounds.", "C#, Unity", "2d-platformer"),
]


def archive_head():
    H = 360
    t = Tile("archive", H)
    t.add(wall(t, PUTTY, H))
    t.add(room_plate(t, 96, 40, "A", ("Archive", "In storage: earlier and smaller works")))
    t.defs.append('<linearGradient id="wood" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6b4626"/><stop offset=".5" stop-color="#4a2f18"/><stop offset="1" stop-color="#2f1d0e"/></linearGradient>'
                  f'<linearGradient id="br" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BRASS_HI}"/><stop offset="1" stop-color="{BRASS_LO}"/></linearGradient>')
    x, y, w, h = 300, 150, 600, 150
    # cards standing up in the open drawer
    rnd = random.Random(2)
    cards = []
    for i in range(16):
        cx = x + 30 + i * 34
        lift = t.keyframes([(0, "transform:translateY(0)"), (1.5 + i * .15, "transform:translateY(0)"), (1.9 + i * .15, "transform:translateY(-10px)"), (2.4 + i * .15, "transform:translateY(0)"), (9, "transform:translateY(0)")], dur=9, timing=EASE)
        tab = rnd.choice([0, 1, 2])
        cards.append(f'<g class="{lift}"><rect x="{cx}" y="{y - 46}" width="{w - 60 - i * 34 + 20 if False else 120}" height="60" fill="#fbf7ec" stroke="#d8cfba"/>'
                     f'<rect x="{cx + 10 + tab * 30}" y="{y - 54}" width="30" height="12" rx="3" fill="#fbf7ec" stroke="#d8cfba"/></g>')
    t.add("".join(cards[::-1]))
    t.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#wood)"/><rect x="{x}" y="{y}" width="{w}" height="6" fill="#7b5532"/>'
          f'<rect x="{x + 12}" y="{y + 14}" width="{w - 24}" height="{h - 28}" fill="none" stroke="#1d1208" stroke-opacity=".5"/>')
    t.add(f'<rect x="{x + w / 2 - 90}" y="{y + 34}" width="180" height="56" rx="3" fill="url(#br)"/><rect x="{x + w / 2 - 80}" y="{y + 42}" width="160" height="40" fill="#fbf7ec"/>'
          + t.text(x + w / 2, y + 69, "Archive", 22, "type", INK, "middle"))
    t.add(f'<path d="M{x + w / 2 - 46},{y + 112} q46,22 92,0" stroke="url(#br)" stroke-width="7" fill="none" stroke-linecap="round"/>')
    t.add(t.text(600, H - 18, "Each card opens the repository.", 15, "sans", GRAPHITE, "middle"))
    return t.save("Archive: a card catalogue drawer of earlier and smaller works.")


def archive_card(code, title, desc, lang, repo):
    H = 320
    t = Tile(f"card-{code.lower()}", H)
    t.defs.append('<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="4" result="n"/>'
                  '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .08 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>')
    t.add(f'<rect width="{W}" height="{H}" fill="{PUTTY}"/>')
    x, y, w, h = 30, 24, W - 60, H - 48
    t.add(f'<rect x="{x + 4}" y="{y + 6}" width="{w}" height="{h}" fill="#000" fill-opacity=".1"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fbf7ec"/>'
          f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" filter="url(#paper)"/>')
    t.add(f'<line x1="{x}" y1="{y + 70}" x2="{x + w}" y2="{y + 70}" stroke="#d9534f" stroke-width="2.5"/>')
    for i in range(1, 6):
        t.add(f'<line x1="{x}" y1="{y + 70 + i * 40}" x2="{x + w}" y2="{y + 70 + i * 40}" stroke="#8fb3d9" stroke-width="1.2"/>')
    t.add(f'<circle cx="{x + w - 60}" cy="{y + h - 40}" r="10" fill="{PUTTY}"/>')
    t.add(t.text(x + 40, y + 54, title, 52, "type", INK))
    t.add(t.text(x + w - 40, y + 50, code, 30, "type", "#9a3a2a", "end"))
    lines = wrap(desc, 35, "type", w - 80)
    for i, l in enumerate(lines[:3]):
        t.add(t.text(x + 40, y + 104 + i * 40, l, 35, "type", "#2b2b2b"))
    t.add(t.text(x + 40, y + h - 32, lang, 28, "type", "#6b6459"))
    return t.save(f"Archive card {code}: {title}. {desc}")


# ═════════════════════════════ Shop and exit ═══════════════════════════════
def shop_head():
    H = 260
    t = Tile("shop", H)
    t.add(wall(t, PUTTY, H))
    t.add(room_plate(t, 96, 40, "S", ("Shop", "Take a postcard on your way out")))
    # a postcard rack
    for i in range(3):
        x = 660 + i * 150
        t.add(f'<rect x="{x}" y="{70}" width="120" height="84" fill="#fbf7ec" stroke="#d8cfba" transform="rotate({(-3, 2, -1)[i]} {x + 60} 110)"/>')
        t.add(f'<rect x="{x + 84}" y="{78}" width="26" height="30" fill="{(OXIDE, LIME, INK)[i]}" transform="rotate({(-3, 2, -1)[i]} {x + 60} 110)"/>')
    t.add(f'<rect x="640" y="164" width="470" height="6" rx="3" fill="{BRASS}"/>')
    t.add(floor(t, H - 50, 50, "wood"))
    return t.save("Museum shop: postcards.")


def postcard(name, title, line, src, crop):
    H = 400
    t = Tile(name, H)
    t.defs.append('<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="6" result="n"/>'
                  '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .08 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>')
    t.add(f'<rect width="{W}" height="{H}" fill="{PUTTY}"/>')
    x, y, w, h = 40, 30, W - 80, H - 60
    t.add(f'<rect x="{x + 5}" y="{y + 7}" width="{w}" height="{h}" fill="#000" fill-opacity=".1"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f6f1e5"/>'
          f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" filter="url(#paper)"/>')
    t.add(f'<line x1="{x + w * .52}" y1="{y + 40}" x2="{x + w * .52}" y2="{y + h - 40}" stroke="#bdb5a3" stroke-width="2"/>')
    t.add(t.text(x + 60, y + 150, title, 96, "display", INK))
    lw = measure(line, 34, "sans-m")
    size = 34 if lw < w * .44 else 34 * w * .44 / lw
    t.add(t.text(x + 64, y + 214, line, round(size, 1), "sans-m", INK))
    t.add(t.text(x + 64, y + 270, "Greetings from Vellore.", 30, "sans", GRAPHITE))
    # stamp
    uri, (iw, ih) = jpeg(src, 260, crop, 72)
    sw, sh = 150, 180
    t.defs.append(f'<clipPath id="st"><rect x="{x + w - 210}" y="{y + 40}" width="{sw}" height="{sh}"/></clipPath>')
    perf = "".join(f'<circle cx="{x + w - 210 + i * 15}" cy="{y + 40 + j}" r="5" fill="#f6f1e5"/>' for i in range(11) for j in (0, sh)) + \
        "".join(f'<circle cx="{x + w - 210 + j}" cy="{y + 40 + i * 15}" r="5" fill="#f6f1e5"/>' for i in range(13) for j in (0, sw))
    t.add(f'<rect x="{x + w - 216}" y="{y + 34}" width="{sw + 12}" height="{sh + 12}" fill="#fff"/>'
          f'<image x="{x + w - 210}" y="{y + 40}" width="{sw}" height="{sh}" href="{uri}" xlink:href="{uri}" preserveAspectRatio="xMidYMid slice" clip-path="url(#st)"/>{perf}')
    t.add(f'<g transform="translate({x + w - 290},{y + 120}) rotate(-12)"><circle r="56" fill="none" stroke="{OXIDE}" stroke-width="3" stroke-opacity=".75"/>'
          f'<circle r="44" fill="none" stroke="{OXIDE}" stroke-width="1.5" stroke-opacity=".75"/>' + t.text(0, -6, "Vellore", 18, "sans-m", OXIDE, "middle", extra='fill-opacity=".8"')
          + t.text(0, 18, "2026", 18, "sans-m", OXIDE, "middle", extra='fill-opacity=".8"')
          + "".join(f'<path d="M70,{-14 + i * 10} q20,-6 40,0 t40,0" stroke="{OXIDE}" stroke-opacity=".6" stroke-width="2" fill="none"/>' for i in range(4)) + "</g>")
    for i in range(3):
        t.add(f'<line x1="{x + w * .56}" y1="{y + h - 130 + i * 44}" x2="{x + w - 50}" y2="{y + h - 130 + i * 44}" stroke="#bdb5a3" stroke-width="2"/>')
    t.add(t.text(x + w * .56 + 6, y + h - 140, "Ajay M.", 34, "display", INK))
    return t.save(f"Postcard: {title}, {line}")


def exit_band():
    H = 320
    t = Tile("exit", H)
    t.add(f'<rect width="{W}" height="{H}" fill="{INK}"/>')
    rise = t.once([(0, "opacity:0;transform:translateY(16px)"), (100, "opacity:1;transform:none")], 1.2, .3)
    t.add(f'<g class="{rise}">' + t.text(96, 132, "Thank you for visiting.", 66, "display", "#f2f0ea") + "</g>")
    t.add(t.text(98, 176, "The paintings are public-domain works reproduced from Wikimedia Commons.", 16, "sans", "#9c9a94"))
    t.add(t.text(98, 200, "Everything around them is drawn in code.", 16, "sans", "#9c9a94"))
    s = "Visit the portfolio"
    w = measure(s, 17, "sans-m") + 40
    t.add(f'<rect x="98" y="232" width="{w:.0f}" height="44" rx="22" fill="{LIME}"/>' + t.text(118, 260, s, 17, "sans-m", INK))
    t.add(t.text(1104, 260, "© 2026 Ajay M.", 14, "sans", "#6f6d68", "end"))
    t.add(f'<rect x="1040" y="100" width="64" height="100" rx="3" fill="none" stroke="#3a3a38" stroke-width="2"/>'
          f'<rect x="1046" y="106" width="52" height="88" fill="#0f2a14"/>' + t.text(1072, 160, "Exit", 15, "sans-m", "#7dff9a", "middle"))
    return t.save("Thank you for visiting. Visit the portfolio.")


ALL = [entrance, ticket, floorplan, corridor, archive_head, shop_head, exit_band]
