# Status and test evidence

**The version 2 brief is now the target. [BRIEF-V2.md](BRIEF-V2.md) tracks it section by section; the milestones below are version 1's.**

Build: version 0.54.0. The exact revision is the git commit this file is in. Status words are the brief's: not started, in progress, implemented, tested, accepted. **Nothing is "accepted": that is the owner's call.**

## Milestones

| Milestone | Status | Evidence |
|---|---|---|
| M0 Foundation: movement, interaction, inventory, saves, settings | Tested | `npm test`, `play.cjs land`, `play.cjs saves`, `input.cjs` |
| M1 Terrain: coastline, fjord, islands, landmarks | Tested; owner review needed | Images below, `play.cjs sea` |
| M2 Home: gather, craft, build, cook, sleep, store | Tested | `play.cjs land`, `play.cjs saves` |
| M3 Expedition: small boat, island ore, return, wolf | Tested | `play.cjs sea`, `play.cjs land` |
| M4 Longship | Tested | `play.cjs sea` |

"Tested" means automated play in a headless browser. People have played earlier versions: 43 of them in the first two days, for 5.8 minutes a play on average, and 8 plays in 54 went past five minutes. Nobody has reported back yet, so feel, pacing, difficulty and sound balance are unproven.

## The brief's twelve functional checks

| Check | What was run | Result |
|---|---|---|
| New game | Starts on the beach, healthy and fed | Pass |
| Gathering | Named prompts; a node can't be taken twice; wrong tool explains itself | Pass |
| Inventory | 6,000 random moves lose or copy nothing; full pack spills into a sack | Pass |
| Crafting | Pays once, delivers once; no room or no bench costs nothing | Pass |
| Building | House with a working door; steep, wet, overlapping and floating pieces refused; bed and chest fit inside | Pass |
| Survival | Hunger warns, hurts slowly, stops when paused; fire burns out and refuels; food restores | Pass |
| Death | One sack with everything; home kept; all recovered | Pass |
| Combat | Wolf bites, can be killed, drops meat, can't bite through a wall | Pass |
| Sailing | Bay to quarry isle 168 s, back 170 s; longship from bay to upper fjord 412 s, and turns round there | Pass |
| Boat recovery | Grounding stops the hull; pushing off never copies boat or cargo | Pass |
| Persistence | Everything identical after reloading the page; aboard, dead, inside a wall, corrupt and missing saves | Pass |
| Terrain | Longship fits the bay, fjord and both highland channels | Pass |

## Terrain evidence

- Original reference: [reference/terrain-reference.jpg](reference/terrain-reference.jpg)
- Coastline overlay (red is the game's coast): [evidence/coastline-overlay.jpg](evidence/coastline-overlay.jpg)
- Untextured overhead: [evidence/terrain-overhead.png](evidence/terrain-overhead.png)
- Southern Bay from low altitude: [evidence/southern-bay.jpg](evidence/southern-bay.jpg)
- Eastern Forest: [evidence/eastern-forest.jpg](evidence/eastern-forest.jpg)
- Fjord passage: [evidence/fjord-passage.jpg](evidence/fjord-passage.jpg)

The coast has 10 land masses and 64 smaller skerries, and land covers 51% of the area. Differences from the reference are in [DECISIONS.md](DECISIONS.md).

## Performance

| Measure | Result |
|---|---|
| Load, local files | about 5 s on the build machine |
| Download | 17 MB, of which music is 3.8 MB and streams |
| Game logic per frame | 0.1 to 0.5 ms average, 1 ms worst |
| Drawing | 1.0 to 1.3 million triangles, 100 to 215 draw calls |
| Filling in undergrowth while walking | 2 to 7 ms every 7 m; a one-off 60 ms on loading in |
| **Frame rate at 1080p** | **Not measured.** The build machine has no graphics card. Turn on Settings, Development tools to see it. |

Route: Southern Bay, Eastern Forest, Empty village, Highlands, turning at each. If the game drops below 40 frames a second for a few seconds it lowers its resolution by itself.

## World detail (0.2.0)

About 114,000 trees in eight looks, up from about 49,000 in three. Ferns, bushes, heather, flowers, reeds, logs, stumps, mushrooms, driftwood and stones grow by ground type and are drawn near the player. There are 39 small places to come across: wrecks, camps, farmyards, fishing racks, logging spots and standing stones. Gulls fly over the coast and crows over the woods. The low graphics setting plants fewer trees.

## Sites (0.3.0)

All 24 major sites and six regional records are placed. Tests visit every site and read its stone, and sail a longship to the water off all seven docks.

## Known issues

- Frame rate on real hardware is unknown.
- Nobody has listened to the sound mix or tried a controller. Both are implemented only.
- Animals walk straight at a target and steer round obstacles; they can get stuck and give up.
- The view behind a ship can pass through trees on a narrow shore.
- Saves live in one browser on one device: clearing the browser's data removes them.
- Stairs fill a whole floor square, so a two-storey house wants at least two foundations.

## Next work, most valuable first

1. Owner plays the first 30 minutes and says what drags or confuses.
2. Collect testers' reports and frame rates (see [PLAYTEST.md](PLAYTEST.md)), then tune.
3. Owner decides: browser or Unreal, and the two widened channels.
4. One more reason to visit each outer island.

## Audit at 0.13.0

| Found | What was done |
|---|---|
| 16 MB to download before the title, because the host sends files unpacked | About 11 MB: the land is packed better with nothing lost (`tools/pack.py`), models are packed and the game unpacks them |
| No way to play on a phone or tablet | Touch controls (`src/touch.js`). Tried in an emulated phone only |
| Raiders, wolves and other players left graphics memory behind each time they came and went | Fixed; `tests/soak.cjs` guards it |
| Slow computers waited 18 seconds or more for help, and only got a lower resolution | A lighter mode within a few seconds, from the title screen on |
| The notice board could not be closed with Esc | Fixed before release |
| No proof that everything in the game can be reached, or that trade cannot be milked | A unit test checks both |

## Audit at 0.15.0, after the owner played

The owner found houses in the air, stairs that ended short, houses without insides, rivers dammed at the mouth and a city that was too small. The tests had checked that things existed, not that a person could use them. What was measured, and what is true now:

| Found | How many | Now |
|---|---|---|
| Rivers that ended in a bank before the sea | 5 of 9 | All open. A test rows a small boat up each of the eight that reach the sea at its level; the ninth is a waterfall |
| Houses that were solid boxes inside | 28, and the mill | Every one can be entered and is furnished |
| Doorways crossed by a tarred board | Every cottage | Clear |
| Buildings on slopes, up to 2.7 m off the ground on one side | 22 | Level ground under each |
| Doors that could not be reached | 4 of 149 | None. A test walks through all 149 |
| Smaller things standing off the ground | About 100 of 1,600 | 10, all slight |
| Things poking through house walls | 7 | None |
| No way from the harbour piers to the town | 6 piers | Stepped ramps, walked by a test |

`node tests/play.cjs world` runs all of this.

## Land, harbour and harvesting at 0.16.0

- **Land.** Reshaped from the original map by `tools/shape.py`: spikes along the coasts, straight-sided plateaus and trench-like rivers are gone. Outside the highlands and the caves, about 1 in 1,900 sampled points of land is still steeper than 40 degrees.
- **Old Harbour.** Terraces, square basin and stone quay wall removed. A curved cove, a timber wharf along the shore, boathouses facing the water, and 93 buildings along winding lanes up to the trading hall. All have interiors.
- **Felling.** The axe opens a notch that deepens with each blow; the trunk shivers, tears off its stump, falls away from the axe between its neighbours, and lies there before it is cleared.
- **Breaking stone and ore.** Cracks spread with each blow, then the rock breaks into its own pieces.
- **Sound.** Recorded blows from Patch's library with synthesised weight, cracking, fall and crash. Levels were measured; nobody has listened to them yet.
- **Known gaps.** Others in a shared world see the fall and the break, not each blow before it. The town streets still have short steep banks between some houses.

## Rivers at 0.17.0

The owner met a step of about three metres in the river behind the landing: the old lower reaches were sea level, then the water jumped to the upper river. All eight rivers were laid again. A test sails a longship up every one, from the sea to its lake, its fork or the waterfall at its head, and fails on any step over 15 cm, any shallows or any grounding.

## The owner's map, 0.18.0

- **Map.** `docs/reference/world-map.jpg` is the layout; `docs/reference/map-placement.json` came with it. Where the pins and the picture disagree, the picture was followed. Moved: 21 of the 28 places, both walled and farming towns, and the three caves.
- **Rivers.** Twelve routes for ships, tested bend by bend with a longship and a warship. Two climb about 40 m to the mountain lakes, at 1 in 21 or gentler. The harbour river now runs over a low pass to the fjord.
- **Towns.** King's Seat (89 buildings) stands above its own river landing; Western Town has 95. Both use the lane layout made for Old Harbour.
- **Ships.** Rowing boat (3 aboard), small boat (3), longship (6), warship (12, shields and striped sail).
- **Reach.** A test finds a walkable way from ship water to every place. The furthest is Western Town, about 390 m.
- **Known gaps.** King's Seat is about 290 m across, wall to wall. The picture shows it nearer 900 m, which its terrace cannot hold.

## Ground, fish and hands at 0.19.0

- **Ground.** Towns, farms, camps and the country behind the landing stand on gentle ground (`HOMES`, `towns`, `grade` in `tools/shape.py`). Roads in `src/roads.json` are graded into the land. Half of Old Harbour's street lengths rise less than 1 in 20; before, some rose more than 1 in 2.
- **Fish.** Sixteen northern species from the owner's Blender pack, prepared by `tools/fish.py` (smoothed, 768-pixel WebP, 1.5 MB in all). They school in the shallows, scatter from swimmers and moving boats, leap now and then, and are shown when caught. The files are ignored by git because the repository is public: put them back with `tools/fish.py` before building from a fresh copy. Without them the old plain fish are used. Halibut still uses the plain fish: the pack has no flatfish.
- **Hands.** First-person arms are taken from a rigged person (`src/hands.js`). Any character with the same bone names can lend its arms.

## The owner's animals at 0.20.0

- `tools/beasts.py` prepares the farm animals and the great cat; the horse has been replaced since, see 0.34.0. The results live in `public/models/bought/`, which git ignores because the repository is public. Without them the older hen and dog stand in, and there are no goats, ducks or great cats.
- Six mountain cats live in the highlands: 150 health, 26 a bite, one at a time.

## The armed woman, 0.21.0

Prepared by `tools/maiden.py` (34,000 triangles, 2.5 MB). Hood, mask and belt knives can be left off, and hair and kit take a dye, so one model gives several people: two raider archers and Dalla the merchant so far. `alt` in a cast entry is the look used when the model is not in this copy of the game.

## Horses, 0.22.0

- `src/riding.js`: a `Steed` stands in the same list as the boats (`land: true`), so owning, sharing, saddlebags, saving and the network messages are the boats' own. `craft()` makes whichever a saved or received kind asks for. `game.afloat` is the boat when it is really a boat.
- Three coats and prices in `HORSES` (`src/data.js`); saddlebag sizes in `MOUNTS` (`server/proto.js`).
- A stable (`stable` in `src/architecture.js`) and a keeper in each of the three towns. Fetching a horse to a stable costs 3 silver.

## The knight, the king and the beards, 0.23.0

- The knight came without pictures, so `tools/knight_paint.py` paints them. Steps: `knight_merge.py`, `knight_bake.py`, `knight_face.py`, `knight_paint.py` (top, low, skin), `knight.py`. The alpha of his colour pictures says how far a dye takes.
- One model, many people: `wear` picks the pieces (coat, mail, plates, hood, helmet, mask, bag, hair), `dye` the coat, `plate` the steel. So far King Harald, his gate guards Ulf and Hakon, Tove, and a raider.
- `src/beard.js` grows beards from any face: `long`, `tie` (1 a steel ring, 2 a gold one) and `shave` (stubble).

## A face for everyone, 0.24.0

- `src/face.js` pushes the space round each head gently, by a number made from the person's look (`face` overrides it): skin, hair, eyebrows and hood move together. Skin tone follows the same number. Other players get theirs from their id.
- The knight gained civilian pieces, made in `tools/knight.py` from his own shapes: `shirt`, `hands`, `cowl`, and three more heads of hair (`crop`, `pony`, `shag`). Colours: `dye` coat, `shirt`, `cowl`, `legs`, `plate`.
- Pieces that are not worn are removed and the rest share one skeleton. Faces, beards and villagers' ways are worked out during loading (`waysAhead`), so arriving in a town no longer stutters for them.

## Your character, 0.25.0

- `src/avatar.js`: a person is eleven small numbers (`AVATAR` in `server/proto.js` holds their limits; the server checks them). `castOf` turns them into a look for `Person`; `Hero` is the player's own body in place of the first, simple one; `ownHands` dresses the hands seen in first person. Kept in the settings, sent as `look`. `src/portrait.js` draws the turning figure on the character screen.
- `tools/fit.py` fits armour that has no skeleton onto one of our people, by matching joints and borrowing the bend of the body beneath. Used for the men's harness (`harness`, in the knight) and the women's plate (`plate`, in the maiden).
- `tools/ranger.py` prepares the ranger. In the game she is Eydis, at Old Harbour, and an outfit for players.
- The maiden's pictures were upside down against her layout until this version. `girlf.blend` is the corrected source; her face and eyes now have pictures of their own.

## Armour is earned, 0.26.0

- Mail shirt, plate armour and helmet are forged (King Harald also sells mail and helmets); the old war harness is his fourth favour, for fifteen raiders. Each protects while carried: the best body piece that still holds, times the helmet (`armour()` in `src/game.js`). They wear and are mended with iron at a forge.
- A look asks for the armour it shows (third entry of an outfit in `src/avatar.js`; a fourth means any one will do). `worn()` is the wish as it can be worn now, and is what others are sent. New armour goes on at once, lost armour comes off (`folkUpdate`).

## One look for every window, 0.27.0

- **Windows.** All in `src/ui.js` and `src/style.css`. Three sizes (`SIZE`): small to answer, medium to choose, large to work in; a large one keeps its height. Every window is `head`, optional `tabs`, its content, and `end` (leave on the left, the main action on the right in red). Lists are made with `row`. Esc always does what the leave button does. Colours, plates and sizes are the variables at the top of the sheet: use them, do not add new ones.
- **Fonts** are in `public/fonts` (Open Font Licence), no longer loaded from Google.
- **People.** Ids and names are unique, with a test. Five passers-by shared an id with a townsperson, so meeting one counted as meeting both.
- **Bridges.** Ships taller than a bridge lay their masts back (`spans` in `src/places.js`, `down` in `Boat.update`), and both bridges have an open span without posts.
- **Also:** a true flatfish for the halibut, flames that stay orange in daylight, axes and picks at one size in the hand, a spade and rake in the yards.

## The landing, and a faster start, 0.28.0

- **Start.** Everything the title needs is asked for at once (`first` in `vite.config.js`). Graphics programs compile beside the loading (`early` in `src/main.js`; they need the three firelights counted). Buildings are modelled in the gaps (`raise`). The loading picture is the title view itself (`public/title.webp`: take it again if that view changes).
- **Hitches.** `Game.warm` prepares people and animals before they are met, and `Batch.ahead` sends one building shape a frame. All dyes share one program.
- **The landing.** `src/landing.js`: your broken ship, her cargo and sail, and Hrolf's fire. Hrolf calls a new arrival over and is the first goal. `wooded` in `src/world.js` grew woods with glades on the plain behind, which had none.
- **Seen by others.** Blows at trees and rocks, arrows as they really fly, and fishing lines: the `see` message, told only to people near.

## Falls, banks and woods in the north, 0.29.0

- **Rivers.** `banks` in `src/world.js` builds the hill up wherever a river stood above the land beside it (four rivers, up to 20 m), and fills the bed behind a fall so the water comes over a lip. A test checks every river.
- **Falls.** `src/falls.js`: strands in front of the sheet, a churn on the pool, spray. A drop counts as a fall when it is steeper than 1 in 2. The inlet under the great falls is deep water with broken cliffs and one shore to land on.
- **Woods** on the bare slopes of the upper fjord (`SLOPES`). Moss, stones, driftwood and dune grass were made again. Cave mouths have no gaps.
- **Next.** The settlements, one at a time. King's Seat was enlarged in 0.41.0.

## Hidden chambers and levels, 0.30.0

- **Levels.** Replaced in 0.31.0, below.
- **Chests.** Settled when opened, by level, in five bands (`BANDS`, from the levels in `STARTS`). The old chests at the sites give a newcomer less iron and silver, and someone past level 3 a little more. Each player has their own chests, playing together too.
- **Six hidden chambers** (`SECRETS`, `src/secrets.js`): behind false walls at the back of the Upper Mine, the Forest Rock Refuge and the Fjord Sea Cave, and three caves on no map, beside the great falls and in two northern cliffs. A cave's `L0` is where its open part ends; `hid` covers the mouth with fallen rock. They fill again after five days. Five people give hints.
- **Treasure** to sell: amber, silver arm rings, gold brooches.
- **Halibut.** The owner's own model, prepared by `tools/halibut.py`, ignored by git like the other fish. Fish pictures in the pack now come from the real models; the drawn ones used to overwrite them.

## Levels to 1,000, attributes and skills, 0.31.0

- **`src/growth.js`** holds all of it. 15,000,000 experience for level 1,000; each level costs about 30 more than the last. First times (`WORTH`, `SITE`) are paid once in a player's life, everyday things (`EVERYDAY`) every time: more in dangerous regions (`DANGER`), more as the level rises (`PACE`), less when repeated within 48 minutes. Jobs pay a share of a level. Simulated at about 146 hours to the top; nobody has played it yet.
- **Attributes** (a point every 4 levels, 50 at most in each of six) and **skills** (a point every 10, 5 at most in each of 24). Nobody can fill them all. Vigour does not count between players.
- **The record** belongs to the player, not the world: `viking-survival.hero` in the browser and `hero` in `patch.saves` when signed in. `join` merges two computers. An old world pays for everything already done the first time it is opened.
- The server remembers levels from 0.32.0, but takes the page's word for them: still no leaderboard.

## Fair fights, 0.32.0

Who can fight whom goes by level, raids by the strongest in each team, and quick joining looks for players near your level. Rules in `docs/TOGETHER.md`. Worlds are not split by level, since there are too few players at once for that.

## Old Harbour finished, 0.33.0

- **`src/harbour.js`.** Flagstones (`pave`, about 2,000, shaped to the ground, drawn within 130 m) on the market street, the two lanes to the square and the quay, the square itself and the hall's yard.
- **The slip** (`WAYS`, `slip`). Ships launched there glide down into the sea (`glide`, `glideTick`); the boat is already in the water for the game, only its picture moves. At the capstan, a damaged ship of your team within 55 m is hauled out and mended whole for half the materials (`haulOut`).
- The town's long pier crossed in front of the stocks. It is now the first pier of the cove, at 233 degrees.
- **The scales** in the trading hall show who pays most for what you carry (`weigh`), among people you have met, and where somebody unmet pays more.
- The server accepts a hull report from 45 m instead of 20, the distance from the capstan to the foot of the slip.

0.33.1: the bridge to Old Harbour ran 12 m too far and ended half a metre in the air. It now stops at each bank, with a sloping way down to the road (`gangway` in `src/places.js`).

## Movement, controls, the map and the horses, 0.34.0

- **People** (`src/motion.js`, `src/motion-data.json`): recorded standing, walking and running, blended by speed, with the feet on the ground and the hips turned for walking sideways and backwards. Work and weapon moves go over the top. First person has sway, a landing dip and alternating fists. Twenty people cost under 0.2 ms a frame on the test machine.
- **Controls** (`src/panels.js`): a keyboard tab and a controller tab. The controller drawing lights up as buttons are pressed, every button can be changed, and names follow the kind of controller (Xbox, PlayStation, Nintendo).
- **Map**: zoom with the wheel, pinch, buttons or triggers; drag or right stick to move. `public/data/map-big.webp` is baked by `tools/map.cjs` and loaded when the map is first opened.
- **Horse** (`tools/horse.py`, `public/models/horse.glb`): the body and legs are now the CC0 horse of Patch's library, because the owner's model was one still shape in mid-gallop with legs of unequal length, and its front legs never bent well. Saddle, bridle, tail, three coats, grazing and the gallop were made here. Walk, trot and gallop all run off one stride, so gaits blend and hoof sounds land with the feet. Loose horses wear no saddle. The files are free to share, so they are in git.
- **Aboard**: riders and sailors are placed after their horse or ship has moved (`seated` in `src/game.js`). Before, they were drawn a frame behind it.

## Draugr, 0.35.0

- The first mythical creature (`src/draugr.js`). This ends the old rule that nothing in the game goes beyond the possible. They are still kept plain: a body, old iron, no spells.
- **Sleepers** lie in the four dry hidden chambers (H1, H2, H5, H6) and get up when somebody comes within about five metres, half that if crouching. 150 health, 24 a blow. They stay in their chamber and go back to bed. Once laid to rest they are gone for five days, like the chest beside them.
- **The Eighth** gets up at the blank stone in the Burial Clearing after dark and goes back under at dawn. 520 health against one, 60% more for each further player near when he rises. He rests three nights.
- **The fight**: slow, long wind-up, a rush now and then. Iron bites in full, stone and wood half, arrows a third. A torch held towards him slows his attacks; a blow with one burns him. He falls and gets up at half health, twice, unless his head is taken or he is burnt.
- **Rewards are different, not stronger**: grave iron makes a barrow blade (an iron sword's damage and reach, almost three times the wear, and half as much again against the dead only). The Ring of the Eighth lets its owner see in the dark. Neither changes a blow between players.
- Shared worlds use the same rules as raiders: one page runs him, the server passes blows on and remembers who is at rest. `play.cjs dead`, `together.cjs` with `PART=dead`.

## Speed, staff, menus, animals, rain and collisions, 0.36.0

- **Speed.** The cause was the weight of the world, not one release. Everything that stands still is now drawn by material (`src/batch.js`): Old Harbour went from about 1,870 draws a picture to about 530, a forest from 950 to 250, and processor time fell by about 40%. Grass, trees and cave insides out of sight are not worked out. Shadows take only what is near (`src/shade.js`) and are redrawn every second picture. People and beasts get simpler shapes from 17 m (`src/thin.js`). The ground's shader reads its noise from one small picture and is drawn last.
- **Graphics setting** (`src/perf.js`): low, medium, high, or automatic. Automatic knows shared-memory laptop chips and starts them on low. Each level has a budget of pixels. While playing, pixels and detail go down when the frame rate drops below 48 and come back when there is room. Measured in software drawing only, never on a real laptop.
- **Staff** (`src/staff.js`, `staff` in `server/room.js`). The development tools show only to the owner, admins and moderators. The owner claims once with a code kept in the game's private shared data (`claim`), by clicking the word Credits five times. The server checks Patch's own player id. `?dev` works on localhost only. This hides the tools; it cannot stop somebody who rewrites the page on their own computer, because packs are still trusted to the page.
- **Menus.** Back returns to the page you came from, nothing in the main menu closes onto nothing, a page that fails falls back to the menu, and joining a world can be cancelled. A test walks every page and leaves it by button, Esc and controller.
- **Wild animals** (`src/wilds.js`, made by `tools/wilds.cjs`): 57 became about 340, placed by habitat, back after one day instead of three. One wolf pack had been standing in the sea.
- **Rain** no longer puts out fires under a roof, in your houses or the coast's, and does not fall on you indoors.
- **Collisions** (`src/solid.js`, `src/bumps.js` made by `tools/solids.cjs`): about 4,400 small solid parts, and the player no longer walks through people, beasts, horses, ships or boulders. Other players can still be walked through, so nobody can be boxed in.

## Ship speeds, 0.36.1

Oars now go as fast as half sail did, and full sail is about 35% faster. Half sail stays at 60% of full. Running aground costs the same as it did before. Top speeds in m/s, oars / half / full, before wind and skills: small boat 4.3 / 5.8 / 9.7, longship 6.9 / 9.3 / 15.5, warship 7.6 / 10.2 / 17, rowing boat 3.8. Straight into the wind, oars beat half sail.

## Worlds that last, and the purse, 0.37.0

- Shared worlds are permanent, with a name, a maker and a lasting code. See docs/TOGETHER.md. Worlds from before 0.37 lived only in their rooms and could not be brought over; what a player carried comes along to the first lasting world they enter.
- The list of worlds shows who is inside each open one and their levels.
- Silver and gold are in a purse, not in pack slots, so a full pack no longer turns money away. One gold is 100 silver; a purse holds 1,000,000 silver's worth in all. Gold comes from hidden chests from level 120, one piece from the strongest of the dead, and the money changer at the scales in Old Harbour. Paying with gold gives change.

## The first favours, 0.37.1

Hrolf gives the torch for the five sticks and a bow with twenty arrows for the six stones, so his next wish, two hides, can be done. Whoever was already past the stones gets the bow when they next speak to him. He sells arrows. While somebody waits for hides, meat or dead wolves, the map and compass mark the nearest places to find them. 26 more groups of boar, four of them 300 to 500 m from the landing.

Finding people, also 0.37.1: `src/guide.js` decides who you have a reason to see (the goal's person, whoever is waiting to pay you, and anybody whose name you heard in talk and have not met). They show on the map, the compass and as pointers on screen (Settings, Accessibility). Traders and stables are on the map from the start, with names over their heads close by. `src/signs.js` puts 16 signposts where roads meet; each arm follows the road net, so a changed road changes its signs.

## Getting a team mate back up, 0.38.0

The death screen fills the window, says what happened and where your things are, and offers your own bed, else a team bed, and the landing beach. It wakes you by itself after 45 seconds. `deathWatch` puts it back if any other window covers it: a chest opening late in a shared world used to hide it for good.

`src/rescue.js`, with `down`, `lift` and `raise` in `server/room.js`. In a shared world, somebody who runs out of health with a team mate still standing goes down instead of dying: 90 seconds, 45 if another player did it. A team mate beside them holds the use key for four seconds with a bandage, their own or the fallen one's. They get up with 35 health and everything they carried. The clock stops while somebody is binding. Beasts and blows leave the fallen alone. Alone, in deep water, aboard a ship, or with nobody in the team standing, death is as before. Leaving the world or closing the page while down counts as dying. Hrolf gives two bandages with the bow and sells them.

## Posts and beams, 0.38.1

Both now keep to the 3 m grid the walls use. Posts stand on the joints where squares meet, on top of wall ends, and under beam ends where there is ground. Beams are 3 m, joint to joint, and start from a post, a wall or another beam, straight on or square off; R goes through the ways one can run. They were 3.2 m long in steps of 2.8 m, from posts 10 cm inside the corner. Posts placed before this count as standing on their corner (`joint` in `src/build.js`); beams placed before stay where they are.

## Gables, 0.38.2

A gable is no longer one fixed triangle. `gableShape` in `src/build.js` reads the height of the roof over its own 3 m of wall and builds the piece to match, so a house two, three or four squares wide closes with one clean triangle. Before there is a roof it goes by the row of walls. Nothing about it is saved: every page works it out from the pieces, so old houses are put right when they load. Where two slopes meet, a cap covers the line.

Collisions from the inside, also 0.38.2: the player moves through `passage` in `src/solid.js`, in steps of 12 cm, so no frame rate and no dodge jumps a wall. `groundAt` gives things tops to stand on (chests, beds, benches, boulders, roofs); roofs, ridges and stairs stop you from below, above and behind (`under_`); `headroom` stops a jump under a floor or roof. The remaining ways out of the coast's houses are their doors, the barn front and the open side of the smithy.

## Teams by asking, and saves that cannot go back, 0.39.0

- Teams: see docs/TOGETHER.md. Before this, a team counted as empty when its people were offline, and the next stranger could be given it, with its doors and chests. In worlds from before, whoever leads a team (the world's maker in theirs) stays and everybody else asks again.
- A viking is kept under a new name (`v.<world>` on the account, `viking-survival.viking.<world>` in the browser). Of two copies the one that has been played longer wins, never the one written last, so an old page left open cannot put somebody back. If the account cannot be reached and the browser has no copy, the player is not let in to start over.
- Favours and goals a viking has done before are not asked again in another shared world (`catchUp` in `src/lobby.js`, from their own record). New solo games still start from the beginning.
- A full pack no longer holds up a favour's reward: what does not fit goes in a sack.
- Coming back before the old connection was cut used to end in "the world did not answer". The page now asks again, and the server sends it.

## The small gaps, 0.40.0

- **Cargo** slows a ship by up to a fifth (`laden` in `src/actors.js`). In a shared world the server says how full a hold is.
- **Workshops** take five jobs, one after another (`stages`, `unload` in `server/proto.js`, used by the page and the server).
- **Raider camps** (`src/camps.js`): fire, banner and weapons while held; cold ashes, a fallen banner and a broken crate once cleared. They come back with the raiders.
- **Camp on the Road** (RC01), between Western Town and the Farmstead: four raiders. It replaces the fight version 2 wanted at Farmstead Hall, whose residents stay.
- **Worked-out rock** leaves a spread of stones until it grows back.
- **Site touches** (`src/touches.js`): 15 places. The two extra doors came in 0.42.0, King's Seat in 0.41.0. The stream at Western Town was dropped (see 0.42.0).
- `tools/solids.cjs` was run again for the new pieces. Nothing else changed.

## King's Seat, 0.41.0

- Plan in `src/cities.js`, court and its models in `src/court.js`. Wall 292 by 212 m (was 200 by 184), about 180 buildings (was 89).
- **The court** is raised ground (`COURT` in `src/world.js`) behind stone walls, with a ramp up from the market. The hall stands at the top of the king's street and faces the gate.
- **New models:** `rampart`, `revet`, `gatefront`, `dragonpost`, `flagstones`, `kingwatch`. `stockade` and `lookout` were taken already: a model name must be new, because the last one wins without a word.
- **Hall:** carved panel over the door, carved door posts, dragon heads.
- **King's lookout** over the water, with a stair. Five more people live in the town.
- Building is not allowed within 158 m of the middle (was 122). Older player buildings in that ring stay, and the town house in their place is left out (`yieldTo`). A player who loads inside a new wall wakes in the nearest street (`toStreet`).
- After moving buildings run `tools/pads.mjs`; after new models run `tools/solids.cjs`.

## Fenrir, the wolves and two doors, 0.42.0

- **Fenrir** (`src/fenrir.js`): on a moor in the Highlands at The Broken Fetter (FW01, -850, -1835), day and night. 3.6 m to the ears. 1,200 health, 70% more for each further player near. Bite 32, paw 22, leap 38. He shows each attack first, turns slowly, rests after it, and is angrier below half. Back after four days. Out of reach on a rock: he leaves and heals.
- **His pelt** (certain the first time, then 15%): warm, and wolves do not hunt whoever carries it. In a shared world that holds for the wolves your own page runs. Two teeth each time, sold for silver.
- **The wolf model** is the owner's (Kasit Studio, no licence on file yet), so it is ignored by git like the other bought models. `tools/wolf.py` boils its 837 bones down to 45 and bakes 14 movements; `tools/wolf_coats.py` takes out the pictures. Fenrir is black, packs are brown, mostly white in the far north. A copy of the game without the files falls back to the library wolf, and to a Fenrir made from it.
- **Doors:** `back: 1` in `src/homes.js` and `archBack` in `src/architecture.js` give a house a second door. The Farmstead's hall and the Cliff Storehouse (`backstore`) have one.
- **Dropped: the stream at Western Town.** The town stands at 9.8 m. The nearest river is 370 m off and at 3.4 m, so it cannot flow there.

## The boar and the deer, 0.43.0

- **Boar:** the owner's sculpt with the owner's pictures (no licence or artist named in either), ignored by git like the other bought models. `tools/boar.py` makes the model, `tools/boar_coats.py` the pictures. Two coats: the grey of the set, and a brown one dyed from its white skin with its colour mask (red is fur, green the tips, blue the nose). In the model file the names BoarBody and BoarHairCards are the wrong way round.
- Deer borrowed the boar's fur in this version. Replaced in 0.44.0.
- Wolves, boars and deer already about when these arrive change into them (`newCoats` in `src/stock.js`).
- **Kept for later: the sea serpent.** The owner's `sea_dragon.glb`: 37 bones, 2,700 corners, one 1024 picture, movements fly, glide, attack (`flySpellPoisonBlast`) and death. Not in the game yet. Names inside it (ArcaneWyrm, BST_Beast, RiderPoint) look like they come from another game, so its licence needs checking first.

## Stags and does, 0.44.0

- The owner's deer (Unity package, "Forest Animals Pack"), ignored by git like the other bought models. Each herd has one stag, the rest are does. They graze, chew, look about, look up when someone comes near, flinch and fall (`live` in `src/actors.js`).
- **Any animal from these packs goes the same way:** `tools/pack_animal.py` makes the model and bakes the chosen movements, `tools/pack_coat.py` the pictures, `packed()` in `src/actors.js` loads them. The speeds it is given are what the tool prints from the pack's `_RM` files.
- A large farm pack is on its way from the owner, to replace cow, sheep and others.

## Cattle, 0.45.0

- From the owner's farm pack: 51 statues with good skins and no bones, ignored by git like the other bought models. `tools/statue_rig.py` gives one a skeleton (joints measured from the side, in `JOINTS`), fits the skin to it, and makes its movements: walking and breathing from the doe, grazing, looking about and chewing worked out. `tools/statue_coat.py` takes out the pictures; `red` turns black patches red-brown.
- `FLOCKS` in `src/actors.js` says which bodies make up a herd. Those marked 1 lie down and stay.

## The whole farm, 0.46.0

- Sheep, lambs, goats, kids, pigs, piglets, donkeys, hens, a rooster, chicks, ducks, geese and rabbits from the same pack. Four-legged ones go through `tools/statue_rig.py`, birds and rabbits through `tools/bird_rig.py` (pecking, glancing, paddling, hopping). `tint=` and `pale=` in `tools/statue_coat.py` make the brown sheep, rust pigs, dark goats and hens, and grey geese.
- `FLOCKS` in `src/actors.js` is the make-up of each flock; `stride` there works out how fast each walk carries its animal, so feet don't slide. `PASTURES` in `src/stock.js` is where they live outside the towns.
- **Not used from the pack:** the two horses (ours is rideable), buffalo and zebu bull (not northern animals), and the walking and grazing poses, since ours walk and graze by themselves. The normal picture of Sheep_3 is damaged in the owner's file.

## Danger by area, 0.47.0

- **`src/danger.js`** is the sums: `LEVELS` gives each of 29 old places a level from 1 (Landing Beach) to 250 (Upper Mine). Land belongs to the nearest one (`areaAt`). At 250 a beast has 90% more health and hits 35% harder; at 1 nothing changed. It depends on where a beast lives, never on who looks, so every page in a shared world agrees. Blows stay under the server's limit of 40.
- **`src/borders.js`** is what the player sees: the tint and levels on the map (Map options, Show danger), a word when stepping onto harder land, and name, level and health of whoever is after you.
- Pay for everyday things now follows the level of the land, from 1 to 1.6 times (it was 1 to 1.5 by region). Raiders and draugr carry up to three times the silver. Nothing is locked, and beasts notice you from no further away than before.
- All six hidden chambers have a guardian now. H3 and H4 are `late` in `BARROWS`, so that groups in saved shared worlds keep their numbers.
- Fenrir and the Eighth keep their own strength. A wounded animal no longer changes health when another player's game takes it over (`part` in `src/mobs.js`). Test: `PART=danger`.

## Weapons with a history, 0.48.0

- **`src/gear.js`** holds the rules: five qualities, levels 1 to 250, marks, odds, and what the forge asks. A slot carries `g: [quality, level, look, marks, name]`, saved as the fourth item of a packed slot. Lists only ever grow, because saves hold letters and numbers out of them.
- **`src/arms.js`** puts a weapon together from `public/models/bought/arms.glb` (88 parts, made by `tools/arms.py` from the owner's kit, with Norse guards and pommels added) and finishes it by quality with `public/arms/*.webp` (drawn by `tools/arms_skin.py`). Without the parts the older tools stand in.
- **`src/armoury.js`** ties it in: finding, forging, Improve weapons at any forge, what others see in your hands (`hold`). New kinds: war axe, iron mace, iron dagger.
- Raiders hold the weapon they drop (about one in three). Draugr 60%. The Eighth leaves Nameless and Fenrir leaves Fetterbreaker the first time. Hidden chests always hold one, old chests three in ten.
- Anything without `g` becomes good quality at its owner's level the moment it is in a pack. Between players quality and level add no harm: the server goes by the kind of weapon only.
- A raid used to strip a stolen stack down to name and number; `share` now keeps the rest.
- Tests: `weapons:` in the folk part, `gear:` in core, `PART=gear` together.
- Still to come from the same plan: armour qualities and places to wear things, taking a weapon apart for its own parts, selling weapons, weapon training.

## Armour and clothes, 0.49.0

- **Places to wear things:** `g.on`, four slots (head, body, cloak, charm), saved as `on`. Only what is there protects; something new goes on by itself when its place is empty. It is lost with the pack. Old saves dress from the pack the first time.
- **`src/gear.js`** now covers armour: the same qualities, levels and marks (Padded, Fur-lined, Quiet, Waxed, Light). `lets()` is how much of a blow comes through. Between players only the kind of armour counts.
- **New: lamellar**, 45% less, at a forge.
- **`src/wardrobe.js`** dresses people in pieces; `tools/wardrobe.py` fits them, `tools/helmets.py` the two helmets, `tools/wardrobe_skin.py` the pictures. The ring mail picture is ours (`public/arms/mail.webp`).
- **The realistic bodies are the base.** Man and woman keep their own trousers, boots and hands, and his mail is his own. The pieces are drawn in close to the body (`draw_in`) and the dyes muted, because straight from the pack they looked puffy and bright beside the rest. Her pictures lie upside down against her mesh in the source file: `flip`.
- Only villagers who were on the simple bodies got new clothes (`NEW` in `src/folk.js`). Those already on the realistic ones keep theirs.
- What you wear is sent in `hold` (`|body:lamellar.3|head:helmet.2`), so others see it.
- The helmet's horns were left off.

## Stone building and furniture, 0.50.0

- **A piece carries its material.** `m: 1` is stone; the kind stays `wall`, `roof` and so on, so snapping, support, shelter and saves work as before. On the server it is the eleventh entry of a piece. `CANSTONE` in `server/proto.js` says which can be stone, `STONE` in `src/data.js` what each costs.
- **Upgrade in place:** Turn wood to stone in the build menu, or lay a stone piece over the same wooden one. `harden` on the server; refused during a raid. Half the timber comes back.
- **`src/masonry.js`** makes the stone: every stone is its own shape and shade, courses of neighbouring walls interlock (`lace`), corners are filled by `corners()` in `src/homely.js`. One draw call a wall.
- **Stone takes 2.5 times the blows** (`tough`). Raiders who chase a player home do not hit stone; they go for a door.
- **Mason's bench** cuts 3 stone into 2 blocks. Also new: stone arch, hearth (rain does not put it out), chimney (stacks, smokes), strong door.
- **Furniture** from the owner's Medieval Big Pack: `tools/props_sort.py` gathers loose parts, `tools/props.py` lightens them, gives them the game's materials and writes `public/models/bought/home.glb`. `src/homely.js` loads it. Crate and barrel hold 12 stacks, strongbox 40.
- Six different things near the bed double a night's rest. The grindstone gives 60 blows of 10% more against beasts and raiders. Cooked food eaten by a lit cauldron lasts half as long again.
- Left for later: corner towers, shutters, balconies, the watchtowers and carts from the same pack.
- Tests: `stone:`, `the mason`, `furniture:` in works; `PART=stone` together.

## The world dressed, 0.51.0

- **`src/dressing.js`** sets down about 570 things after the game has loaded: towers, stakes and stores at the four raider holds; barrels, crates, barrows, pots, timber, carts and scaffolds in the towns; waggons and mangers at old farms; a cart here and there beside the roads; rough jetties on two isles. Nothing is placed by hand: `clearSpot` keeps them off walls, doors, streets, animal pens and villagers' ways (`src/dressed.js`), the same for everybody. They are in a batch of their own (`batch2`), about ten more draws in a town.
- Old `cart` models in the towns are hidden and real ones stand in their place.
- **Each hold has its own colours** on a tall pole (`COLOURS`, `src/banners.js`), gone once it has been cleared. Their towers can be climbed.
- **New to build:** a watchtower with a ladder and a deck at five metres, and a banner in the team's colours (alone: those of your clothes).
- Props come from `tools/props.py`, which writes `world.glb` when the output is called that. The mill keeps its own wheel: it turns and has water on it, which the one in the pack does not.
- If a player's house already stands where something would go, that thing is left out (`yieldTo`).
- Tests: `the coast is dressed`, `a watchtower to climb` in works; `PART=stone` checks that two players get the same coast.
- **Villagers' ways:** `way` in `src/villagers.js` used to look only 9 m around and then walk straight through walls if it found nothing (13 evening ways at King's Seat). It now looks up to 50 m around, and they are all found again once the dressing is down.

## Weapon training and callings, 0.52.0

- **`src/training.js`**: seven kinds (sword, axe, spear, mace, dagger, bow, shield), ten ranks each, kept with the character (`rec.arms`) and earned only by hitting something. Dangerous foes teach more, far weaker ones less, and the same thing for an hour less again (`practise`). Each rank hits 1.5% harder.
- **Ranks 3, 6 and 10 teach something** (`TRAIN`). The move of rank 6 is on **G**, or the second action button on a controller or phone. Shield: strike while blocking. Bow: hold the move while the string is drawn.
- **A thrown spear** never leaves its slot; `held()` is empty while it is out, so it can't be lost or doubled by saving. It comes back by itself after 30 seconds.
- **`stagger`** reaches foes another player's game is running through `mobhit` with `f: 3`.
- **Between players** training rests entirely while a rival is within 40 metres (`rivals`), and the server goes by the kind of weapon only, as before.
- **Callings** (`CALLINGS`): 15 points in a craft, two at most, free to lay down. Taking points back lays them down.
- The developer tab can train every weapon a step, and forget it all.
- Still to come from the plan: selling weapons, reusing parts of weapons, a weekly job, corner towers and shutters, siege engines.
- Test: `training:` in the folk part; `PART=danger` checks a stagger across two players and that training rests near a rival.
- **A pale patch in the sea** off some beaches was the sky showing through: seabed deeper than 20 m was never drawn. It is now, out to 1,100 m (`src/terrain.js`).

## Selling and reusing weapons, 0.53.0

- **`src/dealing.js`**: Egil (Western Town, land up to level 70), Bjorn (Old Harbour, 140) and Kolbein (King's Seat, 250) buy and sell weapons and armour. Their wares follow the day and your level in steps of five, so they are the same for everybody alike and need nothing from the server.
- **`worthOf` in `src/gear.js`** sets the silver: kind, quality, level and wear. Each piece a smith takes in a day brings 7% less, down to a fifth. What they sell costs three times its worth, so nothing bought can be sold on at a gain; the traders' sword, mail, helmet and shield were checked against the best haggler too.
- **Shapes**: taking a weapon or shield apart teaches the letters of its look (`rec.parts`, kept with the character). `reshapeGear` puts known ones on another. Old weapons with an `r` look (Fetterbreaker) keep theirs.
- **Marks** move between pieces of the same kind with `moveMark`, which uses up the first. Masterly work holds two, heirlooms three.
- The scales show what weapons would fetch, and the smiths are on the map with the traders.
- Still to come from the plan: a weekly job, corner towers and shutters, siege engines.
- Test: `dealing:` in the folk part.

## Shutters and corner towers, 0.54.0

- **Windows are openings** now: arrows and sight go through them, nobody walks through. **`shutter`** hangs in one, wooden or stone, and opens like a door (`OPENS` on the server). Its two leaves are separate meshes (`mesh` in `src/homely.js`).
- **`turret`**, the corner tower (`src/masonry.js`): round, 4.1 m across, 5.2 m to the deck. Always stone, so raiders can't break it; another team can, in a raid (`TOUGH` 3200).
- It goes on an outer corner of a foundation, on the end of a fence, yard wall or stockade, or alone. Fences start from seven sides of it. `towerWhy` in `src/build.js` says why it can't stand somewhere.
- `PIECES[k].floors` is a list of floors a piece brings, and a solid may have a seventh number, its own turn.
- The dark gap above the beam of stone windows is closed.
- Tests: `shutters:` and `corner tower:` in the works part, and `PART=stone` with two players.
