---
source_plugin_id: uefn
name: uefn
description: "Placed Creative devices: Epic CreativeDeviceSubsystem placement/properties, Verse-device @editable wiring, level ops, golden paths — not Verse source (use verse) and not entities/prefabs (use scenegraph)"
license: MIT
metadata:
  label: UEFN MCP
  version: 58
  author: UEFN-Ducky
  copyright: Copyright 2026 Mindful Path Company, LLC
  allow_redistribute: true
---

# UEFN MCP — Operator Skill

## Hard rules (every UEFN skill)

1. **Our architecture is the spine** — systems are our packs on `player_manager`; never a second registry, wallet or save table (verse `sys_architecture`).
2. **Scene Graph, always** — anything created, moved, shown, hidden or animated at runtime is an entity / Entity Prefab; Creative devices only for features Fortnite provides; `creative_prop` only for Fortnite physics props (`physics` skill), never moved or hidden from Verse (scenegraph SKILL.md).
3. **Motion is keyframed, always — no `MoveTo`, ever** — every runtime move of an entity (door, lift, platform, spin, bob, projectile, one glide, a chaser, a pet) is `keyframed_movement_component`: `SetKeyframes`, then `Play()`. Never a transform or `TeleportTo` written in a loop. Place once with `SetGlobalTransform`; follow with `SetOrigin`; carry a player on a keyframed platform they stand on; characters use animation assets (scenegraph `movement_transforms`).
4. **No lag** — events over polling, every loop waits, visuals ~10 Hz, pools, shared materials, HUD and saves on change (verse `runtime_pitfalls`).
5. **Everything stops when its owner goes** — stop events on leave and elimination, `defer` cleanup (verse `async`).
6. **One house code style** (verse `code_style`).
7. **Names come from the digest of the installed build** (verse `digests`). The digest wins over every skill page: after a Fortnite update, or when a name does not compile, call `verse_digest_changes()`; an `@experimental` line above a name means it blocks publishing.
8. **Done means played** — build, then one live run; two players for multiplayer (verse `runtime_pitfalls`).

**Building a whole island or feature set:** follow `skill_read_subskill("uefn", "build_order")` — plan, session shell, our packs, mode logic, Scene Graph objects, build then wire, UI, saves, two-player verify, dress — with leveldesign `full_game_director` for the level space. AI-made monsters, loot, spells and cast moves → `ai_game_pipeline`.

**UEFN popups (HARD):** a modal blocks Slate — Epic MCP and `execute_python` hang. `uefn_popups` captures each popup with numbered buttons → `uefn_popup_press(hwnd, n)`; Save prompts: `dismiss_uefn_modal`. Verse-error popups on project open are answered for you; the level is not saved until Verse builds clean → `uefn_popups`. Do not retry Python / `unreal__*`.

**Fortnite client:** after a session launch, `fortnite_client_wait` → `fortnite_client_capture` → `fortnite_client_move`; never touch a loading client → `fortnite_client`.

**Launch blockers:** "Failed to connect to beacon" at Downloading while other islands launch = generated Verse data too big (≤ ~250 KB, flat `[]int`) → `launch_beacon_failure`. Validator "Vertex count of LOD0 ... too high (30,000)" on a Nanite mesh = the fallback is counted → `nanite_fallback_vertex_count`.

**What changed after a Fortnite update:** `verse_digest_changes()` reads it from the installed build; where each change is covered → `skill_read_subskill("uefn", "recent_changes")`. Picking an Epic toolset and its gotchas → `epic_toolsets`. Profiling an island (Spatial Profiler, Timing / Verse Insights, Memory Snapshot, Creator Portal Technical metrics) → `profiling`; driving it through MCP → `profiling_mcp`; common causes and fixes → `profiling_fixes`; reading Verse Insights and fixing a server Verse hitch → `verse_insights`. Save blocked by Data Recovery placeholders, asset redirectors into Verse → `verse_build_lifecycle`. Discover artwork is required to publish from Oct 22 2026 → `creator_portal`. Epic MCP call failed, returned OK but changed nothing, wrong island on :8000, or a bulk edit → `epic_mcp_ops` (Epic's own safety/recovery rules). Full Unreal Engine 5 (not UEFN) → `skill_read_subskill("unreal-engine")`. Moderation flags during cook → `content_prechecks`. Benchmarks, offer errors, memory in MB, Rocket Racing, Fab → `creator_portal`.

**Place like Content Drawer (HARD):** search `/Game/Creative/**` → keep only
`BlueprintGeneratedClass` / `*_C`. **5+ pieces** → one Epic `execute_python` script chaining
`await call_tool(...)` (`epic_mcp`: Batching) → `EditorToolset.LevelToolset.AddToSceneFromClass` (`actorType.refPath` = `Package.Asset_C`)
then `SetActorFolder`. **Never** `AddToSceneFromAsset` on `/Game/Creative`
(`FortStaticMeshActor` cook-fails). Skip `StaticMesh`, `/BakeData/`, `/HLOD/`,
`SM_*`, `…/Meshes/`. Leftover `spawn_actor(…_C)` only for props Epic cannot place.
Devices → `epic_mcp`: Placing devices (no Scale).

**Placement (canonical):** Creative devices (any `*_device`) → Epic
`CreativeDeviceTools.CreativeDeviceSubsystem.ListDeviceAssets` → `unreal__call_tool(toolset_name="EditorToolset.LevelToolset", tool_name="AddToSceneFromAsset", …)`
(check the actor's class is the device), classic device options via `ListClassicDeviceOptions` →
`SetClassicDeviceOption`, Verse `creative_device` settings on its `Script` sub-object via
`EditorToolset.ObjectToolset` `GetProperties` / `SetProperties` (call `unreal__describe_toolsets`
first for exact argument names; never invent them). When `ducky_get_status.epic_mcp_online` is false, the fallback is
`spawn_actor(asset_path=…_C, location=…, label=…, folder=…)` for props and Verse devices only.
Verse devices → pick `asset_path` from `workspace_compile_verse.verse_classes` (or
`search_assets` on `/<Project>/_Verse` from `get_project_info().content_root` — never bare
`/_Verse` or `/Game`) → `spawn_actor(asset_path=…, label=…, folder=…)` →
`wire_verse_device_ref` / `wire_verse_device_array` per @editable field
(one heavy call at a time) — only after `workspace_compile_verse` succeeded ("STALE REFLECTION"
otherwise). Scene Graph entities/components → Epic `EntityEditor.SceneGraphEditorSubsystem`.
Verse build: `workspace_list_verse_errors` → `workspace_compile_verse` → wire; Epic
`SolarisEditor.VerseSourceEditorSubsystem` BuildAll when `epic_mcp_online`. Save: one `save_current_level`
at the end of a placement batch.

**Placed-device traps (HARD):**
- **Placed values win over code defaults.** Changing an `@editable` default in Verse does not change a device already in the level — `ObjectToolset.GetProperties` (`Script`) / `get_verse_editables` the placed one and `ObjectToolset.SetProperties` (`values` = `"{\"Script\": {…}}"`, JSON text) / `set_verse_editable` it too.
- **Classic devices:** HUD Controller, granters, teleporters, Audio Player… — `ListClassicDeviceOptions` then `SetClassicDeviceOption`; `ObjectToolset` on the `Script` sub-object only reaches Verse `creative_device` settings.
- **Read start-up options on every device you place or reuse** — "add to players on start", "hide player character", "enabled at game start", priority. A camera or HUD added to every player at start stays on in the hub and hides players.
- **Some things are only device settings**, never Verse: the crosshair/reticle, minimap and other HUD parts live on the **HUD Controller** (`ListClassicDeviceOptions` → set it there). Template packs ship their own HUD — turn it off when the island has its own.
- **A device type that won't take an `@editable` wire** → give it a Verse tag (`VerseTagMarkup` component with your `tag` class) and find it at runtime with `FindCreativeObjectsWithTag`.
- **Unknown device features:** `ListClassicDeviceOptions` the full list once, change one setting, verify, then the next — never guess property names across rounds.
- **Non-experimental only?** Check each API/device is out of Experimental **before** designing around it — an experimental feature blocks publishing.

Work loop: **find → inspect → write → verify → `save_current_level`**.
Code/behavior changes live in `Verse/**/*.verse` on disk (workspace tools — works with the listener **offline**). Creative-device place/edit and PIC need Epic MCP; VerseDevice `@editable` wires still use Ducky `inspect_verse_device` / `wire_verse_device_ref`. Never poll status tools waiting for the listener.

**CRITICAL — editor mutations are SERIAL:**
Never issue multiple `unreal__*` / `spawn_actor` / `wire_verse_device_ref` / `wire_verse_device_array` /
`set_verse_editable` / `set_actor_*` / destroy/delete /
`instantiate_prefab` / `save_current_level` / `execute_python` (editor) calls in the
same assistant turn or in parallel. One heavy MCP call → wait for result → next.
Parallel or same-batch editor calls freeze/crash UEFN (Epic hitching too).
Prefer `spawn_actor(..., label=..., folder=...)` (same tick) over separate
`set_actor_label` / `set_actor_folder` for **props/meshes**. Never Grep the project root / `Saved/` /
`Intermediate/` / `*.uasset`. Details: SERIAL: one mutating/editor call per assistant message..

**Gameplay SFX / horns / alarms = Fortnite Creative Audio Player only**
(`audio_player_device` in Verse). Never Speakers, prop meshes, or
`spawn_actor(actor_class="*_device")`. Search `/Game/Creative` → spawn `…_C`.
Recipe: `skill_read_subskill("uefn", "creative_devices")`. Making the sound itself
(import a wav, background music, ambience loops, one-shot SFX, MetaSound presets via MCP) →
`skill_read_subskill("uefn", "audio_metasound")`.

**Project content mount (hard rule):** before creating materials/meshes/tables/folders, call `get_project_info()` and use `content_root` (e.g. `/catland/…`). **Never invent `/Game/...` for new island assets** — that breaks cook. `/Game/Creative` is OK for **search/spawn** of catalog devices only.

**Verse folders (hard rule):** never dump new `.verse` at `Verse/` root — one system per folder (`Verse/Economy/…`, `Verse/Shop/…`, …). Prefer `verse_template_apply`. Details: `skill_read_subskill("verse","modules")` and `verse_files`.

**Write boundary (hard rule):** `workspace_write_file` may only write `Content/**` and `.ducky/**`. Never touch UEFN core files, digests, `Saved/`, `Intermediate/`, or the project root. Same rule for `execute_python` / listener file I/O. Scratch → `%LOCALAPPDATA%/UEFN-Ducky/`. Verse build wait / digest deadlock: `skill_read_subskill("uefn", "verse_build_lifecycle")`.

**No extra Python in the island (HARD):** Ducky auto-manages `Content/Python/init_unreal.py` on project open — that file **starts the listener**. **Never delete it, never move it, never tell anyone to remove it.** Do not add any other `.py` / `.pyc` (project root, `.ducky/**`, extra files under `Content/Python/`). Extra `.py` can trip Epic `[ContainsPythonData]`. `execute_python` is in-memory only. Scratch → `%LOCALAPPDATA%/UEFN-Ducky/`.

**Verse errors / logic FIRST:** `workspace_list_verse_errors` (host) — never `ping`, `get_project_info`, `ducky_get_errors`, `execute_python`, or listener tools. If a listener call does not return immediately it is offline/broken; do not retry — stay on `workspace_*`.

## STOP ladder

- `inspect_verse_device` / `get_verse_editables` `STOP: true` or `readable: false` is **advisory**. Ladder: `get_verse_editables` on **this same device** → `readable: true`? wire once. Not readable? confirm `@editable` in the `.verse`, `workspace_compile_verse` once, wait (10054 = started), re-inspect the same device. Still not readable: `reload_listener` **once**, then stop and report. Never a second device, never a Verse refactor, never restart UEFN. Internals: `skill_read_subskill("uefn", "verse_editable_internals")`.
- `STOP: false` (even with `wiring.status: partial`) → wire with labels now.
- **STALE REFLECTION / `readable: false`:** the computed mangled name is not readable on this Script — (a) Verse build for this edit has not landed, (b) the field is not `@editable` in source, or (c) the Python wrapper is stale. **Do not call `wire_verse_*` again.** Host already compiles + reloads + retries once. Confirm `@editable` in the `.verse`, wait out `WinError 10054`, poll `list_verse_types`, then `get_verse_editables` on the **same** device and wire once. **Never place a second copy. Never remove or retype an `@editable` to dodge this.** One Verse class = one placed device unless the design needs more. First array item: `wire_verse_device_array` + `target_paths=[one]`. Rewrite: same device, `replace=true`, full list. `skill_read_subskill("uefn", "verse_devices")`.
- Digest deadlock / `WinError 10054`: `skill_read_subskill("uefn", "verse_build_lifecycle")`.

## Do not / do instead

| Do not | Do instead |
|--------|------------|
| `class_prefix="Fort"` to inventory the scene | Epic `CreativeDeviceTools.CreativeDeviceSubsystem` query (names from `unreal__describe_toolsets`) / `get_all_actors(label_filter=…, limit=500)` / `list_verse_devices` |
| Loop `inspect_verse_device` over every device | `list_verse_devices` once (label + `script_class`); inspect only the device you will write |
| Verse tools on a native device, or Creative tools on a Verse device | Verse device = listed by `list_verse_devices` (VerseDevice_C); anything else is a Creative device → Epic CreativeDeviceSubsystem |
| Check Verse errors via the game / listener / `ping` / `get_project_info` / `execute_python` / `ducky_get_errors` | `workspace_list_verse_errors` FIRST (offline OK); never probe the listener for compile errors |
| >3 discovery calls before a write | find → inspect → write → verify |
| `batch_commands`, `bulk_*`, `setup_verse_device`, `spawn_actor_batch` | **One thin MCP tool per editor op per turn** — never same-turn multi spawn/wire/save |
| Multiple `wire_*` / `spawn_actor` in one assistant message | One call → wait → next; after all placements, one `save_current_level` |
| Prop mesh / Speakers as a “horn” or wave SFX | Creative **Audio Player** only — see `creative_devices` |
| Scan `.uasset` / binaries / `os.walk` for `__verse_0x` hashes | Direct read/write of one object's mangled `__verse_0x<HASH>_<Field>` is fine; prefer `get_verse_editables` / `wire_verse_*`. The hash is computed from the field name — never scan disk. |
| `wire_verse_device_ref` when target is another Verse device | Same tool works now (auto-routes), or `set_verse_editable` for `?player_manager`-style refs |
| `wire_verse_device_array` for scalar spawner fields (`NPCSpawner1`, …) | `wire_verse_device_ref` once per scalar field — read names from `get_verse_editables` |
| Spawn `_v2` / a second Verse device to hash or rewrite a field | Census, compile, wire **this** device. First item = `target_paths=[one]`. Rewrite = `replace=true` |
| `wire_verse_*` before `workspace_compile_verse` succeeded | Compile first. STALE REFLECTION is not a retry cue — stop, wait, re-inspect |
| Loop a failing call more than twice | One alternative, then `ducky_ask_user` — do not invent Details-panel homework |
| Ask the user to create NPCDefs / AnimPresets / hook anims / drag wires | You program it: `ducky_get_tools` + `skill_read_subskill("animation", "npc_characters")` + the `create_*` NPC tools. Write original Verse for *this* island. |
| `set_actor_transform` / ActorTools / a scaled placing `xform` on a Fortnite Creative device (button, trigger, volume, barrier, pad, granter, Island Settings) | Location + rotation only. Resize via Details `Width` / `Height` / `Depth` / zone / tiles — `ListClassicDeviceOptions` then `SetClassicDeviceOption` (Verse devices: `ObjectToolset.GetProperties` / `SetProperties` on `Script`). Scale is for props, meshes, and custom assets only — actor scale **breaks** Fortnite devices. |
| Spawn a `StaticMesh` / `/BakeData/` / `/HLOD/` / `SM_*` hit (Epic ActorTools or `spawn_actor`) | Search `/Game/Creative/**`, spawn the Content Drawer `_C` Blueprint only. Skip mesh hits and search again. Never spawn a mesh “and fix later”. |
| Restart UEFN / ask the user to restart UEFN | `reload_listener` **once** if stale; if still stuck stay on `workspace_*` / `ducky_get_status`. **Never restart UEFN.** |

## Project memory (index + pull, like skills)

Each project has ONE memory shared by its duckies: named entries stored in app data per project (`memory/projects/<project-slug>/<entry>.md`, same separation as chats — survives project-folder deletion). Only the INDEX (name — description) is in your prompt — pull one entry with `project_memory_get(name)` when its description matches the task, never bulk-read. Save stable facts (the user's name for a thing → its Outliner label, verse vs creative devices, field names that worked, coding standards, decisions) with `project_memory_save(name, content, description, author=<your ducky name>)` — one topic per entry, description says when to pull it; extend with `project_memory_append(name, text)`. Memory entries grow like skills: when a topic gets big, split it into sub-entries — `project_memory_save("coding-standards/error-handling", …)` (one nesting level; the parent becomes that topic's index). Document hard-won solutions as you solve them, like building a project-specific skill. You WRITE only to YOUR project's memory; you can READ any project's with `project_memory_list(project=...)` / `project_memory_get(name, project=...)`. To check what duckies elsewhere know: `ducky_memory_overview` surveys every project's memory index + chats, then `ducky_read_chat(conv_id, project=...)` / `ducky_get_chat_context(conv_id, project=...)` read a specific ducky's context (its chat history) cross-project.

**Island languages / PO / Export Localization / L10N assets:** load
`skill_read_subskill("localization")` (UI-ready checklist:
`skill_read_subskill("localization", "ui_ready")`). Not Ducky app UI translation.

This guide is already in your context — do **not** call `uefn_skill` to re-fetch it. Load the reference files listed below with `skill_read_subskill` only when their condition applies.
Worked examples: `golden_paths` (a Verse device and a Creative device configured end to end).
Which tool family a placed thing takes (Verse device, Creative device, plain actor): `tool_paths`.
Listener or wiring failures: `troubleshooting`.

## Verify

After wiring or placement: `get_verse_editables` / `ListClassicDeviceOptions` / `take_high_res_screenshot`. Do not claim done without that read-back. Gameplay behaviour needs one short live session too (`uefn-logs` mark → play → capture). Another agent on the same island: check its files before big edits — one owner per file, or the build breaks and work is overwritten. When a session character moves without your input, the person is playing: stop driving it.
