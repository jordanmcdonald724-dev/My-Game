# Version 2 brief, checked against the game

Checked at version 0.13.0. **Done** means built and passing automated play tests; the owner has not signed anything off yet. **Part** means it works but falls short of the brief. **Not started** means nothing exists.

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
| 5 Start, teaching, journal | Part | Start, guaranteed supplies, knife, damaged boat, goals checked against the world, journal in seven sections, help, map with towns and your own markers | Discovered recipes in the journal |
| 6 Movement and safety | Part | Walk, sprint, crouch, jump, ladders, swimming that tires and then drowns you, eight quick slots, item wheel, aim and block, death sack, stuck recovery, reboarding | Dodge |
| 7 Survival, time, weather | Done | Health, hunger, stamina, 48-minute day, shelter check, sleep that needs shelter and quiet, rest and well-fed bonuses, cold and wet, fires that warm, storms, fog, rain that puts out open fires |  |
| 8 Resources | Done | Every material in the brief; 24 slots; regrowth rules; stumps stay. A test proves every item can be reached from an empty pack |  |
| 9 Workstations | Done | Campfire, workbench, carpenter's bench, loom, tanning frame, kiln, forge; timed loads; unlocked by using or finding one | |
| 10 Equipment and food | Done | All tools and weapons with wear and mending, shield, leather set, cloak, torch, bandages, food | |
| 11 Construction | Done | All structural and home pieces, stations, docks and nets; support rule; 75% refund; keep-clear zones; structures that can be broken and mended in raids |  |
| 12 Combat | Part | Wolves and both raiders with patrol, warning, chase and leash; block, bow, armour, camps; where a blow came from | Boar, dodge |
| 13 Vessels, wind, water | Done | Both boats: rowing, sail, wind, steering, mooring, 12 and 48 slot cargo that slows them, grounding, hull condition |  |
| 14 Vessel building and damage | Part | Repairing the hamlet boat, full material costs for both boats, hull damage and mending, berth and galley on the longship | Shipyard frame that shows the build |
| 15 Progression and completion | Done | Six records, longship at Old Harbour, stores, departure and summary; play goes on afterwards |  |
| 16 Interface and access | Part | All screens, rebinding, text size, view settings, controller, touch, four sound sliders, three difficulties, named worlds, hold or toggle, separate shake control, easy fishing, direction of damage | Pictures on save cards |
| 17 Architecture | Done | Data-driven items, recipes, pieces, boats, sites, towns and people; one module for each system |  |
| 18 Saving | Done | Versioned, checked, one backup, tested migration from every earlier version, damaged saves kept, safe placement, three worlds, five rotating autosaves, removing a world, workshop queues |  |
| 19 Performance and art | Part | Logic timings, triangle and draw counts, asset credits, a long-session test for leaks, a lighter mode that switches itself on | **Frame rate on real computers.** The game reports it privately to the owner's Patch numbers from 0.13.0 |
| 21 Acceptance walkthrough | Part | Each stage is played by the automatic tests, including the departure | One person playing it from beach to departure |

## What is left of the brief

1. Boar, and a dodge for the player.
2. A shipyard frame that shows the longship growing.
3. Recipes in the journal, pictures on save cards.
4. Frame rate on real computers, and one person's playthrough from beach to departure.

## Beyond the brief

The owner has asked for these on top of version 2: people with dialogue and tasks (seven in 0.5.0), markets and silver (0.5.0), nets (0.5.0), and realistic rather than low-poly art. What the brief lacks for a game with a large audience is in [ROADMAP.md](ROADMAP.md).
