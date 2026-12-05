"""Build every tile in ../assets and write ../README.md.   python3 tools/build.py

The README is one continuous walk: every image is set flush against the next (align="top" removes the
gap GitHub leaves under inline images), each image paints its own slice of one wall colour ramp, and
the visitor's route line runs down the left edge of every image."""
import os
import lib
from lib import OUT, ROOT, PUTTY, PLATE
import halls
from rooms import ROOMS, build_room

USER = "Ajay-1011-git"
GH = f"https://github.com/{USER}"
PORTFOLIO = "https://ajay-portfolio-cse.vercel.app"
COUNTER = f"https://komarev.com/ghpvc/?username={USER}&label=Visitor+no.&color=68340e&style=flat-square"
BLACK = "#0d0d0c"

DOORS = {
    "gallery-1": ("Gallery I", "The Inspectors", "Rooms 1 and 2: KAAVAL and CodeJury", "museum-syndics.jpg", None, "plain"),
    "gallery-2": ("Gallery II", "Hands and Water", "Rooms 3 to 5: Setu, flood prediction and ResQPIN", "museum-matthew.jpg", None, "plain"),
    "gallery-3": ("Gallery III", "The New Wing", "Rooms 6 and 7: RAMWise and QALLOC", "museum-mnemosyne.jpg", (.09, .05, .91, .935), "glass"),
}
POSTCARDS = [
    ("postcard-portfolio", "Portfolio", "ajay-portfolio-cse.vercel.app", "museum-rainy-day.jpg", (.55, .25, .85, .75), PORTFOLIO),
    ("postcard-linkedin", "LinkedIn", "linkedin.com/in/ajay-m-cse1011", "museum-syndics.jpg", (.38, .3, .62, .7), "https://linkedin.com/in/ajay-m-cse1011"),
    ("postcard-email", "Email", "ajaym556677@gmail.com", "museum-gisze.jpg", (.6, .65, .95, .95), "mailto:ajaym556677@gmail.com"),
]


RAMPS = {"gallery-2": (.62, 1.0), "gallery-3": (.62, 1.0), "archive": (0, .4), "exit": (0, .3)}


def sequence():
    """(name, builder, display scale, wall colour at top, at bottom, link)"""
    rooms = list(ROOMS)
    seq = [("entrance", halls.entrance, 1, PUTTY, PUTTY, PORTFOLIO), ("ticket", halls.ticket, 1, PUTTY, PUTTY, None),
           ("floorplan", halls.floorplan, 1, PUTTY, PUTTY, None), ("corridor", halls.corridor, 1, PUTTY, PUTTY, None),
           ("gallery-1", None, 1, PUTTY, PUTTY, None)]
    seq += [(r, None, 1, PUTTY, PUTTY, "room") for r in rooms[0:2]]
    seq += [("gallery-2", None, 1, PUTTY, BLACK, None)]
    seq += [(r, None, 1, BLACK, BLACK, "room") for r in rooms[2:5]]
    seq += [("gallery-3", None, 1, BLACK, PLATE, None)]
    seq += [(r, None, 1, PLATE, PLATE, "room") for r in rooms[5:7]]
    seq += [("archive", halls.archive_head, 1, PLATE, PUTTY, None)]
    for i in range(0, len(halls.ARCHIVE), 2):
        seq.append((("CARDS", i), None, .5, PUTTY, PUTTY, None))
    seq += [("shop", halls.shop_head, 1, PUTTY, PUTTY, None), ("POSTCARDS", None, 1 / 3, PUTTY, PUTTY, None),
            ("exit", halls.exit_band, 1, PUTTY, BLACK, PORTFOLIO), ("COUNTER", None, 1, BLACK, BLACK, None)]
    return seq


def build_all():
    sizes = {}
    y = 0
    for name, fn, scale, top, bot, link in sequence():
        if name == "COUNTER":
            continue
        if isinstance(name, tuple):
            i = name[1]
            for j, c in enumerate(halls.ARCHIVE[i:i + 2]):
                n = f"card-{c[0].lower()}"
                lib.WING[n] = (top, bot); lib.PAGE[n] = y
                p, s = halls.archive_card(*c, left=(j == 0)); sizes[n] = s
            y += halls.CARD_H * scale
            continue
        if name == "POSTCARDS":
            for j, (n, title, line, src, crop, _) in enumerate(POSTCARDS):
                lib.WING[n] = (top, bot); lib.PAGE[n] = y
                p, s = halls.postcard(n, title, line, src, crop, left=(j == 0)); sizes[n] = s
            y += halls.PC_H * scale
            continue
        lib.WING[name] = (top, bot); lib.PAGE[name] = y
        lib.RAMP[name] = RAMPS.get(name, (.15, .85))
        if name in DOORS:
            p, s = halls.doorway(name, *DOORS[name])
        elif name in ROOMS:
            p, s = build_room(ROOMS[name])
        else:
            p, s = fn()
        sizes[name] = s
        h = int(open(p).read(600).split(' height="')[1].split('"')[0])
        y += h * scale
    return sizes, y


GUIDES = [
    ("Room 1: KAAVAL", f"{GH}/KAAVAL", """Adversary-in-the-middle phishing kits steal the session cookie *after* multi-factor login succeeds, then replay it from anywhere. KAAVAL makes that cookie useless on its own.

- **PulseLock browser SDK.** At login the browser creates an ECDSA P-256 key pair through Web Crypto. The private key is non-exportable, so it never leaves the browser. WebAuthn ceremonies bind it to the person.
- **Every request is signed** over a fixed canonical string, with a single-use nonce, a strictly increasing sequence number and a freshness window.
- **The gateway re-verifies all of it on every request.** A replayed cookie has no key behind it and is refused, then logged.
- **Radar** scores an organisation's exposure, with every point traced to a named check. **Guardian** enforces OAuth-consent and device-code policy, deny-by-default.
- **Chronicle and the dashboard** show a live event feed and an incident timeline, and narrate each incident in plain language.

Team of four. Ajay built the browser SDK (WebAuthn, key generation, request signing and the protection-state UI); Rohith built the gateway; Adhi built Radar and Guardian; Sai built Chronicle and the dashboard."""),
    ("Room 2: CodeJury", f"{GH}/CodeJury", """A local Python bug-repair system where no single model gets the last word.

- **Fixer A**, a trained model, proposes a patch.
- **The critic** looks for what the patch breaks.
- **The judge** rules on the argument. The selected judge passes 28 of 28 held-out exact-menu checks.
- **Every patch runs in an isolated ARM64 sandbox** before it counts, and every step is written to a SQLite evidence store.
- A browser interface and API share one server, so the whole trial can be replayed.

Built with Sarvesh."""),
    ("Room 3: Setu", f"{GH}/Gestura", """A real-time, two-way interpreter between Indian Sign Language and spoken English that joins ordinary video calls as a virtual participant through OBS, with no platform SDK.

- **Sign to speech.** Hand landmarks from a webcam feed a learned classifier (about 510k parameters) that recognises 40 signs at 76.1% held-out accuracy, then speaks reconstructed English.
- **Speech to sign.** Speech is transcribed, turned into ISL gloss and performed by a rigged 3D avatar. 16 signs have validated poses, and all 26 letters can be fingerspelled.
- **One rule in both directions:** uncertainty is never turned into confident-looking output. Each step decides to translate, clarify or refuse, and only *translate* produces output.
- **Safe mode** falls back to a local speech and language stack when the cloud service slows or fails.

Solo build for hack '26. Setu is not a certified interpreter."""),
    ("Room 4: Hyperlocal flood prediction", f"{GH}/Hyper-Local-Flood-prediction", """A 72-hour flood forecast for one site, the VIT Vellore campus, carried from a global weather ensemble down to a metre-scale simulation.

- **Stage 1A: forecast.** 31 members of NOAA's GEFS ensemble, 6-hourly over 72 hours, cross-checked against river-stage data.
- **Stage 1B: terrain and sensors.** CartoDEM terrain, calibration against Tamil Nadu rain-gauge telemetry, and an ESP32 water-level sensor.
- **Stage 2: physics.** A mesh of 7,458 nodes and 14,737 edges at 2 m spacing. A local-inertial shallow-water solver generates training data, and a graph neural network (SWE-GNN) trained on it steps the flood forward. Live sensor readings nudge the depth.
- **Stage 3: risk.** Each structure is ranked by hazard x exposure x vulnerability.
- **Stage 4: scene and alert.** A React Three Fiber 3D view and a CAP 1.2 alert, in English, Tamil, Hindi, Telugu, Malayalam and Kannada.

When a real input is missing, the stage returns an error and the interface says why, rather than filling the gap with a plausible number. By Ajay M."""),
    ("Room 5: ResQPIN", f"{GH}/resQPIN", """An emergency SOS and disaster-response app built on India Post's DIGIPIN.

- **One-tap SOS** for police, fire, ambulance and Coast Guard, classified by type and severity.
- **DIGIPIN, not coordinates.** GPS is converted into a 10-character code from a nationwide 4 m x 4 m grid, which is far harder to misread over a phone call than latitude and longitude.
- **Atomic dispatch.** Firestore transactions assign exactly one officer per incident.
- **Silent panic mode.** Triple-pressing volume-down sends a high-severity police alert without waking the screen, and records 60 seconds of audio as evidence.
- **Live tracking** puts the victim, the assigned officer and linked family on one map, with ETA.
- **Fisherman mode** adds marine weather, cyclone advisories and Coast Guard dispatch for people far from any street address.

Flutter, Firebase Auth, Cloud Firestore, Google Maps, and Kotlin for the native panic trigger."""),
    ("Room 6: RAMWise", f"{GH}/RAMWise", """Context-aware memory management for Android, in place of plain LRU.

- **A Transformer** predicts which app you will open next.
- **A PPO reinforcement-learning agent** places apps across a three-tier cache (hot, warm, cold), taking RAM pressure and battery into account.
- **A React dashboard** shows every decision live, and a benchmark engine compares it with LRU on realistic usage traces.

Benchmark against LRU: average launch latency 0.92 s to 0.32 s (down 65.5%), cache hit rate 0.55 to 0.88, thrashing down 64.3%.

Made during an ML internship at KnackForge Soft Solutions, 2026."""),
    ("Room 7: QALLOC", None, """A quantum compiler for QAOA circuits.

- **Learned, hardware-aware allocation.** It learns where to place each logical qubit on a real chip, taking the chip's coupling map into account.
- **Resynthesis.** It rewrites QAOA circuits into equivalent circuits that need fewer gates, so they are cheaper to run on noisy hardware.

Research supervised by Prof. M. Bhuvaneswari, VIT."""),
]


def img(name, alt, link=None, width="100%"):
    import hashlib
    v = hashlib.sha1(open(os.path.join(OUT, f"{name}.svg"), "rb").read()).hexdigest()[:8]   # bust GitHub's image cache on every change
    tag = f'<img src="./assets/{name}.svg?v={v}" width="{width}" align="top" alt="{alt}" />'
    return f'<a href="{link}">{tag}</a>' if link else tag


def readme():
    lines = ["<!--",
             "  Profile README for Ajay M., built as a museum you walk through from top to bottom.",
             "  Every image in ./assets is a self-contained animated SVG generated by tools/build.py.",
             "  Paintings are public-domain scans from Wikimedia Commons.",
             "  Edit copy or motion in tools/*.py, then run:  python3 tools/build.py",
             "-->", ""]
    alts = {"entrance": "Ajay M. Machine-learning systems, hung beside the old masters.", "ticket": "Admission ticket. Visitor number stamped at the exit.",
            "floorplan": "Floor plan of the exhibition.", "corridor": "The seven works drift past on one long wall.",
            "gallery-1": "Gallery I: The Inspectors.", "gallery-2": "Gallery II: Hands and Water.", "gallery-3": "Gallery III: The New Wing.",
            "archive": "Archive: earlier and smaller works.", "shop": "Museum shop: postcards.", "exit": "Thank you for visiting. Visit the portfolio."}
    links = {"room-1-kaaval": f"{GH}/KAAVAL", "room-2-codejury": f"{GH}/CodeJury", "room-3-setu": f"{GH}/Gestura",
             "room-4-flood": f"{GH}/Hyper-Local-Flood-prediction", "room-5-resqpin": f"{GH}/resQPIN", "room-6-ramwise": f"{GH}/RAMWise"}
    body = []
    for name, fn, scale, top, bot, link in sequence():
        if name == "COUNTER":
            body.append(f'<p align="center"><img src="{COUNTER}" alt="Visitor number" /></p>')
            continue
        if isinstance(name, tuple):
            i = name[1]
            body.append("".join(img(f"card-{c[0].lower()}", f"{c[1]}: {c[2]}", f"{GH}/{c[4]}", "50%") for c in halls.ARCHIVE[i:i + 2]))
            continue
        if name == "POSTCARDS":
            body.append("".join(img(n, f"{t}: {l}", u, "33.3%") for n, t, l, _, _, u in POSTCARDS))
            continue
        if name in ROOMS:
            body.append(img(name, ROOMS[name]["alt"], links.get(name)))
        else:
            body.append(img(name, alts[name], PORTFOLIO if link == PORTFOLIO else None))
    lines += body
    lines += ["", "<details>", "<summary><b>Audio guide</b>: the full story behind every room</summary>", ""]
    for title, link, text in GUIDES:
        lines += [f"### {title}", "", text, ""]
        if link:
            lines += [f"[Open the repository]({link})", ""]
    lines += ["</details>", ""]
    with open(os.path.join(ROOT, "README.md"), "w") as fh:
        fh.write("\n".join(lines))


def main():
    build_all()                 # first pass: learn every tile's height
    sizes, total = build_all()  # second pass: every tile knows where it sits on the page
    readme()
    for k, v in sizes.items():
        print(f"{k:24s} {v / 1024:7.1f} KB")
    print(f"{'total':24s} {sum(sizes.values()) / 1024:7.1f} KB   page height {total:.0f}")


if __name__ == "__main__":
    main()
