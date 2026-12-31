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
source of truth for names and arguments: look a tool up before your first call to it
(`search_symbols`, `epic_mcp`: Find the tool).
Object arguments are `{"refPath": "<path>"}`. Unknown arguments are refused with the valid
names listed. `get_symbol` (`name` = a `qualified_name` or a toolset) reads one tool's full description,
or every tool of a toolset.

## Where to look

Names change between builds and are not listed here. Discover them live: `search_symbols` for a tool or a word, or `unreal__list_toolsets` (names + one-line summaries), then `unreal__describe_toolsets` with the names you picked; then `unreal__call_tool` (`tool_name`, `arguments`). Pick by job: actors/levels/placing, object properties (Verse device `Script` settings, components), assets and per-type edits, viewport/selection, Creative device catalog and classic options, sessions/game/client log/Verse output, Scene Graph entities/prefabs, Canvas (AI Cards, `canvas` skill), Verse files and build, Verse tags, agent skills, Niagara/PCG/physics/MetaSound/gameplay tags, Sequencer/Control Rig, UMG/MVVM, profiling and captures, editor log. Batching and Python: `execute_python` (`epic_mcp`: Batching).

## Gotchas

- **Fab**: Epic MCP has a Fab toolset (search Fab and the user's Fab library, listing details and license prices, install a listing in UEFN). Find its current name with `unreal__list_toolsets` (it contains `Fab`) and `unreal__describe_toolsets` before the first call; installing a paid listing is the user's decision, ask first.
- **Playsets**: the playset editor subsystem can regenerate the open playset level's playset and read what it places, from Python and MCP.

- **Pictures:** for a picture of the level call Ducky's `take_high_res_screenshot` (works in every
  agent, needs no Epic toolset); `uefn_window_capture` for the editor window itself. Through Epic
  it is the scene capture toolset or the editor app's viewport capture. A bare
  "scene" toolset name answers "Toolset … not found".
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
- **Canvas (Cards mode):** use the Canvas Card tools (`AddCard`, `RunCard`, `RefineCard`, `SaveCardToContent`, `GetCardImages`) and the Canvas tools for `CreateCanvas`, `ListBackends`, and result/provenance reads. Never use `Run`, `PromoteResult`, or `SetProperties` on UEFN Cards; `RunCard`/`RefineCard` on generators are billed and take ~2 min for meshes (never rerun blindly). Details: `canvas` skill.
