# Decision log

| Decision | Why | Can it change? |
|---|---|---|
| **Browser game (three.js 0.186.1, Vite 8) instead of an Unreal Windows build.** The brief fixes Unreal. The owner also asked for the game to be built and published with Patch, which only takes browser games. | Both can't be true at once, and publishing on Patch was the direct instruction. **Needs the owner's confirmation.** | The map data, tuning, rules and tests carry over to another engine. The rendering would be rebuilt. |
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
