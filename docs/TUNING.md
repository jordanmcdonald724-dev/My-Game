# Tuning guide

Everything is in `src/data.js`. Ids are written into saves, so change names and numbers freely but never an id.

- `TUNE`: movement speed, stamina, hunger, starvation, healing, carry and chest slots, fire fuel, refund, regrowth, autosave, day length notes.
- `ITEMS`: name, category, stack limit, what food restores, tool strength (`chop`, `mine`), weapon damage and reach.
- `src/folk.js`: every person's words, prices and tasks, and where each fish lives.
- `COOKING`: campfire recipes. `DIFFICULTY`: how fast hunger falls and how hard animals hit.
- `RECIPES`: cost, output, and `station: 'workbench'` if one is needed.
- `PIECES`: cost, solid boxes `[x, z, half width, half depth, bottom, top]`, and `free` for furniture.
- `VESSELS`: cost and cargo. Hull size, draught, speed and turning are in `SHIPS` in `src/models.js`.
- `WOLF`, `PACKS`, `HERDS`: animal strength and hand-placed encounters `[x, z, how many]`. Keep wolves 250 m from the fishing hut.
- `LANDMARKS`: the 24 sites and one minor ruin: place, one-off chest, text, `record`, `dock`, and a `kind` that picks its layout in `LAYOUT`. `REPAIR` is the damaged boat's cost. `GOALS`: the optional hints.

Coordinates are metres from the middle of the map; +x is east and +z is south. A day lasts 48 minutes, 34 of them light (`src/sky.js`).

To add an item: add it to `ITEMS`, draw an icon in `P` in `src/ui.js`, then use it in a recipe. Run `npm test`, which rejects costs that name a missing item.

To change the land: edit `tools/terrain.py`, compile `gcc -O2 -o tools/work/erode tools/erode.c -lm`, run `python3 tools/mask.py` then `python3 tools/terrain.py`. They need numpy, scipy, pillow and opencv-python-headless.
