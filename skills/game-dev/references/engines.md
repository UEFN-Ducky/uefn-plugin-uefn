---
description: "The GAME.md door, two takes, perf checks and checkpoint in full Unreal Engine 5, Roblox (Luau, TweenService, ProximityPrompt), Godot, Unity and a plain browser file, with the Ducky packs for each."
metadata:
  label: "Engine recipes: Unreal, Roblox, Godot, Unity, web"
  default_enabled: false
---

# Engine recipes

Same method everywhere: graybox, one decision, win, miss and reset, two takes, checkpoint. Units differ: convert the GAME.md door (1.2 m gap, 0.04 m panel, 2.1 m tall, 0.24 m player radius) once.

| Engine | Units | Door gap | Input | Hinge | Latch event | Playtest tool |
| --- | --- | --- | --- | --- | --- | --- |
| UEFN | cm | 120 | Button device / Verse | prop pivot | Verse `MoveTo` result | `playtester` |
| Unreal 5 | cm | 120 | Enhanced Input action | SceneComponent at hinge | end of the timeline | PIE + standalone |
| Roblox | studs (~0.28 m) | ~4.3 | ProximityPrompt (E) | CFrame about the hinge | `Tween.Completed` | `roblox` › `playtest` |
| Godot 4 | m | 1.2 | InputMap action | Node3D parent | Tween `finished` | run the scene |
| Unity | m | 1.2 | Input System action | empty parent | coroutine end | Play mode + build |
| Web | px or m | — | `keydown` (not `repeat`) | canvas rotate | end of the animation | browser |

## Unreal

Keep the GAME.md Unreal guidance: read the project version, launch its own map and player path, reuse working input actions, work in a duplicate test map, verify the real game camera outside the editor viewport, test a packaged build separately if packaging matters, and name the exact version delivered. Retargeting: [Epic IK Retargeter for bipeds](https://dev.epicgames.com/documentation/unreal-engine/retargeting-bipeds-with-ik-rig-in-unreal-engine?lang=en-US).

- **Door:** Actor → `USceneComponent` Hinge (root) → `UStaticMeshComponent` Panel offset by half the width (60 cm) → Handle. An Enhanced Input action toggles; ignore presses while the timeline plays. A Timeline (or elapsed-time lerp) drives the hinge yaw from 0 to 90. Play the click and the visible change from the timeline's Finished event, closed state only.
- **Trap:** `SetRelativeRotation(..., bSweep=true)` sweeps **translation only**; rotation teleports. Sweep the panel against the pawn yourself (a box sweep along the arc in sub-steps, or overlap the rotated box before applying it) so the panel stops before contact.
- **Perf:** `stat unit`, `stat fps`, Unreal Insights over the same route, after a separate cold run; median, 95th percentile, worst hitch. Test a packaged Development or Shipping build on the target hardware.
- **Checkpoint:** packaged build folder + git or Perforce revision + `NEXT.md`.
- Ducky packs: `unreal-engine`, `unreal-export`, `animation`, `rigging`, `metahuman`, `lighting`, `materials`.

## Roblox

Load `skill_read_subskill("roblox", "core")` then `playtest`, `luau` and `remotes`. Studio's MCP runs Luau, playtests, captures the screen and simulates input.

- **Units:** 1 stud ≈ 0.28 m. Door 4.3 × 7.5 studs, 0.15 thick; character about 5 studs tall.
- **Door (server Script):** anchor the panel. Store `Hinge = Panel.CFrame * CFrame.new(-Panel.Size.X/2, 0, 0)` and `Offset = Hinge:Inverse() * Panel.CFrame`. Open target = `Hinge * CFrame.Angles(0, math.rad(90), 0) * Offset`. Tween a `CFrameValue` with `TweenService` and set `Panel.CFrame = Hinge * CFrame.Angles(0, angle, 0) * Offset` on `.Changed` (tweening `Panel.CFrame` straight to the target slides it along a chord instead of the arc). A `ProximityPrompt` (KeyboardKeyCode E, also works on gamepad and touch) toggles; set `Prompt.Enabled = false` while moving. Never open on `Touched`: proximity must not take control.
- **Latch:** on the close tween's `Completed` with `PlaybackState == Enum.PlaybackState.Completed`, play the `Sound` once and change the `PointLight`/`Color`. A cancelled tween does not click.
- **Blocking:** an anchored part moved by CFrame does not push characters. Before each step, `workspace:GetPartBoundsInBox(targetCFrame, Panel.Size)` for a Humanoid; if one is found, stop (GAME.md "stop before contact").
- **Server authority:** the prompt fires on the server, and state lives on the server. Clients only show it (`remotes` for anything a client asks).
- **Two takes:** `roblox` › `playtest`: start play from the same SpawnLocation, simulate the walk-through and the walk-past, read the console count of latch events, capture both screens.
- **Perf:** MicroProfiler (Ctrl+F6) and the Developer Console (F9) memory tab, on a phone as well. Report the device.
- **Checkpoint:** published place version (`open_cloud`, needs the person's key and approval) or a `.rbxl` copy + `NEXT.md`. Rojo or git for scripts if the project uses it.
- **Paid:** Creator Store purchases, Robux, Open Cloud uploads and generated assets all fall under the $0 rule.
- Moving files between Roblox and UEFN: `roblox` › `uefn_bridge`.

## Godot 4

Node3D Hinge → MeshInstance3D + StaticBody3D (AnimatableBody3D if it must push) offset 0.6 m. InputMap action `interact`, ignoring `event.is_echo()`. `create_tween().tween_property(hinge, "rotation:y", deg_to_rad(90), 0.6)`; latch on `finished`. Test `Engine.physics_ticks_per_second` at 30 and 60. Use the project's export preset for the build. Pack: `godot-export`.

## Unity

Empty GameObject Hinge → Panel (offset 0.6 m) with a kinematic Rigidbody + BoxCollider, moved with `Rigidbody.MoveRotation` in `FixedUpdate` so contacts resolve. Input System action `Interact` (`performed`, not held). A coroutine over elapsed time; latch event at the end of the close. Profiler + a development build on the target device. Pack: `unity-export`.

## Web (blank folder)

One offline `index.html`, Canvas 2D top view, no network. `keydown` with `if (e.repeat) return`. Pointer events cover touch. `requestAnimationFrame` with elapsed time. Port the eight checks from `game_md` into a `selfTest()` assert block. Label it "flat interaction study". Packs: `browser`, `ue_web_export`.
