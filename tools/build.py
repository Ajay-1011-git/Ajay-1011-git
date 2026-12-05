"""Build every tile in ../assets and write ../README.md.   python3 tools/build.py"""
import os
from lib import OUT, ROOT
import halls
from rooms import ROOMS, build_room

USER = "Ajay-1011-git"
GH = f"https://github.com/{USER}"
COUNTER = f"https://komarev.com/ghpvc/?username={USER}&label=Visitor+no.&color=68340e&style=flat-square"

GUIDES = {
    "room-1-kaaval": ("Room 1: KAAVAL", f"{GH}/KAAVAL", """
Adversary-in-the-middle phishing kits steal the session cookie *after* multi-factor login succeeds, then replay it from anywhere. KAAVAL makes that cookie useless on its own.

- **PulseLock browser SDK.** At login the browser creates an ECDSA P-256 key pair through Web Crypto. The private key is non-exportable, so it never leaves the browser. WebAuthn ceremonies bind it to the person.
- **Every request is signed** over a fixed canonical string, with a single-use nonce, a strictly increasing sequence number and a freshness window.
- **The gateway re-verifies all of it on every request.** A replayed cookie has no key behind it and is refused, then logged.
- **Radar** scores an organisation's exposure, with every point traced to a named check. **Guardian** enforces OAuth-consent and device-code policy, deny-by-default.
- **Chronicle and the dashboard** show a live event feed and an incident timeline, and narrate each incident in plain language.

Team of four. Ajay built the browser SDK (WebAuthn, key generation, request signing and the protection-state UI); Rohith built the gateway; Adhi built Radar and Guardian; Sai built Chronicle and the dashboard."""),
    "room-2-codejury": ("Room 2: CodeJury", f"{GH}/CodeJury", """
A local Python bug-repair system where no single model gets the last word.

- **Fixer A**, a trained model, proposes a patch.
- **The critic** looks for what the patch breaks.
- **The judge** rules on the argument. The selected judge passes 28 of 28 held-out exact-menu checks.
- **Every patch runs in an isolated ARM64 sandbox** before it counts, and every step is written to a SQLite evidence store.
- A browser interface and API share one server, so the whole trial can be replayed.

Built with Sarvesh."""),
    "room-3-setu": ("Room 3: Setu", f"{GH}/Gestura", """
A real-time, two-way interpreter between Indian Sign Language and spoken English that joins ordinary video calls as a virtual participant through OBS, with no platform SDK.

- **Sign to speech.** Hand landmarks from a webcam feed a learned classifier (about 510k parameters) that recognises 40 signs at 76.1% held-out accuracy, then speaks reconstructed English.
- **Speech to sign.** Speech is transcribed, turned into ISL gloss and performed by a rigged 3D avatar. 16 signs have validated poses, and all 26 letters can be fingerspelled.
- **One rule in both directions:** uncertainty is never turned into confident-looking output. Each step decides to translate, clarify or refuse, and only *translate* produces output.
- **Safe mode** falls back to a local speech and language stack when the cloud service slows or fails.

Solo build for hack '26. Setu is not a certified interpreter."""),
    "room-4-flood": ("Room 4: Hyperlocal flood prediction", f"{GH}/Hyper-Local-Flood-prediction", """
A 72-hour flood forecast for one site, the VIT Vellore campus, carried from a global weather ensemble down to a metre-scale simulation.

- **Stage 1A: forecast.** 31 members of NOAA's GEFS ensemble, 6-hourly over 72 hours, cross-checked against river-stage data.
- **Stage 1B: terrain and sensors.** CartoDEM terrain, calibration against Tamil Nadu rain-gauge telemetry, and an ESP32 water-level sensor.
- **Stage 2: physics.** A mesh of 7,458 nodes and 14,737 edges at 2 m spacing. A local-inertial shallow-water solver generates training data, and a graph neural network (SWE-GNN) trained on it steps the flood forward. Live sensor readings nudge the depth.
- **Stage 3: risk.** Each structure is ranked by hazard x exposure x vulnerability.
- **Stage 4: scene and alert.** A React Three Fiber 3D view and a CAP 1.2 alert, in English, Tamil, Hindi, Telugu, Malayalam and Kannada.

When a real input is missing, the stage returns an error and the interface says why, rather than filling the gap with a plausible number.

By Ajay M."""),
    "room-5-ramwise": ("Room 5: RAMWise", f"{GH}/RAMWise", """
Context-aware memory management for Android, in place of plain LRU.

- **A Transformer** predicts which app you will open next.
- **A PPO reinforcement-learning agent** places apps across a three-tier cache (hot, warm, cold), taking RAM pressure and battery into account.
- **A React dashboard** shows every decision live, and a benchmark engine compares it with LRU on realistic usage traces.

Benchmark against LRU: average launch latency 0.92 s to 0.32 s (down 65.5%), cache hit rate 0.55 to 0.88, thrashing down 64.3%.

Made during an ML internship at KnackForge Soft Solutions, 2026."""),
    "room-6-qalloc": ("Room 6: QALLOC", None, """
A quantum compiler that learns where to place a circuit's logical qubits on a real chip, taking the chip's wiring into account, before any gate is scheduled.

The repository is private for now. The sheet comes off when it goes public."""),
    "room-7-qaoa": ("Room 7: QAOA resynthesis", None, """
The Quantum Approximate Optimisation Algorithm (QAOA) tackles optimisation problems on quantum hardware, but its circuits grow quickly, and noise grows with them. This work rewrites QAOA circuits into equivalent circuits that are cheaper to run.

Research supervised by Prof. M. Bhuvaneswari, VIT."""),
}

DOORS = [
    ("gallery-1", "Gallery I", "The Inspectors", "Rooms 1 and 2: KAAVAL and CodeJury", "#8e8c80", "museum-syndics.jpg", "wood"),
    ("gallery-2", "Gallery II", "Hands and Water", "Rooms 3 and 4: Setu and flood prediction", "#0d0d0c", "museum-matthew.jpg", "dark"),
    ("gallery-3", "Gallery III", "The New Wing", "Rooms 5 to 7: RAMWise, QALLOC and QAOA", None, "museum-mnemosyne.jpg", "glass"),
]

POSTCARDS = [
    ("postcard-portfolio", "Portfolio", "ajay-portfolio-cse.vercel.app", "museum-deluge.jpg", (.3, .3, .6, .7), "https://ajay-portfolio-cse.vercel.app"),
    ("postcard-linkedin", "LinkedIn", "linkedin.com/in/ajay-m-cse1011", "museum-syndics.jpg", (.38, .3, .62, .7), "https://linkedin.com/in/ajay-m-cse1011"),
    ("postcard-email", "Email", "ajaym556677@gmail.com", "museum-gisze.jpg", (.6, .65, .95, .95), "mailto:ajaym556677@gmail.com"),
]


def img(name, alt, link=None, width="100%"):
    tag = f'<img src="./assets/{name}.svg" width="{width}" alt="{alt}" />'
    return f'<a href="{link}">{tag}</a>' if link else tag


def main():
    sizes = {}
    for f in halls.ALL:
        p, n = f(); sizes[os.path.basename(p)] = n
    for d in DOORS:
        p, n = halls.doorway(*d); sizes[os.path.basename(p)] = n
    for key, cfg in ROOMS.items():
        p, n = build_room(cfg); sizes[os.path.basename(p)] = n
    for c in halls.ARCHIVE:
        p, n = halls.archive_card(*c); sizes[os.path.basename(p)] = n
    for name, title, line, src, crop, _ in POSTCARDS:
        p, n = halls.postcard(name, title, line, src, crop); sizes[os.path.basename(p)] = n

    md = ["<!--",
          "  Profile README for Ajay M., built as a museum.",
          "  Every tile in ./assets is a self-contained animated SVG generated by tools/build.py.",
          "  Paintings are public-domain scans from Wikimedia Commons (see the exit tile).",
          "  Edit copy or motion in tools/*.py, then run:  python3 tools/build.py",
          "-->", "",
          img("entrance", "Ajay M. Machine-learning systems, hung beside the old masters.", "https://ajay-portfolio-cse.vercel.app"),
          img("ticket", "Admission ticket. Visitor number printed below."), "",
          f'<p align="center"><img src="{COUNTER}" alt="Visitor number" /></p>', "",
          img("floorplan", "Floor plan of the exhibition."),
          img("corridor", "The seven works drift past on one long wall.")]

    def room(key, cfg):
        title, link, text = GUIDES[key]
        out = [img(key, cfg["alt"], link), "", "<details>", f"<summary><b>Audio guide</b>, {title}</summary>", "", text.strip(), ""]
        if link:
            out.append(f"[Open the repository]({link})")
            out.append("")
        out += ["</details>", ""]
        return out

    keys = list(ROOMS)
    md += [img("gallery-1", "Gallery I: The Inspectors. Rooms 1 and 2."), ""]
    for k in keys[0:2]:
        md += room(k, ROOMS[k])
    md += [img("gallery-2", "Gallery II: Hands and Water. Rooms 3 and 4."), ""]
    for k in keys[2:4]:
        md += room(k, ROOMS[k])
    md += [img("gallery-3", "Gallery III: The New Wing. Rooms 5 to 7."), ""]
    for k in keys[4:7]:
        md += room(k, ROOMS[k])
    md += [img("archive", "Archive: earlier and smaller works, in a card catalogue."), ""]
    cards = [img(f"card-{c[0].lower()}", f"{c[1]}: {c[2]}", f"{GH}/{c[4]}", "50%") for c in halls.ARCHIVE]
    for i in range(0, len(cards), 2):
        md.append("".join(cards[i:i + 2]))
    md += ["", img("shop", "Museum shop: postcards."), "",
           "".join(img(n, f"{t}: {l}", u, "33.3%") for n, t, l, _, _, u in POSTCARDS), "",
           img("exit", "Thank you for visiting. Visit the portfolio.", "https://ajay-portfolio-cse.vercel.app"), ""]
    with open(os.path.join(ROOT, "README.md"), "w") as fh:
        fh.write("\n".join(md))
    total = sum(sizes.values())
    for k, v in sizes.items():
        print(f"{k:28s} {v / 1024:7.1f} KB")
    print(f"{'total':28s} {total / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
