---
description: "Level Sequence cinematics — cine camera, cuts, spawnables vs possessables, Cinematic Sequence device wiring, multi-actor choreography, Verse play"
metadata:
  label: "Sequencer cinematics"
  default_enabled: false
  load_condition: "User wants a cutscene, cinematic, camera sequence, Level Sequence with cameras, Cinematic Sequence device, multi-actor choreography, or camera cuts"
---

# Sequencer cinematics (UEFN)

Deep-dive for **Level Sequences** used as cutscenes / camera moves. Basics of
transform keys live in `anim_authoring` — load this when cameras, devices, or
multi-actor shots are involved.

Always `anim_author_capabilities({})` first. Tool availability varies by UEFN build.

## Routes reminder

| Need | Route |
|------|-------|
| Prop slide / door | Verse `animation_controller` or Sequence transform keys |
| Camera cutscene | Level Sequence + **Cinematic Sequence device** |
| Skeletal acting | AnimSequence / retargeted clips on bindings |

## Sequencer through Epic MCP

Epic exposes the engine's Sequencer scripting libraries as toolsets, one per library. Prefer
them over `execute_python` for cameras, cuts and keys:

| Toolset | Use for |
| --- | --- |
| `LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary` | `CreateLevelSequence` (`packagePath`, `assetName`), selection, loop mode, lock |
| `LevelSequenceEditor.LevelSequenceEditorSubsystem` | `OpenLevelSequenceAsync`, `AddActors`, `CreateCameraBinding`, `BakeTransformWithSettings`, `PlayAsync`, `ConvertToCustomBinding` (possessable / spawnable); outliner `SetNodeMuted` / `SetNodeSolo` / `SetNodeLocked` |
| `SequencerScripting.MovieSceneSequenceExtensions` | `SetPlaybackRange`, `AddTrack` (sequence tracks such as camera cuts), `GetBindings`, `FindBindingByName` |
| `SequencerScripting.MovieSceneBindingExtensions` | `AddTrack` on a binding |
| `SequencerScripting.MovieSceneTrackExtensions` | `AddSection` |
| `SequencerScripting.MovieSceneSectionExtensions` | `SetRange`, `SetCameraCutBinding`; keys: `AddFloatKey` / `AddBoolKey` / `AddIntegerKey` / `AddStringKey`, `GetKeys`, `RemoveChannelKeyAtFrame` |
| `SequencerScripting.MovieSceneConditionExtensions` | section / track conditions |
| `ControlRigEditor.ControlRigSequencerEditorLibrary` | character acting: `FindOrCreateControlRigTrackFromReference`, `LoadAnimSequenceIntoControlRigSectionWithRange`, `GetControlRigControls`, `SetLocalControlRigTransform`, `KeyControls` / `KeyControlsAtFrames`, `BakeToControlRigFromReference`, `ImportFBXToControlRigTrack` |
| `SequencerScriptingEditor.SequencerToolsFunctionLibrary` | `ImportLevelSequenceFBX`, `ExportAnimSequence`, `LinkAnimSequence` |

Full tool list and argument names: `unreal__describe_toolsets`. Camera cuts no longer need `execute_python`:
`CreateCameraBinding` → `SetCameraCutBinding` on the camera cut section. VFX activated through Sequencer now play (fixed).

## Create sequence + bind actors

```
anim_author_capabilities({})
# FIRST: get_project_info() → content_root (e.g. /MyProject/)
create_level_sequence({"dest_folder": "/MyProject/Cinematics",
    "name": "LS_Intro", "fps": 30, "length_seconds": 8})
add_sequence_binding({"sequence_path": ".../LS_Intro",
    "actor_path": "GateProp"})
add_transform_keys({"sequence_path": ".../LS_Intro",
    "binding_name": "GateProp", "keys": [
      {"time": 0.0, "location": [0,0,0], "interp": "auto"},
      {"time": 2.0, "location": [0,0,384], "interp": "auto"}]})
get_sequence_info({"sequence_path": ".../LS_Intro"})
```

- `rotation` = `[roll, pitch, yaw]` degrees; `time` in seconds.
- Keep sequences **under ~30 s**; chain shorts with fades.
- Verify keys with `get_sequence_info` — don't assume.

## Cameras

1. Place or spawn a camera actor the project allows (Cine Camera when available —
   `list_actor_classes` / `search_assets`; don't invent paths).
2. `add_sequence_binding` the camera.
3. Key transform (and focal length via `execute_python` / property tracks when thin
   tools don't expose lens — `uefn_editor_python_hints` + `describe_class` first).
4. Camera **Cut** track: switch active camera over time — may require
   `execute_python` on the Level Sequence API when no thin tool exists.

Shot discipline (also leveldesign `cinematic_composition`):

- Eye-height establish (~170 uu) before hero close-up.
- Hold 3–5 frames on the money pose; ease into moves.
- One idea per shot; cut on action.

## Spawnables vs possessables

| Kind | Meaning in practice |
|------|---------------------|
| **Possessable** | Sequence drives an actor **already in the level** (usual UEFN path for props/cameras you placed) |
| **Spawnable** | Sequence spawns its own instance for the shot — useful for one-off cine props; cleanup/state rules differ |

Prefer possessables for island props that must match gameplay state. If spawnable
APIs aren't exposed in your build, place actors and bind them (possessable).

## Cinematic Sequence device

Playback is **not** "press play in Sequencer" for players — it's the device:

1. Place **Cinematic Sequence** device (`get_all_actors(label_filter=…)` (or Epic `CreativeDeviceSubsystem`) / Creative device list).
2. Set Sequence asset to `LS_Intro` (Epic `CreativeDeviceSubsystem` `ListClassicDeviceOptions` →
   `SetClassicDeviceOption` — use real option names from the list).
3. **Auto Start off** unless intentional; one authoritative trigger (Verse or wire).
4. Ending camera shots: prefer **Pause at end** over Stop (stuck-camera bugs).
5. Props that should stay where the anim ended: When Finished → **Keep State**.

Verse: trigger the device's play function after `search_verse_digest` /
`get_verse_api` for the exact API — don't guess event names.

`cinematic_sequence_device.GetSequenceLength()<transacts>:float` returns the
sequence length in seconds — use it instead of a hard-coded `Sleep`:

```verse
Cine.Play()
Sleep(Cine.GetSequenceLength())   # then hand control back / start the round
```

Other device calls (digest): `Play(Agent)` / `Stop(Agent)` / `Pause(Agent)` (the agent overload is
**required** unless the device's visibility is *Everyone*), `PlayReverse`, `GoToEndAndStop`,
`SetPlaybackTime` / `SetPlaybackFrame`, `SetPlayRate(float)` / `GetPlayRate`, and
`StoppedEvent:listenable(tuple())`. Too slow? Raise the play rate (e.g. 1.2) instead of re-keying.

### Per-player intro on a trigger volume

The shape that ships: a volume a few metres in front of the spawn pad (not on it), a
Verse device that plays once per player and freezes them for the shot. Hide the Verse
device in game.

```verse
var SeenIntro : [agent]logic = map{}

PlayIntro(Agent:agent)<suspends>:void =
    if (Character := Agent.GetFortCharacter[]):
        Character.PutInStasis(stasis_args{AllowTurning := false, AllowFalling := false})
    IntroSequence.Play(Agent)
    race:                                   # StoppedEvent can be missed; cap the wait
        IntroSequence.StoppedEvent.Await()
        Sleep(IntroSequence.GetSequenceLength() + 1.0)
    if (Character := Agent.GetFortCharacter[]):
        Character.ReleaseFromStasis()
```

Compiles (`IntroSequence` is an `@editable cinematic_sequence_device`; needs
`/Fortnite.com/Devices`, `/Fortnite.com/Characters`, `/Verse.org/Simulation`). The Problems
panel may flag `StoppedEvent.Await()` as "Unknown member `Await`": an LSP false positive, the
real build accepts it (`listenable` extends `awaitable`).

### Starting from the player's view (Can Blend)

A cut from the gameplay camera into the cine camera is the **Camera Cut track's Can
Blend** flag plus an ease-in on the cut section, not a Fade track. Agents that can't
find a tool for it fall back to a fade-from-black: wrong when the user wants a blend.

- **Can Blend is UI-only.** It is not an editor property: `MovieSceneCameraCutTrack`
  exposes only `display_name`, `eval_options`, `display_options`, `condition_container`,
  `decorations`, `track_row_display_names`, `track_tint` (Python stub and
  `EditorToolset.ObjectToolset.GetProperties` both fail on `bCanBlend` / `can_blend`).
  Ask the person: Sequencer → right-click the **Camera Cuts** track → **Can Blend**.
- **The ease-in is scriptable:** `MovieSceneCameraCutSection.set_ease_in_duration(frames)`
  (inherited from `MovieSceneSection`; `easing` is also an editor property).

Fade to black only at the end, before control returns.

### Check the camera path for clipping

After keying, scrub the camera at every key and midway between keys (screenshot or a
trace from the camera position): orbits clip trees and walls when the orbit radius
contains geometry (a 7.5 m orbit around a shop counter passes through the shop wall).
Shrink the radius or add a key, then check again.

## Cutscene audio: MetaSound through Epic MCP

Import → MetaSound → device, all by MCP:

1. `EditorToolset.SoundWaveToolset.ImportFile` — wav/ogg → Sound Wave asset under the
   project's content root.
2. `MetaSoundToolset.MetaSoundAuthoringToolset`: `CreateSourcePresetBuilder` (or
   `CreatePatchPresetBuilder`) → `SetDefaults` (looping, volume, the wave input) →
   `BuildToAsset`. Edit an existing one: `FindMetaSoundAssets` → `AttachBuilderToAsset`
   → `SetDefaults` → `CommitBuilderToAsset` → `DetachBuilderFromAsset`.
3. Play it with an **Audio Player** device (music, ambience, loops, one-shots); set the
   asset with `CreativeDeviceSubsystem.SetClassicDeviceOption`. Streaming-sound subtitles now wait for
   the sound to start.

## FX and sound tracks in a sequence

- **Niagara burst at a frame:** place the effect (e.g. Fortnite's gas explosion Niagara
  system) with **Auto Activate off**, bind it → **+ → Niagara Component** → **FX System
  Toggle** track → key **Trigger** (or Activate / Deactivate) at the frame.
- **One-shot sound:** **+ Track → Audio Track** → drop the Sound Wave / MetaSound at the
  frame. Use an Audio Player device for music and loops instead (above).
- **Run beside an FX blast:** key the actor's Transform with **Linear** keys so the speed
  stays constant, and fire the FX once the actor is clear of it.
- Device options for a repeating cutscene: **Loop Playback**, and **On Finish → Restore
  State** on the last one, so the bound props go back to where they started.

## Multi-actor choreography

1. Block shot list (times + who moves).
2. Bind each actor + camera.
3. Key transforms sparsely; ease arrivals.
4. `get_sequence_info` after each bind batch.
5. PIE with 2+ players when possible — join-in-progress / camera contention
   won't show in a solo editor scrub.
6. `save_asset` on the sequence → `save_current_level()`.

## Failure table

| Symptom | Fix |
|---------|-----|
| Nothing plays in game | Device not wired / Auto Start off with no trigger |
| Double playback | Two triggers overlapping |
| Stuck camera | Pause-at-end; restore player control explicitly |
| Shot fades in from black instead of blending from the player | Camera Cut track **Can Blend** not set (track right-click menu, no script path); a Fade track was used instead |
| Camera passes through a wall / tree | Orbit radius contains geometry; check every key, shrink the radius |
| `Play()` does nothing for one player | Device not set to *Everyone*: use `Play(Agent)` |
| Keys missing | Outside section range; re-add keys via tool |
| Actor doesn't move | Wrong binding / wrong actor_path label |
| Capabilities false | Fall back to Verse prop anim or FBX anim path |

## Don'ts

- Don't build a 3-minute single sequence — split.
- Don't animate everything in the level — only what the shot needs.
- Don't skip `anim_author_capabilities`.
- Don't use Stop-at-end for camera sequences when Pause is available.

## Related

- Transform / Verse / AnimSequence basics → `anim_authoring`
- Shot framing in the level → leveldesign `cinematic_composition`
- Lighting the shot → leveldesign `lighting`
- NPC acting → `npc_characters`, `retargeting`
