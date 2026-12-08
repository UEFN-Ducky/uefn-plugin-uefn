---
description: "Deep editor-tool workflow for Scene Graph: component class resolution, asset components, prefab creation wrinkles, actor conversion, and troubleshooting capability misses"
metadata:
  order: 2
  label: "Editor tools (deep workflow)"
  default_enabled: false
  load_condition: "A scene graph tool errored or refused, a component class will not resolve, prefab creation/instantiation is involved, or actors need converting to entities"
---

## Scene Graph editor tools — beyond the golden path

### Reading `scene_graph_capabilities`

```
{"script_subsystem": true, "converter_subsystem": true,
 "builtin_component_classes": {"mesh_component": true, ...},
 "entities_in_level": 5}
```

- `script_subsystem: false` → this UEFN build has no Scene Graph scripting;
  nothing else in this pack's editor tools will work. Say so — do not fall back
  to `execute_python` guessing.
- A `false` builtin class → that alias is missing on this build; use
  the SceneGraphEditorSubsystem component listing (`unreal__describe_toolsets` for the exact tool name) to see what exists.

### Component class resolution in SceneGraphEditorSubsystem `AddComponent`

Three spellings, tried in order:

1. **Alias** — `mesh_component`, `spot_light_component`,
   `keyframed_movement_component`, ... (see capabilities probe for the list).
2. **Verse class name** — any name from SceneGraphEditorSubsystem `ListComponentClasses`,
   including the project's own Verse components (kind `project`) once the
   project's Verse has built.
3. **Full class object path** — e.g.
   `/MyProject/_Verse/Assets.Props-SM_Rock` (kind `asset_generated`).

SceneGraphEditorSubsystem `ListComponentClasses` (`nameFilter`, `maxResults`) filters by substring; kinds
are `builtin` (engine), `project` (your Verse code), `asset_generated`
(digest classes for meshes/particles/sounds in project content).

### Asset components

SceneGraphEditorSubsystem `AddComponent` (`entity`, `componentClass` = `{"refPath": <class>}` with the asset's generated class from `ListComponentClasses`) wires a mesh/particle/sound asset:

- The asset MUST live in the project mount (`/MyProject/...`). `/Game/...`
  Fortnite content has no digest class — the tool errors, that is by design.
- The resulting component's class is the asset's generated class (e.g.
  `Props-SM_Rock`), a subclass of `mesh_component` — reading/removing it by
  `mesh_component` still works (base-class match).
- Import new content first with the asset pipeline tools, then attach it.

### Entities vs the outliner

- Entities live under the level's `LevelEntity` container; the simulation root
  (`SimulationEntity`) and `LevelEntity` show up in SceneGraphEditorSubsystem `ListEntities` as
  infrastructure — do not destroy or reparent them.
- the SceneGraphEditorSubsystem destroy tool soft-deletes (the object becomes `TRASH_*` until save); the
  tools filter trash out of listings automatically.
- A prefab asset's own entities are not in the level listing — reach them with
  `ListEntities` `{"rootEntity": <prefab rootEntity>}` (`prefab_only`).

### Prefabs (prefab asset first)

Hard rules and orbit pitfalls: `skill_read_subskill("scenegraph", "prefab_only")`.

- **Epic `EntityEditor.SceneGraphEditorSubsystem` `CreatePrefab`** makes the
  asset and returns its `rootEntity`; edit its contents with SceneGraphEditorSubsystem
  (`AddComponent`, `ObjectToolset.SetProperties` on components, …), then `ApplyPrefabEdits` and
  `save_asset`. Prefer this over the Ducky helpers below.
- `create_empty_prefab` (Ducky fallback) creates a blank `EntityPrefab` asset
  under the project mount (e.g. `/MyProject/SolarSystem/EP_Thing`) and saves
  it. Nothing is placed in the level. Edit its contents the same way
  (`SceneGraphEditorSubsystem.GetPrefab` → `rootEntity`).
- `create_prefab_from_entities` packages **loose** named entities and REPLACES
  them in the level with an instance of the **new** prefab. The asset saves
  immediately; its Verse class appears in Assets.digest.verse only after the
  next Verse build, and is usable (`using`, SceneGraphEditorSubsystem `AddComponent`) only after
  the Verse VM relinks — a fresh digest is **not** enough. Wait out
  `[WinError 10054]` (build started); never retry the compile. If linking
  fails with `Script error 9002`, use the comment-out → rebuild → uncomment
  procedure in `skill_read_subskill("uefn", "verse_build_lifecycle")`.
  Fails if the asset path already exists — pick a new `prefab_name`.
  One editor mutator per assistant message; `save_directory` every 5–10 prefabs.
- **NEVER** `create_prefab_from_entities` on an already-placed `EP_*` instance
  (or its children) to “save overrides back” — that can collapse the hierarchy
  into an empty shell. Destroy broken instances (or `SceneGraphEditorSubsystem`
  `ResetPrefabInstance`), re-place the original asset, and edit the prefab
  asset over MCP instead (`prefab_only`).
- `instantiate_prefab` places via `EditorActorSubsystem.spawn_actor_from_object`
  on the EntityPrefab (same as Content Browser drag). Result: an
  `EntityProxyActor` wrapping the prefab entity under `LevelEntity`. Optional
  SpatialMath `translation` `[forward, left, up]`. Do not spawn
  `EntityProxyActor` by class with `spawn_actor`.
- Placing: SceneGraphEditorSubsystem `CreateEntity` with the prefab's `generatedClass`
  works without proxy actors. For prefab-owned content edit the
  `.EntityPrefab` asset over MCP (`prefab_only`). Do not treat level-instance
  edits as the source of truth.
- Prefab overrides (per-instance property tweaks) are NOT a separate scripting
  API — prefer editing the prefab asset; level tweaks diverge other instances.
- SceneGraphEditorSubsystem `ListEntities` filters `TRASH_*`, `REINST_*`, and EntityProxyActor shadow
  copies so each placed prefab appears once (canonical LevelEntity path).
- **no more entity proxy actors in the editor.** UEFN works on Scene Graph entities
  directly (faster); some entity right-click menu entries moved, same features. Don't look
  for an `EntityProxyActor` in the Outliner or `get_all_level_actors` to find an entity —
  use SceneGraphEditorSubsystem `ListEntities`. Prefabs show collapsed in the Outliner by default.
- editor: the actor picker can pick Scene Graph entities (also for grid align);
  very large prefabs no longer reinitialize while you drag them in or drag Details
  sliders / the gizmo (full reinit on release); Lumen in the Prefab Editor (Show menu);
  pasting subobjects between prefabs no longer leaves a cross-package reference that
  failed cooking; Epic MCP has a **Prefab toolset** (`uefn` `epic_toolsets`).
- **copy/paste of vectors, rotations and transforms** in Details works the same in
  every display mode. Verse types copy as **Verse literals** (e.g.
  `vector3{Forward := 100.0, Left := 0.0, Up := 50.0}`); paste accepts a Verse literal **or**
  engine values (`X=…,Y=…,Z=…`) and converts LUF ↔ engine axes for you (Left = −Y). Use it
  to move a placed entity's transform into Verse code without hand-converting axes.
- **Content Browser filters**: *Has Performance Validation Warnings* / *Has
  Performance Validation Errors* — use them to list the assets the validator flags before
  publishing.
- **Asset validation severity levels**: each validation issue is a **warning** or an
  **error**; fix errors first (they block), triage warnings. Validator output is a fix list,
  never a delete list.

### Static vs Verse spawn

- Always-on / match-start: prefab asset + `instantiate_prefab` +
  `save_current_level`.
- Runtime spawn/despawn: Verse `P_*{}` + `Sim.AddEntities` (see
  `verse_authoring`) after Verse rebuild.

### Converting actors

`convert_actors_to_entities` (approval-gated) runs Epic's converter subsystem
on specific actors. It is one-way — confirm with the user, and
`save_current_level` after. Not every actor class is convertible; the tool
reports per-actor results. Devices should stay devices.

### Troubleshooting

- **"No editable property 'X'"** — property names are case-sensitive digest
  names; run `get_verse_api({"name": "<component class>"})` and use the `var`
  field name exactly (`Visible`, not `visible`).
- **Ambiguous entity name** — multiple matches are listed in the error; pass
  the full object path instead of the display name.
- **Transform moved the wrong way** — remember `[forward, left, up]`:
  `left: 50` is Unreal `Y = -50`. Verify with SceneGraphEditorSubsystem `ListEntities` bounds.
- **Component missing after project Verse edit** — the editor needs a Verse
  build before new project component classes exist; push changes and retry.
  Project paths often look like
  `/<Project>/_Verse.Verse-<Module>-<class_name>`.
- **Changes gone after UEFN restart** — `save_current_level()` was skipped
  (level) or the EntityPrefab was not Saved (asset).
- **Prefab hierarchy vanished after packaging** — you likely ran
  `create_prefab_from_entities` on an existing instance; restore via
  `instantiate_prefab` of the original asset (see `prefab_only`).
- **Pivot won't orbit / `local_transform_error`** — add `transform_component`
  (or `SetLocalTransform` in Verse) before KFM.
- **Prefab Editor toolbar tools missing** (fix) — when the viewport toolbar is
  too narrow, the hidden tools are in its menu; the multi-viewport layout names show
  and the Maximize checkbox reflects a maximized viewport.
