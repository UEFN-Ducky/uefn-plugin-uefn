---
description: "Scene Graph input (Dec 5 2026 update, Experimental — blocks publishing): subscribe an entity to a player's input and read it in a component's OnReceive; the four priorities Modal, Menu, HUD, Game (highest first, consuming stops lower ones but not Fortnite's own controls yet); server-side only; Move's Left is positive when moving right; AddMapping for actions only Fortnite's controls turn on; comparing actions with = can fail; how it relates to /Verse.org/Input (GetPlayerInput, AddInputMapping, GetInputEvents)"
metadata:
  order: 16
  label: "Input on entities (Experimental)"
  default_enabled: false
  load_condition: "An entity or Scene Graph component that reacts to player input (keys, buttons, Move), input priorities Modal / Menu / HUD / Game, consuming input so other code doesn't get it, a menu or vehicle that captures input, input events in OnReceive, AddMapping, Scene Graph input subscription"
---

## Input on entities (Experimental)

New in the Dec 5 2026 update (UEFN 44) and **Experimental: an island that uses it cannot be published yet.** For a
publishable island keep player input on `/Verse.org/Input` (`GetPlayerInput`,
`AddInputMapping`, `GetInputEvents(Action)` → `TriggerActivationEvent` …) or the input
devices (verse `sys_input_devices`); the custom controller (`custom_player_controller`)
uses that path.

What it adds: an **entity subscribes to a player's input**, and the input arrives as a
scene event that the entity's components read in `OnReceive`, like perception events
(`perception`). Epic's notes give the behaviour but no signatures: find the subscribe call and the event type with
`verse_digest_changes("Input")` and `search_verse_digest("input")` before writing any code.
Don't invent names.

### How it behaves

- **Priorities:** four standard levels, **Modal**, **Menu**, **HUD**, **Game**. Subscribers
  get an input from the highest priority down. A menu subscribes at Menu, the gameplay
  entity at Game.
- **Consuming:** a subscriber can consume an input (return `true` from `OnReceive`, as with
  every scene event) so lower priorities never see it. Consuming does **not** yet stop
  Fortnite's own controls: the player still jumps or fires. Block those another way
  (stasis, disabling the item) while a menu is open.
- **Server only:** the events are delivered on the server. Expect network delay; this is not
  a client-predicted control path. For input that must feel instant, subscribe a
  `<predicts>` method to `/Verse.org/Input` events instead (`skill_read_subskill("verse", "predicts")`).
- **Move:** the `Left` value of the Move action is **positive when the player moves right**
  (the opposite of what `Left` suggests). Negate it before you treat it as a SpatialMath
  Left offset.
- **Fortnite-only actions:** an action that only Fortnite's built-in controls turn on may
  send subscribers nothing, or only the phases your `GetInputEvents` subscriptions already
  listen to. Turn on a mapping that contains the action with `AddMapping`.
- **Comparing actions:** checking an event's action with `=` can fail even when they
  match (known issue). Keep one subscription per action instead of one handler that
  compares.

### Rules

- One owner per input: decide which entity consumes it, and give it the right priority
  instead of checking a global "menu open" flag in every handler.
- Keep the subscription's `cancelable` and cancel it in `OnEndSimulation` or when the
  player leaves (verse `async`).
- Keep handlers short: they run on the server for every press.
- Before shipping, move the feature to `/Verse.org/Input` or a device, or wait until the
  digest no longer marks these names `@experimental`.
