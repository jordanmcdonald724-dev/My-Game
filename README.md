# Viking Survival

An open-world Viking survival game for the browser. Wash ashore in the Southern Bay, build a home, take a small boat to the quarry isle, bring back iron, and launch a longship into the fjord.

![A longship in the fjord](docs/evidence/fjord-passage.jpg)

## Run it

You need Node 20 or newer.

```bash
npm install
```

```bash
npm run dev
```

Open the address it prints. Add `?dev` for the development tools. `npm run build` writes the finished game to `dist/`.

## Test it

```bash
npm test
```

With the dev server running on port 5173, `node tests/play.cjs land`, `sea` and `saves` play the real game in a headless browser. They need Playwright.

## Controls

| Action | Keys (all rebindable) | Controller |
|---|---|---|
| Move, or steer and set sail | W A S D | Left stick |
| Look | Mouse | Right stick |
| Use the held tool, place a piece | Left click | Right trigger |
| Interact / second action, turn a piece | E / R | Left face button / left trigger |
| Jump / sprint | Space / Shift | Bottom button / left shoulder |
| Pack and crafting / build / map | Tab / B / M | Top button / D-pad up / Select |
| Eat / change view | F / V | D-pad down / left |
| Journal | J | D-pad right |
| Quick slots | 1 to 8 or the wheel | Right shoulder |
| Cancel building / pause | Right click / Esc or P | Right face button / Start |

## Saves

The game saves in the browser's local storage: every 45 seconds, when you sleep, land or board, and from the pause menu. Keys: `viking-survival.save`, `.save.backup`, `.save.damaged` and `viking-survival.settings`. To reset everything, clear the site's data. **New game** moves the current save to the backup slot.

## Where things are

| Path | What it is |
|---|---|
| `src/data.js` | Every item, recipe, piece, boat, animal, landmark and tuning number |
| `src/game.js` | Player, interaction, building, survival, saving |
| `src/actors.js` | Boats and animals |
| `src/inventory.js`, `src/saves.js` | Item transactions and save files, free of drawing code |
| `src/world.js`, `terrain.js`, `water.js`, `sky.js`, `flora.js` | The region |
| `src/ui.js`, `src/input.js`, `src/audio.js` | Screens, controls, sound |
| `tools/mask.py`, `tools/terrain.py` | Turn the map into terrain |
| `docs/` | [Status and tests](docs/STATUS.md), [checked against the version 2 brief](docs/BRIEF-V2.md), [decisions](docs/DECISIONS.md), [tuning](docs/TUNING.md), [playtest guide](docs/PLAYTEST.md) |

Credits: [public/CREDITS.md](public/CREDITS.md).
