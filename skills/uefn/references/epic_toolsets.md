---
description: "Which Epic UEFN MCP toolset covers which job, and the gotchas the live descriptions don't tell you — use before unreal__describe_toolsets to pick the right one"
metadata:
  order: 2
  label: "Epic toolsets: picking one + gotchas"
  default_enabled: false
  load_condition: "Choosing an Epic toolset or tool name (unreal__call_tool), or the user asks what the UEFN MCP can do — level/actors, assets, Niagara, PCG, Sequencer, profiling/Insights, scene capture, prefabs, physics assets, gameplay tags, logs, data/curve tables, textures, meshes, UMG/MVVM, MetaSound, Python"
---

# Epic UEFN MCP toolsets

The server has four meta-tools: list toolsets, describe toolsets, describe tools, call a
tool (Ducky shows them with the `unreal__` prefix). The live list and descriptions are the
source of truth for names and arguments; describe a toolset before your first call to it.
Object arguments are `{"refPath": "<path>"}`. Unknown arguments are refused with the valid
names listed. Inside an `execute_python` script, `get_symbol("Toolset.Tool")` reads a tool.

## Where to look

| Job | Toolset family |
| --- | --- |
| Actors, levels, folders, placing from a class or asset, traces | `EditorToolset` (actor / level) |
| Any object's properties (Verse device `Script` settings, components) | `EditorToolset.ObjectToolset` |
| Assets, redirectors, validation, tables, textures, meshes, materials | `EditorToolset` (asset and per-type toolsets) |
| Viewport, selection, camera, notifications | `EditorToolset` editor app |
| Creative device catalog, classic device options, event bindings | `CreativeDeviceTools.CreativeDeviceSubsystem` |
| Sessions, game start/stop, client log, Verse output, memory | `ValkyrieFortniteToolset` (Session, MemoryCalculation) |
| Scene Graph entities, components, prefabs | `EntityEditor.SceneGraphEditorSubsystem` |
| Verse files and build | `SolarisEditor.VerseSourceEditorSubsystem` |
| Verse tags on actors | `VerseTagsEditor.VerseTagsEditorSubsystem` |
| Batching tool calls, Python | `PythonScriptingTools.execute_python` (`epic_mcp`: Batching) |
| Epic's own agent skills (PCG, Sequencer, MetaSound, UMG…) | `ToolsetRegistry.AgentSkillToolset` (`ListSkills`, `GetSkills`) |
| Niagara, PCG, physics assets, MetaSound, gameplay tags | their own named toolsets |
| Sequencer, keys, Control Rig | `LevelSequenceEditor` (sequence editor subsystem and library), `SequencerScripting` (`MovieScene…Extensions`), `SequencerScriptingEditor.SequencerToolsFunctionLibrary`, `ControlRigEditor.ControlRigSequencerEditorLibrary` |
| UMG, MVVM bindings, widget animations, widget analysis | UMG / MVVM / widget toolsets |
| Profiling and captures | `SpatialProfilerToolset`, `InsightsToolset`, `SceneCaptureToolset` |
| Editor log | `ConsoleToolset` |

## Gotchas

- **Fab**: Epic MCP has a Fab toolset (search Fab and the user's Fab library, listing details and license prices, install a listing in UEFN). Find its current name with `unreal__list_toolsets` (it contains `Fab`) and `unreal__describe_toolsets` before the first call; installing a paid listing is the user's decision, ask first.
- **Playsets**: the playset editor subsystem can regenerate the open playset level's playset and read what it places, from Python and MCP.

- **Pictures:** for a picture of the level call Ducky's `take_high_res_screenshot` (works in every
  agent, needs no Epic toolset); `uefn_window_capture` for the editor window itself. Through Epic
  it is the scene capture toolset or the editor app's viewport capture. No toolset is named
  "scene" or "SceneTools": that name answers "Toolset … not found".
- **Place Creative content from its class, never from its asset:** placing a `/Game/Creative/**`
  Blueprint from the asset makes a static mesh actor that fails to cook.
- **PCG:** Epic ships a PCG graph skill (read it through the agent skill toolset) and leveldesign
  `procedural_generation` covers ours. Epic's skill names a graph duplicate and a singular param
  setter that don't exist: duplicate through the asset toolset and set params in bulk. Graph refs
  are objects; node refs are `"<graph path>:<nodeName>"`. The instant PCG graph runner must be
  called directly, not from a script.
- **Python-backed toolsets** (Geometry, Python scripting / `execute_python`) need
  Python enabled for the main project first; enabling is asynchronous, so check again before use.
- **Logs:** the console toolset reads the editor log (compile results, Content Pre-Check, blueprint
  errors); the session toolset reads the launched client's log and Verse `Print` output.
- **Profiling needs a running session.** Discovery is async: list clients or targets (retry once),
  acquire or check you can capture, sample, stop.
- **Verse field types** for UMG bindings are a short list (ask the Verse fields toolset); event
  fields take at most one simple parameter. Details: verse `umg_verse_field_events`.
