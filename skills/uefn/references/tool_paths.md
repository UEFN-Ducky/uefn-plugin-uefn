---
description: "Decision table — Verse device vs native Creative device vs plain actor, and which read/write tools each takes"
metadata:
  order: 1
  label: "Tool paths"
  default_enabled: false
  load_condition: "Unsure whether a placed thing is a Verse device, Creative device, or plain actor — or which inspect/set tool applies"
---

## Which tool path? (read first)

**Creative devices + census:** use nested Epic UEFN MCP — `skill_read_subskill("uefn", "epic_mcp")`.
`unreal__call_tool` → `CreativeDeviceTools.CreativeDeviceSubsystem` (`ListDeviceAssets`,
`ListClassicDeviceOptions`, `SetClassicDeviceOption`, event bindings, …); placing is
`EditorToolset.LevelToolset.AddToSceneFromAsset` (`epic_mcp`: Placing devices). The old Ducky Creative-device
find/inspect/set tools were pruned and no longer exist. Epic offline or erroring twice →
degrade to `spawn_actor` (props/Verse devices) / `get_all_actors(label_filter=…)` and finish.

UEFN still has **two** device shapes. Using the wrong path fails silently.

| You see in level | Path | Read | Write (one op per call) |
|------------------|------|------|-------------------------|
| Native Creative (granter, button, spawner, `Device_*_C`) | Epic `CreativeDeviceSubsystem` | `ListClassicDeviceOptions` via `unreal__call_tool` | `SetClassicDeviceOption` via `unreal__call_tool` |
| Custom Verse (`VerseDevice_C`) | Ducky VerseDevice | `inspect_verse_device` | `wire_verse_device_ref`, `set_verse_editable`, … |
| Static mesh / prop / Fort actor | Ducky actors **or** Epic `EditorToolset.ActorToolset` / `EditorToolset.LevelToolset` | `get_all_actors` or Epic describe | `set_actor_properties` / Epic |
| A picture of the level or editor | Ducky `take_high_res_screenshot` (level) / `uefn_window_capture` (editor window) **or** Epic `SceneCaptureToolset.SceneCaptureToolset` | the returned `path` | — |

**Decision:** Epic CreativeDeviceSubsystem for Creative; `inspect_verse_device` only for project Verse scripts.

**Never scale Fortnite Creative devices.** Location/rotation OK. Resize via
`SetClassicDeviceOption` (Width/Height/zone options). Scale is for props/meshes only.
