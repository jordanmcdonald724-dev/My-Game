# Version 2 brief, checked against the game

Checked at version 0.5.0. **Done** means built and passing automated play tests; no person has accepted anything yet. **Part** means it works but falls short of the brief. **Not started** means nothing exists.

## The short version

- **The map needs no change.** The image in version 2 is the same one the terrain was traced from.
- **What exists mostly survives.** Saves, item handling, building, boats and sites already work the way the brief asks: stable ids, one shared inventory, one boat class for both vessels.
- **The scope is much larger.** Version 1 asked for a prototype. Version 2 asks for the complete game, and puts back things version 1 told us to leave out: weather exposure, wind, hull damage, blocking and dodging, the bow, fishing, raiders and a completion goal.
- **Engine: settled.** Version 2 says Unreal and Windows. The owner chose to stay with the browser game.

## Section by section

| Brief section | Status | What's there | What's missing |
|---|---|---|---|
| 1 Product identity | Done | Single-player, first-person on foot and at sea, 3.1 miles a side, handmade map; a browser game by the owner's choice | A Windows download, if wanted for selling |
| 2 Gameplay loop | Part | Arrival, homestead, coastal travel and longship stages | Skilled craft, iron equipment and regional mastery stages |
| 3 World geography | Done | Coast, fjord, bay, highlands, lake and islands; a longship fits every channel; docks; edge of the world turns you back | Owner's approval of the two widened channels |
| 4 Sites | Part | All 24 placed with approach, identity, finite reward and journal entry; six records | Raiders at the guarded sites; sites that teach carpentry and leatherwork don't unlock anything yet |
| 5 Start, teaching, journal | Part | Start, guaranteed supplies, knife, damaged boat, goals checked against the world, journal, help, map with your own markers | Discovered recipes in the journal |
| 6 Movement and safety | Part | Walk, sprint, crouch, jump, ladders, swimming that tires and then drowns you, eight quick slots, death sack, stuck recovery, reboarding | Aim, block, dodge |
| 7 Survival, time, weather | Part | Health, hunger, stamina, 48-minute day, shelter check, sleep that needs shelter and quiet, rest bonus, rain that puts out open fires | Cold, wetness, warmth from fires, named weather states |
| 8 Resources | Part | Wood, stone, fibre, rope, berries, mushrooms, meat, six fish, silver, iron ore; 24 slots; regrowth rules; animals return after three days | Hardwood, planks, resin, hide, leather, charcoal, ingots, nails, cloth, sailcloth, bandages |
| 9 Workstations | Part | Campfire with fuel and a cooking panel, workbench | Carpenter bench, tanning rack, kiln, forge, sailmaker; queues and unlocks |
| 10 Equipment and food | Part | Two fishing rods, six fish, set nets, stone knife, axe and pickaxe, spear, iron axe, roast meat, stew | Club, shield, bow, arrows, iron pickaxe, spear and sword, clothing, cloak; item condition and repair |
| 11 Construction | Part | All 18 structural and home pieces, plus a gable; support rule; 75% refund; keep-clear zones round sites | Four shore pieces, the new stations, structure damage and repair |
| 12 Combat | Part | One-hit-per-swing melee; wolf with patrol, warning, chase, leash; deer that flee | Boar, both raiders, block, dodge, bow, armour, camps |
| 13 Vessels, wind, water | Part | Both boats: rowing, sail, steering, 12 and 48 slot cargo, grounding | Wind, mooring, cargo slowing the boat, hull condition |
| 14 Vessel building and damage | Part | Repairing the hamlet boat for 16 wood and 4 rope; building both boats | Shipyard frame, full material costs, hull damage and recovery, berth and galley on the longship |
| 15 Progression and completion | Part | Six records tracked | Old Harbour mooring, supply manifest, completion summary |
| 16 Interface and access | Part | All main screens, rebinding, text size, view settings, controller, four sound sliders, three difficulties, named worlds, hold or toggle, separate shake control | Direction of damage, simplified fishing |
| 17 Architecture | Part | Data-driven items, recipes, pieces, boats and sites; shared transactions | Station queues and world state as separate modules. Building, places and saving were split out of `src/game.js` in 0.4.0 |
| 18 Saving | Done | Versioned, checked, one backup, tested migration from every earlier version, damaged saves kept, safe placement, three worlds, five rotating autosaves, removing a world | Station queues, once they exist |
| 19 Performance and art | Part | Logic timings, triangle and draw counts, asset credits | **Frame rate on a real computer** |
| 21 Acceptance walkthrough | Not started | | Needs the systems above |

## Order of work

The brief's own order, with what each stage still needs:

1. **P1 Survival and home:** built in 0.4.0.
2. **P2 Travel:** wind, mooring, cargo handling, swimming stamina.
3. **P3 Progression and threats:** stations with queues, materials, equipment condition, fishing, bow, shield, boar, raiders.
4. **P4 Full world and longship:** cold and wetness, weather states, shipyard, hull damage, longship berth and galley. *The sites and records from this stage are already in.*
5. **P5 Completion:** harbour, manifest, summary, difficulty, sound sliders.
6. **P6 Release checks:** frame rate, the full walkthrough, packaging.

## Beyond the brief

The owner has asked for these on top of version 2: people with dialogue and tasks (seven in 0.5.0), markets and silver (0.5.0), nets (0.5.0), and realistic rather than low-poly art. What the brief lacks for a game with a large audience is in [ROADMAP.md](ROADMAP.md).
