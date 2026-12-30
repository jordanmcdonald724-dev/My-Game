# Version 2 brief, checked against the game

Checked at version 0.3.0. **Done** means built and passing automated play tests; no person has accepted anything yet. **Part** means it works but falls short of the brief. **Not started** means nothing exists.

## The short version

- **The map needs no change.** The image in version 2 is the same one the terrain was traced from.
- **What exists mostly survives.** Saves, item handling, building, boats and sites already work the way the brief asks: stable ids, one shared inventory, one boat class for both vessels.
- **The scope is much larger.** Version 1 asked for a prototype. Version 2 asks for the complete game, and puts back things version 1 told us to leave out: weather exposure, wind, hull damage, blocking and dodging, the bow, fishing, raiders and a completion goal.
- **One conflict needs the owner.** Version 2 fixes Unreal and a Windows build. This is a browser game.

## Section by section

| Brief section | Status | What's there | What's missing |
|---|---|---|---|
| 1 Product identity | Part | Single-player, first-person on foot and at sea, 3.1 miles a side, handmade map | **Unreal and Windows**: this is a browser game |
| 2 Gameplay loop | Part | Arrival, homestead, coastal travel and longship stages | Skilled craft, iron equipment and regional mastery stages |
| 3 World geography | Done | Coast, fjord, bay, highlands, lake and islands; a longship fits every channel; docks; edge of the world turns you back | Owner's approval of the two widened channels |
| 4 Sites | Part | All 24 placed with approach, identity, finite reward and journal entry; six records | Raiders at the guarded sites; sites that teach carpentry and leatherwork don't unlock anything yet |
| 5 Start, teaching, journal | Part | Start, guaranteed supplies, knife, damaged boat, goals checked against the world, journal, help, map with your own markers | Discovered recipes in the journal |
| 6 Movement and safety | Part | Walk, sprint, jump, swim, eight quick slots, death sack, stuck recovery, reboarding | Crouch, aim, block, dodge; swimming costs no stamina; no drowning |
| 7 Survival, time, weather | Part | Health, hunger, stamina, 48-minute day, sleep, rain and storms as looks | Cold, wetness, shelter check, fires going out in rain, fog state, rest bonus |
| 8 Resources | Part | Wood, stone, fibre, rope, berries, meat, iron ore; 24 slots; regrowth rules; animals return after three days | Hardwood, planks, resin, hide, leather, mushrooms, fish, charcoal, ingots, nails, cloth, sailcloth, bandages |
| 9 Workstations | Part | Campfire with fuel, workbench | Carpenter bench, tanning rack, kiln, forge, sailmaker; queues and unlocks |
| 10 Equipment and food | Part | Stone knife, axe and pickaxe, spear, iron axe, roast meat | Club, shield, bow, arrows, iron pickaxe, spear and sword, clothing, cloak, rod, stew; item condition and repair |
| 11 Construction | Part | Foundation, floor, wall, doorway, window, roof, gable, stairs, door, bed, chest, fire; support rule; 75% refund | Half wall, ridge roof, ladder, post, beam, fence, gate, torch, shore pieces; structure damage and repair; keep-clear zones round sites |
| 12 Combat | Part | One-hit-per-swing melee; wolf with patrol, warning, chase, leash; deer that flee | Boar, both raiders, block, dodge, bow, armour, camps |
| 13 Vessels, wind, water | Part | Both boats: rowing, sail, steering, 12 and 48 slot cargo, grounding | Wind, mooring, cargo slowing the boat, hull condition |
| 14 Vessel building and damage | Part | Repairing the hamlet boat for 16 wood and 4 rope; building both boats | Shipyard frame, full material costs, hull damage and recovery, berth and galley on the longship |
| 15 Progression and completion | Part | Six records tracked | Old Harbour mooring, supply manifest, completion summary |
| 16 Interface and access | Part | All main screens, rebinding, text size, view settings, controller, two sound sliders | World slots, difficulty, effects and ambience sliders, separate shake control, hold or toggle, credits of days survived |
| 17 Architecture | Part | Data-driven items, recipes, pieces, boats and sites; shared transactions | Station queues and world state as separate modules: `src/game.js` is too large and should be split before the next systems |
| 18 Saving | Part | Versioned, checked, one backup, tested migration from 0.1 and 0.2, damaged saves kept, safe placement | Three worlds, five rotating autosaves, removing a world |
| 19 Performance and art | Part | Logic timings, triangle and draw counts, asset credits | **Frame rate on a real computer** |
| 21 Acceptance walkthrough | Not started | | Needs the systems above |

## Order of work

The brief's own order, with what each stage still needs:

1. **P1 Survival and home:** split `game.js`; crouch; shelter check; the missing building pieces; world slots; stew and mushrooms.
2. **P2 Travel:** wind, mooring, cargo handling, swimming stamina.
3. **P3 Progression and threats:** stations with queues, materials, equipment condition, fishing, bow, shield, boar, raiders.
4. **P4 Full world and longship:** cold and wetness, weather states, shipyard, hull damage, longship berth and galley. *The sites and records from this stage are already in.*
5. **P5 Completion:** harbour, manifest, summary, difficulty, sound sliders.
6. **P6 Release checks:** frame rate, the full walkthrough, packaging.
