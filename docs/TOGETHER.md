# Playing together

Early test, 0.49.0. **Title screen, Play together**: your worlds, every open world with who is inside, a button to start one, and a box for a code. **T** opens teams and invites. **X** points something out to your team.

## What is shared

| Shared through the server | Each player's own, for now |
|---|---|
| Players, team, name, look | Pack, health, hunger, goals, journal |
| Buildings, doors, fires, nets | Wolves, deer, raiders and villagers |
| Trees, stones, plants, ore | Talking, trading and favours |
| Chests, sacks, boats and cargo, workshops | Old chests at sites, the damaged boat |
| Time of day, weather, waves | |

What a team builds is theirs: others can't open, take apart or bar it, except in a raid.

## Teams

A team is its people, not whoever is online (`server/teams.js`). Everybody starts with a team of their own and is never put in another. To be in one you ask, and its leader answers; while the leader is away, the others may. The leader can remove people, hand the lead on, or stop requests. A team keeps its home and its place while all of it sleeps. Somebody alone in a team takes what they built along when another team takes them in. Nobody builds within 12 m of another team's work, sets another team's bed as home, or wakes up inside another team's home.

## Fighting and raids

Teams can fight anywhere but common ground, if their levels are close enough.

**Who can fight.** The lower of two players must have at least half the other's level, or be within 50 levels. Level 10 meets 1 to 60, 50 meets 1 to 100, 500 meets 250 to 1,000. It always holds both ways (`fair` in `server/proto.js`). A name in grey is somebody you can't fight. A raid goes by the strongest player here in each team; nobody too far off can join a raiding or raided team, break its walls or mend them. Small advantages between players who can fight stay: better-fitting armour, cheaper blocks and dodges, longer breath.

**Where levels are kept.** Each page tells the server its level, and the server keeps the highest it ever heard (`lv.<player>` in the game's shared data, from level 25), so nobody can come back as a beginner. Somebody who alters their own page can still lie the first time they are ever seen.

**Joining.** The list shows every open world, whatever the levels inside. "Find me a world" takes the fullest one near your level, then any with people, then one that is resting, and only then makes a new one. A private world is off the list; its code still works.
 To break into a home, a team declares a raid from the team screen (**T**).

| Step | |
|---|---|
| Declare | Both teams need a home, the defenders at least 20 minutes old. Somebody must be there to defend, and raiders may be at most twice as many, plus one |
| Warning | 3 minutes |
| Raid | 20 minutes. Axes break walls fastest; foundations and beds never break. Defenders mend with wood (**R**) |
| Loot | Half of each stack in a broken chest spills out. The rest stays the owners' |
| After | Defenders put everything back for free. Two hours of peace for them, 20 minutes' rest for the raiders |

## Limits

64 players, 12 in a team. 330 building pieces, 20 chests and 14 boats for a team; 2,600 pieces in a world. A world has no end: it stays until its maker removes it. A player can make five.

## Worlds that last

A Patch room closes soon after it empties, and a new version of the game cannot enter an old room. So a room is only a doorway. `server/worlds.js` keeps the world itself in the game's shared data, under a code that never changes: saved every 30 seconds and when the last player leaves, in two copies that take turns. One room holds a world at a time; a second is sent to the first, and takes over only after 80 seconds of silence. Time stands still while a world is empty. Each player's pack and place are kept in their browser and, signed in, with their Patch account (`src/lobby.js`).

## Checked

| Check | Result |
|---|---|
| `npm test`: the server's rules | Teams, one winner for each tree, chests one at a time, boats, leaving, nonsense input, levels and fair fights |
| `tests/together.cjs`: three real browsers through Patch's test servers | Join by code, see each other, build, share a chest, one steers while two ride 59 m, helm handed over, coming back |
| Raid between two real browsers on Patch's test servers, with short waiting times | Sword 32 damage, 5 through a shield; arrow hits; wall broken in 13 s; raid ends; wall rebuilt |
| 64 test players in one spot on Patch's test servers | All joined in 8 s, eight teams of 8, 10 updates a second each, 154 ms worst gap, no errors |
| Server work with 64 players and a full world | 15 ms of the 500 ms allowed each second |

**Not checked:** real people on real home connections, and how smoothly a computer draws dozens of players at once.

## Next

2. Trading and favours that work for a team.
