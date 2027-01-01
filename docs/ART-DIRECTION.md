# Look: where the game stands against the owner's visual direction

The owner's *Visual Direction and Landmark Register* (version 1, December 30 2026) and its eight concept boards set the look. This file tracks it. "Laid out" means built after the board and checked in the game's own light by its maker; **acceptance is the owner's**.

Where the document and the owner's later wishes differ, the wishes win: friendly people stay in the settlements, though the document assumes none.

## One building language (`src/architecture.js`)

Weathered grey boards with tarred feet, fieldstone footings, lashed timber, sod or shingle roofs, faded rust-red and cream cloth. The player's building pieces and every settlement use the same helpers.

## The 24 places

| Place | State | Still differs from the board |
|---|---|---|
| SB01 Landing Beach | Laid out | |
| SB02 Fishing Hamlet | Laid out; cottages can be entered, with a lit hearth | Hauling logs, tar pot and planks beside the boat |
| SB03 Old Harbour | **Done** | Paved market lanes and squares, a slip with a working capstan, shelves and scales in the hall, the strand in use |
| SB04 Coastal Marker, CF03 Branch Lookout | Laid out | Marker stands beside a lookout platform at both |
| CF01 Waterfall Landing | Laid out | The river valley below the falls was cut down into an inlet a longship can enter |
| CF02 Ruined Ferry Dock | Laid out | Pier is whole, not broken |
| CF04 Cliff Storehouse | Laid out | Hoist doesn't overhang the water |
| WL01 Abandoned Farm | Laid out | |
| WL04 Farmstead Hall | Laid out | Close-up sheet: shingled open shed, supply corner, second door, and the occupied and cleared yards |
| WL02 Hunting Meadow | Laid out | |
| WL03 Mill Ruin | Laid out | The river is wider and calmer than the board's stream |
| EF01 Lake Camp | Laid out | |
| EF02 Resin Grove, EF04 Woodland Hideout | Laid out | |
| EF03 Burial Clearing | Laid out | |
| NH01 Lower Ore Cut, NH04 Upper Mine | Laid out | Boulders round the portal, not a cut face |
| NH03 Ridge Watch | Laid out | |
| NH02 Mountain Shelter | Part | Close-up sheet: sod roof over a weighted shingle edge, fireplace that lights, bed, chest and shelf, rocks round it |
| OI01 Quarry Island | Laid out | Quarried face is one short wall |
| OI02 Watchtower Island, OI03 Ruined Stronghold, OI04 Outer Anchorage | Laid out | |

## Other families

| Family | State |
|---|---|
| Building kit, shore kit, both vessels | Done to the boards. Longship has berth, fire box, cargo; sleeping and cooking aboard work |
| Tools and weapons sheet | Done, club and iron pickaxe and spear included. Wear and mending work |
| Workbench, cooking hearth, chest, bed, torch | Done |
| Forge, kiln, tanning frame, carpenter's bench, loom | **Working** |
| Villagers | Thirteen, beside the seven named people: they work, walk, sit, talk, and go in at night |
| Build and crafting menus | In sections, each piece with a picture; item wheel on **Q** |
| Drying rack, garden | Scenery only |
| Trees, grass, rock, footpaths | Reworked towards the boards |
| Boar, damage states of boats | **Done**: a boar shaped from the library pig, with tusks and bristles; scarred and low-lying hulls |

## Cost of the new look

Triangles drawn, before and after the change, before the last trim of the spruces: harbour 1.14 to 1.35 million, hamlet 1.05 to 1.20, deep forest 1.48 to 2.27. Not measured on players' computers.

## Boards received later, in the order they will be worked

| Board | Used so far | Still to do |
|---|---|---|
| Resources and processed materials | **All of it**: hardwood from oaks, resin from pines and the grove, planks, cloth, sailcloth, bandages, hide, leather, charcoal, ingots, nails | Mined-out rock that stays visible (stumps do) |
| Structural building kit | Red paint marks, door braces, rail fence, planked gate | Shingled sloped roof next to the sod ridge, open doorway frame |
| Player clothing | Leather set and fur cloak as items; cold on high ground, at night and in heavy rain | Both seen on the body and arms |
| Raider family | **Done**: axe and bow raiders with sash, leg wraps, quiver and split shield; guarded approach, block, bow drawn, low alert crouch. At the stronghold, hideout and cliff storehouse | Occupied and cleared dressing of their camps |
| WL04, SB02, SB03, NH02 close-ups | Quay, broken jetty, chimneys, bent pine | See the table above |
| Shore construction kit | Mooring posts, braced piles, **docks players can build and moor at** | Shipyard frame that building a longship needs |
| Regional foliage | **Done**: pines with open crowns, white birches, plumed reeds, clover, bellflowers, juniper, shore grass, moss | |
| Terrain and surfaces | **Done**: pebble shores, seaweed line, wet dark rock, moss cushions, patchy snow, stone steps on steep paths | |
| Reusable ruin language | **Done**: breached wall, heap, fallen roof, lean-to with patched cloth, half-fallen upper floor | Damaged doors |
| Weather and visibility | **Done**: wet wood, stone and ground, puddles, flags on the wind, stronger surf | |

## Third set of boards: places seen close, inside and from every side

| Board | In the game already | Still to look after |
|---|---|---|
| OI02 Watchtower Island | Round tower with a chamber, chest, half-fallen floor, banner; stone steps up; ruined hall frame | View framed back to the jetty |
| OI03 Ruined Stronghold | Roofed gatehouse, breached walls with a second way in, raider lean-to, fallen roof, hall, tents, store | Steps to the lookout, shelves and rug in the store, camp that looks different once cleared |
| EF04 Woodland Hideout | Hut you can enter, three tents, lean-to with patched cloth, tanning frames, palisade | Hidden winding entry |
| CF04 Cliff Storehouse | Storehouse with a floor you can walk on, hoist, awning | Stone terrace over the drop, cargo platform with rail and hoist beyond the edge, back door, sacks, chests and shelves inside, painted mark on the rock |
| WL03 Mill Ruin | Mill, wheel in the water, bridge, saw shed | Water falling from the channel on to the wheel, stone-lined race, carpentry shelter with bench, saw and plank stacks |
| EF03 Burial Clearing | Ship of stones, two mounds, path | Mounds inside the ship, low kerb stones between the uprights, record stone at the entrance with plain cut marks, path all the way round |
| NH04 Upper Mine | **Done**: a tunnel you can walk into, braced, with rails, lamps and an ore chamber with three seams | Snow patches, a railing at the edge |
| Forest Rock Refuge (CV01) | **Done**, west of the Resin Grove: bedroll, cold hearth under a crack of light, hides, chest | |
| Fjord Sea Cave (CV02) | **Done**, on the west side of the inner fjord: row in, moor, landing planks, chest | An inner pool |

Caves: the land is a height map and can't have a hollow, so each is cut as a trench, lined with rock, and the old hillside laid back over it (`src/caves.js`).

## Fourth set of boards: boats, screens, home objects and records

Status is kept up to date as each lands.

| Board | Now | Still to do |
|---|---|---|
| Small coastal boat, player interactions | **Done**: boat panel, wind, hull states, mooring, mending ashore, ship menu (B) | The hand on the steering oar |
| Longship, expedition deck | **Done**: sleep in the berth when moored, cook at the fire box, cargo, mending with planks, resin and nails | A boarding plank |
| Inventory and production | **Done**: item detail, wear and mending, transfer, recipes; items shown as pictures of real models | A shop queue of several jobs |
| Exploration and construction | **Done** | |
| Journal and discovery | **Done**, with the departure preparation | |
| Menus, saves and accessibility | **Done**: main menu, new game, settings in tabs, pause | Pictures on the save cards, showing controller signs on request |
| Home fixtures and survival objects | **Done**: flat chest, hanging pot, resin torch, bandage | The bandage seen on the arm |
| Six regional records | **Done**: a different object in each region | |

## Fifth set of boards: the three cities

| City | In the game | State |
|---|---|---|
| King's Seat (KS01) | Headland in the central fjord: twin gate towers, palisade with wall towers, town, court on the upper terrace, king's hall with the king on his dais, landing with the royal longship | **Done**, with the carved panel over the hall door and the stone walls under the court |
| Old Harbour (SB03) | Round cove with a timber wharf, five piers and moored ships, boathouses on the shore, a winding market street up to the trading hall, shipyard with crane | **Done** |
| Western Town (WT01) | Assembly green with hall, well, bell and notice board; smithy, barns, pens with sheep and cattle, ploughed fields | **Done**, with orchards. No stream: the land there has no water to feed one |
