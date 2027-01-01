# Decision log

| Decision | Why | Can it change? |
|---|---|---|
| **Browser game (three.js 0.186.1, Vite 8) instead of an Unreal Windows build.** The brief fixes Unreal. The owner also asked for the game to be built and published with Patch, which only takes browser games. | Both can't be true at once, and publishing on Patch was the direct instruction. **Confirmed by the owner on 30 December 2026: stay in the browser.** | The map data, tuning, rules and tests carry over to another engine. The rendering would be rebuilt. |
| Terrain traced from the brief's Appendix A image, at 4 m a pixel: 5.0 km (3.1 miles) a side | It lines up exactly with the labelled map and has no clouds or labels | Rerun `tools/` |
| Vertical scale 1.4, highest peak about 320 m | Peaks read from the bay without making the lowlands steep | `SY` in `tools/terrain.py` |
| Two streams beside the Highlands widened to about 32 m | A longship has to fit. **Differs from the reference; owner to review** | `tools/terrain.py` |
| Beaches graded, and a trail added to the summit | Landing places and a walkable route up | `tools/terrain.py` |
| First person on foot; the view behind the ship is the default at sea | The brief's default on foot; at sea you need to see the hull. V swaps either | Settings |
| Simple sail settings, no wind rules | The brief defers wind | `VESSELS`, `SHIPS` |
| Support rule: a piece that others rest on can't be dismantled | Predictable, nothing collapses by surprise | `dismantle()` |
| Dismantling returns half, rounded down | Mistakes are cheap, moving house isn't free | `TUNE.refund` |
| Animals aren't saved. A killed one returns after 3 days; living ones reset when you leave | Small saves, no lost encounters | `WOLF.respawnDays` |
| Trees, rock and ore grow back after 3 to 8 days, never beside your buildings | Nobody can run out of a basic | `TUNE.regrowDays` |
| Rain and storms are looks and waves only | The brief defers weather penalties | `src/sky.js` |
| The Viking model is AI-generated (Scenario, CC BY 4.0), as credited | The only free one that fitted | Replace `viking.glb` |
| Denser forests go beyond the brief's content budget | The owner asked for a fuller, more realistic map. No new resources were added; young trees give less wood | `src/flora.js`, `src/decor.js`, `SCENES` in `src/data.js` |
| The game sends moments of play (goal reached, death, landmark, boat launched, frame rate) to Patch's private numbers | To see where testers stop. No names or text are sent | `tell()` in `src/game.js` |
| **Version 2 of the brief is the production baseline from 0.3.0** | The owner supplied it as the final target | [BRIEF-V2.md](BRIEF-V2.md) |
| **Still a browser game, though version 2 again says Unreal and a Windows build** | The owner said the new brief shouldn't mean changing what exists. Confirmed afterwards: stay in the browser. A Windows download can wrap the same game later | Rules, data, map and tests carry over; drawing would be rebuilt |
| First person at sea by default | Version 2 fixes the camera. V still switches to the outside view, which the brief calls unnecessary | `seaChase` in settings |
| The existing village became Farmstead Hall, and the old lowland ruin a minor site | Keeps built places without moving anything on the map | `LANDMARKS` |
| Rope and boat costs are stepping stones until carpentry and sailmaking exist | Version 2's costs need planks, nails and sailcloth | `VESSELS`, `RECIPES` |
| Mature trees, boulders and ore don't grow back; young trees do | Version 2, section 8 | `TUNE.regrowDays` |
| Shelter means a roof piece overhead and something solid in at least six of eight directions within 5 m | Simple enough to explain, and one open doorway still counts | `shelterAt()` in `src/build.js` |
| Named sites can't be built on, except the camps, the landing and the farm | Version 2, section 11 | `keepClear()` |
| A single save from before 0.4 becomes the first world | Nobody loses a game | `adopt()` in `src/saves.js` |
| **People, dialogue, markets and silver**, which version 2 rules out | The owner asked for them after playing 0.4.0. What the owner says now wins | `src/folk.js` |
| Fishing by hand-crafted rod from the first minutes, not at a workbench | The owner wants it to be one of the first things you learn | `RECIPES` |
| **Realistic, not low-poly.** People are public-domain realistic humans re-dressed in code; wolves and deer were rounded off and given fur | Owner's direction | `src/person.js`, `src/fur.js` |
| Hunger halved, sprint three times as long, about three times as many loose stones, and decorative pebbles made too small to mistake for them | First playtest | `TUNE`, `src/flora.js`, `src/decor.js` |
| Loose stones, sticks and fibre return after one day, not the brief's three | First playtest: too scarce | `TUNE.regrowDays` |
| **Playing together: worlds of up to 64, teams of up to 12** | The owner's target. 64 is the most Patch runs with a game server. New players fill teams to 8 first, so a full world is eight teams of 8 | `server/proto.js` |
| The server on Patch decides everything shared, not one player's computer | Nothing can be copied by accident, and the world survives anyone leaving | `server/room.js` |
| Together, the clock and weather can't be skipped; sleeping rests you but the night goes on | Others are awake | `src/online.js` |
| Wolves, deer, trading, favours and the old chests at sites are each player's own for now | Next stage | `src/online.js` |
| A shared world is kept in the game's shared data, and a room is only its doorway | Rooms end a day after they empty and with every release, which wiped people's worlds |
| Raids are allowed, but declared: 3 minutes' warning, 20 minutes long, only while a defender is in the world, never more than about two to one | The owner chose raiding. Losing a home while asleep is what makes people quit games like this | `RAID` and `raid` in `server/` |
| Raiders carry off at most half of each stack, broken pieces go back up free, then two hours' peace | A raid should hurt, not end someone's game | `share`, `rebuild` |
| Newcomers have 20 minutes' protection; the landing, market and people's homes are common ground | A place to start and to trade | `SAFE` |
| Private worlds can switch fighting off | Families and friends | `peace` |
| Longship: plain carved posts, rust-red sail, no dragon head or shields | The owner's vessel board | `src/models.js` |
| Workshops at Old Harbour are open to all; using them teaches you to build your own | The brief unlocks kilns and forges by inspecting ore; this way the first ingot needs no guide | `src/works.js` |
| Amounts are the brief's: 2 hide a leather, 4 wood for 2 charcoal, 2 ore and 1 charcoal an ingot, 1 ingot for 10 nails | Until hardwood and cloth exist, the iron spear uses plain wood and leather clothing uses rope | `WORKS` in `server/proto.js`, `RECIPES` |
| A longship needs 60 nails in place of 12 ore | It is the same 12 ore, but now through the forge | `VESSELS` |
| Old workshops hold one load for each team; the server keeps the time | Nobody can block or empty another team's load | `work`, `gather` in `server/room.js` |
| A longship takes 80 planks, 24 hardwood, 60 nails, 16 rope and 8 sailcloth; the brief says 100, 40, 80, 30 and 24 | 24 sailcloth is 288 flax plants. Same recipe, less repetition | `VESSELS` |
| A new small boat needs no iron or hardwood, unlike the brief | Hardwood needs an iron axe, and the first iron is across the water. Repairing the hamlet's boat still costs only wood and rope | `VESSELS` |
| Oaks need an iron axe | The brief. Trees of that kind could be felled with stone before 0.9.0 | `isOak` in `src/game.js` |
| Raiders hold the stronghold, hideout and cliff storehouse, not the Farmstead Hall | Torsten and his neighbours live there | `CAMPS` in `src/raiders.js` |
| At most two raiders strike at once, and arrows are aimed with an error that grows with distance | A fight you can read and win | `src/raiders.js` |
| Cold slows stamina and quickens hunger, never kills | It should make you want a cloak, not a wiki | `mending` in `src/wheel.js` |
| Villagers follow a timetable worked out from the world's clock; raiders and animals are run by one player's page near them, and the server passes them on | Everyone sees the same people in the same places. Nothing runs where nobody is | `src/villagers.js`, `src/mobs.js` |
| Favours, records, goals and old chests are each player's own | One player finishing a mission must never lock it for others | |
| In a shared world the stronghold fills again after a day, and beaten raiders can be searched by everyone there | The same reason. Alone, it stays cleared for good | `GROUPS` in `src/mobs.js` |
| Worn-out tools still work at a third of their strength | Nobody should be stuck without a tool | `wearOut` in `src/game.js` |
| A hull at 0% floats low and slow, and never sinks | The board: riding lower but still afloat | `src/seafaring.js` |
| Wind changes sailing speed from about half to a little over full; it never stops a ship | Enough to plan a route by | `drive` in `src/seafaring.js` |
| Towns are levelled into the land and drawn in batches | A house is 22,000 triangles. Batching keeps a whole town about as heavy as deep forest | `level` in `src/world.js`, `src/batch.js` |
| A harbour basin was dug at Old Harbour, bringing the sea 40 m closer | The board shows ships at the quay in front of the houses | `basin` in `CITIES` |
| Buildings a player already had where a town grew are kept, and the town leaves out what is in their way | Nobody loses a home to an update | `yieldTo` in `src/places.js` |
| All three towns are on the map from the start; the other places still have to be found | They are towns: everybody knows where they are | |
| No fighting or building in the towns | Common ground, like the landing | `SAFE` in `server/proto.js` |
| Towns gather at a fire in the evening, and passers-by have one line instead of a story | Life in the streets without fifty dialogues to write and read | `src/townlife.js`, `src/folk.js` |
| Notice boards: three jobs a day from the day number, once for each player | A reason to come back tomorrow that needs no server | `orders` in `src/townlife.js` |
| Light under street torches is painted on the ground | Thirty real lights would halve the frame rate | `pools` in `src/townlife.js` |
| Models are packed as `.gz` and unpacked by the game, not by the host | Works the same on Patch, in Patch's local server and anywhere else | `loadGlb` in `src/util.js` |
| Ships are built in the workshop queue at a shipyard | The timer, saving, refunds and the rules for teams were already there and tested | `src/shipyard.js`, `WORKS` in `server/proto.js` |
| No two parts of the game may share a method name by accident | "Haul the ship" silently broke "haul the net" | `tests/names.test.js` |
| The lower reach of every river is sea level, up to the last rapids | Replaced in 0.17.0, see below | |
| Old Harbour follows a round cove and the hill behind it; no terraces, no straight quay | The owner found the box-cut ground wrong beside the concept boards. Houses find their own places along curved lanes | `COVE`, `LANES`, `settle` in `src/cities.js` |
| Homes go up or down with the ground when the land changes | Nobody's house is left in the air by an update | `resettle` in `src/persist.js` |
| Land is shaped offline, by slope limits and river valleys, never cut with boxes while loading | Straight cuts left cliffs and dams that made no sense | `tools/shape.py`, then `tools/pads.mjs` |
| A struck tree or rock is swapped for a stand-in that can be cut or broken | The rest of the forest stays cheap to draw, and the cut is real | `src/harvest.js` |
| Rivers are level with the sea for a third of their length, then rise no faster than 1 in 80; boats ride the river's own surface | A short steep rapid stopped every boat in the middle of the map | `tools/rivers.py`, `level` in `src/world.js`, `NAV` |
| The two lowland lakes stand about 4 m above the sea, in valleys | Three rivers meet in the eastern lake, so a ship can cross from coast to coast | `tools/rivers.py` |
| Mountain lakes are reached by long climbing rivers, not locks or portage | The owner wants longships on the upper lakes. The lakes were set at 40 m so the climb can be rowed | `tools/route.py`, `tools/rivers.py` |
| A longship seats six, a warship twelve | The owner's numbers; a full team fits one hull | `SEATS` in `server/proto.js` |
