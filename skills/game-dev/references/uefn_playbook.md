---
description: "How to run each GAME.md recipe on a UEFN island with Ducky tools: first hour, the door with devices or Verse, two takes with Play Tester, diagnosing symptoms in Fortnite, paid generation with Ducky, perf and memory, checkpoint and handoff."
metadata:
  label: GAME.md in UEFN
  default_enabled: false
---

# GAME.md in UEFN

UEFN facts that change the recipes: **1 uu = 1 cm**, Z up (Epic MCP speaks XYZ; the UEFN world is LUF). The build grid is **512 uu**, one wall story is about **384 uu** and the player is about **190 uu** tall. The player controller, camera and input are Fortnite's. You add **devices** and **Verse**, not a character controller. A "build" is a **Launch Session** or a **private version** (`ducky_publish_private_version`), never a packaged exe.

## First hour in UEFN

| Elapsed | UEFN way | Evidence (Ducky tool) |
| --- | --- | --- |
| 0–5 | `ducky_get_status`; read `Content/Verse/**`; Epic `unreal__*` census of the devices in the level; `project_memory_list`. | Launch path = the island + its session; what already works. |
| 5–15 | Graybox with Fortnite Creative props or primitives placed with `AddToSceneFromClass`. One decision through one device (button, trigger, mutator zone). | `take_high_res_screenshot` of two states. |
| 15–30 | Win (end game or score device), recoverable miss (player spawner or round reset), reset. | `playtester_run` for the win and the miss. |
| 30–45 | Make the confusing moment readable: light, color, a billboard or HUD message, the camera. | Before and after with the same camera (`take_high_res_screenshot`, same transform). |
| 45–60 | Build Verse clean (`workspace_compile_verse`), a fresh session, the wrong route, a private version, `NEXT.md`. | Private version id + Play Tester results. |

Load `skill_read_subskill("uefn", "core")` before device work and `skill_read_subskill("verse", "core")` before Verse. Verse devices stay hidden in game. Never scale Creative devices: use their Width/Height/Depth options.

## Five lines, UEFN examples

- **Fantasy:** what Fortnite can't already give the player. **Decision:** a device or Verse branch the player picks differently on run two. **Signal:** a prop moving, a light, an `audio_player_device`, a HUD message. **Recovery:** respawn time, round reset, checkpoint device. **Proof:** two `playtester_run` goals from the same player spawn.

## Door in UEFN

Same exercise as `game_md` › `Worked example. The door`, in UEFN units: gap **120 uu** wide, panel **4 uu** thick and **210 uu** tall, player radius about **34 uu** (the Fortnite capsule, not the 24 cm in the GAME.md top view). Fortnite's own door props (in building pieces) already swing and collide. Use one when the interaction exists already; build this when you need control.

**A. Devices only (no Verse):** a **Prop Mover** on the panel, triggered by a **Button**. Its rotation option turns the panel about the prop's pivot, so the pivot must sit on the hinge. A **Customizable Light** turns on at "closed". One **Audio Player** plays the click from the mover's "finished" event, never from the button.

**B. Verse (one latch event drives the click and the visible change).** Checked against this island's digests: `creative_prop.MoveTo(vector3, rotation, float)<suspends>:move_to_result`, `rotation.ApplyYaw`, `DegreesToRadians`, `button_device.InteractedWithEvent`. **The class has not been compiled.** Before wiring it, run `workspace_compile_verse` in the target island, then `get_verse_editables`.

```verse
using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/SpatialMath }

# Panel pivot must sit on the hinge (author the mesh that way in Blender).
hinge_door_device := class(creative_device):
    @editable Panel : creative_prop = creative_prop{}
    @editable Button : button_device = button_device{}
    @editable LatchSound : audio_player_device = audio_player_device{}
    @editable LatchLight : customizable_light_device = customizable_light_device{}
    @editable OpenDegrees : float = 90.0
    @editable SwingSeconds : float = 0.6

    var IsOpen : logic = false
    var IsMoving : logic = false
    var LatchCount : int = 0

    OnBegin<override>()<suspends> : void =
        LatchLight.TurnOn()
        Button.InteractedWithEvent.Subscribe(OnPressed)

    # Presses during the swing are ignored (GAME.md step 4).
    OnPressed(Agent : agent) : void =
        if (not IsMoving?):
            spawn{ Swing() }

    Swing()<suspends> : void =
        set IsMoving = true
        Start := Panel.GetTransform()
        Sign := if (IsOpen?) then -1.0 else 1.0
        Target := Start.Rotation.ApplyYaw(Sign * DegreesToRadians(OpenDegrees))
        if (not IsOpen?):
            LatchLight.TurnOff()
        Result := Panel.MoveTo(Start.Translation, Target, SwingSeconds)
        if (Result = move_to_result.DestinationReached):
            if (IsOpen?):
                set IsOpen = false
                # The single latch event: click + light, once per closure.
                set LatchCount += 1
                LatchSound.Play()
                LatchLight.TurnOn()
            else:
                set IsOpen = true
        set IsMoving = false
```

Watch out: a `MoveTo` that is blocked returns `WillNotReachDestination`, and then no click plays, which is what GAME.md asks for. Props push players instead of stopping, so test "trigger the swing while standing in the way" in a session.

**Two takes for the door:** `playtester_run(goal="walk through the door after pressing the button", interact=True)`, then `playtester_run(goal="walk past the door without pressing anything")`, both from the same player spawn. The light state at the end of take B must be unchanged. Count latch clicks with `uefn-logs` (add a `Print` next to `LatchSound.Play()` while testing).

## Two takes with Play Tester

`skill_read_subskill("playtester", "core")`. Run both goals from one spawn, the intended one and the deliberate other one, plus a recovery goal. Each result must name the inputs, what was seen and the first divergence. Use `playtester_run(..., success="<yes/no question about the screen>")`. Verse unit checks go to the `tester` pack (`verse_test_run`). That is a unit test, not a playthrough (GAME.md "Outcome").

## Diagnose by symptom, in Fortnite

| GAME.md symptom | UEFN first check | Ducky route |
| --- | --- | --- |
| Miniature town | Props scaled off the 512/384 grid; doors under ~250 uu tall; camera FOV | `leveldesign` › core metrics |
| Wrong from the street | Silhouettes at thumbnail size from the player camera | `take_high_res_screenshot`, small |
| Place looks empty | NPC spawners with patrol paths, `npc-ai` behaviors | `npc-ai`, `conversations` |
| Weightless / sliding hero | Custom animation on a Fortnite skeleton | `animation`, `duckyanimation`, `rigging` |
| Player misses the exit | Light, color, a HUD or billboard cue after a turn | `lighting`, `leveldesign` |
| Wet stone looks plastic | One roughness value everywhere | `materials`, `realistic-materials` |
| Good screenshot, stutters | Memory budget, too many moving props, Verse loops that run every tick | `asset-optimization`, `uefn-logs`, island Memory Calculator |
| Sound dead | No Audio Player attenuation, no silence | `audio_player_device` options via `ListClassicDeviceOptions` |
| Fails on another machine | Works only in your edit session; never tested in a private version on console or mobile | `ducky_publish_private_version` + test on the target device |

## Paid generation with Ducky

GAME.md's $0 rule covers every Ducky generator: `ducky_generate_image`, `meshy-api`, `tripo-api`, the `ai_model3d_*` tools and any fal MCP. The sequence is the same: name the problem in the current playable view, price the worst case, ask once (`ducky_ask_user`, the price in the question), reserve, submit once, never resubmit after a timeout (look the job up first), stage the file, check it in the same view, accept or reject with one reason. Keep the ledger JSON (`game_md` section `When a fal request is worth making`) in `%LOCALAPPDATA%/UEFN-Ducky/` or a private folder, never in `Content/`. A mesh goes in through `blender` → `export-pipeline` → UEFN import. Check the pivot (hinge), units (cm), collision and LODs (`collision-proxy`, `lod-pipeline`) before it replaces the gray panel.

## Performance and memory in UEFN

Measure in a session on the **target device** (PC, console, mobile), not in the editor viewport. Report the device, the route and the worst hitch. Check the island memory budget with the Memory Calculator, and `asset-optimization` for heavy meshes and textures. The 16.7 ms (60 fps) and 33.3 ms (30 fps) frame budgets from GAME.md still apply. Fortnite platforms on mobile and Switch are the floor.

## Checkpoint in UEFN

- **build/playable** → the private version id + island code, written to `NEXT.md`. **build/previous** → the last private version that verified.
- **Source** → `Content/Verse/**` committed in git when the island has a repo (stage named files only). Otherwise the Revision Control check-in.
- **evidence/** → Play Tester results and screenshots under the chat's attachments or `%LOCALAPPDATA%/UEFN-Ducky/`, never `Saved/DuckyCaptures`.
- **Durable lessons** → `project_memory_save`. That is the shared memory; NEXT.md holds this session's handoff.
- Picking up a checkpoint: launch the island, repeat the shortest Play Tester goal, then change anything.

## Final reply (UEFN)

Lead with the island and how to start it (session or private version code) and one line of controls. Then: which Play Tester goals passed, what remains a mockup, what was not checked (a device you can't reach, audio by ear), paid use (approved / billed / pending), the next single change.
