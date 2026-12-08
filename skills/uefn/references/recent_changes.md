---
description: "What changed recently in UEFN / Fortnite and which skill covers each item — how to see the changes of the installed build (verse_digest_changes), then the Dec 5 2026 update (UEFN 44): SpatialMath migration to /Verse.org/SpatialMath, Map API, health & damage and cameras out of Experimental, Scene Graph input and navigation (Experimental), perception handles, skeletal meshes as mesh components (_asset), UI module clash, entity names, component reparenting error, private loot pool fields, BitShiftLeft / BitShiftRight, first over a generator, custom player outfits / Cosmetic API / character templates, new Conversations model, Verse Debugger, pawn origin, Epic MCP execute_python / device tools / renames; earlier: loot pools, perception, camera modifier pieces, modifier order, Day Sequence device from Verse, movement components, input actions, Fab toolset, PCG, quests (Progression API), Health & Damage Pipeline, subscribable events, clock / timer / playable, tags on creative objects, held-item poses, Teleporter props, vehicle fuel, Epic MCP toolset names + profiling / PCG / Sequencer / MetaSound / Prefab / Scene Capture toolsets, Creator Portal Technical tab, Verse asset redirectors, Data Recovery, Gaussian splats, USD import, breaking changes and known issues"
metadata:
  order: 0
  label: "Recent changes and where they are covered"
  default_enabled: false
  load_condition: "The user asks what is new or what changed in UEFN / Fortnite / the latest update / release notes, pastes release notes, or asks about something a recent update changed (UEFN 44 / the Dec 5 2026 update, SpatialMath deprecation, Forward/Left/Up, Map API, minimap layers, health pipeline publishable, camera far clipping or dampen modifiers gone, Scene Graph input, FindPath, perception entity_handle, SK_ _asset error 3509, UI module 3588, entity naming, custom outfits, Cosmetic API, gemma-4-26b-npc-v1, Verse Debugger, execute_python, loot pools, perception, camera modifiers, day sequence, PCG, quests / Progression, health pipeline, Subscribe on events, timers, tags, MCP toolset names, profiling, Creator Portal Technical, redirectors, Data Recovery, a new Verse compile error after an update)"
---

# Recent changes and where they are covered

**The installed build is the truth, not this page.** This page is written by hand and goes
stale with every Fortnite update.

1. `verse_digest_changes()` lists what the newest build on this PC added, removed and changed
   in the Verse API, and what is no longer experimental. Use it first, every time.
2. `get_verse_api("<name>")` for a definition; `unreal__list_toolsets` /
   `unreal__describe_toolsets` for the Epic MCP tools that exist right now.
3. A name with `@experimental` above it in the digest blocks publishing. No page here decides
   that: the digest does.
4. When the user pastes release notes, map each item to a row below or to a skill with
   `skill_search`; if none covers it, read the digest and build from that.

## Newest

### UEFN 44 (Dec 5 2026)

| Change | What it is | Skill |
| --- | --- | --- |
| **SpatialMath migration** | `/UnrealEngine.com/Temporary/SpatialMath` (X/Y/Z) deprecated for `/Verse.org/SpatialMath` (Forward/Left/Up; Left = -Y for positions, not scales). Epic APIs take both now (`TeleportTo`, `Respawn(Transform)`, `SpawnProp`, `GetGlobalViewTransform`, `keyframe_delta.DeltaTransform`); the old module warns from UEFN 45, when persisted `vector3` fields may be retyped | verse `spatial_math_migration` (rule in verse SKILL.md) |
| `vector2` / `vector2i` moved | now in `/UnrealEngine.com/Temporary/UI` (old names still work); known issue: that import + the old SpatialMath = ambiguous `Distance` | verse `spatial_math_migration`, `compile_errors` |
| **Map API** | `/Fortnite.com/UI/Map`: `map_layer` per `agent_group` (View, Appearance, Priority), `AddMapLayer` / `RemoveMapLayer` / `GetMapLayers`, capture / texture / material sources, per-player appearance; cleared each round; `Map` / `UI` name clash | verse `map_api` |
| **Health & damage out of Experimental** | publishable; NPC prefab starting / max Overshield, Shield, Health; weapon damage reaches components on the hit entity and its prefab; pools only in code (`GetHealthPools`, `AddHealthPool` …; saved Details pools dropped); contributors → `Participants`; wildlife ignores pool changes | verse `sys_health_pipeline` |
| **Cameras out of Experimental** | camera API, modifier stacks and pieces publishable; physical camera `ISO`, `ShutterSpeed`, `FocusDistance`; `FarClippingPlaneDistance` and Far Clipping removed, `NearClippingPlaneDistance` optional; dampen translation / rotation modifiers removed; Field of View modifier (Experimental); user modifiers implement `modifier(camera_state)` | scenegraph `cameras` |
| **Scene Graph input** (Experimental) | entities subscribe to player input, `OnReceive`; Modal / Menu / HUD / Game priorities; server only; Move's Left positive to the right; `AddMapping` | scenegraph `input` |
| **Navigation** (Experimental) | `FindPath` → `navigation_path` (ground segments, same frame, doesn't move), `StaleEvent` | scenegraph `navigation` |
| Perception handles | `DetectedEntity` is an `entity_handle`; Emitter / Detector handles; `GetCurrentSightData` on the detector handle; `MakeEntityHandle`; `HalfAngle` up to pi | scenegraph `perception` |
| **Skeletal meshes as mesh components** | Project Settings → Verse, on for new projects, irreversible: component `SK_X`, asset `SK_X_asset`; old references → 3509 | scenegraph `components`; verse `compile_errors` |
| `UI` module in `/Verse.org/SceneGraph` | a project module / folder named `UI` → 3588 ambiguous identifier | verse `compile_errors` |
| Entity / prefab names | must be Verse identifiers (`Door_01`); existing names keep working; enforcement coming | scenegraph SKILL.md |
| Component reparenting | adding / moving a component to another entity logs `LogEntity: Error`; will fail later | scenegraph `components` |
| Pawn entity origin | island setting: Ground (new islands) / Center (existing) | scenegraph SKILL.md |
| Loot pools (Experimental) | `Options` / `SourceLootPools` private → `AddOption`, `GetOptions`, `AddLootPool`, `RemoveLootPool`, `GetLootPools` | verse `sys_loot_pools` |
| Language | `BitShiftLeft[Value, Count]` / `BitShiftRight[…]` (`<decides>`: square brackets; fail on negative counts); `first` over a generator alone can't be the right side of `set` or a map key (3502) | verse `datatypes`, `compile_errors` |
| **Custom player outfits** | own skeletal mesh on the Fortnite skeleton as the player outfit: outfit prefab + `fort_outfit_cosmetic` + `SetCosmetic`, character templates (Character Template Class), movement components; guard template NPC outfits Experimental; Canvas generates outfits; payout and Game Details rules | scenegraph `custom_outfits`; animation |
| Conversations model | `gemma-4-26b-npc-v1` replaces `gemini-3.1-flash-lite` (retires Feb 28 2027); Persona Modifier model dropdown | `conversations` |
| Verse Debugger (Alpha) | VS Code, Run > Start Debugging / F5, needs a UEFN session with Use Verse VM | verse SKILL.md (error checks) |
| Interactions fixes | interact range matches the prompt; an interactable disabled before the game can be re-enabled; interactables added at runtime work | scenegraph `components` |
| **Epic MCP** | `execute_python` replaces `execute_tool_script` (ProgrammaticToolset retired); devices through `CreativeDeviceTools.CreativeDeviceSubsystem` (`PlaceDevice`, `Get/Set/ListDeviceProperties` removed); renames (`SolarisEditor.VerseSourceEditorSubsystem`, `EntityEditor.SceneGraphEditorSubsystem`); new toolsets (PCG, WidgetFinder agent toolsets, …); unknown arguments refused | uefn `epic_mcp`, `epic_mcp_ops`, `epic_toolsets`, `creative_devices` (details under MCP below) |

### Before that

| Change | What it is | Skill |
| --- | --- | --- |
| **Loot pools** | Weighted loot tables in Verse that return item entities; nested pools; Fortnite's own chest / ammo box / supply drop / food box loot | verse `sys_loot_pools` |
| **Perception** | Entities that see, hear and feel touch: emitter + detector components, filtered subscriptions | scenegraph `perception` |
| **Camera modifier pieces** | Attach to entity, boom arm, offset, collision push, set translation / rotation, panning and dolly framing (dampen pieces later removed). The orbit / fixed angle / fixed point modifiers are gone: build them from the pieces | scenegraph `cameras`, `custom_player_controller` |
| **Modifier stacks run in the order added** | `AddModifier(Modifier)` takes the modifier only; positions are gone (cameras and the damage pipeline) | scenegraph `cameras`; verse `sys_health_pipeline` |
| **Day Sequence device from Verse** | `day_sequence_device`: `Enable` / `Disable` / `FadeIn` / `FadeOut`, time of day, sun, fog, skylight, sky and clouds | verse `devices` |
| Character movement components | `fort_jump_component`, `fort_crouch_component`, `fort_glide_component`, `fort_skydive_component`, `fort_swim_component`, `fort_down_but_not_out_component`: read each with `get_verse_api` | scenegraph `components` |
| Input actions | `Move`, `Interact` and `InteractMapping`; `PointerRotate` (two-finger rotate on touch): check each for `@experimental` | verse `sys_input_devices`; `virtualpointer` |
| HUD Controller touch buttons | **Respect Player Transform** (with Apply Canvas Transform on: your position is the default, a player's own placement wins) and **Override Touch Control Pickup Button** | `virtualpointer` `touch_layout_override`; uefn `creative_devices` |
| Fab toolset in Epic MCP | search Fab and the user's Fab library, listing details and prices, install a listing in UEFN | uefn `epic_toolsets` |
| Playset regenerate | regenerate the open playset level's playset and read what it places, from Python and MCP | uefn `epic_toolsets` |
| Brand content | **Project > Change Brand** opens Add Branded Content or Switch Brand (was a dropdown in Project Settings) | uefn `creator_portal` |
| Shadows of the Abbey | Feature Example island: high-fidelity environment kits that share textures and materials to save memory | leveldesign `content_catalog` |
| Damage pipeline | a zero damage or heal still returns a result and signals `OnDamaged` / `OnHealed` | verse `sys_health_pipeline` |
| Wedge target query | finds Scene Graph entities with no actor behind them | scenegraph `template_abilities` |

## Build with it

| Change | What it is | Skill |
| --- | --- | --- |
| **Progression API out of Experimental** | Quests and objectives publishable: `/Verse.org/Progression` `quest`, `objective`, `quest_participant`, `quest_membership`; `/UnrealEngine.com` `basic_quest`, `has_quest_rewards`, `has_quest_presentation`, `progress_objective` | verse `sys_quests` (linked from `sys_progression`, `sys_architecture`) |
| Progression renames (*not in the notes*) | `JoinQuest` → `Quest.Join(Participant, Info)` returning `result(quest_membership, []quest_error)`; `AbandonQuest` → `Quest.Abandon`; `quest_objective` → `objective`, `SetRequiredCount` → `SetRequiredProgress`; `quest_reward` → `Grant` / `Preview` / `CanReceive`; participant info `Contributes/Observes/Receives` → `Contribute/Observe/Receive`. Old experimental code stops compiling | verse `sys_quests` § migrating, `compile_errors` |
| **Health & Damage Pipeline** (Experimental then; publishable since UEFN 44) | `/UnrealEngine.com/HealthPipeline` `health_component`, pools, damage/healing events and modifiers; Fortnite shield/overshield pools; built-in weapons damage entities; 9 known issues | verse `sys_health_pipeline` (from `sys_damage_health`) |
| **Events are subscribable** | `event(t)` implements `listenable(t)` (`@available`) — `MyEvent.Subscribe(Handler)` works; a hand-written `Subscribe` extension now clashes (delete it). New `proxy_listenable` / `MakeProxyListenable` | verse `events_subscriptions`, `async`, `umg_verse_field_events`, `whats_new` |
| **clock / timer / playable** | `clock`, `SecondsSinceEpochClock`, `playable` (Play / Pause / Resume / Stop + events, `playable_stop_reason`), `timer` (ReferenceClock, PlayRate, Start/EndSeconds, Get/SetSeconds) | verse `sys_rounds_timers`, `sys_time_tracking` |
| `Last[]` | `Array.Last[]`, `Last[OffsetFromLast]` (`<computes><decides>`) | verse `datatypes` |
| Preceding `<final>` field init | a field initialiser may read a preceding `<final>` field (8 limits) | verse `classes` |
| Tags on creative objects | `has_tags` (`@available`; islands uploaded in older builds don't get it), `AddTag` / `RemoveTag` / `ContainsTag` …; `GetTags`, `tag_view`, `tag_search_criteria` deprecated → `FindCreativeObjectsWithTag(tag)` | verse tags page, `devices` |
| `timeline_element` per-agent duration (*not in the notes*) | `SetRemainingDurationForAgent` / `GetRemainingDurationForAgent`; class now `<abstract>` | verse `sys_rounds_timers` |
| `AddMember` / `RemoveMember` (*not in the notes*) | return `result(void, …)` instead of `result(comparable, …)` | verse `compile_errors` |
| `BeginFire` / `EndFire` / `IsFiring[]` (*not in the notes*) | `@available` firing control | scenegraph `custom_weapons` |
| **Held item poses** | `fort_item_owner_pose_modifier_component` on `held_item_template`: fire torch (default), flashlight, map, small / large consumable | scenegraph `held_items` |
| Prefabs inherit their parent class | `pistol_template`, `assault_rifle_template`, `sub_machine_gun_template`, `shotgun_template`, `held_item_template` are no longer `<final>`; a prefab is its parent's subclass in Verse | scenegraph `custom_weapons`, `custom_items`, `held_items` |
| **Teleporter + props** | `Teleport` / `Activate` with a `creative_prop`, `TeleportPropEvent`, `EnterPropEvent`, `enableable`, physics props | verse `devices`; uefn `creative_devices` |
| **Vehicle fuel** | `SetFuelRemaining`, `SetFuelUsageDriving/Boosting/Idle`; `GetFuelRemaining` / `GetFuelCapacity` return -1.0 with no fuel | verse `devices` |
| `SprintedEvent` | fires on sprint input change (was movement start/stop) | verse `devices` |
| Interactable hold logic | `OnStarted` now at hold start; move completion logic to `SucceededEvent` | scenegraph `components` |
| **Scene Graph cameras** | angles in **radians**, `FieldOfView` (was `FieldOfViewDegrees`), modifier layers, user modifiers run on the server; `camera_body` / `camera_lens` not `<final>`; `has_camera_modifier` removed; `GlobalModifierPosition` / `VisualModifierPosition` removed | scenegraph `cameras`, `custom_player_controller` |
| Scene Graph handles (*not in the notes*) | `entity_handle`, `component_handle(t)`, `mesh_part_handle`; Source/TargetMeshHandle on hit and overlap results | scenegraph `components`, `movement_transforms` |
| Same-frame overlap / sweep | results valid the same frame — drop the `Sleep(0.0)` workaround | scenegraph `movement_transforms` |
| No proxy actors | the editor works with entities directly; advice that finds entities through proxy actors is stale | scenegraph `editor_tools` |
| **Scene Graph performance** | cheaper bulk spawning, cheaper moves, the server skips unmoved entities, less reinstancing on compile / push, faster mass deletes, less client memory for many Verse objects / material properties, better memory tracking. Some gains need a **new cook** | scenegraph `SKILL` (performance), uefn `profiling` |
| `weak_map` limit 4 → 6 | per island persistent `weak_map`s | verse `persistence` |
| Asset modules default to project-wide | Verse modules with reflected assets are project-accessible by default | verse `modules` |
| NPC actions (*not in the notes*) | `npc_actions_component` (`NavigateTo`, `Focus`, `Idle`, …), `guard_actions_component` (`Tether`) replace deprecated NPC calls | npc-ai pack; verse `devices` § NPC |
| HUD Controller | per-button **Apply Canvas Transform** (separate from Override Icon); **Interact + Pickup** override (shared, static); layout data scales buttons | uefn `creative_devices` |
| Cinematic Sequence device | `GetSequenceLength()<transacts>:float` | uefn `creative_devices`; animation |
| **PointerZoom publishable** | pinch-to-zoom, also mouse wheel and right stick; **touch values 50× larger** (retune thresholds) | `virtualpointer` |
| Safe Zone widget | UMG safe-area container | verse `umg_layout`, `umg_palette` |
| **PCG in UEFN** | PCG graphs on actors (PCG Component), PCG Library, deterministic seeds; MCP PCG toolset | leveldesign `procedural_generation`; uefn `epic_toolsets` |
| **Gaussian splats** (Experimental) | PLY / SPZ import as photoreal backdrops, all platforms | leveldesign `content_catalog` |
| Frenzy Fields | Floor / Wall / Roof / Props galleries, Fields + Barn prefabs | leveldesign `content_catalog` |
| **Chaos outfit / cloth in Dataflow** | make cloth and MetaHuman clothing in UEFN | metahuman `assemble_uefn_export` |
| **USD import (Interchange)** | `.usd/.usda/.usdc/.usdz` → meshes, materials, textures, skeletal anims; no USD export | modeling import |
| Animation | RigMapper preview panel; Control Rig Dynamics convex collider / confiner | animation |
| Materials | Verse material inheritance, RVT displacement, Substrate SLW in RT | materials |

## MCP

| Change | Skill |
| --- | --- |
| **Toolsets renamed (breaking):** `editor_toolset.toolsets.{actor,asset,scene,…}` → `EditorToolset.{Actor,Asset,Level,…}Toolset` with PascalCase tools (`SceneTools.add_to_scene_from_class` → `LevelToolset.AddToSceneFromClass`, arg `actorType`); `ValkyrieToolset.{Device,Session}Toolset` → `ValkyrieFortniteToolset.*`; `SolarisEditor.VerseSourceEditorSubsystem`; `ConsoleToolset.LogsToolset`; Python toolset `EnablePythonForMainProject` | uefn `epic_toolsets` (rename table), `epic_mcp` |
| New toolsets: PCG + PCGSpatial, 7 Sequencer, MetaSound authoring, SoundWave, Prefab, Scene Capture, Curve Atlas, Player State, Insights (Target / Timing / Memory Snapshot), Spatial Profiler, UMG Debug, Widget Static Analysis, Agent Skills, Python Scripting, Geometry | uefn `epic_toolsets` |
| **Profiling via MCP**: Timing / Verse Insights, Memory Snapshot, Spatial Profiler | uefn `profiling`, `profiling_mcp`, `profiling_fixes` |
| Cinematics (Sequencer), MetaSound audio, IK Retargeter (in the notes; no IK Retargeter toolset in the live list) | uefn `epic_toolsets`; animation; uefn `audio_metasound`, `creative_devices` (audio) |
| Batching through `execute_python` + `call_tool` (UEFN 44 removed `ProgrammaticToolset`; raw `unreal` Python stays last resort) | uefn `epic_mcp`, `epic_mcp_ops` |
| **UEFN 44 device tools:** `CreativeDeviceTools.CreativeDeviceSubsystem` (`ListDeviceAssets`, classic options, event bindings); placing = `LevelToolset.AddToSceneFromAsset`; Verse device settings = `ObjectToolset` on `Script`; `PlaceDevice` / `Get/Set/ListDeviceProperties` removed | uefn `epic_mcp`, `creative_devices` |
| **UEFN 44 renames:** `SolarisEditor.VerseSourceEditorSubsystem` (was `VerseToolset.VerseToolset`, `Grep` → `SearchFiles`), `EntityEditor.SceneGraphEditorSubsystem` (was Entity / Prefab toolsets, `FindEntities` → `ListEntities`, component properties via `ObjectToolset`), meta-tools `describe_toolsets` / `describe_tools`; unknown arguments are refused | uefn `epic_mcp`, `epic_toolsets`; scenegraph `editor_tools` |
| **UEFN 44 new toolsets:** Verse tags (`VerseTagsEditor.VerseTagsEditorSubsystem`), Memory Calculation, WidgetFinder, Input (PIE input), PCG editor subsystem, Unreal Assistant context, 51 Epic agent skills (`AgentSkillToolset.ListSkills`) | uefn `epic_toolsets` |
| MCP settings in **Editor Settings** (not per project), Start / Stop, config setup button, server instructions, image content, auto-start fix | uefn `epic_mcp` |

## Publishing and Creator Portal

| Change | Skill |
| --- | --- |
| **Projects > Technical**: Client (Client Crashes, Hitch Rate, Missed Frames) and Server (Frame Time 33.3 ms, CPU 75%, Memory GB; P95 / median; version markers) | uefn `creator_portal` |
| Rejection explanations with gameplay video, image preview, reviewed thumbnail, audio | uefn `creator_portal` |
| Memory on every cook, real units (MB), per-asset breakdown, thermometer gone | uefn `creator_portal`, `profiling` |
| Progression API and PointerZoom publishable; Health Pipeline and cameras publishable since UEFN 44 | verse `sys_quests`; `virtualpointer`; verse `sys_health_pipeline`; scenegraph `cameras` |
| Custom player outfits: declare them in Game Details; islands that replace players' outfits lose engagement payout eligibility while that release is live (grace to Mar 31 2027 for islands published before Dec 5 2026); never sell outfits in-island (rule 1.23) | scenegraph `custom_outfits` |
| EDC feedback form (separate from bug reports) | uefn `creator_portal` |

## Editor

| Change | Skill |
| --- | --- |
| **Verse asset redirectors** (Project Settings → Reflect UE Redirectors into Verse Manifest): old names become deprecated aliases; Replace References / Force Delete | uefn `verse_build_lifecycle` |
| **Data Recovery**: objects with a missing Verse class become placeholders and **block saving** until fixed (Tools → Data Recovery) | uefn `verse_build_lifecycle` |
| Verse diagnostics for packages incremental compilation skipped | uefn `verse_build_lifecycle` |
| Python in **Editor Preferences**, enabled **per project** (Ducky's `init_unreal.py` needs it) | uefn `troubleshooting` |
| Live edit: entity prefab assets, snap tools, Blocking / Post Process volumes (Water Body Exclusion still needs push) | uefn `troubleshooting`; scenegraph `editor_tools` |
| `ValkyrieMap=` command line overrides the startup map | uefn `troubleshooting` |
| Compact connectivity HUD | uefn `fortnite_client` |
| Profiling: Verse Insights in Timing Insights (Server target, Use Verse VM), Memory Snapshot filters, mobile profiling, Quick Find | uefn `profiling`, `verse_insights` |
| Editor QoL: copy/paste vectors and transforms as Verse literals (LUF ↔ engine), custom grid transform, actor picker picks entities, performance-validation Content Browser filters, Lumen in the Prefab Editor | scenegraph `editor_tools` |
| Lore: VS Code diff for `.uefnproject` / `.verse` / `.uplugin`, no 24 h reminder, `Lore.vsix`, Branch Explorer fixes | uefn `troubleshooting` |

## Fixes worth knowing

`InvalidIslandVersionOnServer` after version history changes · launch stuck on an idle
client · persistence item duplication on multi-disconnect · JSON parser near 32-bit int max
(verse `persistence`) · `FindEntitiesWithComponent` / `FindComponents` missing components
added in lifetime functions · `Enable()` starting sound / particles with AutoPlay off ·
`basic_interactable_component.Cooldown` with a Duration · `interaction_component.Disable()`
still prompting · Verse class object editables now independent per prefab instance · crash
assigning a device to an optional `@editable` on a Verse component · pasting a device shared
its `@editable` device reference with the original · `SetPresentableToPlayers` across entities ·
Social Synergy API outside edit sessions · Virtual Pointer with a PS5 controller · Pickaxe
emote damage while disabled · migrated assets missing until restart · VFX via Sequencer ·
undo push flag, voice-mute crash, live-edit entity placement error, World Partition client
edits · in-game UI (split-screen transactions, disabled custom buttons, in-world UI order) ·
audio (streaming subtitles wait for play, Windows mic list) · Python `unreal.Array` / `Set`
in-place ops returned None, `>=` acted like `>` (uefn `epic_mcp_ops`).

## Known issues

| Issue | Workaround | Skill |
| --- | --- | --- |
| Scene Graph camera director not found on a play server; `GetComponent[camera_director_component]` fails | private-only `using { /Fortnite.com/SceneGraphCameras }`; Third Person Controls device for interaction | scenegraph `cameras` |
| Health Pipeline: rockets ricochet, lightweight projectiles, some weapons (Flare Gun), lingering AoE once, physics collisions, healing items, hit FX, no team filtering, zero-delta entries; wildlife ignores pool changes and shields; health component only on NPC templates (not vehicles or building props) | see the page | verse `sys_health_pipeline` |
| Adding a component that already belongs to another entity logs an error (future: fails) | create a new one per entity | scenegraph `components` |
| `/UnrealEngine.com/Temporary/UI` + old SpatialMath in one file: ambiguous `vector2` `Distance` | drop the old import or qualify `(/UnrealEngine.com/Temporary/UI:)Distance` | verse `spatial_math_migration` |
| A project `Map` definition or `UI` module breaks code importing `/Fortnite.com/UI` | rename or qualify | verse `map_api`, `compile_errors` |
| Entity input: consuming doesn't stop Fortnite's own controls; `=` on actions can fail; server only | see the page | scenegraph `input` |
| Cameras: player facing and interaction distance still follow the Fortnite camera | Third Person Controls device for interaction | scenegraph `cameras` |

## Upgrade notes (breaking)

| Break | Fix | Skill |
| --- | --- | --- |
| `SK_X` skeletal mesh references → 3509 after *Use Skeletal Meshes as Mesh Components* | `SK_X_asset` for the asset | scenegraph `components`; verse `compile_errors` |
| Project module / folder `UI` → 3588 with `/Verse.org/SceneGraph` | qualify with the project path | verse `compile_errors` |
| `set Y = first{X : Xs}` / `first` as a map key → 3502 | bind it to a local first | verse `compile_errors` |
| Persisted `vector3` retyped to `/Verse.org/SpatialMath` → V3645 | keep the old type until UEFN 45 | verse `spatial_math_migration` |
| Perception `DetectedEntity` / `Emitter` / `Detector` are handles; `GetRepresentedEntity` returns `entity_handle` | `GetEntity[]`, `GetComponent[]`, `MakeEntityHandle` | scenegraph `perception` |
| Health pools set in Details / archetypes dropped; `Contributors` → `Participants` | add pools in code | verse `sys_health_pipeline` |
| `weighted_loot_pool.Options` / `basic_lootable_component.SourceLootPools` private | `AddOption` / `AddLootPool` and getters | verse `sys_loot_pools` |
| `FarClippingPlaneDistance`, dampen camera modifiers removed; subclassing `camera_modifier` restricted | drop them; `modifier(camera_state)` | scenegraph `cameras` |
| UMG view bindings with a split struct pin stopped updating (widgets saved before UEFN 44) | in View Bindings re-split the pin or remove orphaned pins, reset values, compile, save | verse `umg_view_bindings` |
| Own `Subscribe` extension on `event` → ambiguous overload | delete it; use the built-in `Subscribe` | verse `events_subscriptions`, `compile_errors` |
| `FieldOfViewDegrees`, degree angles on cameras | `FieldOfView`, radians | scenegraph `cameras` |
| `GlobalModifierPosition` / `VisualModifierPosition` removed | modifier layers | scenegraph `cameras`; verse `compile_errors` |
| Asset module accessibility clash (modules with reflected assets no longer need an accessibility specifier, so more identifiers are visible across the project) | add qualifiers or adjust your `using` paths (3588 ambiguous identifier) | verse `modules`, `compile_errors` |
| Material inheritance: qualified member access `Value.(Class)Member` fails with "unknown member" when `Member` moved to a parent class; same-name extension methods on material classes that now inherit from each other conflict | remove the qualification (`Value.Member`) or name the **parent** class that now declares the member; extension methods: delete the child's if identical, else rename (rename all to surface every call site; fix children before parents) | materials `runtime_materials_verse`; verse `compile_errors` |
| Experimental Progression code (`JoinQuest`, `quest_objective`, …) | migrate to the renamed API | verse `sys_quests` |
| Touch values 50× larger | retune thresholds | `virtualpointer` |
| MetaHuman normals are no longer recalculated automatically when you assemble a character from MetaHuman Creator | if the existing normals are wrong, assemble again (the separate Interchange DNA Import Settings option only turns normal recalculation off) | metahuman `assemble_uefn_export` |
| Epic MCP older-build toolset / tool names | current names | uefn `epic_toolsets` |

Compile-probe error codes for each break: verse `compile_errors`. Roadmap: Epic's UEFN roadmap
page.
