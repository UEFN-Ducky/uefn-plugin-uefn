---
description: "Nested Epic UEFN MCP — Settings label, Editor Settings (Start/Stop, config setup), the bridge meta-tools, key toolsets (about 100 toolsets in UEFN 44, renamed on older builds — full catalog in epic_toolsets), placing devices, batching with execute_python"
metadata:
  order: 0
  label: "Epic UEFN MCP"
  default_enabled: true
  load_condition: "Any editor Verse/device/entity/PIC work, or when Settings → MCPs / unreal__* / UEFN MCP is mentioned"
---

# Epic UEFN MCP (nested under Ducky)

## Prefer Epic first (HARD)

When `ducky_get_status.epic_mcp_online` is true, **always** use `unreal__*` for
anything Epic covers (devices, entities, PIC, in-editor Verse, actors/assets,
Epic material / Niagara / UMG toolsets). Do **not** reach for the Ducky listener
for those jobs. Listener is second — only Epic-offline gaps and Ducky-only work
below.

**NEVER `execute_python` to spawn / place / assign materials through the `unreal` API.**
5+ editor ops → one Epic `PythonScriptingTools.execute_python` script that only chains
`await call_tool("Toolset.Tool", ...)` (Batching below), not
`EditorLevelLibrary.spawn_actor_from_object` in the Ducky listener.

**Check every result (HARD):** Epic tools can report failure in the payload with no
exception — anything not an explicit success is a stop. Save before and after bulk
edits. Safety, recovery, wrong-editor-on-:8000 → `epic_mcp_ops`.

## Where it shows in the app

Settings → **MCPs** → nested row **UEFN MCP (Epic)**  
- slug / id: `unreal-mcp`  
- transport: http → `http://127.0.0.1:8000/mcp`  
- prefix on the IDE bridge: `unreal__*`

If you only see a title-cased **Unreal-Mcp** as Custom, refresh/update the app — the catalog label is **UEFN MCP (Epic)**.

### In UEFN

- MCP settings moved from Project Settings to **Editor Settings** — no per-project enable any more; one setting covers every island.
- Editor Settings has **Start / Stop** MCP controls and a **config setup button** that writes the client config for supported models (same as `ModelContextProtocol.GenerateClientConfig`).
- Fixed: MCP did not start by default when the editor launched. In older builds a dead `:8000` right after launch was this bug; now check Editor Settings → MCP → Start.
- The server now sends **server instructions** on `initialize`, and tools can return **image content** (e.g. `SceneCaptureToolset.Capture`, `EditorAppToolset.CaptureEditorImage`) instead of a file path only.

Check health: `ducky_get_status` → `epic_mcp_online` (a TCP probe, not a session guarantee). If an `unreal__*` call errors or the tools are missing: retry once, then degrade to the closest Ducky tool (`spawn_actor` for props/Verse devices, `workspace_*`, `wire_verse_*`) and finish the task — never "offline → stop". Mention `epic_mcp_setup_steps` in one line after the work is done.

## Only four MCP meta-tools exist

Epic does **not** expose flat `unreal__<tool>` names. Every editor Epic call is:

1. `unreal__list_toolsets` — discover toolset names  
2. `unreal__describe_toolsets({ "toolset_names": ["<name>"] })` — tool names and descriptions (`"include_schemas": true` adds argument schemas); `unreal__describe_tools({ "tool_names": ["<Toolset>.<Tool>"] })` for single tools  
3. `unreal__call_tool({ "toolset_name": "<name>", "tool_name": "<Tool>", "arguments": {…} })`

`tool_name` is the short name from describe (e.g. `ListDeviceAssets`, `CreateEntity`, `BuildAll`). Unknown arguments are refused ("called with unrecognized parameter(s) … Valid parameters: […]"): retry with the names it lists. Prefer short names; if Epic rejects, retry with the fully qualified name from describe.

**SERIAL:** one `unreal__call_tool` (or other heavy editor op) per assistant turn.

## Key toolsets (UEFN)

| Job | toolset_name | Example tools |
|-----|--------------|---------------|
| Creative / Verse devices | `CreativeDeviceTools.CreativeDeviceSubsystem` | `ListDeviceAssets(nameFilter)`, event bindings (`ListEventBindings`, `GetBindingOptions`, `AddEventBinding`, `RemoveEventBinding`). **Classic (Blueprint) devices:** `ListClassicDeviceOptions(devicePath, nameFilter, categoryFilter)` → `SetClassicDeviceOption(devicePath, optionName, value)`, validated like the Details panel (inactive options and bad values are rejected); `GetClassicDeviceOptionValues` when `allowedValues` was left out. **Placing** a device: Placing devices below. **Verse `creative_device` settings:** on its `Script` sub-object through `EditorToolset.ObjectToolset` (below) |
| Scene Graph entities | `EntityEditor.SceneGraphEditorSubsystem` | `ListEntities`, `CreateEntity`, `AddComponent`, `SetEntityTransform`, `RenameEntity`, `ReparentEntity`, `DeleteEntity`, … |
| Prefabs | `EntityEditor.SceneGraphEditorSubsystem` | `CreatePrefab`, `CreatePrefabFromEntities`, `GetPrefabOverrides`, `ApplyPrefabEdits`, `ResetPrefabInstance`, `BreakPrefabInstance` |
| Verse files / build (in-editor) | `SolarisEditor.VerseSourceEditorSubsystem` | `FileTree`, `ListFiles`, `ReadFile`, `WriteFile`, `Replace`, `BuildAll`, … |
| PIC / live session | `ValkyrieFortniteToolset.SessionToolset` | `StartSession`, `PushChanges`, `StartGame`, `StopGame`, `GetSessionStatus`, `GetVerseOutput`, … |
| Player state | `FortGameplayToolset.FortPlayerToolset` | `GetLocalPlayerState` |
| Editor app / PIE-ish | `EditorToolset.EditorAppToolset` | viewport, selection, pivot, notifications, … (CVar tools removed now) |
| Screenshots | `SceneCaptureToolset.SceneCaptureToolset` | `ListModes` / `DescribeMode`, `Capture`, `CaptureActiveEditorView`, `CaptureGameViewport` — returns image content |
| Actors / levels / assets | `EditorToolset.ActorToolset`, `EditorToolset.LevelToolset`, `EditorToolset.AssetToolset` | Fortnite catalog props: **`LevelToolset.AddToSceneFromClass`** with `actorType.refPath` = Content Drawer `Package.Asset_C` (+ `name`, `xform`). **Never** `AddToSceneFromAsset` on `/Game/Creative` (creates `FortStaticMeshActor`, cook-fails). Skip `StaticMesh` / `/BakeData/` / `/HLOD/` / `SM_*` / `…/Meshes/`. The older-build snake_case names no longer exist (rename table: `epic_toolsets`). |
| Materials | `EditorToolset.MaterialToolset` (+ `MaterialInstanceToolset`, `CurveAtlasToolset`) | Epic material graph when preferred |
| PCG | `PCGToolset.PCGToolset`, `PCGToolset.PCGSpatialToolset` | `CreateGraph`, `AddNode`, `ConnectNodePins`, `SpawnGraphInstance`, `ExecuteGraphInstance`; `RunPCGInstantGraph` must be called directly, not from an `execute_python` script |
| Sequencer | `LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary`, `LevelSequenceEditor.LevelSequenceEditorSubsystem`, `SequencerScripting.MovieScene*Extensions` (sequence, binding, track, section, condition…), `SequencerScriptingEditor.SequencerToolsFunctionLibrary`, `ControlRigEditor.ControlRigSequencerEditorLibrary` | `CreateLevelSequence`, `OpenLevelSequenceAsync`, `AddActors`, `CreateCameraBinding`, `AddTrack` / `AddSection` / `AddFloatKey`, `ConvertToCustomBinding`, Control Rig keys, `ImportLevelSequenceFBX` / `ExportAnimSequence` (animation `sequencer_cinematics`) |
| Audio | `EditorToolset.SoundWaveToolset`, `MetaSoundToolset.MetaSoundAuthoringToolset` | `ImportFile` → preset builders → `BuildToAsset` (fails now: set the SoundWave on the Audio Player device instead; `audio_metasound`) |
| Profiling | `SpatialProfilerToolset.ProfilerToolset`, `InsightsToolset.*` | needs a running session; see `profiling` |
| Niagara | `NiagaraToolsets.NiagaraToolset_System` (+ Component / Assets / Info) | Epic Niagara assembly |
| UMG | `UMGEditor.WidgetBlueprintEditorSubsystem`, `MVVMToolset.MVVMToolset`, `VerseFieldsToolset.VerseFieldsToolset`, `WidgetAnimationToolset.WidgetAnimationToolset`, `WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset` (`DescribeWidget`, `GetWidgetTreeDepth`), `UMGEditor.UMGDebuggerSubsystem` | widget tree + MVVM; Verse `event` fields (verse `umg_verse_field_events`). What to build: Epic's Verse UI Kit rules — verse `verse_ui_kit` (custom kit buttons only; `AssetToolset.SaveAsset(assetPath)` per asset) |
| Logs | `ConsoleToolset.LogsToolset` (was `EditorToolset.LogsToolset`) | `GetLogEntries(logCategory, pattern, maxEntries)`, `GetLogCategories`, `Get/SetVerbosity` — compile results, Content Pre-Checks |
| Data / curve tables | `EditorToolset.DataTableToolset`, `EditorToolset.CurveTableToolset` | `GetSchema`, `GetRows`, `SetRows`, `AddRows`, `ImportFile`… |
| Meshes / textures / primitives | `EditorToolset.StaticMeshToolset`, `.SkeletalMeshToolset`, `.TextureToolset`, `.PrimitiveToolset` | inspect / edit mesh, bones, sockets, collision complexity, import/export textures |
| Physics assets | `PhysicsToolsets.PhysicsAssetToolset` | create and edit Physics Assets |
| Gameplay tags | `GameplayTagsToolset.GameplayTagsToolset` | `ListTags`, `GetTagInfo`, `FindReferencersByTag` |
| Python enablement | `ValkyrieToolset.ValkyriePythonToolset` | `IsPythonReadyForMainProject`, `EnablePythonForMainProject` (Python-backed toolsets load after this) |
| Batched calls + Python | `editor_toolset.toolsets.python_scripting.PythonScriptingTools` | `read_me` (once per session), `execute_python(script)` — chains tools with `await call_tool(...)` (Batching below); `search_symbols`, `get_symbol` look up tools and the `unreal` API. Raw `unreal` code is the **last resort**, see `epic_mcp_ops` |
| Object properties | `EditorToolset.ObjectToolset` | `ListProperties`, `GetProperties(instance, properties)`, `SetProperties(instance, values)`, `GetPropertySchema`, `GetClass` — any object, a Verse device's `Script` settings and Scene Graph components included |

Always `describe_toolsets` before first call in a session if arguments are unclear — property names and `refPath` shapes are Epic-owned (arguments are camelCase: `actorType`, `assetPath`, `folderPath`). Every toolset with exact tool names and the older-build renames: `skill_read_subskill("uefn", "epic_toolsets")`. Epic fixed dialogue popups stalling MCP progress; keep `dismiss_uefn_modal` for anything that still blocks.

## Placing devices

1. `CreativeDeviceSubsystem.ListDeviceAssets({"nameFilter": "Button"})` → the device's `assetPath`.
2. `EditorToolset.LevelToolset.AddToSceneFromAsset({"assetPath": <assetPath>, "name": "Btn_Start", "xform": {"translation": {x, y, z}, "rotation": {...}}})` — Epic's device path (`assetPath` is the `PID_*` asset `ListDeviceAssets` gives, outside `/Game/Creative`). No scale.
3. Check the result is the device: `ObjectToolset.GetClass({"instance": <actor ref>})` must not be `FortStaticMeshActor`.
   If it is, delete it and place the `…_C` class with `AddToSceneFromClass` (`actorType`) instead.
4. Verse device: `SetClassicDeviceOption` (`VisibleInGame`, `False`; it is `True` when placed) and read it back.
   Use an option's `name` (`ZoneWidth`), never its `displayName`: that one is in the editor's language.

**Never scale Fortnite Creative devices.** Resize volumes/triggers/barriers with
`SetClassicDeviceOption` (their Width / Height / Depth / zone / tiles options — a Mutator zone: `ZoneWidth` / `ZoneDepth` / `ZoneHeight`, in grid squares;
`ListClassicDeviceOptions(devicePath, nameFilter="Width")` names them). Actor scale is
for props and custom assets only.

**Verse `creative_device` settings (`@editable`):** they live on the device's `Script`
sub-object. `ObjectToolset.GetProperties({"instance": {"refPath": <device>}, "properties": ["Script"]})`
gives the Script object's path (list / get its settings on it);
`ObjectToolset.SetProperties({"instance": {"refPath": <device>}, "values": "{\"Script\": {\"MaxScore\": 10}}"})`
(`values` is JSON **text**; in an `execute_python` script pass `values=json.dumps({...})`)
sets them through the device, bounds enforced. A `Script` that reads back null means
the project's Verse is not built: build it (`VerseSourceEditorSubsystem.BuildAll`),
never create a Script object.

## Batching (execute_python + call_tool)

`editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` runs
unsandboxed Python in the editor (`unreal` preimported, top-level `await` allowed).
UEFN 44 removed the sandboxed `ProgrammaticToolset` / `execute_tool_script`. Workflow:

1. `read_me` once per session.
2. `unreal__describe_toolsets` (or `get_symbol("Toolset.Tool")`) for every tool the script calls.
3. `unreal__call_tool(toolset_name="editor_toolset.toolsets.python_scripting.PythonScriptingTools", tool_name="execute_python", arguments={"script": {"content": "<python>", "language": "Python"}})`.

Inside the script: `await call_tool("Toolset.Tool", argName=value, ...)` (full tool
name, keyword arguments) returns the tool's return value as JSON-shaped data
(object refs as `{"refPath": path}`) and raises on failure. Reading a field the tool
does not declare raises `KeyError`, even through `.get`. The **last expression** is
the result (a string as-is, anything else as JSON); `print` goes to the Output Log
only. Add `await asyncio.sleep(0)` in long loops so the editor stays responsive.

Use it when a task needs 5+ placements, property sets, or entity edits; the SERIAL
rule still applies to the single script call (one per turn), the batching happens
inside the editor.

```python
placed = []
for i, (x, y) in enumerate([(0, 0), (400, 0), (800, 0)]):
    actor = await call_tool("EditorToolset.LevelToolset.AddToSceneFromClass",
        actorType={"refPath": "/Game/Creative/Props/X/BP_Crate.BP_Crate_C"},
        name=f"Crate_{i}", xform={"translation": {"x": x, "y": y, "z": 0}})
    await call_tool("EditorToolset.LevelToolset.SetActorFolder", actor=actor, folderPath="Props/Crates")
    placed.append(actor)
    await asyncio.sleep(0)
placed
```

**Fortnite catalog batch (HARD):** place props with
`EditorToolset.LevelToolset.AddToSceneFromClass` and `actorType.refPath` =
`Package.Asset_C`, then `SetActorFolder`. **Never** `AddToSceneFromAsset` for a
`/Game/Creative` prop. Devices: Placing devices above (no Scale).

**Instance arrays (HARD):** `ObjectToolset.SetProperties` cannot replace
`perInstanceSMData` or `perInstanceSMCustomData` in one write. Unreal raises
`ArrayAdd: elements changed alongside the size change; insertion points are
ambiguous` when the array length and the element transforms change together.
Set the array to `[]`, then set the new instances. Ducky's Epic proxy does
that split on a direct `unreal__call_tool`; inside an `execute_python` script, make
the two `SetProperties` calls yourself.

## Coordinates

Epic toolsets use **XYZ** (`xform.translation {x, y, z}`). UEFN SpatialMath / many Ducky helpers use **LUF**. Do not paste LUF vectors into Epic `arguments`.

## What stays on Ducky (listener second — Epic cannot / offline)

Only when Epic is offline **or** the job is Ducky-only:

- Offline Verse on disk: `workspace_*`, digests (`search_verse_digest`, …)  
- VerseDevice `@editable` wiring: `inspect_verse_device`, `wire_verse_device_ref`, …  
- Prefab helpers: `create_empty_prefab`, `instantiate_prefab`, …  
- Screenshots / Meshy / Blender / Store plugins, level-design spatial helpers  
- `spawn_actor` for leftover `_C` props Epic cannot place (never a `StaticMesh` / BakeData / HLOD hit)  

The old Ducky Creative-device find/inspect/set, PIE, and entity/component tools were
pruned and no longer exist — never call them. Creative devices → `CreativeDeviceTools.CreativeDeviceSubsystem`;
entities/components → `EntityEditor.SceneGraphEditorSubsystem`; PIC/session → `ValkyrieFortniteToolset.SessionToolset`.
