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
| Jump / sprint / crouch | Space / Shift / C | Bottom button / left shoulder / right stick click |
| Pack and crafting / build / map | Tab / B / M | Top button / D-pad up / Select |
| Eat / change view | F / V | D-pad down / left |
| Journal | J | D-pad right |
| Quick slots | 1 to 8 or the wheel | Right shoulder |
| Cancel building / pause | Right click / Esc or P | Right face button / Start |

## Saves

There are three worlds, kept in the browser's local storage. Each has a main save (written when you sleep, land, launch, die or leave, and from the pause menu), the one before it, and five rotating autosaves, one every five minutes. Keys: `viking-survival.w1` to `.w3`, each with `.backup`, `.auto0` to `.auto4` and `.damaged`, and `viking-survival.settings`. Remove a world from **Worlds** on the title screen, or clear the site's data to reset everything.

## Where things are

| Path | What it is |
|---|---|
| `src/data.js` | Every item, recipe, piece, boat, animal, landmark and tuning number |
| `src/game.js` | Player, interaction, survival, camera |
| `src/folk.js`, `src/people.js`, `src/cast.js`, `src/person.js` | What people say and trade; talking and tasks; how they look |
| `server/room.js`, `server/proto.js`, `src/online.js` | Playing together: the server's rules, what both sides share, the players' side |
| `src/works.js` | Workshops |
| `src/raiders.js`, `src/villagers.js`, `src/mobs.js` | Raiders; villagers and their day; how both are shared |
| `src/seafaring.js` | Wind, hull, mooring, life aboard |
| `src/caves.js` | The caves |
| `src/cities.js`, `src/batch.js` | Plans of the three towns; drawing them in batches |
| `src/stock.js`, `src/smoke.js` | Sheep, cattle, hens and dogs; hearth smoke |
| `src/townlife.js` | Evening fires, torches, windows, greetings, notice boards, the bell |
| `src/homes.js` | What stands inside every house, and how houses look from afar |
| `src/pads.js` | Level ground under buildings on slopes |
| `src/shipyard.js` | Shipyards, mooring posts, bringing a holed ship home |
| `src/touch.js` | Playing on a phone or tablet |
| `src/things.js` | A small model of every item, for its picture |
| `src/wheel.js`, `src/pictures.js` | Item wheel, bandages and cold; pictures for the build menu |
| `src/combat.js` | Shield, bow and arrows |
| `src/architecture.js` | Everything built of wood, stone and sod |
| `src/fishing.js` | Rods, shoals and nets |
| `src/fur.js` | Fur and beards |
| `src/build.js`, `src/places.js`, `src/persist.js` | Building and shelter; sites and collisions; worlds and settings |
| `src/actors.js` | Boats and animals |
| `src/inventory.js`, `src/saves.js` | Item transactions and save files, free of drawing code |
| `src/world.js`, `terrain.js`, `water.js`, `sky.js`, `flora.js` | The region |
| `src/ui.js`, `src/input.js`, `src/audio.js` | Screens, controls, sound |
| `tools/mask.py`, `tools/terrain.py` | Turn the map into terrain |
| `docs/` | [Status and tests](docs/STATUS.md), [checked against the version 2 brief](docs/BRIEF-V2.md), [decisions](docs/DECISIONS.md), [tuning](docs/TUNING.md), [playtest guide](docs/PLAYTEST.md), [roadmap](docs/ROADMAP.md), [playing together](docs/TOGETHER.md), [look](docs/ART-DIRECTION.md) |

Credits: [public/CREDITS.md](public/CREDITS.md).
