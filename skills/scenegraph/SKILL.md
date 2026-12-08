---
source_plugin_id: uefn
name: scenegraph
description: "UEFN Scene Graph — use when the task is entities, components, or Entity Prefabs: create/edit them via Epic SceneGraphEditorSubsystem + Ducky prefab helpers, query the exact Verse API from digests, author Verse components that compile and actually move, grant stock items/weapons through inventories, custom Armory weapon prefabs, custom non-weapon item prefabs, template abilities (fort_template_ability / fort_item_ability_component), Scene Graph cameras + orbit camera modifiers, fully custom entity player controllers (Move input, custom gravity/jump), custom player outfits and character templates, entity input subscriptions and FindPath navigation (both Experimental). Not for general Verse source (verse skill) or placed Creative devices (uefn skill)."
license: MIT
metadata:
  label: "UEFN Scene Graph"
  version: 33
  managed_by: uefn-ducky
  author: UEFN-Ducky
  copyright: Copyright 2026 Mindful Path Company, LLC
  allow_redistribute: true
---

# UEFN Scene Graph — entities, components, prefabs

## Hard rules (every UEFN skill)

1. **Our architecture is the spine** — systems are our packs on `player_manager`; never a second registry, wallet or save table (verse `sys_architecture`).
2. **Scene Graph, always** — anything created, moved, shown, hidden or animated at runtime is an entity / Entity Prefab; Creative devices only for features Fortnite provides; `creative_prop` only for Fortnite physics props (`physics` skill), never moved or hidden from Verse (scenegraph SKILL.md).
3. **Motion is keyframed, always — no `MoveTo`, ever** — every runtime move of an entity (door, lift, platform, spin, bob, projectile, one glide, a chaser, a pet) is `keyframed_movement_component`: `SetKeyframes`, then `Play()`. Never a transform or `TeleportTo` written in a loop. Place once with `SetGlobalTransform`; follow with `SetOrigin`; carry a player on a keyframed platform they stand on; characters use animation assets (scenegraph `movement_transforms`).
4. **No lag** — events over polling, every loop waits, visuals ~10 Hz, pools, shared materials, HUD and saves on change (verse `runtime_pitfalls`).
5. **Everything stops when its owner goes** — stop events on leave and elimination, `defer` cleanup (verse `async`).
6. **One house code style** (verse `code_style`).
7. **Names come from the digest of the installed build** (verse `digests`). The digest wins over every skill page: after a Fortnite update, or when a name does not compile, call `verse_digest_changes()`; an `@experimental` line above a name means it blocks publishing.
8. **Done means played** — build, then one live run; two players for multiplayer (verse `runtime_pitfalls`).

## Changes agents miss

The digest of the installed build decides; `verse_digest_changes()` lists what an update changed.

| Change | What to do | Page |
|---|---|---|
| Cameras use **radians**; `FieldOfViewDegrees` → `FieldOfView` | convert degrees (`* PiFloat / 180.0`) | `cameras` |
| Cameras, modifier stacks and the modifier pieces are **out of Experimental**; dampen translation / rotation modifiers and `FarClippingPlaneDistance` removed; `NearClippingPlaneDistance` is `option{…}`; ISO / ShutterSpeed / FocusDistance; field of view modifier Experimental | drop the removed names; user modifiers implement `modifier(camera_state)` | `cameras` |
| Camera modifiers are small pieces that run in the order added; `fort_orbit` / `fort_fixed_angle` / `fort_fixed_point` modifiers and modifier positions do not exist | stack attach + boom arm + offset + collision push pieces; `AddModifier(Modifier)` | `cameras` |
| Perception: sight, hearing, touch | emitter + detector components, filtered `Subscribe` | `perception` |
| Perception events carry **handles** | `DetectedEntity.GetEntity[]`, `Detector.GetCurrentSightData[Emitter]`, `MakeEntityHandle`; `HalfAngle` up to pi | `perception` |
| **Skeletal meshes as mesh components** (Project Settings → Verse; on for new projects, irreversible) | the component is `SK_X`, the asset `SK_X_asset`; Script error 3509 → add `_asset` | `components` |
| `/Verse.org/SceneGraph` has a `UI` module | a project module / folder named `UI` is ambiguous (3588): qualify it with the project path | verse `compile_errors` |
| Entity / prefab names must be **Verse identifiers** | `Door_01`, not `Door 01` / `1stDoor` / `Door-A` (existing names still work; enforcement coming) | below |
| Pawn entity origin is an island setting: **Ground** (new islands) or **Center** (existing) | measure offsets from the right origin when placing things on the player entity | — |
| Entity input (Modal / Menu / HUD / Game priorities) and `FindPath` navigation — **Experimental** | don't ship them yet | `input`, `navigation` |
| Custom player outfits / character templates; guard template NPC outfits (Experimental) | `fort_outfit_cosmetic` + `SetCosmetic`; Character Template Class | `custom_outfits` |
| Vectors: `/UnrealEngine.com/Temporary/SpatialMath` deprecated | new code `/Verse.org/SpatialMath` only | verse `spatial_math_migration` |
| A user-written camera modifier moves the whole camera to the server | use only Epic's pieces when the camera must feel immediate | `cameras` |
| Camera director not found on a play server | keep `using { /Fortnite.com/SceneGraphCameras }` in every camera file | `cameras` |
| Interacting is harder with a Scene Graph camera | add a Third Person Controls device | `cameras` |
| Interactable hold: `OnStarted` at hold **start** | completion logic → `SucceededEvent`; remove workarounds | `components` |
| Moves visible to overlap/sweep the same frame | no `Sleep` between move and query | `movement_transforms` |
| Component on another entity → `LogEntity: Error` (future: fails) | fresh component per entity, created with `Entity :=` that entity | `components` |
| Prefabs subclass their parent; templates/items not `<final>` | `assault_rifle_template[E]` casts work | `custom_weapons` |
| `fort_item_owner_pose_modifier_component` (5 hold poses) | `SetEquippedPose` | `held_items` |
| Editor uses entities directly (no proxy actors); prefab live edit | find entities with `ListEntities` | `editor_tools`, `prefab_only` |
| Built-in damage hits entities; health pipeline **publishable**; pools set in code only (Details / archetype pools dropped); NPC prefab Overshield / Shield / Health; `Participants` | health pipeline | verse `sys_health_pipeline` |
| Max `weak_map` per module 4 → 6 | — | verse `persistence` |
| **Performance:** spawning many entities is cheaper (fewer hitches), moving costs less per frame, the server skips entities that haven't moved, Verse compile / Push Changes reinstance less, mass deletes are faster, many Verse objects or material properties use less client memory, Scene Graph memory is tracked better | **re-cook (launch/push again) to see it**; still pool and reuse, still move with KFM, not per-tick teleports; measure with the Memory Snapshot *Scene Graph* filter | below, uefn `profiling` |

### Performance: what it changes for you

- **Spawning in bulk** (waves, PCG-style scatter from Verse, pickups) hitches less, but a pool
  (spawn once, hide / show, `RemoveFromParent` only at the end) is still cheaper than spawn/destroy loops.
- **Movement:** a moved entity costs less per frame, and the server no longer processes
  entities that **didn't move**, so many static or rarely moving entities are now cheap. Keep
  movers on `keyframed_movement_component` instead of per-frame `SetGlobalTransform`.
- **Memory:** islands with many Verse objects or Verse-driven material properties use less
  client memory **once the island is uploaded again**. Check with Memory Snapshot's *Filter by Scene Graph
  Objects* (entities vs components; it doesn't show parent links).
- **Editor:** Verse compiles and Push Changes spend less time reinstancing, mass entity deletes are faster,
  and big prefabs don't reinitialize while you drag them (they do on release).
- **Some gains need a new cook:** launch or push again before you profile a change.

## What to build it with

| You need | Build it as | Example |
|----------|-------------|---------|
| Something the code creates, moves or animates (platform, door, lift, mover, projectile, pickup, effect anchor) | **Entity / Entity Prefab** + components (`mesh_component`, `keyframed_movement_component`, your Verse components) | moving platform = prefab + `keyframed_movement_component` driven by a small Verse component |
| A Fortnite feature (grant items, spawn players, seat a player, zones, buttons, HUD messages) | **Creative device**, wired with `@editable` | spawn pad, `item_granter_device`, `chair_device`, `trigger_device` |
| Custom weapons and items | Armory / item **Entity Prefabs** | `custom_weapons`, `custom_items` |
| Characters and enemies | NPC character definition + `npc_behavior` | the `npc-ai` skill |
| Any UI | Verse UI Kit UMG widgets | verse `verse_ui_kit` |
| Static set dressing | A placed mesh or prefab instance, no Verse | — |
| Runtime props (`creative_prop`, `SpawnProp`) | Never for anything Verse moves, shows or hides — that is an entity. Only Fortnite physics props (`physics` skill) | — |

Spawn at runtime by constructing the prefab class and parenting it
(`Parent.AddEntities(array{EP_Crate{}})`). Many pieces that move together → one
parent entity. Short-lived entities (effects, debris, projectiles) are pooled:
hidden and reused, never destroyed and recreated in bursts (verse
`runtime_pitfalls` §4).

**Entity CRUD is nested Epic UEFN MCP.** Settings → MCPs → **UEFN MCP (Epic)**.
Use `unreal__list_toolsets` → `unreal__describe_toolsets` → `unreal__call_tool` into
`EntityEditor.SceneGraphEditorSubsystem` (`ListEntities`, `CreateEntity`, `AddComponent`,
`SetEntityTransform`, …). There are no flat `unreal__<tool>` MCP tools.
Ducky keeps prefab helpers (`create_empty_prefab`, `create_prefab_from_entities`,
`instantiate_prefab`, `convert_actors_to_entities`) plus `scene_graph_capabilities`.
Epic toolsets speak **XYZ**; do not pass SpatialMath LUF into Epic `arguments`.
If an Epic call errors, retry once, then degrade to the Ducky prefab helpers /
`spawn_actor` and finish the task (setup steps only afterwards). The removed Ducky
entity tools no longer exist. Map: `skill_read_subskill("uefn", "epic_mcp")`.

**CRITICAL — editor mutations are SERIAL:** one heavy MCP call
(`unreal__*` / `instantiate_prefab` / `spawn_actor` / `wire_verse_device_ref` /
`save_current_level` / …) → wait → next. Never parallel or same-turn multi —
freezes UEFN. Details: SERIAL: one mutating/editor call per assistant message.. Button
devices for grants: nested Epic Creative devices (`creative_devices`).

Scene Graph is UEFN's entity-component system: **entities** are containers,
**components** add behavior/visuals (one component per class per entity), and
**prefabs** package entity trees into reusable assets. Editor-side structure is
built with the tools below; runtime behavior is written in Verse
(`/Verse.org/SceneGraph`).

The tools are **small composable primitives** — probe, read, create, change —
chain them for the task at hand.

**Prefab asset first.** Prefab-owned content is edited on the `.EntityPrefab`
asset (or packaged from *loose* level entities into a *new* prefab). Never treat
mutating a placed level instance as the primary workflow — see
`skill_read_subskill("scenegraph", "prefab_only")`.

## The tools (flat MCP tools)

| Kind | Tools |
|------|-------|
| **PROBE** | `scene_graph_capabilities` (prefab helpers); entity CRUD via Epic `EntityEditor.SceneGraphEditorSubsystem` (`skill_read_subskill("uefn", "epic_mcp")`) |
| **PREFAB (Epic)** | `EntityEditor.SceneGraphEditorSubsystem`: `CreatePrefab` (optional `parentClass` template), `GetPrefab`, `ApplyPrefabEdits`, `CreatePrefabFromEntities`, `GetPrefabForEntity`; prefab **contents** are edited with the SceneGraphEditorSubsystem tools on the prefab's `rootEntity` |
| **PREFAB (Ducky fallback)** | `create_empty_prefab`, `create_prefab_from_entities`, `instantiate_prefab`, `convert_actors_to_entities` |
| **VERSE API** | `get_verse_api`, `search_verse_digest`, `list_verse_modules` |

Always `scene_graph_capabilities({})` first for prefab helper availability. Entity
list/create uses Epic SceneGraphEditorSubsystem (`ListEntities` / `CreateEntity`).

## Golden path (build an entity in the editor)

```
scene_graph_capabilities({})
unreal__describe_toolsets({ "toolset_names": ["EntityEditor.SceneGraphEditorSubsystem"] })
unreal__call_tool({
  "toolset_name": "EntityEditor.SceneGraphEditorSubsystem",
  "tool_name": "ListEntities",
  "arguments": {}
})
unreal__call_tool({
  "toolset_name": "EntityEditor.SceneGraphEditorSubsystem",
  "tool_name": "CreateEntity",
  "arguments": { … }   # XYZ; follow describe_toolsets schema / refPath
})
unreal__call_tool({
  "toolset_name": "EntityEditor.SceneGraphEditorSubsystem",
  "tool_name": "AddComponent",
  "arguments": { … }
})
# Component fields: EditorToolset.ObjectToolset ListProperties / GetProperties / SetProperties
# on the component object; SetEntityTransform via SceneGraphEditorSubsystem as needed.
# Prefab packaging stays on Ducky helpers below.
```

## Golden path (Entity Prefab — asset first, then place)

Build the prefab and everything on it over MCP. Never stop at
an empty prefab and hand the user Details-panel steps.

```
# 1. Create the asset. Returns rootEntity + generatedClass. parentClass is optional
#    (e.g. /Armory/_Verse/VNI/ArmoryRuntime.held_item_template).
unreal__call_tool({"toolset_name": "EntityEditor.SceneGraphEditorSubsystem", "tool_name": "CreatePrefab",
  "arguments": {"folderPath": "Prefabs", "assetName": "EP_Lamp"}})

# 2. Edit its contents with SceneGraphEditorSubsystem on rootEntity
#    (/<Proj>/Prefabs/EP_Lamp.Default__EP_Lamp_C): AddComponent, ObjectToolset SetProperties
#    on the component, CreateEntity with parentEntity = rootEntity for children (transforms relative to the root).
#    Class paths: ListComponentClasses {"nameFilter": "..."}.

# 3. Push edits to placed copies, then save the asset.
unreal__call_tool({"toolset_name": "EntityEditor.SceneGraphEditorSubsystem", "tool_name": "ApplyPrefabEdits",
  "arguments": {"prefab": {"refPath": "/<Proj>/Prefabs/EP_Lamp.EP_Lamp"}}})
save_asset(...)

# 4. Place: SceneGraphEditorSubsystem CreateEntity with entityClass = generatedClass, then save_current_level().

# Or package LOOSE level entities into a NEW prefab (sources become an instance).
# NEVER call this on an already-placed EP_* instance — it can collapse the tree.
create_prefab_from_entities({
  "entity_names": ["Lamp"], "prefab_name": "EP_Lamp", "folder": "/MyProject/Prefabs"})

# Ducky fallback for placing (Content Browser drag equivalent):
instantiate_prefab({
  "prefab_path": "/MyProject/Prefabs/EP_Lamp",
  "translation": [800, 0, 0]})
save_current_level()
```

Static / always-on: prefab asset + placed copy + `save_current_level`.
Use Verse `P_*` spawn **only** for runtime spawn/despawn. Prefab-owned
structure/components after the asset exists: SceneGraphEditorSubsystem on the prefab's
`rootEntity` (`SceneGraphEditorSubsystem.GetPrefab` returns it), `ApplyPrefabEdits`, save.
Custom items step by step: `custom_items`.

## Golden path (write Verse against Scene Graph)

```
get_verse_api({"name": "entity"})            # exact members on THIS build
get_verse_api({"name": "component"})         # lifecycle + TickEvents contract
get_verse_api({"name": "mesh_component"})    # before using any component API
get_verse_api({"name": "keyframed_movement_component"})  # BEFORE any motion
get_verse_api({"name": "inventory_component"})  # BEFORE granting items/weapons
get_verse_api({"name": "P_MyPrefab"})        # generated prefab class (Assets.digest)
# then write the .verse file with workspace_write_file and check workspace_list_verse_errors
```

Never guess a Verse signature — `get_verse_api` returns the real declaration
with doc comments from the project's digest files. `search_verse_digest` for
free-text hunts, `list_verse_modules` for the module map.

## Hard rules

- **Prefab asset first / never level-instance mutations as source of truth.**
  Prefab-owned hierarchy, meshes, and Verse comps belong on the `.EntityPrefab`
  (Save the prefab). Do not move bodies, add meshes, or attach comps on the
  placed level copy as the primary workflow — those become instance overrides
  (or destroy hierarchy). Details: `prefab_only`.
- **Prefab contents are editable over MCP.** `SceneGraphEditorSubsystem.GetPrefab`
  / `CreatePrefab` return the prefab's `rootEntity`; every SceneGraphEditorSubsystem tool
  (`AddComponent`, `CreateEntity` with `parentEntity`, `ListEntities` with
  `rootEntity`) works on it, and `ObjectToolset.SetProperties` sets its components' fields. Then `ApplyPrefabEdits` and
  save the asset. The old "MCP cannot see EntityPrefab tabs, use the UI" limit
  is gone — do the edit yourself. Do not “fix it on the level instance
  instead.”
- **Never `create_prefab_from_entities` on an already-placed prefab instance** —
  packaging `EP_*` children into a new shell can collapse the tree. Only package
  *loose* level entities into a *new* prefab name.
- **ALWAYS digest-check before Scene Graph Verse** — `get_verse_api` /
  `search_verse_digest` for every unfamiliar type. Never invent APIs.
- **ALL motion = `keyframed_movement_component`. No exceptions for "simple"
  moves.** Doors, lifts, platforms, spinners, bobbing pickups, projectiles, a
  single glide and chasers are all keyframes
  (`using { /Verse.org/SceneGraph/KeyframedMovement }`): `SetKeyframes(
  []keyframed_movement_delta, oneshot_/loop_/pingpong_…)`, then `Play()`.
  KFM plays natively in the Pre-Physics phase, not in your Verse — Epic's own
  page says it avoids the per-update cost of `TeleportTo` / `MoveTo` — so
  hundreds of movers stay cheap. **Never** write `SetGlobalTransform` /
  `SetLocalTransform` / `TeleportTo` / `MoveTo` in a loop to animate anything.
  The rules that bite (`movement_transforms` has the recipes):
  - `SetKeyframes` rebases onto the **current** transform and does **not**
    autoplay — place first, then `SetKeyframes`, then `Play()`.
  - Each delta starts where the previous one ended; Translation and Scale are
    **added**. Write `Scale := vector3{}` in every delta (`0` = same size;
    `1` adds 1, so a scale-1 mesh doubles); never a negative scale.
  - Keys a designer tunes go in an `@editable []keyframed_movement_delta` on
    your component (`keyframed_path_component`), not hard-coded.
  - A full turn is four 90° keys (one 360° key is no rotation).
  - Chasing = a short keyframe re-aimed ~10 times a second
    (`ChaseSegments`), never a per-frame transform.
  - Five easings, all concrete and publishable: `linear_`, `ease_`,
    `ease_in_`, `ease_out_`, `ease_in_out_cubic_bezier_easing_function{}`.
  - `<final>`: compose, never subclass. Empty pivots need `transform_component`
    first (`SetLocalTransform` creates one). **Never** `creative_prop` /
    `animation_controller` keyframes for Scene Graph entities — different API.
- **Per-frame `OnSimulate` + `loop` + `Sleep(0.0)` + a measured delta is for
  pure state, never for writing a transform.** The one place it drives motion
  is reading player input in a custom controller (`custom_player_controller`).
  Break on `not IsSimulating[]`; `OnSimulate` runs **once** — wrap it in `loop`.
  **`TickEvents.PrePhysics.Subscribe(...)` does NOT compile in creator code** —
  `execution_listenable` is `class<epic_internal>` (verified by build: "Invalid
  access of internal function … Subscribe"). Details: `verse_authoring`.
- **Follow/attach = origin, not per-tick copying.** `SetOrigin(entity_origin{
  Entity := Target})` / `ResetOrigin()` re-base an entity onto another without
  reparenting. Do not change origin and move in the same frame. Details:
  `movement_transforms`.
- **Components simulate in the editor as well as in play.** A static viewport
  usually means no `transform_component`, a component that was never attached
  (Verse not rebuilt), logic in the wrong hook, or a missing `Play()` — work
  the checklist in `movement_transforms`, then confirm in PIE / Launch Session.
- **No Scene Graph `button_component`.** Player interaction =
  `interactable_component` / `basic_interactable_component`. Creative
  `button_device` is a device, not an entity component. Catalog: `components`.
- **Weapons and items are entities, not devices.** Stock Fortnite guns are
  concrete classes under `/Fortnite.com/Weapons` / `/Fortnite.com/Items` —
  grant with `Inventory.AddItemDistribute(AssaultRifle_BR_CH4S1_Rare{})` after
  finding the agent's descendant `inventory_component`. Never `spawn_actor` a
  weapon class. Punch / FPS melee: grant `Unarmed_Creative_V1_Common{}` the same
  way — never a custom punch montage. Recipes: `itemization`. **Custom player firearms** are Entity
  Prefabs from `/Fortnite.com/Armory` templates (`assault_rifle_template`,
  pistol / shotgun / SMG) with `fort_trace_weapon_component` — mesh swap,
  tuning (`ShotAmmoCost` 0 = no ammo), skins as extra prefabs, and Verse
  grant/equip/clear/mutate by prefab type: `custom_weapons`. Owned persist +
  load on join + `collectible_object_device` pickup + UMG shop: verse
  `sys_owned_weapons`. `EP_*` from another folder needs the prefab folder
  declared `<public>` (Script error 3593); Item Granter / Spawner / Save Point
  do not handle custom prefabs.
  **Custom non-weapon items** are blank Entity Prefabs with an itemization
  shell (`item_component` + pickup/description/icon/mesh) plus **your Verse
  components** for any equipped/dropped behavior (categories/stack/rarity,
  KFM, grant/equip) — no Creative granter path yet. **You build them** over
  MCP end to end (`CreatePrefab` → `AddComponent` × 5 → text / category /
  icon → save → place → Verse grant): `custom_items`.
  **Template abilities** (Spicy Sprint, status-effect AbilityElements,
  `fort_item_ability_component` + `fort_template_ability`) — `template_abilities`.
  `fort_template_ability` is not parametric (`x := class(fort_template_ability):`,
  or no Verse at all); target queries take `Targets := array{…}` (`Any` → `Neutral`).
  Abilities are out of Experimental (publishable); wedge `Angle` is in radians
  (`CentralAngle` gone), `fort_self_ability_target_query`, attribute modifier point/span
  are in Verse, open enums need `_ =>`. Verse-authored abilities (`ability(context,
  effect)`, `ability_context.Instigator : ?entity`, `Use()` is no_rollback) —
  `custom_abilities`.
  **Held items** (a carried torch / lantern / tool, `held_item_template`) — `held_items`;
  Hold pose via `fort_item_owner_pose_modifier_component` (torch default,
  flashlight, map, small/large consumable). Prefabs made from a template are Verse
  subclasses of it (templates are no longer `<final>`).
  Scene-event `OnReceive` runs on the server only (client calls are ignored).
- **Mesh axis quirks**: put FBX yaw/pitch offsets on a **child** mesh entity
  (`SetLocalTransform`), keep root entity yaw = thrust/look heading.
- **SpatialMath axes, not Unreal axes**: translations/scales are
  `[forward, left, up]` (`left` = Unreal's -Y), rotations are quaternions
  `[x, y, z, w]`. All transform tools use this convention.
- **Property names are case-sensitive Verse digest names** (`Visible`,
  `Collidable`, `HideDuration`) — check `get_verse_api(<component>)` first. The
  mangled `__verse_0x...` storage names are handled internally; never pass them.
- **One component per subclass _group_ per entity** — not per class. All lights
  derive from `light_component`, so an entity holds **one light total**; two
  lights need two entities. Adding an existing class returns the one already
  there.
- **Asset components need PROJECT content**: mesh/particle/sound components
  reference the project's digest-generated asset classes; Fortnite `/Game/...`
  content will not attach. New island assets use `get_project_info().content_root`
  (never invent `/Game/...` for creates).
- **Entity names must be unique per level.** SceneGraphEditorSubsystem `CreateEntity` errors on
  duplicates; rename instead of recreating.
- **Entity and prefab names are Verse identifiers:** a letter or `_` first, then letters,
  digits and `_` (`Door_01`, `EP_Lamp`; never `Door 01`, `1stDoor`, `Door-A`). Old names
  keep working for now, but Epic will enforce the rule (Verse references by name), so every
  new entity and prefab follows it.
- **Entity Prefabs are first-class MCP tools.** `create_empty_prefab` /
  `create_prefab_from_entities` (loose entities → new name only) create assets
  under the project mount; `instantiate_prefab` places them via
  `spawn_actor_from_object` (same as Content Browser drag). Do
  **not** `spawn_actor` an `EntityProxyActor` by class. The editor works on
  entities directly (no proxy actors) — find placed prefabs with `ListEntities`.
- **Module name collision** — do not put Verse under `Content/Verse/<Name>/`
  when `Content/<Name>/` already owns Assets module `Name`. Use a distinct
  folder (see `prefab_only` / `verse_authoring`).
- **Static vs dynamic:** always-on → prefab asset + `instantiate_prefab` +
  `save_current_level`. Runtime spawn/despawn → Verse `P_*{}` +
  `Sim.AddEntities` / `RemoveFromParent` after Verse rebuild (see
  `verse_authoring`). **Never re-add an entity you removed** — it comes back
  invisible with its collision still there. To blink something out and back,
  `Disable()` / `Enable()` its `mesh_component`s and switch their `Collidable` /
  `Queryable` (`Disable()` only stops rendering) — `SetShown`; `RemoveFromParent`
  is final. Never hide anything by teleporting it away.
- **Custom Verse components cannot be attached from the editor tools until the
  project's Verse has built** — write the `.verse` file, push changes, then the
  class exists to add in the editor (or add it in the Details panel). Project
  path spelling often: `/<Project>/_Verse.Verse-<Module>-<class_name>`.
- **Devices are not entities.** Existing device wiring stays on
  `wire_verse_device_ref` / `set_verse_editable`; Scene Graph tools only touch
  entities.

## After ANY scene graph change

`save_current_level()` for level/instance edits. Prefab-owned asset edits:
`SceneGraphEditorSubsystem.ApplyPrefabEdits`, then `save_asset` on the EntityPrefab.
Nothing auto-saves.

## Reference files

Load with `skill_read_subskill("scenegraph", "<id>")`:

- `verse_authoring` — component lifecycle, per-frame `TickEvents`, runtime `P_*` spawn, hierarchy queries, module collision
- `editor_tools` — class resolution, asset comps, prefab packaging wrinkles, troubleshooting
- `components` — full builtin catalog, asset vs plain, `BasicShapes`, itemization comps, no `button_component`
- `prefab_only` — prefab-asset-first hard rules, MCP level-vs-tab limit, banned repackage, orbit recipe
- `movement_transforms` — THE motion page: KFM for every move (editable keyframe path component, bob, spin, one glide, chasing with keyframe segments), full KFM API, local vs global, origins/attach, LUF axes, why it isn't moving, known transform bugs
- `itemization` — items and inventories, granting stock weapons from `/Fortnite.com/Weapons`, pickups, equipping
- `custom_weapons` — custom Armory Entity Prefabs (AR/pistol/shotgun/SMG), mesh/pivot/collision, `fort_trace_weapon_component`, Verse grant: poll until `GetFirstInventory[Agent]` succeeds (a `Sleep(0.1)` loop you write — not an API) + AddItemDistribute then GetParentInventory/PickUp/Equip (not AddResult.Ok); stat ranges, infinite ammo, rarity, skins, upgrades from base values, find held guns by prefab type. Owned collectible + canvas shop + persist + load on join → verse `sys_owned_weapons`
- `custom_items` — make a custom item yourself over MCP (CreatePrefab, component class paths, message text from Verse, category/rarity via Python, icon, place, grant); itemization shell + Verse components for any behavior, categories/stack/rarity, KFM spin component, equipped logic, Verse grant/has/clear by prefab type (no Creative granter yet)
- `cameras` — Scene Graph camera components (perspective/orthographic/physical with ISO / ShutterSpeed / FocusDistance), `camera_director_component.AddCamera[...]`, the modifier stack (`AddModifier(Modifier)` has NO `<decides>`, runs in the order added), the camera modifier pieces (attach, boom arm, offset, collision push, set, framing, field of view) and orbit / fixed angle / fixed point recipes with full field tables, enter/exit transitions + blends, why `camera_state` and `mesh_component` are `epic_internal`. Out of Experimental except the field of view modifier; dampen modifiers and far clipping removed.
- `custom_player_controller` — fully custom locomotion on an entity: `Move`/`Jump` on `TraversalMapping`, `OnSimulate` + `Sleep(0.0)` delta loop (tick subscribe is `epic_internal`), editable speed/accel/friction/gravity/jump, orbit camera install, stock character in stasis; compiled templates via `verse_template_apply("custom_movement")`
- `template_abilities` — Fortnite template abilities (publishable): `fort_template_ability` (not parametric), `fort_item_ability_component` on an item prefab, `Targets` arrays (open enum), `fort_self_ability_target_query`, wedge `Angle` in radians, AbilityElements (burn/pepper/removal), attribute modifier point/span (in Verse), animation spans, IA_Sprint, hotbar grant device
- `custom_abilities` — Verse-authored abilities (/UnrealEngine.com/Abilities): `ability(context, effect)`, `ability_context` (Instigator `?entity`), effect prefab + `ability_effect_component` lifecycle, `Use()` no_rollback, Cancel / CanCancel / cancel_reason, granting with input, compiled heal-over-time example
- `perception` — sight, hearing and touch: emitter + detector components, filtered `Subscribe`, events in `OnReceive` (entity / component / detector handles), a guard that sees
- `input` — entities subscribed to player input (Experimental): Modal / Menu / HUD / Game priorities, consuming, server-only, Move's Left sign, `AddMapping`
- `navigation` — `FindPath` → `navigation_path` of ground segments, `StaleEvent`, moving along it with keyframes (Experimental); NPCs keep `NavigateTo`
- `custom_outfits` — custom player outfits and character templates: outfit prefab from a body type template, `fort_outfit_cosmetic`, `SetCosmetic(OutfitCosmeticCategory, …)`, Character Template Class, movement components on `fort_player_character`, guard template NPC outfits, publishing rules
- `held_items` — `held_item_template`: carryable non-weapon prefabs (torch → lantern/tool/banner), setup, Verse grant/equip, ADS toggles

## Verify

`changeset_list` after prefab save; `save_asset` on the EntityPrefab yourself — never ask the user to save.
