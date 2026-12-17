---
description: "Every link: the GAME.md bookmarks (where to find them, by problem), the fal technical references, plus engine docs for Epic/UEFN/Verse, Unreal, Roblox, Godot and Unity, and classic game-feel, design and playtesting sources."
metadata:
  label: References
  default_enabled: false
---

# References

## From GAME.md (all kept)

Every original link, with what to look for, is in `game_md`. Load the section that matches the problem:

- `skill_read_subskill("game-dev", "game_md", section="The bookmarks, sorted by what broke")`, with groups: Start with the fal builders · When scale, camera or architecture feels wrong · When the world only works in a still · When prompting or handoff is the bottleneck · Sixteen more demonstrations, traced to their creators · Direct technical references.
- fal endpoints, prices and request bodies: section `When a fal request is worth making`.
- Ferry motion test (Kevin Ngo): section `Turn good references into useful fixes`.
- Two takes (Ricker): section `Verify the build, leave it recoverable`.

Some X links need a login. Prices were checked on December 15, 2026, so get a new quote before using them.

## Epic: UEFN, Verse, Unreal

- UEFN documentation: https://dev.epicgames.com/documentation/en-us/uefn
- Verse language reference: https://dev.epicgames.com/documentation/en-us/uefn/verse-language-reference
- Fortnite Creative devices: https://dev.epicgames.com/documentation/en-us/fortnite-creative
- Unreal Engine documentation: https://dev.epicgames.com/documentation/en-us/unreal-engine
- IK Retargeter for bipeds (from GAME.md): https://dev.epicgames.com/documentation/unreal-engine/retargeting-bipeds-with-ik-rig-in-unreal-engine?lang=en-US
- Search those docs for these topics: "Memory Management" (UEFN memory calculator), "Unreal Insights", "Enhanced Input", "Timelines", "Packaging Projects".
- API lookups inside Ducky: `search_verse_digest`, `get_verse_api` (the island's own digests are the truth).

## Roblox

- Creator documentation: https://create.roblox.com/docs
- Luau language: https://luau.org
- Topics to search in the docs: TweenService, ProximityPrompt, CFrame, Remote events and callbacks, MicroProfiler, Developer Console, Open Cloud, DataStores.
- Inside Ducky: the `roblox` pack (`core`, `playtest`, `luau`, `remotes`, `studio_mcp`, `open_cloud`).

## Godot and Unity

- Godot docs: https://docs.godotengine.org
- Unity manual: https://docs.unity3d.com/Manual/index.html

## Game feel, design and playtesting (classic sources)

- Martin Jonasson & Petri Purho, "Juice it or lose it" (GDC Europe 2012 talk, YouTube). Feedback and the signal line.
- Jan Willem Nijman (Vlambeer), "The art of screenshake" (INDIGO 2013 talk). Hit feedback.
- Steve Swink, *Game Feel* (book, 2008). Input → response → context.
- Jesse Schell, *The Art of Game Design: A Book of Lenses*. A lens is a question to ask; use them for the five lines.
- Maddy Thorson, "Celeste & Forgiveness". Coyote time and input buffers as recovery.
- Glenn Fiedler, "Fix Your Timestep!": https://gafferongames.com/post/fix_your_timestep/. Frame-rate independent motion (the 30/60 fps check).
- Robert Nystrom, *Game Programming Patterns*: https://gameprogrammingpatterns.com. State machines for the door and game loops.
- Amit Patel, Red Blob Games: https://www.redblobgames.com. Grids, pathfinding, procedural maps (the city generator).
- GDC Vault: https://gdcvault.com. Firsthand postmortems (GAME.md "Study one move").

The engine doc URLs are the official roots. For the talks and books, search by the exact title and author, and check that the source is firsthand before citing it.
