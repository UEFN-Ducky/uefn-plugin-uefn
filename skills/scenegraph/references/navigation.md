---
description: "Scene Graph navigation (Dec 5 2026 update, Experimental — blocks publishing): FindPath(entity, start, destination) returns a navigation_path of straight ground segments in the same frame, does not move anything; StaleEvent fires when the navigation under the path changes (request a new one); ground only — no jumps, flying, swimming, other body sizes or custom costs; moving along the path with keyframes; NPCs keep NavigateTo"
metadata:
  order: 17
  label: "Navigation paths (Experimental)"
  default_enabled: false
  load_condition: "Pathfinding for a Scene Graph entity, a walkable path between two points, FindPath, navigation_path, StaleEvent, route around obstacles, a pet / drone / cart that follows a path, drawing a route on the ground, navmesh query from Verse"
---

## Navigation paths (Experimental)

New in the Dec 5 2026 update (UEFN 44) and **Experimental: an island that uses it cannot be published yet.** It
answers one question: *what is a walkable ground route for this entity from A to B?*

- `FindPath(entity, start, destination)` returns a `navigation_path` made of **straight
  segments**, computed **in the same frame**.
- It **does not move** the entity. Moving along the path is yours: one
  `keyframed_movement_component` delta per segment (`movement_transforms`), never a
  per-frame transform.
- A path is a snapshot. Its `StaleEvent` fires when the navigation it crossed changes (a
  door closes, an obstacle appears): stop, and ask for a new path from where the entity is.
- First release: **ground paths only** — no jumps, no flying or swimming routes, no
  alternate body sizes, no custom costs.

Epic's notes give these names but not the signatures. Read them in the installed digest
first: `get_verse_api("navigation_path")`, `search_verse_digest("FindPath")`.
The positions are `/Verse.org/SpatialMath` vectors (`spatial_math_migration`).

### Which tool

| Need | Use |
|---|---|
| An NPC (guard, creature, custom NPC) walks somewhere | `npc_actions_component.NavigateTo(MakeNavigationTarget(…))` (npc-ai skill, verse `sys_npc_ai`) — publishable, moves the character for you |
| A Scene Graph entity (pet, drone, cart, marker) follows a walkable route | `FindPath` + keyframes (this page; Experimental) |
| Ground height, nearest path, zones without any query at runtime | verse `sys_world_data` (baked world data) |
| A route preview drawn on the floor | `FindPath`, then place pooled marker entities on the segment points |

### Pattern

1. `FindPath` from the entity's current position to the goal; handle failure (no route).
2. Turn the segments into keyframes: each delta's Translation = segment end − segment
   start, Rotation turning to face the segment, Duration = length / speed.
3. `SetKeyframes`, `Play()`, and subscribe to the path's `StaleEvent`.
4. On `StaleEvent`: stop the movement, `FindPath` again from the current position, repeat.
5. Cancel the subscription when the entity is removed (verse `async`).

### Before you ship

Keep this code in its own folder so it can be stripped, or replace it with NPC
`NavigateTo` / baked `sys_world_data` routes, until the digest drops `@experimental`.
