# Tuning guide

Everything is in `src/data.js`. Ids are written into saves, so change names and numbers freely but never an id.

- `TUNE`: movement speed, stamina, hunger, starvation, healing, carry and chest slots, fire fuel, refund, regrowth, autosave, day length notes.
- `ITEMS`: name, category, stack limit, what food restores, tool strength (`chop`, `mine`), weapon damage and reach.
- `RECIPES`: cost, output, and `station: 'workbench'` if one is needed.
- `PIECES`: cost, solid boxes `[x, z, half width, half depth, bottom, top]`, and `free` for furniture.
- `VESSELS`: cost and cargo. Hull size, draught, speed and turning are in `SHIPS` in `src/models.js`.
- `WOLF`, `PACKS`, `HERDS`: animal strength and hand-placed encounters `[x, z, how many]`. Keep wolves 250 m from the fishing hut.
- `LANDMARKS`: place, one-off chest and memorial text. `GOALS`: the optional hints.

Coordinates are metres from the middle of the map; +x is east and +z is south. A day lasts 20 minutes (`dt / 50` in `src/sky.js`).

To add an item: add it to `ITEMS`, draw an icon in `P` in `src/ui.js`, then use it in a recipe. Run `npm test`, which rejects costs that name a missing item.

To change the land: edit `tools/terrain.py`, compile `gcc -O2 -o tools/work/erode tools/erode.c -lm`, run `python3 tools/mask.py` then `python3 tools/terrain.py`. They need numpy, scipy, pillow and opencv-python-headless.
