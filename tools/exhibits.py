"""Devices that stand beside each painting, and the slow four-step demo each one plays.
Every demo is one concrete use of the project, told so a visitor understands it at a glance."""
import math, random

from lib import *

T = 36.0
STEPS = [0.6, 5.6, 10.6, 15.6]          # each step gets five seconds
HOLD = 35.2                             # everything clears just before the loop restarts
COPPER = "#d9773f"
OK = "#3a7d1f"


def on(t, a, b=None, rise=6, fade=.6, scale=None):
    return t.window(a, b if b is not None else HOLD, fade, rise, scale)


def g(cls, body, extra=""):
    return f'<g class="{cls}" {extra}>{body}</g>'


# ── devices ──────────────────────────────────────────────────────────────
def _shadow(t, cx, y, w):
    sid = t.uid("dsh")
    t.defs.append(f'<radialGradient id="{sid}"><stop offset="0" stop-color="#000" stop-opacity=".35"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')
    return f'<ellipse cx="{cx:.0f}" cy="{y:.0f}" rx="{w * .55:.0f}" ry="{w * .05:.0f}" fill="url(#{sid})"/>'


def laptop(t, x, y, w, screen, base=520):
    """A slim laptop. screen(t, sw, sh) draws the display in local coordinates, scaled up by w/base."""
    k = w / base
    h = w * .63
    sx, sy, sw, sh = x + 13, y + 13, w - 26, h - 24
    cid = t.uid("scr")
    t.defs.append(f'<clipPath id="{cid}"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="5"/></clipPath>')
    bid = t.uid("base")
    t.defs.append(f'<linearGradient id="{bid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e4e5e8"/><stop offset=".6" stop-color="#c3c5ca"/><stop offset="1" stop-color="#8e9096"/></linearGradient>')
    return (_shadow(t, x + w / 2, y + h + 22, w * 1.2) +
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="#1b1b1d"/><rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" rx="17" fill="none" stroke="#4a4a4e" stroke-opacity=".6"/>'
            f'<circle cx="{x + w / 2}" cy="{y + 7}" r="2.2" fill="#3a3a3e"/>'
            f'<g clip-path="url(#{cid})"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="#fff"/><g transform="translate({sx},{sy}) scale({k:.4f})">{screen(t, sw / k, sh / k)}</g></g>'
            f'<path d="M{x - 34},{y + h} H{x + w + 34} L{x + w + 26},{y + h + 14} Q{x + w / 2},{y + h + 20} {x - 26},{y + h + 14} Z" fill="url(#{bid})"/>'
            f'<rect x="{x + w / 2 - 44}" y="{y + h}" width="88" height="5" rx="2.5" fill="#9fa1a6"/>'), h + 20


def tablet(t, x, y, w, h, screen, base=500):
    k = w / base
    sx, sy, sw, sh = x + 16, y + 16, w - 32, h - 32
    cid = t.uid("scr")
    t.defs.append(f'<clipPath id="{cid}"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="10"/></clipPath>')
    return (_shadow(t, x + w / 2, y + h + 14, w) +
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="28" fill="#1b1b1d"/><rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" rx="27" fill="none" stroke="#55555a" stroke-opacity=".6"/>'
            f'<circle cx="{x + 8}" cy="{y + h / 2}" r="2.2" fill="#3a3a3e"/>'
            f'<g clip-path="url(#{cid})"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="#fff"/><g transform="translate({sx},{sy}) scale({k:.4f})">{screen(t, sw / k, sh / k)}</g></g>'), h


def phone(t, x, y, w, screen, dark=False, base=250):
    k = w / base
    h = w * 2.04
    sx, sy, sw, sh = x + 11, y + 11, w - 22, h - 22
    cid = t.uid("scr")
    t.defs.append(f'<clipPath id="{cid}"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="34"/></clipPath>')
    return (_shadow(t, x + w / 2, y + h + 14, w * 1.2) +
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="44" fill="#1b1b1d"/><rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" rx="43" fill="none" stroke="#5a5a5f" stroke-opacity=".7"/>'
            f'<rect x="{x - 2}" y="{y + 120}" width="3" height="46" rx="1.5" fill="#2a2a2d"/>'
            f'<g clip-path="url(#{cid})"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{"#0f1317" if dark else "#f6f6f7"}"/><g transform="translate({sx},{sy}) scale({k:.4f})">{screen(t, sw / k, sh / k)}</g></g>'
            f'<rect x="{x + w / 2 - 38}" y="{y + 20}" width="76" height="22" rx="11" fill="#000"/>'), h


def stepper(t, x, y, w, labels, dark=False):
    """Numbered steps under the exhibit; the one playing lights up and its bar fills."""
    ink = "#f2f0ea" if dark else INK
    mute = "#8f8d87" if dark else "#6f6e69"
    col = w / len(labels)
    out = []
    for i, lab in enumerate(labels):
        cx = x + i * col
        a = STEPS[i]
        b = STEPS[i + 1] if i + 1 < len(STEPS) else HOLD
        out.append(f'<line x1="{cx}" y1="{y}" x2="{cx + col - 24}" y2="{y}" stroke="{mute}" stroke-opacity=".45" stroke-width="2"/>')
        fill = t.keyframes([(0, "transform:scaleX(0)"), (a, "transform:scaleX(0)"), (a + 4.8, "transform:scaleX(1)"), (HOLD, "transform:scaleX(1)"), (HOLD + .4, "transform:scaleX(0)"), (T, "transform:scaleX(0)")],
                           timing="linear", origin="0% 50%")
        out.append(f'<rect class="{fill}" x="{cx}" y="{y - 1.5}" width="{col - 24}" height="3" fill="{LIME if dark else INK}"/>')
        out.append(f'<circle cx="{cx + 13}" cy="{y + 30}" r="13" fill="none" stroke="{mute}"/>' + t.text(cx + 13, y + 35, str(i + 1), 13, "sans-m", mute, "middle"))
        lines = wrap(lab, 16, "sans-m", col - 60)
        out.append("".join(t.text(cx + 36, y + 35 + k * 20, l, 16, "sans-m", mute) for k, l in enumerate(lines)))
        act = on(t, a, b + .05, rise=0, fade=.4)
        out.append(g(act, f'<circle cx="{cx + 13}" cy="{y + 30}" r="13" fill="{LIME}"/>' + t.text(cx + 13, y + 35, str(i + 1), 13, "sans-m", INK, "middle")
                     + "".join(t.text(cx + 36, y + 35 + k * 20, l, 16, "sans-m", ink) for k, l in enumerate(lines))))
    return "".join(out)


# ── small UI pieces ──────────────────────────────────────────────────────
def chrome_bar(t, w, title, dark=False):
    bg, ink = ("#2a2a2d", "#c9c9cc") if dark else ("#efeff1", "#55555a")
    return (f'<rect width="{w}" height="30" fill="{bg}"/>' + "".join(f'<circle cx="{14 + i * 14}" cy="15" r="4.5" fill="{c}"/>' for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]))
            + f'<rect x="{w / 2 - 110}" y="7" width="220" height="17" rx="8.5" fill="{"#3a3a3e" if dark else "#ffffff"}"/>'
            + t.text(w / 2, 19.5, title, 11, "sans", ink, "middle"))


def bubble(t, x, y, who, color, text, w=190, ink=INK, bg="#ffffff"):
    lines = wrap(text, 12.5, "sans", w - 44)
    h = 16 + len(lines) * 16
    return (f'<circle cx="{x + 11}" cy="{y + 11}" r="11" fill="{color}"/>' + t.text(x + 11, y + 15.5, who, 11.5, "sans-m", INK if color in (LIME, CHALK) else "#fff", "middle")
            + f'<rect x="{x + 28}" y="{y}" width="{w - 28}" height="{h}" rx="9" fill="{bg}" stroke="#e3e3e6"/>'
            + "".join(t.text(x + 38, y + 18 + k * 16, l, 12.5, "sans", ink) for k, l in enumerate(lines))), h


def check(x, y, c=OK, s=1):
    return f'<path d="M{x - 4 * s},{y} l{3 * s},{3 * s} l{6 * s},{-7 * s}" stroke="{c}" stroke-width="{2 * s}" fill="none" stroke-linecap="round"/>'


# ═════════════════════════════ KAAVAL ══════════════════════════════════════
def kaaval_screen(t, w, h):
    S = STEPS
    o = [chrome_bar(t, w, "bank.example/account")]
    lw = w * .56
    # the bank page
    o.append(t.text(18, 58, "Your account", 16, "sans-m", INK))
    for i, bw in enumerate([.8, .6, .7]):
        o.append(f'<rect x="18" y="{74 + i * 22}" width="{(lw - 36) * bw:.0f}" height="10" rx="5" fill="#ececef"/>')
    o.append(f'<rect x="18" y="132" width="92" height="28" rx="14" fill="{INK}"/>' + t.text(64, 150, "Transfer", 12, "sans-m", "#fff", "middle"))
    # PulseLock panel
    o.append(f'<rect x="{lw}" y="30" width="{w - lw}" height="{h - 30}" fill="#111214"/>'
             f'<circle cx="{lw + 16}" cy="48" r="4.5" fill="{LIME}"/>' + t.text(lw + 27, 52, "PulseLock gateway", 12, "sans-m", "#f2f0ea"))
    # 1 passkey sign-in
    m = on(t, S[0] + .2, S[1] - .3, scale=.94)
    o.append(g(m, f'<rect x="28" y="54" width="{lw - 56}" height="150" rx="14" fill="#fff" stroke="#e3e3e6" {lift_filter(t)}/>'
               + t.text(lw / 2, 84, "Sign in with a passkey", 14, "sans-m", INK, "middle")
               + "".join(f'<path d="M{lw / 2 - r},{140} a{r},{r} 0 0 1 {2 * r},0" stroke="{INK}" stroke-width="2" fill="none" stroke-opacity="{.4 + i * .2}"/>' for i, r in enumerate([12, 20, 28]))
               + t.text(lw / 2, 178, "Touch the sensor", 11.5, "sans", "#77777c", "middle")))
    k = on(t, S[0] + 2.0, scale=.9)
    o.append(g(k, f'<rect x="{lw + 12}" y="66" width="{w - lw - 24}" height="46" rx="10" fill="#1d2410" stroke="{LIME}" stroke-opacity=".7"/>'
               + t.text(lw + 24, 85, "Session key created", 12, "sans-m", LIME) + t.text(lw + 24, 101, "P-256, cannot be exported", 10.5, "sans", "#b9c48f")))
    # 2 every request signed
    rows = [("GET /account", "seq 41"), ("POST /transfer", "seq 42"), ("GET /statements", "seq 43")]
    for i, (r, s) in enumerate(rows):
        c = on(t, S[1] + .3 + i * 1.3)
        yy = 128 + i * 30
        o.append(g(c, f'<rect x="{lw + 12}" y="{yy}" width="{w - lw - 24}" height="24" rx="6" fill="#1a1b1e"/>'
                   + t.text(lw + 20, yy + 16, r, 11, "type", "#e8e8ea") + t.text(w - 36, yy + 16, s, 10.5, "sans", "#8e8e93", "end") + check(w - 22, yy + 11, LIME, .9)))
    # 3 the stolen cookie
    a = on(t, S[2] + .2, scale=.92)
    o.append(g(a, f'<rect x="20" y="{h - 128}" width="{lw - 30}" height="108" rx="10" fill="#1b1310" stroke="{COPPER}" stroke-width="1.5" {lift_filter(t)}/>'
               + t.text(34, h - 106, "Attacker's machine", 12, "sans-m", COPPER) + t.text(34, h - 84, "Cookie: session=7f3a...c91", 11, "type", "#f1d8c8")
               + t.text(34, h - 64, "Replaying POST /transfer", 11, "type", "#f1d8c8") + t.text(34, h - 42, "No browser key", 11, "sans", "#c9a48f")))
    r = on(t, S[2] + 2.2)
    yy = 218
    o.append(g(r, f'<rect x="{lw + 12}" y="{yy}" width="{w - lw - 24}" height="40" rx="6" fill="#2a1710" stroke="{COPPER}"/>'
               + t.text(lw + 20, yy + 16, "POST /transfer", 11, "type", "#f1d8c8") + t.text(lw + 20, yy + 32, "no key signature: 403", 11, "sans-m", COPPER)))
    # 4 explained
    e = on(t, S[3] + .2, scale=.94)
    o.append(g(e, f'<rect x="12" y="40" width="{lw - 22}" height="{h - 174}" rx="12" fill="#ffffff" stroke="#e3e3e6" {lift_filter(t)}/>'
               + f'<circle cx="36" cy="66" r="9" fill="{COPPER}"/>' + t.text(52, 71, "Session hijack blocked", 13.5, "sans-m", INK)
               + "".join(t.text(28, 96 + i * 16, l, 11.5, "sans", "#4a4a4f") for i, l in enumerate(wrap("A request carried this session's cookie but not its browser key. It was refused and logged.", 11.5, "sans", lw - 60)))))
    return "".join(o)


# ═════════════════════════════ CodeJury ════════════════════════════════════
def codejury_screen(t, w, h):
    S = STEPS
    o = [chrome_bar(t, w, "CodeJury: case 412")]
    lw = w * .52
    o.append(f'<rect x="0" y="30" width="{lw}" height="{h - 30}" fill="#fbfbfc"/>' + t.text(14, 50, "stats.py", 11.5, "sans-m", "#55555a"))
    code = [(1, "def mean(xs):"), (2, "    return sum(xs) / len(xs)"), (6, "def test_mean_empty():"), (7, "    assert mean([]) == 0.0")]
    ly = lambda n: 72 + (n - 1) * 19
    for n, s in code:
        o.append(t.text(14, ly(n), str(n), 11, "type", "#b0b0b5") + t.text(34, ly(n), s, 11.5, "type", INK) if n != 2 else "")
    bad = on(t, S[0] + .1, S[1] + 1.4, rise=0)
    o.append(g(bad, f'<rect x="28" y="{ly(2) - 13}" width="{lw - 36}" height="18" fill="#fbe3d6"/>' + t.text(14, ly(2), "2", 11, "type", "#b0b0b5")
               + t.text(34, ly(2), "    return sum(xs) / len(xs)", 11.5, "type", INK)))
    fixed = on(t, S[1] + 1.4, rise=0)
    o.append(g(fixed, f'<rect x="28" y="{ly(2) - 13}" width="{lw - 36}" height="56" fill="#e9f7d9"/>'
               + "".join(t.text(14, ly(n), str(n), 11, "type", "#b0b0b5") + t.text(34, ly(n), s, 11.5, "type", INK)
                         for n, s in [(2, "    if not xs:"), (3, "        return 0.0"), (4, "    return sum(xs) / len(xs)")])))
    # terminal
    ty = h - 70
    o.append(f'<rect x="0" y="{ty}" width="{lw}" height="70" fill="#141518"/>')
    o.append(g(on(t, S[0] + .8, S[3]), t.text(12, ty + 22, "FAILED test_mean_empty", 11, "type", COPPER) + t.text(12, ty + 40, "ZeroDivisionError: division by zero", 11, "type", "#c9a48f")))
    o.append(g(on(t, S[3] + .2), t.text(12, ty + 22, "sandbox (isolated ARM64): 3 tests", 11, "type", "#c9c9cc")))
    o.append(g(on(t, S[3] + 1.8, scale=1.2), t.text(12, ty + 42, "3 passed", 12, "type", LIME) + t.text(90, ty + 42, "evidence saved", 11, "type", "#8e8e93")))
    # jury
    o.append(f'<rect x="{lw}" y="30" width="{w - lw}" height="{h - 30}" fill="#f1f1f3"/>' + t.text(lw + 14, 50, "The jury", 11.5, "sans-m", "#55555a"))
    bx, bw = lw + 10, w - lw - 20
    b1, h1 = bubble(t, bx, 62, "F", LIME, "Fixer: guard the empty list and return 0.0.", bw)
    b2, h2 = bubble(t, bx, 62 + h1 + 8, "C", COPPER, "Critic: should empty input raise instead?", bw)
    b3, h3 = bubble(t, bx, 62 + h1 + h2 + 16, "J", INK, "Judge: the test says 0.0. Accept it, run the sandbox.", bw)
    o.append(g(on(t, S[1] + .3, scale=.95), b1))
    o.append(g(on(t, S[2] + .3, scale=.95), b2))
    o.append(g(on(t, S[2] + 2.4, scale=.95), b3))
    st = on(t, S[3] + 2.4, scale=1.6)
    o.append(g(st, f'<rect x="{bx + 30}" y="{62 + h1 + h2 + h3 + 30}" width="120" height="30" rx="15" fill="{LIME}" transform="rotate(-6 {bx + 90} {62 + h1 + h2 + h3 + 45})"/>'
               + t.text(bx + 90, 62 + h1 + h2 + h3 + 50, "Patch accepted", 12.5, "sans-m", INK, "middle", extra=f'transform="rotate(-6 {bx + 90} {62 + h1 + h2 + h3 + 45})"')))
    return "".join(o)


# ═════════════════════════════ Setu ════════════════════════════════════════
def person(cx, cy, s, skin, shirt, hair="#2a1d16"):
    return (f'<path d="M{cx - 30 * s},{cy + 30 * s} q0,-26 {30 * s},-28 q{30 * s},2 {30 * s},28 Z" fill="{shirt}"/>'
            f'<rect x="{cx - 5 * s}" y="{cy - 8 * s}" width="{10 * s}" height="{8 * s}" fill="{skin}"/>'
            f'<circle cx="{cx}" cy="{cy - 18 * s}" r="{13 * s}" fill="{skin}"/>'
            f'<path d="M{cx - 13 * s},{cy - 18 * s} a{13 * s},{13 * s} 0 0 1 {26 * s},0 q-6,-6 -13,-5 q-7,-1 -13,5 Z" fill="{hair}"/>')


def hand(x, y, skin, dots=None):
    """An open hand: palm and four fingers, with optional landmark dots."""
    o = f'<ellipse cx="{x}" cy="{y}" rx="7" ry="8" fill="{skin}"/>'
    for i, (dx, ln) in enumerate([(-5, 9), (-1.6, 11), (1.8, 11), (5.2, 9)]):
        o += f'<rect x="{x + dx - 1.6:.1f}" y="{y - 6 - ln:.1f}" width="3.2" height="{ln}" rx="1.6" fill="{skin}"/>'
    o += f'<rect x="{x - 11}" y="{y - 3}" width="7" height="3.2" rx="1.6" fill="{skin}" transform="rotate(-30 {x - 7} {y})"/>'
    if dots:
        for dx, dy in [(0, 2), (-5, -15), (-1.6, -17), (1.8, -17), (5.2, -15), (-9, -6), (0, -6)]:
            o += f'<circle cx="{x + dx}" cy="{y + dy}" r="1.8" fill="{dots}"/>'
    return o


def setu_screen(t, w, h):
    S = STEPS
    o = [f'<rect width="{w}" height="{h}" fill="#151517"/>', chrome_bar(t, w, "Team call: 4 people", dark=True)]
    gw, gh = (w - 24) / 2, (h - 30 - 104) / 2
    tiles = [(8, 38, "Priya"), (16 + gw, 38, "Rahul"), (8, 46 + gh, "Setu, interpreter"), (16 + gw, 46 + gh, "You")]
    for x, y, n in tiles:
        o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{gw:.0f}" height="{gh:.0f}" rx="8" fill="#26262a"/>')
    # Priya signs
    px, py = tiles[0][0] + gw / 2, tiles[0][1] + gh * .62
    o.append(person(px, py, 1, "#c99a7a", "#5b6b8a", "#3b2416"))
    wave = t.keyframes([(0, "transform:translate(0px,0px)"), (.5, "transform:translate(-6px,-8px)"), (1, "transform:translate(0px,0px)")], dur=1, timing="ease-in-out")
    o.append(g(on(t, S[1] + .2, S[2]), f'<g class="{wave}">{hand(px + 34, py - 8, "#c99a7a", LIME)}</g>'))
    o.append(g(on(t, S[3] + .2), f'<g class="{wave}">{hand(px + 34, py - 8, "#c99a7a", COPPER)}</g>'))
    # Rahul speaks
    rx, ry = tiles[1][0] + gw / 2, tiles[1][1] + gh * .62
    talk = t.keyframes([(0, "opacity:.9;transform:scale(1)"), (.6, "opacity:0;transform:scale(1.5)"), (1.2, "opacity:0;transform:scale(1.5)")], dur=1.2, timing="ease-out")
    o.append(g(on(t, S[2] + .2, S[3]), f'<circle class="{talk}" cx="{rx}" cy="{ry - 18}" r="22" fill="none" stroke="{LIME}" stroke-width="2"/>'))
    yx, yy = tiles[3][0] + gw / 2, tiles[3][1] + gh * .62
    o.append(person(yx, yy, 1, "#b88a68", "#6b5b8a"))
    # Setu joins and signs
    sx, sy = tiles[2][0] + gw / 2, tiles[2][1] + gh * .62
    la = t.keyframes([(0, "transform:translate(0px,0px)"), (.7, "transform:translate(-5px,-7px)"), (1.4, "transform:translate(2px,-2px)"), (2.0, "transform:translate(0px,0px)")], dur=2.0, timing="ease-in-out")
    ra = t.keyframes([(0, "transform:translate(0px,0px)"), (.6, "transform:translate(6px,-4px)"), (1.3, "transform:translate(-3px,-9px)"), (2.0, "transform:translate(0px,0px)")], dur=2.0, timing="ease-in-out")
    setu = (person(sx, sy, 1, "#d9cfb6", "#2f3a1a", "#d9cfb6") + f'<circle cx="{sx}" cy="{sy - 18}" r="13" fill="none" stroke="{LIME}" stroke-width="1.5"/>'
            + f'<g class="{la}">{hand(sx - 26, sy - 4, "#d9cfb6")}</g><g class="{ra}">{hand(sx + 26, sy - 6, "#d9cfb6")}</g>'
            + f'<rect x="{sx + 22}" y="{sy - 46}" width="30" height="14" rx="7" fill="{LIME}"/>' + t.text(sx + 37, sy - 36, "AI", 9.5, "sans-m", INK, "middle"))
    o.append(g(on(t, S[0] + 1.0, scale=.9), setu))
    o.append(g(on(t, S[0] + .2, S[0] + 1.2, rise=0), t.text(sx, sy - 6, "Joining...", 12, "sans-m", "#9c9a94", "middle")))
    o.append(person(rx, ry, 1, "#a77b5c", "#4c7a5b", "#1b1410"))
    for x, y, n in tiles:
        o.append(t.text(x + 10, y + gh - 10, n, 11, "sans-m", "#e8e8ea"))
    # toast and captions
    o.append(g(on(t, S[0] + 1.4, S[1], scale=.95), f'<rect x="{w / 2 - 90}" y="40" width="180" height="26" rx="13" fill="{LIME}"/>' + t.text(w / 2, 57, "Setu joined the call", 12, "sans-m", INK, "middle")))
    cap = lambda txt, col="#ffffff": (f'<rect x="10" y="{h - 52}" width="{w - 20}" height="42" rx="8" fill="#000" fill-opacity=".85"/>' + t.text(w / 2, h - 26, txt, 13, "sans-m", col, "middle"))
    chip = lambda txt, col=LIME: (f'<rect x="{w / 2 - measure(txt, 11.5, "sans-m") / 2 - 10:.0f}" y="{h - 80}" width="{measure(txt, 11.5, "sans-m") + 20:.0f}" height="22" rx="11" fill="{col}"/>'
                                  + t.text(w / 2, h - 65, txt, 11.5, "sans-m", INK, "middle"))
    o.append(g(on(t, S[1] + 1.0, S[2]), chip("Reading signs: HELLO, ALL, SEE, ME") + cap("Priya: “Hello, can everyone see me?”")))
    o.append(g(on(t, S[2] + .8, S[3]), chip("Signing for Priya: YES, WELCOME, TEAM") + cap("Rahul: “Yes! Welcome to the team.”")))
    o.append(g(on(t, S[3] + 1.0), chip("Low confidence", COPPER) + cap("Setu: “Sorry, could you sign that again?”", "#f6c9ac")))
    return "".join(o)


# ═════════════════════════════ Flood ═══════════════════════════════════════
def flood_screen(t, w, h):
    S = STEPS
    o = [f'<rect width="{w}" height="{h}" fill="#f6f6f7"/>', t.text(16, 26, "Flood forecast: VIT Vellore campus", 14, "sans-m", INK),
         f'<rect x="{w - 72}" y="12" width="58" height="20" rx="10" fill="{INK}"/>' + t.text(w - 43, 26, "72 h", 11.5, "sans-m", "#fff", "middle")]
    mx, my, mw, mh = 12, 42, w * .6, h - 96
    t.defs.append(f'<clipPath id="mapclip"><rect x="{mx}" y="{my}" width="{mw:.0f}" height="{mh}" rx="10"/></clipPath>')
    o.append(f'<rect x="{mx}" y="{my}" width="{mw:.0f}" height="{mh}" rx="10" fill="#e7ece4"/><g clip-path="url(#mapclip)">')
    rnd = random.Random(5)
    # roads and buildings
    o.append(f'<path d="M{mx},{my + mh * .55} H{mx + mw} M{mx + mw * .42},{my} V{my + mh}" stroke="#ffffff" stroke-width="10"/>')
    blocks = [("A", .08, .10, .26, .32), ("B", .55, .10, .3, .28), ("C", .10, .66, .24, .26), ("D", .55, .64, .18, .2), ("E", .78, .64, .16, .3)]
    risk = {"C": "#d9534f", "D": "#e6a23c", "A": "#e6a23c"}
    for n, fx, fy, fw, fh in blocks:
        x, y, bw, bh = mx + fx * mw, my + fy * mh, fw * mw, fh * mh
        o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{bw:.0f}" height="{bh:.0f}" rx="4" fill="#ffffff" stroke="#cfd3cc"/>' + t.text(x + bw / 2, y + bh / 2 + 4, f"Block {n}", 10.5, "sans-m", "#6b6b70", "middle"))
        if n in risk:
            o.append(g(on(t, S[2] + .4 + "CDA".index(n) * .5, rise=0), f'<rect x="{x:.0f}" y="{y:.0f}" width="{bw:.0f}" height="{bh:.0f}" rx="4" fill="{risk[n]}" fill-opacity=".25" stroke="{risk[n]}" stroke-width="2"/>'))
    # water spreading over three time steps
    for k, (sc, op) in enumerate([(.5, .35), (.8, .45), (1.1, .55)]):
        cx, cy = mx + mw * .3, my + mh * .78
        pts = []
        for a in range(0, 360, 30):
            r = (38 + rnd.uniform(-8, 10)) * sc * (1.6 if 100 < a < 260 else 1.0)
            pts.append(f"{cx + r * 1.6 * math.cos(math.radians(a)):.0f},{cy + r * .7 * math.sin(math.radians(a)):.0f}")
        o.append(g(on(t, S[1] + .4 + k * 1.4, rise=0, fade=1.0), f'<polygon points="{" ".join(pts)}" fill="#3b8fd6" fill-opacity="{op}"/>'))
    o.append("</g>")
    # time slider
    sy = my + mh + 20
    o.append(f'<line x1="{mx + 8}" y1="{sy}" x2="{mx + mw - 8}" y2="{sy}" stroke="#c9c9cc" stroke-width="3" stroke-linecap="round"/>'
             + t.text(mx + 8, sy + 22, "Now", 11, "sans", "#55555a") + t.text(mx + mw - 8, sy + 22, "+72 h", 11, "sans", "#55555a", "end"))
    head = t.keyframes([(0, "transform:translateX(0px)"), (S[1] + .4, "transform:translateX(0px)"), (S[2], f"transform:translateX({mw - 16:.0f}px)"), (HOLD, f"transform:translateX({mw - 16:.0f}px)"), (T, "transform:translateX(0px)")], timing="ease-in-out")
    o.append(f'<g class="{head}"><circle cx="{mx + 8}" cy="{sy}" r="7" fill="{INK}"/></g>')
    # right panel, one card per step
    rx, rw = mx + mw + 12, w - mw - 36
    card = lambda a, b, body: g(on(t, a, b, scale=.96), f'<rect x="{rx:.0f}" y="{my}" width="{rw:.0f}" height="{mh + 30}" rx="10" fill="#ffffff" stroke="#e3e3e6"/>' + body)
    lines = []
    for i in range(31):
        v, pts = 0, []
        for s in range(13):
            v += max(0, rnd.gauss(1.1, .9))
            pts.append(f"{rx + 10 + s * (rw - 20) / 12:.0f},{my + 150 - v * 6:.0f}")
        lines.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="#3b8fd6" stroke-opacity=".28" stroke-width="1"/>')
    o.append(card(S[0] + .3, S[1] + .2, t.text(rx + 12, my + 22, "Rainfall, next 72 h", 12, "sans-m", INK) + t.text(rx + 12, my + 38, "31 forecast runs (GEFS)", 10.5, "sans", "#77777c") + "".join(lines)))
    chips = "".join(g(on(t, S[1] + .4 + k * 1.4, S[2] + .2, rise=0), f'<rect x="{rx + 12}" y="{my + 102 + k * 30}" width="{rw - 24:.0f}" height="24" rx="12" fill="#e7f0fa"/>'
                      + f'<circle cx="{rx + 26}" cy="{my + 114 + k * 30}" r="5" fill="#3b8fd6" fill-opacity="{.4 + k * .3:.1f}"/>' + t.text(rx + 38, my + 118 + k * 30, lbl, 11, "sans-m", INK))
                    for k, lbl in enumerate(["+24 h: water pools", "+48 h: it spreads", "+72 h: peak extent"]))
    o.append(card(S[1] + .2, S[2] + .2, chips + t.text(rx + 12, my + 22, "Water depth", 12, "sans-m", INK) + t.text(rx + 12, my + 38, "metre-scale, on 7,458 nodes", 10.5, "sans", "#77777c")
                  + f'<defs><linearGradient id="dep" x1="0" x2="1"><stop offset="0" stop-color="#3b8fd6" stop-opacity=".15"/><stop offset="1" stop-color="#3b8fd6"/></linearGradient></defs>'
                  + f'<rect x="{rx + 12}" y="{my + 54}" width="{rw - 24}" height="12" rx="6" fill="url(#dep)"/>' + t.text(rx + 12, my + 82, "0 m", 10, "sans", "#77777c") + t.text(rx + rw - 12, my + 82, "deeper", 10, "sans", "#77777c", "end")))
    risks = [("Block C", "High", "#d9534f"), ("Block D", "Medium", "#e6a23c"), ("Block A", "Medium", "#e6a23c"), ("Block B", "Low", "#3a7d1f")]
    o.append(card(S[2] + .2, S[3] + .2, t.text(rx + 12, my + 22, "Risk by building", 12, "sans-m", INK)
                  + "".join(t.text(rx + 12, my + 50 + i * 24, n, 11.5, "sans", INK) + f'<rect x="{rx + rw - 66}" y="{my + 38 + i * 24}" width="54" height="17" rx="8.5" fill="{c}" fill-opacity=".18"/>'
                            + t.text(rx + rw - 39, my + 50 + i * 24, r, 10, "sans-m", c, "middle") for i, (n, r, c) in enumerate(risks))))
    langs = ["English", "Tamil", "Hindi", "Telugu", "Malayalam", "Kannada"]
    o.append(card(S[3] + .2, None, f'<circle cx="{rx + 22}" cy="{my + 22}" r="9" fill="#d9534f"/>' + t.text(rx + 38, my + 27, "Flood warning", 13, "sans-m", INK)
                  + "".join(t.text(rx + 12, my + 52 + i * 15, l, 11, "sans", "#4a4a4f") for i, l in enumerate(wrap("Waterlogging likely around Block C. Avoid the low road.", 11, "sans", rw - 24)))
                  + "".join(f'<rect x="{rx + 12 + (i % 2) * (rw / 2 - 6):.0f}" y="{my + 100 + (i // 2) * 24}" width="{rw / 2 - 18:.0f}" height="19" rx="9.5" fill="#f1f1f3"/>'
                            + t.text(rx + 12 + (i % 2) * (rw / 2 - 6) + (rw / 2 - 18) / 2, my + 113 + (i // 2) * 24, l, 10, "sans-m", INK, "middle") for i, l in enumerate(langs))
                  + t.text(rx + 12, my + 186, "CAP 1.2, government format", 10, "sans", "#77777c")))
    return "".join(o)


# ═════════════════════════════ ResQPIN ═════════════════════════════════════
def resq_screen(t, w, h):
    S = STEPS
    o = [t.text(26, 34, "9:41", 12, "sans-m", "#e8e8ea"), t.text(w / 2, 82, "ResQPIN", 16, "sans-m", "#e8e8ea", "middle")]
    cx, cy = w / 2, h * .42
    # 1 SOS
    pulse = t.keyframes([(0, "opacity:.6;transform:scale(1)"), (1.4, "opacity:0;transform:scale(1.6)"), (1.6, "opacity:0;transform:scale(1.6)")], dur=1.6, timing="ease-out")
    sos = (f'<circle class="{pulse}" cx="{cx}" cy="{cy}" r="62" fill="none" stroke="#ff5a4e" stroke-width="3"/>'
           f'<circle cx="{cx}" cy="{cy}" r="62" fill="#ff5a4e"/>' + t.text(cx, cy + 10, "SOS", 30, "sans-m", "#fff", "middle"))
    o.append(g(on(t, S[0], S[1] - .2, rise=0), sos + t.text(cx, cy + 96, "Hold for Coast Guard", 12.5, "sans", "#b9b9be", "middle")))
    o.append(g(on(t, S[0] + 2.4, S[1] - .2, scale=.9), f'<rect x="16" y="{h * .72:.0f}" width="{w - 32}" height="54" rx="14" fill="{LIME}"/>'
               + t.text(w / 2, h * .72 + 24, "Coast Guard alerted", 13.5, "sans-m", INK, "middle") + t.text(w / 2, h * .72 + 42, "Fisherman mode", 11, "sans", "#3d4a22", "middle")))
    # 2 DIGIPIN
    gx, gy, gs = 30, 112, w - 60
    grid = "".join(f'<line x1="{gx + i * gs / 4:.0f}" y1="{gy}" x2="{gx + i * gs / 4:.0f}" y2="{gy + gs}" stroke="#3a4048"/><line x1="{gx}" y1="{gy + i * gs / 4:.0f}" x2="{gx + gs}" y2="{gy + i * gs / 4:.0f}" stroke="#3a4048"/>' for i in range(5))
    lv = []
    for k, (a, code) in enumerate([(S[1] + .2, "4PJ"), (S[1] + 1.8, "4PJ-9KT"), (S[1] + 3.4, "4PJ-9KT-2C7M")]):
        cell = [(2, 2), (1, 2), (1, 0)][k]
        hi = f'<rect x="{gx + cell[0] * gs / 4:.0f}" y="{gy + cell[1] * gs / 4:.0f}" width="{gs / 4:.0f}" height="{gs / 4:.0f}" fill="{LIME}" fill-opacity=".3" stroke="{LIME}" stroke-width="2"/>'
        b = S[1] + 1.8 + k * 1.6 if k < 2 else S[2] - .2
        zoom = t.keyframes([(0, "opacity:0;transform:scale(1)"), (a, "opacity:0;transform:scale(1)"), (a + .3, "opacity:1;transform:scale(1)"), (b - .4, "opacity:1;transform:scale(1)"),
                            (b, f"opacity:0;transform:scale({4 if k < 2 else 1})"), (T, "opacity:0;transform:scale(1)")], timing="cubic-bezier(.5,0,.2,1)",
                           origin=f"{(cell[0] + .5) * 25:.1f}% {(cell[1] + .5) * 25:.1f}%")
        lv.append(f'<g class="{zoom}">{grid}{hi}</g>')
        lv.append(g(on(t, a + .2, b, rise=0, fade=.3), t.text(w / 2, gy + gs + 52, code, 24, "type", LIME, "middle")))
    o.append(f'<g>{"".join(lv)}</g>')
    o.append(g(on(t, S[1] + .4, S[2] - .2, rise=0), t.text(w / 2, gy + gs + 80, "Your DIGIPIN", 12, "sans-m", "#e8e8ea", "middle") + t.text(w / 2, gy + gs + 98, "10 characters, a 4 m square", 11, "sans", "#9c9a94", "middle")))
    # 3 officer assigned, live map
    mapv = on(t, S[2] + .1, rise=0)
    my_ = 104
    route = f"M40,{my_ + 190} C80,{my_ + 150} 120,{my_ + 170} {w / 2},{my_ + 100}"
    L = 260
    draw = t.keyframes([(0, f"stroke-dashoffset:{L}"), (S[2] + .4, f"stroke-dashoffset:{L}"), (S[2] + 3.4, "stroke-dashoffset:0"), (T, "stroke-dashoffset:0")], timing="ease-in-out")
    o.append(g(mapv, f'<rect x="12" y="{my_}" width="{w - 24}" height="220" rx="16" fill="#1a2b3a"/>'
               + "".join(f'<path d="M12,{my_ + 30 + i * 46} q{w / 2},-20 {w - 24},6" stroke="#25405a" stroke-width="2" fill="none"/>' for i in range(5))
               + f'<path class="{draw}" d="{route}" stroke="{LIME}" stroke-width="3" fill="none" stroke-dasharray="{L}" stroke-linecap="round"/>'
               + f'<circle cx="40" cy="{my_ + 190}" r="7" fill="#e8e8ea"/>' + t.text(52, my_ + 208, "Coast Guard", 10.5, "sans", "#b9b9be")
               + f'<path d="M{w / 2},{my_ + 100} l-10,-18 a12,12 0 1 1 20,0 z" fill="{LIME}"/>'))
    o.append(g(on(t, S[2] + 1.2, scale=.94), f'<rect x="16" y="{my_ + 232}" width="{w - 32}" height="64" rx="14" fill="#1e2328"/>'
               + t.text(30, my_ + 256, "Officer assigned", 13, "sans-m", "#e8e8ea") + t.text(30, my_ + 276, "To 4PJ-9KT-2C7M, ETA 6 min", 11, "sans", "#9c9a94")
               + f'<rect x="{w - 92}" y="{my_ + 244}" width="66" height="20" rx="10" fill="{LIME}"/>' + t.text(w - 59, my_ + 258, "Assigned", 10.5, "sans-m", INK, "middle")))
    # 4 family follows
    o.append(g(on(t, S[3] + .3, scale=.94), f'<rect x="16" y="{my_ + 306}" width="{w - 32}" height="74" rx="14" fill="#1e2328"/>'
               + t.text(30, my_ + 330, "Family circle", 13, "sans-m", "#e8e8ea")
               + "".join(f'<circle cx="{38 + i * 26}" cy="{my_ + 356}" r="11" fill="{c}"/>' for i, c in enumerate(["#c99a7a", "#a77b5c", "#8a6a50"]))
               + t.text(118, my_ + 360, "3 watching live", 11, "sans", "#9c9a94")))
    return "".join(o)


# ═════════════════════════════ RAMWise ═════════════════════════════════════
APPS = [("Maps", "#3b8fd6", '<path d="M-6,5 L0,-7 L6,5 L0,2 Z" fill="#fff"/>'), ("Music", "#e0464e", '<circle r="4" fill="#fff"/><path d="M3,-1 v-8 h5" stroke="#fff" stroke-width="2" fill="none"/>'),
        ("Mail", "#5b6b8a", '<rect x="-7" y="-5" width="14" height="10" rx="2" fill="#fff"/><path d="M-7,-5 l7,6 l7,-6" stroke="#5b6b8a" stroke-width="1.5" fill="none"/>'),
        ("Camera", "#2a2a2d", '<circle r="5" fill="none" stroke="#fff" stroke-width="2"/>'), ("Chat", "#3a7d1f", '<rect x="-7" y="-6" width="14" height="10" rx="4" fill="#fff"/>'),
        ("Game", "#8a5bd6", '<rect x="-8" y="-4" width="16" height="8" rx="4" fill="#fff"/>'), ("Notes", "#e6a23c", '<path d="M-5,-5 h10 M-5,0 h10 M-5,5 h6" stroke="#fff" stroke-width="2"/>'),
        ("Bank", "#1b6b5a", '<path d="M-7,6 h14 M-6,-1 v6 M0,-1 v6 M6,-1 v6 M-8,-2 L0,-8 L8,-2 Z" stroke="#fff" stroke-width="1.6" fill="none"/>')]


def app_icon(x, y, i, s=1.0):
    n, c, glyph = APPS[i]
    return f'<g transform="translate({x},{y}) scale({s})"><rect x="-17" y="-17" width="34" height="34" rx="10" fill="{c}"/>{glyph}</g>'


def ram_screen(t, w, h):
    S = STEPS
    o = [t.text(26, 34, "9:00", 12, "sans-m", INK)]
    # home grid
    for i in range(8):
        x, y = 40 + (i % 4) * ((w - 80) / 3), 80 + (i // 4) * 62
        o.append(app_icon(x, y, i) + t.text(x, y + 30, APPS[i][0], 9.5, "sans", "#55555a", "middle"))
    py = 210
    panel = lambda a, b, body: g(on(t, a, b, scale=.96), f'<rect x="12" y="{py}" width="{w - 24}" height="{h - py - 20}" rx="18" fill="#ffffff" stroke="#e3e3e6" {lift_filter(t)}/>' + body)
    # 1 routine
    rows = [("9:00", 0, "Maps"), ("9:05", 1, "Music"), ("9:30", 2, "Mail")]
    body = t.text(28, py + 28, "Your mornings", 13.5, "sans-m", INK) + t.text(28, py + 46, "learned from usage traces", 10.5, "sans", "#77777c")
    for k, (tm, i, n) in enumerate(rows):
        body += g(on(t, S[0] + .8 + k * .9, S[1] + .2), t.text(28, py + 82 + k * 40, tm, 12, "sans-m", "#77777c") + app_icon(86, py + 78 + k * 40, i, .8) + t.text(108, py + 82 + k * 40, n, 12.5, "sans", INK))
    o.append(panel(S[0] + .2, S[1] + .2, body))
    # 2 prediction
    pulse = t.keyframes([(0, "opacity:.7;transform:scale(1)"), (1.2, "opacity:0;transform:scale(1.8)"), (1.4, "opacity:0;transform:scale(1.8)")], dur=1.4, timing="ease-out")
    o.append(g(on(t, S[1] + .2, S[2]), f'<circle class="{pulse}" cx="40" cy="80" r="20" fill="none" stroke="{INK}" stroke-width="2"/>'))
    bar = t.keyframes([(0, "transform:scaleX(0)"), (S[1] + 1.2, "transform:scaleX(0)"), (S[1] + 2.6, "transform:scaleX(.82)"), (HOLD, "transform:scaleX(.82)"), (T, "transform:scaleX(0)")], timing=EASE, origin="0% 50%")
    o.append(panel(S[1] + .4, S[2] + .2, t.text(28, py + 28, "Transformer", 13.5, "sans-m", INK) + t.text(28, py + 46, "after Maps, you usually open", 10.5, "sans", "#77777c")
                   + app_icon(46, py + 92, 1) + t.text(74, py + 90, "Music", 15, "sans-m", INK) + t.text(74, py + 108, "next app", 10.5, "sans", "#77777c")
                   + f'<rect x="28" y="{py + 132}" width="{w - 56}" height="10" rx="5" fill="#ececef"/><rect class="{bar}" x="28" y="{py + 132}" width="{w - 56}" height="10" rx="5" fill="{INK}"/>'
                   + t.text(w - 28, py + 162, "82% likely", 12, "sans-m", INK, "end")))
    # 3 tiers
    tiers = [("Hot", "0.1 s"), ("Warm", "0.4 s"), ("Cold", "1.8 s")]
    body = t.text(28, py + 28, "PPO agent places apps", 13.5, "sans-m", INK)
    tw = (w - 56) / 3
    for k, (n, s) in enumerate(tiers):
        x = 28 + k * tw
        body += f'<rect x="{x + 3:.0f}" y="{py + 44}" width="{tw - 6:.0f}" height="150" rx="10" fill="#f1f1f3"/>' + t.text(x + tw / 2, py + 64, n, 12, "sans-m", INK, "middle") + t.text(x + tw / 2, py + 80, s, 10, "sans", "#77777c", "middle")
    body += app_icon(28 + tw / 2, py + 108, 0, .8) + app_icon(28 + tw / 2, py + 150, 2, .8) + app_icon(28 + tw * 2.5, py + 108, 7, .8)
    fly = t.keyframes([(0, f"opacity:0;transform:translate(0px,-60px)"), (S[2] + 1.4, "opacity:0;transform:translate(0px,-60px)"), (S[2] + 1.6, "opacity:1;transform:translate(0px,-60px)"),
                       (S[2] + 2.6, "opacity:1;transform:translate(0px,0px)"), (HOLD, "opacity:1;transform:translate(0px,0px)"), (T, "opacity:0")], timing=EASE)
    body += f'<g class="{fly}">{app_icon(28 + tw * 1.5, py + 108, 1, .8)}</g>'
    drop = t.keyframes([(0, "opacity:1;transform:translate(0px,0px)"), (S[2] + 3.0, "opacity:1;transform:translate(0px,0px)"), (S[2] + 4.0, f"opacity:1;transform:translate({tw:.0f}px,44px)"),
                        (HOLD, f"opacity:1;transform:translate({tw:.0f}px,44px)"), (T, "opacity:1;transform:translate(0px,0px)")], timing=EASE)
    body += f'<g class="{drop}">{app_icon(28 + tw * 1.5, py + 150, 5, .8)}</g>'
    body += g(on(t, S[2] + 1.6, rise=0), t.text(28, py + 220, "Music preloaded to Warm.", 11.5, "sans-m", INK) + t.text(28, py + 238, "Game moved down to Cold.", 11.5, "sans", "#55555a"))
    o.append(panel(S[2] + .2, S[3] + .2, body))
    # 4 faster
    grow1 = t.keyframes([(0, "transform:scaleX(0)"), (S[3] + .8, "transform:scaleX(0)"), (S[3] + 2.0, "transform:scaleX(1)"), (HOLD, "transform:scaleX(1)"), (T, "transform:scaleX(0)")], timing=EASE, origin="0% 50%")
    bw = w - 56
    o.append(panel(S[3] + .2, None, t.text(28, py + 28, "Average app launch", 13.5, "sans-m", INK) + t.text(28, py + 46, "benchmark on realistic traces", 10.5, "sans", "#77777c")
                   + t.text(28, py + 82, "RAMWise", 12, "sans-m", INK) + f'<rect class="{grow1}" x="28" y="{py + 90}" width="{bw * .32 / .92:.0f}" height="16" rx="8" fill="{LIME}" stroke="{INK}" stroke-width=".8"/>'
                   + t.text(28 + bw * .32 / .92 + 8, py + 103, "0.32 s", 12, "sans-m", INK)
                   + t.text(28, py + 134, "Plain LRU", 12, "sans-m", "#77777c") + f'<rect class="{grow1}" x="28" y="{py + 142}" width="{bw * .78:.0f}" height="16" rx="8" fill="#c9c9cc"/>'
                   + t.text(28 + bw * .78 + 8, py + 155, "0.92 s", 12, "sans-m", "#77777c")
                   + t.text(28, py + 196, "Cache hit rate 0.88 vs 0.55", 12.5, "sans-m", INK) + t.text(28, py + 214, "65.5% faster launches", 11, "sans", "#55555a")))
    return "".join(o)


# ═════════════════════════════ QALLOC ══════════════════════════════════════
def _circ(t, x, y, gates, n=4, sp=26, w=230, ink="#eaf6ff"):
    o = []
    for i in range(n):
        o.append(f'<line x1="{x}" y1="{y + i * sp}" x2="{x + w}" y2="{y + i * sp}" stroke="{ink}" stroke-opacity=".45" stroke-width="1.1"/>' + t.text(x - 8, y + i * sp + 4, f"q{i}", 10.5, "sans-m", ink, "end"))
    for kind, col, a, b in gates:
        gx = x + col
        if kind == "cx":
            o.append(f'<line x1="{gx}" y1="{y + a * sp}" x2="{gx}" y2="{y + b * sp}" stroke="{ink}" stroke-width="1.3"/><circle cx="{gx}" cy="{y + a * sp}" r="3.4" fill="{ink}"/>'
                     f'<circle cx="{gx}" cy="{y + b * sp}" r="6.5" fill="none" stroke="{ink}" stroke-width="1.3"/><line x1="{gx - 6.5}" y1="{y + b * sp}" x2="{gx + 6.5}" y2="{y + b * sp}" stroke="{ink}" stroke-width="1.3"/>')
        else:
            o.append(f'<rect x="{gx - 10}" y="{y + a * sp - 9}" width="20" height="18" rx="4" fill="#0b1118" stroke="{ink}" stroke-width="1.1"/>' + t.text(gx, y + a * sp + 3.5, kind, 9, "sans-m", ink, "middle"))
    return "".join(o)


H4 = [("H", 8, q, q) for q in range(4)]
BEFORE = H4 + [("cx", 28, 0, 1), ("RZ", 46, 1, 1), ("cx", 64, 0, 1), ("cx", 84, 1, 2), ("cx", 100, 1, 2), ("cx", 120, 1, 2), ("RZ", 138, 2, 2), ("cx", 156, 1, 2),
               ("cx", 176, 2, 3), ("RZ", 194, 3, 3), ("cx", 212, 2, 3)]
AFTER = H4 + [("cx", 28, 0, 1), ("RZ", 46, 1, 1), ("cx", 64, 0, 1), ("cx", 84, 1, 2), ("RZ", 102, 2, 2), ("cx", 120, 1, 2), ("cx", 140, 2, 3), ("RZ", 158, 3, 3), ("cx", 176, 2, 3)]


def qalloc_screen(t, w, h):
    S = STEPS
    o = [f'<rect width="{w}" height="{h}" fill="#0b1118"/>', chrome_bar(t, w, "qalloc: compile qaoa_maxcut.qasm", dark=True)]
    o.append(t.text(16, 52, "Circuit", 12, "sans-m", "#9fb0c0"))
    cx0, cy0 = 40, 74
    for i, gate in enumerate(BEFORE):
        o.append(g(on(t, S[0] + .3 + i * .22, S[2] + 1.8, rise=0, fade=.3), _circ(t, cx0, cy0, [gate], n=0, w=0)))
    o.append(g(on(t, S[0] + .1, rise=0), _circ(t, cx0, cy0, [], w=226)))
    o.append(g(on(t, S[2] + .2, S[2] + 1.8, rise=0, fade=.3), f'<rect x="{cx0 + 74}" y="{cy0 + 12}" width="36" height="40" rx="6" fill="{COPPER}" fill-opacity=".25" stroke="{COPPER}" stroke-width="1.5"/>'
               + t.text(cx0 + 92, cy0 + 96, "these two cancel", 10.5, "sans-m", COPPER, "middle")))
    o.append(g(on(t, S[2] + 1.4, rise=0, fade=.8), _circ(t, cx0, cy0, AFTER, n=0, w=0)))
    # gate counts
    o.append(g(on(t, S[2] + 2.4), t.text(16, cy0 + 112, "This example", 10.5, "sans", "#9fb0c0")
               + t.text(16, cy0 + 132, "two-qubit gates 8 to 6", 12, "sans-m", LIME) + t.text(16, cy0 + 150, "same output, shorter circuit", 11, "sans", "#c9d3dc")))
    # chip layout on the right
    o.append(t.text(w * .58, 52, "Chip layout", 12, "sans-m", "#9fb0c0"))
    nodes = [(0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (3, 2)]
    nx, ny, ns = w * .6, 78, 46
    P = lambda u, v: (nx + u * ns, ny + v * ns)
    edges = [((0, 0), (1, 0)), ((1, 0), (2, 0)), ((2, 0), (3, 0)), ((0, 0), (0, 1)), ((0, 1), (0, 2)), ((2, 0), (2, 1)), ((2, 1), (2, 2)), ((0, 2), (1, 2)), ((1, 2), (2, 2)), ((2, 2), (3, 2))]
    chip = "".join(f'<line x1="{P(*a)[0]}" y1="{P(*a)[1]}" x2="{P(*b)[0]}" y2="{P(*b)[1]}" stroke="#4b6a3a" stroke-width="2"/>' for a, b in edges)
    chip += "".join(f'<circle cx="{P(u, v)[0]}" cy="{P(u, v)[1]}" r="7" fill="#0b1118" stroke="{LIME}" stroke-opacity=".6" stroke-width="1.5"/>' for u, v in nodes)
    o.append(g(on(t, S[1] + .2, scale=.95), chip))
    targets = [(1, 0), (2, 0), (2, 1), (2, 2)]
    for i, (u, v) in enumerate(targets):
        tx, ty = P(u, v)
        sx, sy = cx0 - 22, cy0 + i * 26
        fly = t.keyframes([(0, f"opacity:0;transform:translate({sx - tx:.0f}px,{sy - ty:.0f}px)"), (S[1] + 1.0 + i * .5, f"opacity:0;transform:translate({sx - tx:.0f}px,{sy - ty:.0f}px)"),
                           (S[1] + 1.1 + i * .5, f"opacity:1;transform:translate({sx - tx:.0f}px,{sy - ty:.0f}px)"), (S[1] + 2.3 + i * .5, "opacity:1;transform:translate(0px,0px)"),
                           (HOLD, "opacity:1;transform:translate(0px,0px)"), (T, "opacity:0")], timing=EASE)
        o.append(f'<g class="{fly}"><circle cx="{tx}" cy="{ty}" r="10" fill="{LIME}"/>' + t.text(tx, ty + 4, f"q{i}", 9.5, "sans-m", INK, "middle") + "</g>")
    o.append(g(on(t, S[1] + 3.4, S[3]), t.text(w * .58, ny + 3 * ns + 6, "Learned placement:", 11, "sans", "#9fb0c0") + t.text(w * .58, ny + 3 * ns + 22, "neighbours stay neighbours", 11.5, "sans-m", "#e8eef3")))
    # 4 compiled
    o.append(g(on(t, S[3] + .3, scale=.95), f'<rect x="{w * .56:.0f}" y="{h - 86}" width="{w * .42:.0f}" height="70" rx="12" fill="{LIME}"/>'
               + t.text(w * .56 + 16, h - 60, "Compiled for this chip", 13, "sans-m", INK) + t.text(w * .56 + 16, h - 40, "ready to run on hardware", 11, "sans", "#3d4a22")))
    return "".join(o)
