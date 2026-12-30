# Playing together

Early test, 0.6.0. **Title screen, Play together**: join a world, start a private one, or type a code. **T** opens teams and invites. **X** points something out to your team.

## What is shared

| Shared through the server | Each player's own, for now |
|---|---|
| Players, team, name, look | Pack, health, hunger, goals, journal |
| Buildings, doors, fires, nets | Wolves and deer |
| Trees, stones, plants, ore | Talking, trading and favours |
| Chests, sacks, boats and cargo | Old chests at sites, the damaged boat |
| Time of day, weather, waves | |

What a team builds is theirs: others can't open, take apart or bar it. Players can't hurt each other.

## Limits

64 players, 12 in a team. 330 building pieces, 20 chests and 14 boats for a team; 2,600 pieces in a world. A world stays a day after the last player leaves, then it is gone.

## Checked

| Check | Result |
|---|---|
| `npm test`: the server's rules | Teams, one winner for each tree, chests one at a time, boats, leaving, nonsense input |
| `tests/together.cjs`: three real browsers through Patch's test servers | Join by code, see each other, build, share a chest, one steers while two ride 59 m, helm handed over, coming back |
| 64 test players in one spot on Patch's test servers | All joined in 8 s, eight teams of 8, 10 updates a second each, 154 ms worst gap, no errors |
| Server work with 64 players and a full world | 15 ms of the 500 ms allowed each second |

**Not checked:** real people on real home connections, and how smoothly a computer draws dozens of players at once.

## Next

1. Wolves and deer shared by everyone near them.
2. Trading and favours that work for a team.
3. Whether teams can raid each other: the owner's decision.
4. Worlds that last longer than a day.
