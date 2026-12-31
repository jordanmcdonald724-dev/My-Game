# Version 2 brief, checked against the game

Checked line by line against the brief at version 0.14.0. **Done** means built and passing automated play tests; the owner has not signed anything off yet. **Part** means it works but falls short of the brief. **Not started** means nothing exists.

## The short version

- **The map needs no change.** The image in version 2 is the same one the terrain was traced from.
- **What exists mostly survives.** Saves, item handling, building, boats and sites already work the way the brief asks: stable ids, one shared inventory, one boat class for both vessels.
- **The scope is much larger.** Version 1 asked for a prototype. Version 2 asks for the complete game, and puts back things version 1 told us to leave out: weather exposure, wind, hull damage, blocking and dodging, the bow, fishing, raiders and a completion goal.
- **Engine: settled.** Version 2 says Unreal and Windows. The owner chose to stay with the browser game.

## Section by section

| Brief section | Status | What's there | What's missing |
|---|---|---|---|
| 1 Product identity | Done | Single-player, first-person on foot and at sea, 3.1 miles a side, handmade map; a browser game by the owner's choice | A Windows download, if wanted for selling |
| 2 Gameplay loop | Done | Arrival, homestead, coastal travel, workshops and iron, the six regions, longship and departure |  |
| 3 World geography | Done | Coast, fjord, bay, highlands, lake and islands; a longship fits every channel; docks; edge of the world turns you back | Owner's approval of the two widened channels |
| 4 Sites | Part | All 24 placed with approach, identity, finite reward and journal entry; six records | Dressing of occupied and cleared camps |
| 5 Start, teaching, journal | Done | Start, guaranteed supplies, knife, damaged boat, goals checked against the world, journal in eight sections with recipes and what unlocks them, help, map with towns and your own markers |  |
| 6 Movement and safety | Done | Walk, sprint, crouch, jump, dodge, ladders, swimming that tires (faster in cold water and at night) and then drowns you, eight quick slots, item wheel, aim and block, death sack, stuck recovery, reboarding |  |
| 7 Survival, time, weather | Done | Health, hunger, stamina, 48-minute day, shelter check, sleep that needs shelter and quiet, rest and well-fed bonuses, cold and wet, fires that warm, storms, fog, rain that puts out open fires |  |
| 8 Resources | Done | Every material in the brief; 24 slots; regrowth rules; stumps stay. A test proves every item can be reached from an empty pack |  |
| 9 Workstations | Done | Campfire, workbench, carpenter's bench, loom, tanning frame, kiln, forge; timed loads; unlocked by using or finding one | |
| 10 Equipment and food | Done | All tools and weapons with wear and mending, shield, leather set, cloak, torch, bandages, food | |
| 11 Construction | Done | All structural and home pieces, stations, and the shore pieces: dock, mooring post, shipyard; support rule; 75% refund; keep-clear zones; raiders break what stands between them and you, and pieces can be mended |  |
| 12 Combat | Done | Deer, boar, wolf and both raiders; dodge, block, bow, armour that wears, camps; where a blow came from |  |
| 13 Vessels, wind, water | Done | Both boats: rowing, sail, wind, steering, mooring, 12 and 48 slot cargo that slows them, grounding, hull condition |  |
| 14 Vessel building and damage | Done | Repairing the hamlet boat; shipyard where the hull rises in stages and is launched when ready; hull damage and mending, an emergency patch at sea, a holed ship hauled to her last mooring with her cargo; berth and galley on the longship |  |
| 15 Progression and completion | Done | Six records, the harbour mooring to mend, longship at Old Harbour, stores, departure and a summary; play goes on afterwards |  |
| 16 Interface and access | Done | All screens, rebinding, text size, view settings, controller, touch, four sound sliders, three difficulties, named worlds with a picture, hold or toggle, separate shake control, easy fishing, direction of damage, weather by name on the map |  |
| 17 Architecture | Done | Data-driven items, recipes, pieces, boats, sites, towns and people; one module for each system |  |
| 18 Saving | Done | Versioned, checked, one backup, tested migration from every earlier version, damaged saves kept, safe placement, three worlds, five rotating autosaves, removing a world, workshop queues |  |
| 19 Performance and art | Part | Logic timings, triangle and draw counts, asset credits, a long-session test for leaks, a lighter mode that switches itself on | **Frame rate on real computers.** The game reports it privately to the owner's Patch numbers from 0.13.0 |
| 21 Acceptance walkthrough | Part | `node tests/play.cjs story` plays the brief's complete walkthrough in one world, from the beach to the departure, and reloads it afterwards | One person playing it |

## What is left of the brief

Nothing is left to build. Two things only people can do:

1. Measure the frame rate on real computers. The game reports it privately to the owner's Patch numbers.
2. Play the walkthrough from beach to departure, and say whether it is any good.

## Where the game differs from the brief on purpose

| The brief | The game | Why |
|---|---|---|
| Unreal, Windows, offline, no friendly settlements or dialogue | Browser, with optional multiplayer, towns and people | The owner's later decisions |
| A worn-out tool cannot be used | It works at a third of its strength | Nobody is stranded far from home without an axe |
| Stations unlock from inspected records | They unlock from records, and also from using the old workshops at Old Harbour | A new player finds a way on without searching |
| Longship: 100 planks, 40 hardwood, 30 rope, 24 sailcloth, 80 nails | 80, 24, 16, 8 and 60 | Tuned down: the brief allows it |
| Loose wood and stone return after three days | Pickups return after one | The owner asked for more of them |
| Raiders can damage what you built | In worlds played alone. Together, only raids between teams break things | One set of rules for breaking things in shared worlds |

## Beyond the brief

The owner has asked for these on top of version 2: people with dialogue and tasks (seven in 0.5.0), markets and silver (0.5.0), nets (0.5.0), and realistic rather than low-poly art. What the brief lacks for a game with a large audience is in [ROADMAP.md](ROADMAP.md).
