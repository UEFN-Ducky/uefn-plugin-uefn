---
description: "Map API (Dec 5 2026 update) — /Fortnite.com/UI/Map: replace the minimap and full-screen map for a group of players from Verse. map_layer(member_info) with Group (agent_group), View (map_capture_source live capture / map_texture_source / map_material_source, Center + Width), Appearance (map_appearance: Zoom map_zoom_fixed / map_zoom_full_frame, Shape, RotationMode, Opacity, WalkingOpacity, ShowInfoPanel, MaskedMaterial), Priority; Enable / Disable / IsEnabled / IsActiveFor; AddMapLayer / RemoveMapLayer / GetMapLayers on the simulation entity; per-player appearance with has_map_member_info; who wins (priority, ties, Map Controller devices); layers cleared at round end; the Map / UI name clash"
metadata:
  order: 30
  label: "Map API (minimap and full-screen map layers)"
  default_enabled: false
  load_condition: "Custom minimap or full-screen map from Verse, a map per team or per zone, a dungeon / floor map, map image or texture, live map capture, map zoom / shape / rotation / opacity, hiding the minimap, map_layer, AddMapLayer, map_capture_source, map_texture_source, map_material_source, map_appearance, has_map_member_info, Map Controller device priority, /Fortnite.com/UI/Map"
---

## Map API — minimap and full-screen map layers

New in the Dec 5 2026 update (UEFN 44), publishable. A **map layer** replaces the island map for the players in one
`agent_group`: what image it shows (`View`), how the minimap looks (`Appearance`) and how
it ranks against other layers (`Priority`). Use it for per-floor maps, a dungeon map, a
team-only map or a zoomed arena minimap. Names below are from Epic's Verse API
reference; confirm them in the installed digest with `get_verse_api("map_layer")` before
you write.

```verse
using { /Fortnite.com/Devices }
using { /Fortnite.com/Playspaces }       # GetPlayspace()
using { /Fortnite.com/UI/Map }
using { /Verse.org/AgentGroup }
using { /Verse.org/SceneGraph }
using { /Verse.org/Simulation }
using { /Verse.org/SpatialMath }        # Center is a /Verse.org/SpatialMath vector3
```

### The pieces

| Name | What it is |
|---|---|
| `map_layer(member_info)` | One layer. `Group : agent_group_interface(member_info)` (who sees it), `View` (a `map_source`), `Appearance` (a `map_appearance`), `Priority` (float, highest wins). View, Appearance and Priority can be changed at runtime. `Enable()`, `Disable()` (stops applying, stays registered), `IsEnabled[]`, `IsActiveFor[Agent]` (succeeds when this layer is the map that agent sees) |
| `map_capture_source{Center, Width}` | The world rendered live. `Center` (world position), `Width` (side of the square area, cm, > 0) |
| `map_texture_source{Center, Width, Image}` | A `texture` as the map image |
| `map_material_source{Center, Width, Material}` | A `material` as the map image |
| `map_appearance` | `Zoom : map_zoom`, `Shape : map_shape`, `RotationMode : map_rotation_mode`, `Opacity : float` (0.0–1.0, clamped), `ShowInfoPanel : logic` (game info panel on the full-screen map), `WalkingOpacity : ?float` (opacity while moving; unset keeps `Opacity`), `MaskedMaterial : ?material` (mask; the live capture ignores it) |
| `map_zoom_fixed{Factor}` / `map_zoom_full_frame{}` | Fixed multiplier (> 0, higher = closer) / fit the whole map in the minimap |
| `map_shape` | `Default` (player setting), `Square`, `Circular` |
| `map_rotation_mode` | `Default` (player setting), `On` (turns with the player), `Off` (fixed) |
| `has_map_member_info` | Your member-info class for the group. Its `Appearance : ?map_appearance` overrides the layer's appearance for that one player |
| `(Entity:entity).AddMapLayer(Layer)` | Registers the layer on the **simulation entity**. Returns a `result`; error `add_map_layer_error` when it is already registered or the entity is not in a world. Not `<decides>`: parentheses |
| `(Entity:entity).RemoveMapLayer(Layer)` | Unregisters it; `remove_map_layer_error` when it isn't registered |
| `(Entity:entity).GetMapLayers()` | The registered layers (member-info type erased) |

### Who sees which map

- **Layers don't stack.** Each player sees one map: the **enabled** layer with the highest
  `Priority` whose group contains them. A tie goes to the layer that most recently became
  active for that player. With no layer, the island map shows.
- **Map Controller devices** are ranked the same way, by their *Map Priority* option, so a
  device and a Verse layer compete on one scale.
- Invalid values are ignored rather than applied: a NaN / Inf `Center`, a `Width` or zoom
  `Factor` of 0 or less, a NaN / Inf `Priority` or opacity.
- **Layers are dropped when the round ends.** Add them again each round (a device's
  `OnBegin` runs again every round).
- To switch maps for one player, move them between groups or change priorities; to pause a
  layer without losing it, `Disable()`.

### A team arena map (built from Epic's reference pages; compile before relying on it)

```verse
arena_map_info := class(has_map_member_info) {}

arena_map_device := class(creative_device):
    @editable
    ArenaCenter : vector3 = vector3{}
    @editable
    ArenaWidth : float = 20000.0

    Members : agent_group(arena_map_info) = agent_group(arena_map_info){}

    OnBegin<override>()<suspends> : void =
        Layer := map_layer(arena_map_info):
            Group := Members
            View := map_capture_source{Center := ArenaCenter, Width := ArenaWidth}
            Appearance := map_appearance:
                Zoom := map_zoom_full_frame{}
                Shape := map_shape.Square
                RotationMode := map_rotation_mode.Off
                Opacity := 1.0
                ShowInfoPanel := true
                WalkingOpacity := option{0.6}
                MaskedMaterial := false
            Priority := 10.0
        if (Sim := GetSimulationEntity[]):
            Sim.AddMapLayer(Layer)              # round start: layers from the last round are gone
        for (Player : GetPlayspace().GetPlayers()):
            Members.AddMember(Player, arena_map_info{})
```

`AddMember` / `AddMapLayer` return `result`s: check `GetError[]` when you need to know why
it failed. Field names and which fields have defaults: confirm with
`get_verse_api("map_appearance")` before building one.

### Gotchas

- **Name clash:** a project definition named `Map`, or a project module / folder named
  `UI`, can make code that imports `/Fortnite.com/UI` (or `/Fortnite.com/UI/Map`) fail with
  an ambiguous identifier (3588). Rename yours or qualify it with your project path
  (`compile_errors`).
- `Center` is a `/Verse.org/SpatialMath` vector3 (Forward/Left/Up). A position from
  `fort_character.GetTransform()` (old module) needs `FromVector3` (`spatial_math_migration`).
- `MaskedMaterial` does nothing on a live capture; use a texture or material source for a
  round or shaped mask.
- Markers and icons on the map are still the Map Indicator device; a layer only replaces
  the map image and how the minimap looks.
