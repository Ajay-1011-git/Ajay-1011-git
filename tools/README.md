# How this profile is built

Every image in `../assets` is a self-contained animated SVG (fonts subset and embedded, paintings embedded as JPEG), so GitHub can show it without any external requests.

- `lib.py`: palette, fonts, motion helpers, and the building itself (walls, floors, picture lights, plaques, the floor plan).
- `rooms.py`: the seven rooms. Each has a project animation over its painting and an infrared pass that reveals the system diagram.
- `halls.py`: entrance, ticket, floor plan, corridor, gallery doorways, archive cards, shop and exit.
- `build.py`: builds everything and writes `../README.md`, including the audio guides.

Rebuild: `pip install fonttools brotli pillow` then `python3 tools/build.py` from the repository root.

Paintings (public domain, via Wikimedia Commons), in `../src`:
Hans Holbein the Younger, *The Merchant Georg Gisze* (1532); Rembrandt, *The Syndics of the Drapers' Guild* (1662);
Caravaggio, *The Calling of Saint Matthew* (1600); Leonardo da Vinci, *A Deluge* (about 1517);
Dante Gabriel Rossetti, *Mnemosyne* (1881); Joseph Wright of Derby, *An Experiment on a Bird in the Air Pump* (1768).

Fonts: Gloock, Schibsted Grotesk and Courier Prime, all under the SIL Open Font License (see `fonts/`).
The visitor counter is komarev.com's profile counter for this username, so the count carries on from the old README.
