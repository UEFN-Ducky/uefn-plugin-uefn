---
description: "Overlay minigames — per-agent instance map, stasis, a pre-placed UMG cell grid driven by Verse fields (no Verse canvas), input_trigger movement, game loop, cleanup"
metadata:
  order: 38
  label: "Game systems — overlay minigame / grid board (MinigameController)"
  default_enabled: false
  load_condition: "Building an on-screen overlay or grid minigame — board cells, stasis, input triggers, per-player game instances"
---

## Overlay minigame — MinigameController

A full-screen (or panel) game that runs **on the UI** while the character is frozen in the
world. The board is a UMG widget like every other screen — never a Verse canvas (`ui`).
Start / pause / results / quit screens are kit screens (`verse_ui_kit`). A frozen player
(stasis, or the kit's `Helper.HoldPlayerStill`) is released on **every** way out, and Back
always leaves the game. Input: `sys_input_devices`.

### Pieces

```
minigame_device (creative_device)
  @editable PlayerManager, EnterButton, input_trigger_devices…
  var Games : [agent]minigame_instance = map{}

minigame_instance (class<unique>)
  grid state ([]int), Board : UW_Mini_Board, GameLoop
```

### The board widget

Fix the largest board size (e.g. 10 × 20) and pre-place every cell:

```
CanvasPanel Root_Canvas
  Overlay Board_Overlay (centre)
    Image Board_Bg
    UniformGridPanel Cells_Grid
      Image Cell_0_0 … Cell_9_19          (one per cell, small square brush)
```

Each cell gets a `color` field (`Cell_0_0_Color`) bound to its Image's `ColorAndOpacity`.
Generate the fields and bindings for all cells in one Epic `execute_python` script (`await call_tool`), not a call per
cell. Smaller boards hide unused cells with `IsCellVisible` fields.
Line clear / score: a Widget Animation (`umg_animations`), e.g. a row flash.

### Enter / exit

1. Player hits a world `button_device` → create an instance if under `MaxConcurrent`.
2. `PutInStasis` (confirm the digest API) and optionally hide the character.
3. `AddWidget(Board, player_ui_slot{ InputMode := ui_input_mode.None })`.
4. `Register` the movement / exit input triggers for that agent.
5. `spawn{ GameLoop() }`.
6. Exit / game over → unregister, `RemoveWidget`, release stasis, show the character,
   drop the map entry.

### Game loop

```verse
GameLoop<private>()<suspends> : void =
    loop:
        if (not Playing?):
            break
        Sleep(TickSeconds)          # e.g. 0.05
        ApplyHeldMovement()         # flags from input_trigger Pressed/Released
        StepGravityOrLogic()
        PushChangedCells()          # set only the fields whose value changed
```

### Cross-mode cleanup

Expose `KickPlayerOut(Agent)` / `KickAllPlayersOut()` so other modes (match start) can eject
minigame players. On `PlayerRemoved`, always clean up that agent's instance.

### Gotchas

- Capacity: refuse entry when `Games` length >= max.
- `.None` + input triggers — not UI buttons — for movement.
- Unregister inputs on every exit path and on leave.
- Write only changed cells per tick; writing every field every tick floods replication.
