---
description: "Native Creative device workflows — classic device options (ListClassicDeviceOptions / SetClassicDeviceOption), place-in-level golden path, Fortnite Audio Player for SFX/horns, Teleporter props + TeleportPropEvent, HUD Controller Interact/Pickup override and per-button Apply Canvas Transform, Cinematic Sequence GetSequenceLength, MetaSound via MCP"
metadata:
  order: 4
  label: "Creative devices"
  default_enabled: false
  load_condition: "Configuring a native Creative device (granter, button, spawner, teleporter, audio player…) or placing devices / horns / SFX in the level"
---

## Native Creative devices (Epic `CreativeDeviceTools.CreativeDeviceSubsystem`)

Epic-built devices: item granters, conditional buttons, player spawners,
teleporters, timers, **Audio Players**, etc.

**Prefer nested Epic UEFN MCP** (`skill_read_subskill("uefn", "epic_mcp")`):

```
unreal__describe_toolsets({ "toolset_names": ["CreativeDeviceTools.CreativeDeviceSubsystem"] })
unreal__call_tool({
  "toolset_name": "CreativeDeviceTools.CreativeDeviceSubsystem",
  "tool_name": "ListDeviceAssets",   # or ListClassicDeviceOptions / SetClassicDeviceOption / event bindings
  "arguments": { … }                 # use refPath objects from prior Epic returns
})
```

Placing one is `EditorToolset.LevelToolset.AddToSceneFromAsset` with the `assetPath`
`ListDeviceAssets` gives (XYZ location/rotation, omit Scale) — `epic_mcp`: Placing devices.

**Settings:** classic (Blueprint) devices — granters, buttons, teleporters, Audio
Player, HUD Controller, Island Settings … — use `ListClassicDeviceOptions(devicePath)` then
`SetClassicDeviceOption(devicePath, optionName, value)` (validated like the Details panel:
inactive options and unlisted values are rejected; `GetClassicDeviceOptionValues` when
`allowedValues` is left out). **Verse `creative_device`** settings live on its `Script`
sub-object: `EditorToolset.ObjectToolset` `GetProperties({"instance": {"refPath": <device>}, "properties": ["Script"]})` /
`SetProperties({"instance": {"refPath": <device>}, "values": "{\"Script\": {…}}"})` (`values` is JSON text; `epic_mcp`).

The old Ducky Creative-device find/inspect/set tools were pruned and no longer exist.
Call `unreal__describe_toolsets` first to read the exact argument names — never invent them.
If `ducky_get_status.epic_mcp_online` is false or an Epic call errors twice, degrade:
`spawn_actor(asset_path=…, location=…, label=…, folder=…)` places props and Verse devices
and you finish the task — never "offline → stop".

Prefer **Fortnite Creative devices** from `/Game/Creative` (or
`/Game/Creative/Devices`) for gameplay devices. Confirm Blueprint with
`ListDeviceAssets` → Epic `AddToSceneFromAsset` (or Ducky `spawn_actor(…_C)` for props only —
skip `StaticMesh` / `/BakeData/` / `/HLOD/` / `SM_*` hits; never spawn a mesh “and fix later”).

**Never scale Fortnite Creative devices (HARD).** Actor `scale` / `set_actor_scale3d`
/ Epic ActorTools scale / a scaled `xform` when placing **breaks** buttons, triggers, volumes,
barriers, pads, granters, Island Settings. Place with location + rotation only —
**omit Scale**. To resize, `ListClassicDeviceOptions(devicePath, nameFilter="Width")` then
`SetClassicDeviceOption` (its `Width` / `Height` / `Depth` / zone / tiles options). Location and rotation via
`set_actor_transform` are fine. Scale is for props, meshes, and custom assets only.

**SERIAL:** one heavy MCP call → wait → next (never same-turn multi spawn/wire).
See SERIAL: one mutating/editor call per assistant message..

| Job | Tool |
|-----|------|
| Discover assets | Epic `ListDeviceAssets` |
| Place | Epic `LevelToolset.AddToSceneFromAsset` (`assetPath` from `ListDeviceAssets`) |
| Read ToyOptions | Epic `ListClassicDeviceOptions` (Verse device: `ObjectToolset.GetProperties` on `Script`) |
| Write | Epic `SetClassicDeviceOption` (Verse device: `ObjectToolset.SetProperties` `values` = `"{\"Script\": {…}}"`, JSON text) |
| Event graph | Epic `ListEventBindings` / `AddEventBinding` / … |

**Do not** use VerseDevice `@editable` tools for ToyOptions (e.g. granter item list).

**Island Settings:** same Epic CreativeDeviceSubsystem path; load
`skill_read_subskill("islandsettings", "session_setup")`.
Rule: `MaxPlayers = N` requires **N Player Spawn Pads**.

## Verse `*_device` name ≠ placeable Blueprint

`teleporter_device`, `button_device`, `item_granter_device`, … are **Verse API types** (digests / `@editable` typing). They are **not** `spawn_actor` class names.

| Job | Tool |
|-----|------|
| Learn API / events | `search_verse_digest(query="teleporter")` → `get_verse_api(name="teleporter_device")` |
| Place in level | Epic `CreativeDeviceTools.CreativeDeviceSubsystem` `ListDeviceAssets` → `EditorToolset.LevelToolset.AddToSceneFromAsset`; offline fallback: `search_assets(search="…", directory="/Game/Creative")` → `spawn_actor(asset_path="…_C")` |

**Props / Prefabs / full Creative catalog** (walls, Sets, Content Drawer map): not this
file — `skill_read_subskill("leveldesign", "content_catalog")`. Device **API types** are
all listed via digests: `list_verse_types(digest="fortnite", kind="class", name_filter="_device")`.

## Place devices in the level (golden path)

When the user says **place / add / put** triggers, granters, teleporters, spawn pads — **do it immediately** with defaults. Prefer Epic CreativeDeviceSubsystem:

```
unreal__describe_toolsets({ "toolset_names": ["CreativeDeviceTools.CreativeDeviceSubsystem"] })
unreal__call_tool({
  "toolset_name": "CreativeDeviceTools.CreativeDeviceSubsystem",
  "tool_name": "ListDeviceAssets",
  "arguments": {}
})
unreal__call_tool({
  "toolset_name": "EditorToolset.LevelToolset",
  "tool_name": "AddToSceneFromAsset",
  "arguments": { "assetPath": "<assetPath>", "name": "Hub_Granter_1", "xform": { "translation": {…}, "rotation": {…} } }   # XYZ — omit Scale
})
# check ObjectToolset.GetClass({"instance": <actor ref>}) is the device, not FortStaticMeshActor (epic_mcp: Placing devices)
```

Props-only fallback (not Creative ToyOptions): `search_assets` under `/Game/Creative` → spawn only `BlueprintGeneratedClass` `_C` paths (`spawn_actor(asset_path="…_C", label=…, folder=…)`). Skip mesh / BakeData / HLOD hits. Never `spawn_actor(actor_class="*_device")`.
Use separate `set_actor_label` / `set_actor_folder` only when renaming an existing actor.
Nested folders by area/system (`Hub/Spawners`, `Hub/Teleporters`, `Area1/Combat`).

**Granters:** Epic `ListDeviceAssets` → pick the Item Granter asset → `AddToSceneFromAsset` → `SetClassicDeviceOption` per option. Offline fallback: `search_assets(search="Item_Granter", directory="/Game/Creative")` → `spawn_actor(asset_path="…BP_Creative_Item_Granter…_C", …)` (full `_C` suffix from the search hit).

**Granter driven from Verse:** `GrantItem(Agent)` grants the current item;
`CycleToRandomItem(Agent)` / `CycleToNextItem(Agent)` only **select** the next
item unless the granter's **Grant on Cycle** option is on — set it with
`SetClassicDeviceOption` on every granter Verse cycles, or nothing is granted.
Random loadouts: one granter per slot (several items each, Grant on Cycle on),
cycled once each from the Verse handler.

**Teleporter (built-in Creative device):**

```
search_verse_digest(query="teleporter")   # optional — confirms teleporter_device API
unreal__describe_toolsets(toolset_names=["CreativeDeviceTools.CreativeDeviceSubsystem"])   # exact argument names — never invent them
unreal__call_tool(toolset_name="CreativeDeviceTools.CreativeDeviceSubsystem", tool_name="ListDeviceAssets", arguments={})
# → Creative Teleporter device asset (not Athena B_Teleporter gadgets)
unreal__call_tool(toolset_name="EditorToolset.LevelToolset", tool_name="AddToSceneFromAsset", arguments={"assetPath": …, "name": …, "xform": …})  # ONE call, wait
unreal__call_tool(toolset_name="CreativeDeviceTools.CreativeDeviceSubsystem", tool_name="SetClassicDeviceOption", arguments={…})  # after ListClassicDeviceOptions; one option per call
save_current_level()
```

Offline fallback only (`epic_mcp_online` false or Epic errored twice):
`search_assets(search="Teleporter", directory="/Game/Creative", limit=10)` →
`spawn_actor(asset_path="…/BP_Creative_Device_Teleporter.BP_Creative_Device_Teleporter_C", location=[x, y, z], select=false, label="Hub_TP_Area1", folder="Hub/Teleporters")`
→ `save_current_level()`. Bare `search="Teleporter"` without `directory="/Game/Creative"` hits Athena gadgets — wrong family.

### Audio Player (horns / wave SFX / alarms) — hard rule

Making the sound asset first (import a wav/mp3, music, ambience loop, one-shot, MetaSound
presets via MCP, tested results): `skill_read_subskill("uefn", "audio_metasound")`.

Gameplay SFX = Fortnite Creative **Audio Player** only (`audio_player_device` in
Verse). **Never** Speakers, prop “horn” meshes, or Scene Graph `sound_component`
as the primary path.

```
unreal__describe_toolsets(toolset_names=["CreativeDeviceTools.CreativeDeviceSubsystem"])   # exact argument names — never invent them
unreal__call_tool(toolset_name="CreativeDeviceTools.CreativeDeviceSubsystem", tool_name="ListDeviceAssets", arguments={})
# pick the Creative Audio Player device (not a prop kit / Speakers)
unreal__call_tool(toolset_name="EditorToolset.LevelToolset", tool_name="AddToSceneFromAsset", arguments={"assetPath": …, "name": …, "xform": …})  # ONE call, wait
unreal__call_tool(toolset_name="CreativeDeviceTools.CreativeDeviceSubsystem", tool_name="SetClassicDeviceOption", arguments={…})  # sound / play options, one at a time
# wire to Verse ONE field per turn (workspace_compile_verse must have succeeded first):
wire_verse_device_ref(actor_path="<VerseDevice>", field="HordeHornAudio", target_path="<AudioLabel>")
save_current_level()   # once, at the end of the batch
```

Offline fallback only: `search_assets(search="Audio", directory="/Game/Creative", limit=15)` →
`spawn_actor(asset_path="<AudioPlayer>_C", location=[x,y,z], select=false, label="Hub_Horn", folder="Hub/Audio")`.

Never `spawn_actor(actor_class="audio_player_device")`.

### First Person Camera + Unarmed (FPS melee)

Verse type `gameplay_camera_first_person_device`. Place it like any other
Creative device: `ListDeviceAssets` → pick the **First Person Camera** asset →
`AddToSceneFromAsset` (location/rotation only — **never scale**). Never
`spawn_actor(actor_class="gameplay_camera_first_person_device")`.

Punch / unarmed melee is **not** a device and **not** a custom montage. Grant
`Unarmed_Creative_V1_Common{}` via `AddItemDistribute` (`skill_read_subskill("scenegraph", "itemization")`).

### Player Movement Device caps

ToyOptions via `ListClassicDeviceOptions` / `SetClassicDeviceOption` — **never scale**
the device. New maxima (values above the old caps are at-own-risk):

| ToyOption | Old cap | older-build max |
|-----------|---------|-----------|
| Sprint Maximum Speed | 2,000 | **11,000** |
| Tactical Sprint Speed Multiplier | 5 | **20** |
| Maximum Acceleration | 1,000 | **10,000** |

`ListDeviceAssets` once for the Content Drawer **Player Movement Device** `*_C`.
The Verse type `movement_modulator_device` is the speed modulator — do **not**
assume it is the Player Movement Device until the asset name matches.

**Wire to Verse device:** after placement, wait → `inspect_verse_device` →
`wire_verse_device_ref(actor_path="MyDevice", field="SomeTriggerField", target_path="MyTrigger_1")` —
**one field per turn**.

## Device changes

- **Teleporter + props (Verse):** `teleporter_device.Teleport` / `Activate` take a
  `creative_prop`; `TeleportPropEvent` fires when a prop teleports. The device implements
  `enableable`, teleports physics props moved by Verse, and has **On Teleported Prop** /
  **On Enter Prop** events for device wiring. API: `get_verse_api(name="teleporter_device")`.
- **HUD Controller:** **Interact** and **Pickup** can be overridden; they share one
  contextual action, so one override applies to both and is static. **Apply Canvas
  Transform** now works **per button** (on = your position wins over the player's layout;
  off = keep the player's layout, still apply your icon) and no longer resets the rest of
  the player's custom layout; it is separate from **Override Icon**. Custom HUD layout data
  now affects button scale.
- **Cinematic Sequence device:** `GetSequenceLength` in Verse.
- **Audio:** sound waves and MetaSounds can be made through MCP
  (`EditorToolset.SoundWaveToolset.ImportFile` → `MetaSoundToolset.MetaSoundAuthoringToolset`
  preset builders; `BuildToAsset` failed in live tests) — `audio_metasound`; play them with the
  **Audio Player** device as above.
- Fixed: pasting a device that has an `@editable` device reference no longer shares that
  reference with the original — after copy-paste, re-check the copy's wires once.
- Fixed: `SprintedEvent` fired on movement start/stop instead of sprint input changes;
  Pickaxes with built-in emotes could damage while Pickaxes were disabled.

## Device fixes

- **Guard Spawner** keeps the weapons you assign in the editor (it used to remove them).
- **Shock Rocks** no longer destroy structures when Environmental Damage is off.
- The vehicle exit key shows as bound on keyboard and mouse.
- **HUD Controller** touch layouts (Touch Control Layout Override, Apply Canvas
  Transform): virtualpointer `touch_layout_override`.

## Racing without the Rocket Racing template

Rocket Racing **template** islands were unpublished and cannot be
updated. Build racing with the migrated tools on a normal island: **Track Spline
Tool**, **Boost Pads**, **Volume Hazards**, vehicle **Spawner** devices (find
them with `ListDeviceAssets(nameFilter=…)`). Converting an old island:
`creator_portal`.
