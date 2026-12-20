---
description: "Client-side Verse with the <predicts> effect: which events start predicted code (player input events, component TickEvents), what it can touch (transforms smoothed, sound / particle Play-Stop, input; character read-only; no cameras, no built-in physics, devices only inside dictate), allowed field types, the dictate: block, transform access rules on clients, best practices (DeltaTime, store input then tick, server timers, loop sounds on state change, distance triggers, pools), per-platform frame budget, troubleshooting, and three full examples (hovercraft with boost, sentry drone, shared buzzer with server cooldown)"
metadata:
  order: 7
  label: "Client prediction (<predicts>)"
  default_enabled: false
  load_condition: "Instant response to player input, client-side Verse, <predicts> or dictate in code, input lag / delayed doors, sounds or vehicles, per-frame movement in a component tick (TickEvents.PrePhysics / PostPhysics), Verse-driven vehicles, carts, hovercraft, drones, swarms, knockback, grapples, top-down or arena shooters, instant pads / pickups / triggers, rhythm or timing games, 'Predicts: Auto-disabled', compile errors on <predicts> fields or overrides"
---

## Client prediction (`<predicts>`)

Without it, every line of island Verse runs on the server: a press travels to the server,
the code runs, the result travels back, and only then does the door open or the sound play.
A `<predicts>` member function runs **on the player's client right away and on the server
too**. The server stays in charge: rewards, damage, eliminations and anything that must be
fair run only on the server (inside `dictate:`), and when client and server disagree the
server wins and the engine smooths the client's view to match.

Opt-in per function; unmarked code is unchanged. Works in UEFN sessions and published
islands. Exact `<predicts>` marks on APIs come from the digest of the installed build
(`search_verse_digest("<predicts>")`, `get_verse_api(name)`) — the digest wins over this page.

> **Exception to hard rule 3.** `keyframed_movement_component` is still the default for
> every mover. Per-frame `SetGlobalTransform` is right **only** inside a `<predicts>` tick
> driven by player input or your own predicted maths (a vehicle, a drone, a swarm). Predicted
> code cannot touch an entity with a simulating `keyframed_movement_component` at all.

### Good fits

- Vehicles, tanks, carts, creatures moved by your own Verse code
- Arena and top-down games: shooting, knockback, grapples, pushing
- Swarms and crowds steered by a player's input
- Moving platforms, doors, pads, pickups, distance-based triggers
- Instant sounds and particles on player actions
- Rhythm and timing games driven by a server clock

### Setup in four steps

1. **Mark a member function `<predicts>`.** The function passed to `Subscribe` must be a
   `<predicts>` method of a class (Scene Graph component, `creative_device` subclass or a
   plain class). It may call other `<predicts>` methods and module-level `<predicts>` helpers.
2. **Subscribe it from server code** (`OnBeginSimulation`, a player-join handler). `Subscribe`
   itself is not `<predicts>`.
3. **Mark every field it reads or writes `<predicts>`.** The server syncs `<predicts>` fields
   of the subscribed object, and of objects reachable from it through `<predicts>` fields,
   for objects in range of that player.
4. **Put server-only work in `dictate:`.** It runs only on the server; on a client it does
   nothing. `dictate:` has type `void`.

```verse
health_component := class<final_super>(component):
    @editable RewardGranter:item_granter_device = item_granter_device{}  # unmarked: dictate only
    var Health<predicts>:int = 100

    ApplyDamage(Attacker:player, Amount:int)<predicts>:void =
        if (Health > 0, Amount > 0):
            set Health = Max(0, Health - Amount)
            if (Sound := Entity.GetComponent[sound_component]):
                Sound.Play()                  # instant on the client
            if (VFX := Entity.GetComponent[particle_system_component]):
                VFX.Play()
            if (Health = 0):
                dictate:                      # server only
                    if (Mesh := Entity.GetComponent[mesh_component]):
                        Mesh.Disable()
                    RewardGranter.GrantItem(Attacker)
```

### Events that start predicted code (the full list)

| Event | From | Use |
|---|---|---|
| `TriggerActivationEvent`, `BeginDetectEvent`, `DetectionOngoingEvent`, `CancelActivationEvent`, `EndDetectEvent` | `/Verse.org/Input`: `GetPlayerInput[Player].GetInputEvents(Action)` | presses, holds, stick values |
| `TickEvents.PrePhysics`, `TickEvents.PostPhysics` | `/Verse.org/SceneGraph`, on every component | movement and anything per frame, at the client's frame rate |

Nothing else starts predicted code: device events, mesh overlap events
(`EntityEnteredEvent` …) and `Sleep` loops stay server-only. Only the **built-in** input
actions in `/Fortnite.com/Input` work; custom input action assets are not supported yet.

### What predicted code can affect

| System | Predicted? | What happens |
|---|---|---|
| Entity transforms (`GetGlobalTransform`, `SetGlobalTransform`) | yes, smoothed | No collision check: fast moves pass through walls unless your code tests for hits; a platform moved this way does not carry a Fortnite character. Small server differences blend in; large ones snap to the server |
| `sound_component` `Play()` / `Stop()` | yes | Immediate; updates to match the server if it disagrees |
| `particle_system_component` `Play()` / `Stop()` | yes | Immediate, follows the smoothed position, updates to match the server |
| Player input (`/Verse.org/Input`) | yes | Your own input runs at once; other players' input arrives late, held buttons continue and stick values fade until the next update |
| Fortnite character | read only | Keeps Fortnite's own movement prediction; predicted code reads where it is, never moves it |
| Cameras | no | |
| Built-in physics | no | `<predicts>` is off on islands with **Enable Physics (Beta)** on (default off). Your own physics maths in a predicted tick is fine |
| Creative devices | partly | A `creative_device` subclass can hold `<predicts>` fields and subscribe `<predicts>` methods to input events. Built-in devices (`button_device`, `item_granter_device`, `trigger_device` …), their events, actions and transforms are server-only: unmarked fields, used only inside `dictate:` |

### APIs predicted code can call

| Area | Calls |
|---|---|
| Entities, components | `GetComponent[]`, `GetComponents()`, `FindDescendantComponents()`, `FindAncestorComponents()`, `IsInScene[]`, `component.Entity` |
| Transforms | `GetGlobalTransform()`, `SetGlobalTransform()` (rules below) |
| Audio, effects | `sound_component.Play()` / `Stop()`, `particle_system_component.Play()` / `Stop()` |
| Math | `/Verse.org/Verse` maths marked `<predicts>` (`Clamp`, `Min`, `Max` …); `/Verse.org/SpatialMath` `vector3`, `rotation`, `transform`; `/UnrealEngine.com/Temporary/UI` basic `vector2` / `vector2i` (create, `X`/`Y`, `+ - *`; `vector2` also `/`; `vector2i` also `DotProduct`, `Equals[]`, `ToString`). `vector2` `Length`, `Distance`, `DotProduct`, `Lerp` stay server-only |
| Utilities | `ToString()`, `Join()`, `Print()`, `Err()`, `log.Print()` with a string. Client `Print` output exists in UEFN edit sessions only |

Not callable from predicted code (server-only — do it in `dictate:` or in setup): spawning
or removing entities, `mesh_component` `Enable()` / `Disable()`, `GetFortCharacter[]`, random
numbers, time, `Sleep`, every device. `Play` / `Stop` are bare `<predicts>`, so a
`<predicts><transacts>` function cannot call them: keep sound/VFX calls in bare
`<predicts>` functions. Check any other name with `get_verse_api` before using it.

### Fields, structs and other rules

- **Field types:** `int`, `float`, `logic`, enums, class references, options `?t` of those,
  and structs whose `<predicts>` fields use those. **Never** `string`, arrays `[]t`, maps
  `[k]v` or class-type values, even inside an option or struct. A `<predicts>` class
  reference syncs the reference only, not the unmarked fields behind it.
- **Overrides:** an `<override>` of a `<predicts>` field is already `<predicts>`; writing it
  again is a compile error.
- **Structs:** `my_struct := struct<predicts>{…}` lets predicted code create values; mark its
  fields `<predicts>` separately. Island code cannot declare `class<predicts>` or
  `interface<predicts>`.
- **Outside `dictate:`** predicted code cannot construct class instances, call constructors
  or `spawn`.
- **No parametric `<predicts>`:** not on `(t:type)` functions, parametric structs, or members
  (fields, methods, overrides) of parametric classes / interfaces. Calling built-in generic
  `<predicts>` functions (`GetComponent[sound_component]`) is fine.
- **Locals, parameters, immutable module constants** work directly and are never marked.
  Unmarked class / struct fields and module-scope `var`s need `dictate:`.
- **Other effects still apply:** a function called in an `if` still needs `<decides>`
  (plus `<transacts>` if it changes state) next to `<predicts>`: `FindTarget()<predicts><decides><transacts>:entity`. → `effects`

### Transform access on a client

- **Ordinary Scene Graph entities:** read and move freely. An entity without a
  `transform_component` reads the nearest ancestor that has one. Give every entity you move
  its `transform_component` on the server first.
- **Read only** (`GetGlobalTransform` yes, `SetGlobalTransform` no): the Fortnite character's
  root entity; any entity whose transform follows another entity as its origin (directly or
  through an ancestor).
- **Neither:** entities with a simulating `keyframed_movement_component` (even paused or
  stopped); entities backed by Fortnite actors or Creative devices; non-root parts of a
  character; entities following a non-entity origin (actor, socket).
- A forbidden access raises a **client** Verse runtime error (client log) and stops the
  function at that line; prediction stays on. An entity not yet synced to that client (out
  of range) stops it **silently**. Either way the server still runs everything, so it looks
  like prediction did not run. Guard stored references with `IsInScene[]`.

### Best practices

- **Scale continuous movement by `DeltaTime`**, never a fixed step per tick:
  ```verse
  # Wrong: twice as fast at 60 fps as at 30 fps
  NextPos := Current.Translation + Forward * 10.0
  # Right: same speed at every frame rate
  NextPos := Current.Translation + Forward * (600.0 * DeltaTime)
  ```
- **Store input when it arrives, use it in the tick.** Input events and ticks run at
  different rates: write the value to a `<predicts>` field in the handler, act on it in
  `TickEvents.PrePhysics` / `PostPhysics`.
- **Never rely on tick order.** Tick handlers may run in another order on a client: read
  every position before writing any, or move interacting entities from one function.
- **Long timers and cooldowns live on the server** (`spawn` + `Sleep` inside `dictate:`);
  share a ready flag or whole seconds through a `<predicts>` field (Example 3).
- **Looping sounds start and stop on a state change**, never `Play()` every frame:
  ```verse
  if (Mode <> LastMode):
      if (Mode = drive_mode.Boost):
          if (Sound := BoostSound?) { Sound.Play() }
      else if (LastMode = drive_mode.Boost):
          if (Sound := BoostSound?) { Sound.Stop() }
      set LastMode = Mode
  ```
- **Instant pads, pickups, triggers: distance or bounds checks in the tick.** Overlap events
  are server-only.
- **Pool on the server, move in predicted code.** Create entities during setup, move them into
  or out of play with `SetGlobalTransform()`; check `IsInScene[]` first.
- **Same maths on both sides.** Never change a local inside `dictate:` — client and server
  then compute different results. Only the server-only *action* goes inside:
  ```verse
  # Wrong
  var Speed:float = 500.0
  dictate { set Speed = 900.0 }
  # Right
  dictate { RewardGranter.GrantItem(Player) }
  ```
- **Few `<predicts>` fields.** Mark only what predicted code reads or writes; never cache what
  `GetGlobalTransform()` or a quick sum gives you. Each field costs CPU and network every frame.
- **Light per-frame work.** No per-frame time cap: heavy loops or `Print` in a tick lower that
  player's frame rate.
- **No runaway calls.** A call that runs too long, loops too often or nests too deep is
  stopped; a player who keeps hitting that (or whose connection can't keep up) gets
  `<predicts>` turned off and falls back to server-only. In edit sessions it shows a warning
  instead (network overload only logs; a broken stream still turns it off). Ordinary runtime
  errors stop only that one call.

### Frame budget (most predicted work per frame, steady network)

Leave plenty of room for art, rendering and other gameplay; busy multiplayer lowers these.
Test on the slowest platform you support.

| Work per frame | PC 60 | PS5 60 | Switch 2 60 | PS4 60 | PS4 30 | Switch 30 |
|---|---|---|---|---|---|---|
| Entities with an empty predicted tick | 1200 | 730 | 430 | 190 | 420 | 340 |
| Entities moving every frame | 260 | 260 | 140 | 62 | 130 | 130 |
| Transform reads (across 50 entities) | 19000 | 9900 | 3500 | 750 | 2700 | 2600 |
| `int` field writes (8 per ticking entity) | 2000 | 1800 | 1100 | 510 | 900 | 810 |

### Example 1 — hovercraft with boost

One driver steers with the movement stick and holds Sprint to boost. Input handlers only
store values; `OnPrePhysics` toggles thruster sound / VFX on boost transitions and moves
the entity every frame.

```verse
using { /Fortnite.com/Input }
using { /Fortnite.com/Playspaces }
using { /Verse.org/Input }
using { /Verse.org/SceneGraph }
using { /Verse.org/Simulation }
using { /Verse.org/SpatialMath }

hovercraft_component<public> := class<final_super>(component):
    @editable CruiseSpeed<predicts>:float = 800.0
    @editable BoostSpeed<predicts>:float = 1500.0
    @editable TurnSpeed<predicts>:float = 140.0

    var Throttle<predicts>:float = 0.0
    var Steer<predicts>:float = 0.0
    var IsBoosting<predicts>:logic = false
    var WasBoosting<predicts>:logic = false

    var Driver:?player = false       # server only
    var Subs:[]cancelable = array{}  # server only

    # Record input for the next tick.
    OnMove(Player:player, Axes:vector3)<predicts>:void =
        set Throttle = Clamp(Axes.Forward, -1.0, 1.0)
        set Steer = Clamp(Axes.Left, -1.0, 1.0)  # +Axes.Left steers right

    OnMoveEnd(Player:player, Elapsed:float)<predicts>:void =
        set Throttle = 0.0
        set Steer = 0.0

    OnBoostStart(Player:player, Pressed:logic)<predicts>:void =
        set IsBoosting = Pressed

    OnBoostEnd(Player:player, Elapsed:float)<predicts>:void =
        set IsBoosting = false

    # Apply saved input each frame.
    OnPrePhysics(DeltaTime:float)<predicts>:void =
        if (IsBoosting <> WasBoosting):
            SetBoostEffects(IsBoosting)
            set WasBoosting = IsBoosting

        if (IsBoosting? or Throttle <> 0.0 or Steer <> 0.0):
            ForwardSpeed := if (IsBoosting?) then BoostSpeed else Throttle * CruiseSpeed
            Current := Entity.GetGlobalTransform()
            NextRotation := Current.Rotation * MakeRotationDegrees(vector3{Up := 1.0}, -Steer * TurnSpeed * DeltaTime)
            NextPosition := Current.Translation + NextRotation.GetForwardAxis() * (ForwardSpeed * DeltaTime)
            Entity.SetGlobalTransform(transform{Translation := NextPosition, Rotation := NextRotation, Scale := Current.Scale})

    SetBoostEffects(Active:logic)<predicts>:void =
        if (Sound := Entity.GetComponent[sound_component]):
            if (Active?):
                Sound.Play()
            else:
                Sound.Stop()
        if (VFX := Entity.GetComponent[particle_system_component]):
            if (Active?):
                VFX.Play()
            else:
                VFX.Stop()

    # Server setup and cleanup.
    OnBeginSimulation<override>():void =
        (super:)OnBeginSimulation()
        if (Playspace := Entity.GetPlayspaceForEntity[]):
            set Subs = array:
                TickEvents.PrePhysics.Subscribe(OnPrePhysics)
                Playspace.PlayerAddedEvent().Subscribe(TryBindDriver)
            for (Player : Playspace.GetPlayers()):
                TryBindDriver(Player)

    OnEndSimulation<override>():void =
        for (Sub : Subs):
            Sub.Cancel()
        if (WasBoosting?):
            SetBoostEffects(false)
        set Subs = array{}
        set Driver = false
        (super:)OnEndSimulation()

    TryBindDriver(Player:player):void =
        if (not Driver?, Input := GetPlayerInput[Player]):
            set Driver = option{Player}
            Input.AddInputMapping(Character.TraversalMapping)
            Move := Input.GetInputEvents(Character.Move)
            Boost := Input.GetInputEvents(Character.Sprint)
            set Subs = Subs + array:
                Move.BeginDetectEvent.Subscribe(OnMove)
                Move.TriggerActivationEvent.Subscribe(OnMove)
                Move.EndDetectEvent.Subscribe(OnMoveEnd)
                Boost.BeginDetectEvent.Subscribe(OnBoostStart)
                Boost.EndDetectEvent.Subscribe(OnBoostEnd)
```

### Example 2 — sentry drone that guards the player

Floats at the owner's shoulder (guard), flies at any enemy in range (attack), then flies
back (return). `EnemiesRoot` points at the parent entity of your Scene Graph enemies (each
with an `enemy_target_component`), so the drone scans that group, not the whole island.
The client hides the hit target at once; only the server removes it.

```verse
using { /Fortnite.com/Characters }
using { /Fortnite.com/Playspaces }
using { /Verse.org/SceneGraph }
using { /Verse.org/Simulation }
using { /Verse.org/SpatialMath }

# Add this component to the Scene Graph enemy entities under EnemiesRoot.
enemy_target_component<public> := class<final_super>(component){}

sentry_drone_component<public> := class<final_super>(component):
    @editable EnemiesRoot<predicts>:?entity = false
    @editable EngageRange<predicts>:float = 600.0
    @editable AttackRange<predicts>:float = 120.0
    @editable DroneSpeed<predicts>:float = 1400.0

    var OwnerEntity<predicts>:?entity = false
    var IsReturning<predicts>:logic = false

    var Subs:[]cancelable = array{}  # server only

    OnPrePhysics(DeltaTime:float)<predicts>:void =
        if (CharEntity := OwnerEntity?, CharEntity.IsInScene[]):
            CharXform := CharEntity.GetGlobalTransform()
            DroneXform := Entity.GetGlobalTransform()
            ShoulderPos := CharXform.Translation + CharXform.Rotation.GetLeftAxis() * 90.0 + vector3{Up := 160.0}

            if (IsReturning?):
                NewPos := MoveTowards(DroneXform, ShoulderPos, DroneXform.Rotation, DroneSpeed * DeltaTime)
                if (Distance(NewPos, ShoulderPos) <= 25.0):
                    set IsReturning = false
            else if (Target := FindNearestEnemy[CharXform.Translation]):
                TargetPos := Target.GetGlobalTransform().Translation
                NewPos := MoveTowards(DroneXform, TargetPos, DroneXform.Rotation, DroneSpeed * DeltaTime)
                if (Distance(NewPos, TargetPos) <= AttackRange):
                    if (Sound := Entity.GetComponent[sound_component]):
                        Sound.Play()
                    if (VFX := Entity.GetComponent[particle_system_component]):
                        VFX.Play()
                    # Out of play at once on the client; the server removes the entity.
                    Target.SetGlobalTransform(transform{Translation := vector3{Up := -100000.0}})
                    dictate:
                        Target.RemoveFromParent()
                    set IsReturning = true
            else:
                MoveTowards(DroneXform, ShoulderPos, CharXform.Rotation, DroneSpeed * DeltaTime)

    FindNearestEnemy(OwnerPos:vector3)<predicts><decides><transacts>:entity =
        Root := EnemiesRoot?
        Root.IsInScene[]
        var BestTarget:?entity = false
        var BestDist:float = EngageRange
        for (Enemy : Root.FindDescendantComponents(enemy_target_component)):
            Dist := Distance(OwnerPos, Enemy.Entity.GetGlobalTransform().Translation)
            if (Dist < BestDist):
                set BestTarget = option{Enemy.Entity}
                set BestDist = Dist
        BestTarget?

    MoveTowards(Current:transform, Goal:vector3, NextRotation:rotation, MaxStep:float)<predicts>:vector3 =
        if (MaxStep <= 0.0):
            return Current.Translation
        ToGoal := Goal - Current.Translation
        Remaining := ToGoal.Length()
        NextPos := if (Remaining <= MaxStep) then Goal else Current.Translation + ToGoal.MakeUnitVector() * MaxStep
        Entity.SetGlobalTransform(transform{Translation := NextPos, Rotation := NextRotation, Scale := Current.Scale})
        NextPos

    # Server setup and cleanup (a real island also refreshes OwnerEntity on respawn).
    OnBeginSimulation<override>():void =
        (super:)OnBeginSimulation()
        if (Playspace := Entity.GetPlayspaceForEntity[]):
            set Subs = array:
                TickEvents.PrePhysics.Subscribe(OnPrePhysics)
                Playspace.PlayerAddedEvent().Subscribe(TryBindOwner)
            for (Player : Playspace.GetPlayers()):
                TryBindOwner(Player)

    OnEndSimulation<override>():void =
        for (Sub : Subs):
            Sub.Cancel()
        set Subs = array{}
        set OwnerEntity = false
        set IsReturning = false
        (super:)OnEndSimulation()

    TryBindOwner(Player:player):void =
        if (not OwnerEntity?, Char := Player.GetFortCharacter[], CharEntity := Char.GetEntity[]):
            set OwnerEntity = option{CharEntity}
```

### Example 3 — shared buzzer with a server cooldown

Any player presses Interact to claim the buzzer: instant sound and VFX on their client;
`dictate:` makes sure only the first press to reach the server wins the item. The
cooldown runs on the server (`spawn` + `Sleep`), so every player shares it with no drift.

```verse
using { /Fortnite.com/Devices }
using { /Fortnite.com/Input }
using { /Fortnite.com/Playspaces }
using { /Verse.org/Input }
using { /Verse.org/SceneGraph }
using { /Verse.org/Simulation }

shared_buzzer_component<public> := class<final_super>(component):
    @editable RewardGranter:item_granter_device = item_granter_device{}
    @editable WinSound:audio_player_device = audio_player_device{}
    @editable CooldownSeconds:float = 5.0

    var IsReady<predicts>:logic = true
    var Subs:[]cancelable = array{}  # server only

    # Instant feedback on the client; only the server confirms the winner.
    OnBuzz(Player:player, Pressed:logic)<predicts>:void =
        if (Pressed?, IsReady?):
            set IsReady = false
            if (PressSound := Entity.GetComponent[sound_component]):
                PressSound.Play()
            if (PressVFX := Entity.GetComponent[particle_system_component]):
                PressVFX.Play()
            dictate:
                RewardGranter.GrantItem(Player)
                WinSound.Play(Player)
                spawn:
                    ResetAfterCooldown()

    ResetAfterCooldown()<suspends>:void =
        Sleep(CooldownSeconds)
        if (IsInScene[]):
            set IsReady = true

    # Server setup and cleanup.
    OnBeginSimulation<override>():void =
        (super:)OnBeginSimulation()
        if (Playspace := Entity.GetPlayspaceForEntity[]):
            set Subs = array:
                Playspace.PlayerAddedEvent().Subscribe(BindPlayer)
            for (Player : Playspace.GetPlayers()):
                BindPlayer(Player)

    OnEndSimulation<override>():void =
        # Leave Character.InteractMapping on so normal Fortnite interact keeps working.
        for (Sub : Subs):
            Sub.Cancel()
        set Subs = array{}
        set IsReady = true
        (super:)OnEndSimulation()

    BindPlayer(Player:player):void =
        if (Input := GetPlayerInput[Player]):
            Input.AddInputMapping(Character.InteractMapping)
            set Subs = Subs + array:
                Input.GetInputEvents(Character.Interact).BeginDetectEvent.Subscribe(OnBuzz)
```

Examples 1–3 are Epic's, from the page below. Check each `using` path and input name
(`Character.TraversalMapping`, `Character.Sprint`, `Character.Interact`) against the
installed digest before you build.

### Troubleshooting

| Symptom | Likely cause | Check |
|---|---|---|
| Input does nothing | mapping not active, or `Subscribe` never ran | `AddInputMapping(...)` ran for that player; `GetPlayerInput[Player]` succeeded on the server |
| Works but still lags | not running on the client | function is `<predicts>`; subscribed to an input event or component tick (not a device or overlap event); Enable Physics (Beta) off; the response sits outside `dictate:`; network stats overlay shows `Predicts: On` (hidden when off or blocked by physics, red `Predicts: Auto-disabled` if turned off mid-game) |
| Stops partway on the client, server carries on | forbidden transform access (client log) or an unsynced entity | Transform access above; client log; `IsInScene[]` on stored entities |
| Compile error on a field, `<override>` or `if` | unsupported field type, repeated `<predicts>` on an override, unmarked field outside `dictate:`, missing `<decides>` / `<transacts>` | Fields, structs and other rules above; `compile_errors` |
| Warning banner in edit session, or `<predicts>` turns off mid-game | a call too long / too many loops / too deep, or network overload | drop heavy loops and per-frame `Print`, fewer field writes per frame, compare with the frame budget |
| `Print` from a client run not in the editor log | client output goes to the client log, edit sessions only | read the client log (`uefn-logs`) |

### Further reading

- Epic: [Execute Client-Side Verse with Predicts](https://dev.epicgames.com/documentation/fortnite/execute-clientside-verse-with-predicts-in-fortnite) — the source of this page's tables and examples.
- Credit: this page draws on the open-source Verse skill by Magnus Enebakk (@enebz2): [magnusenebakk-epic/verse-skill](https://github.com/magnusenebakk-epic/verse-skill) —
  [`reference/apis/client-prediction.md`](https://github.com/magnusenebakk-epic/verse-skill/blob/main/reference/apis/client-prediction.md)
  (what runs where, a compiled hover-pad example),
  [`reference/language/effects.md`](https://github.com/magnusenebakk-epic/verse-skill/blob/main/reference/language/effects.md) (`<predicts>` compile rules and the marked-API table) and
  [`reference/apis/input.md`](https://github.com/magnusenebakk-epic/verse-skill/blob/main/reference/apis/input.md) (client-predicted input handlers).
- In this pack: `effects` (effect rules still apply), `async` (server timers), `sys_input_devices`
  (device-based input, server-only); scenegraph `movement_transforms` (keyframed default),
  `input` (entity input, server-only).
