---
description: "Health and damage pipeline (publishable since the Dec 5 2026 update) — /UnrealEngine.com/HealthPipeline + /Fortnite.com/FortHealthPipeline: health_component on Scene Graph entities and NPC templates, custom health pools set in code (GetHealthPools / GetHealthPool / AddHealthPool / RemoveHealthPool — no longer in Details or archetypes), NPC prefab starting / max Overshield, Shield and Health, custom health pools (health_pool_entry + health_pool_tag), Fortnite pools fort_health / fort_shield / fort_overshield, per-hit rules with health_adjustment_modifier stacks (event / pool / component layers), damage types (damage_tag subclasses), dealing damage or healing from Verse with damage_event / healing_event + SendUp (context Instigator + Participants), who hit me (OnReceive), OnDamaged / OnHealed / OnDied, a compiled destructible prop, the known issues, and when to use the classic fort_character damage API instead"
metadata:
  order: 13
  label: "Health & damage pipeline"
  default_enabled: false
  load_condition: "Destructible props or objects that take weapon damage, custom health pools / armor / barriers / stacking shields, damage types with resistances or immunities, damage over time, lifesteal, damage amplification, damaging or healing Scene Graph entities, health_component, damage_event, HealthPipeline, FortHealthPipeline, NPC health / shield / overshield on a prefab, health pools missing after an update, Contributors / Participants"
---

## Health & damage pipeline

> **Out of Experimental: islands that use it can be published** (Dec 5 2026 update). The
> digest decides: a name that still has `@experimental` above it blocks publishing. Players
> keep the classic `fort_character` API (`sys_damage_health`) for reading and setting their
> health and shield.

What it gives you: your own health pools instead of working around Overshield / Shield /
Health; your own rules on every hit; damage and healing for **anything in the scene**, not
just players. Fortnite characters use the same pipeline, so most Fortnite weapons, abilities
and explosions follow your rules. Built-in weapon damage now hits Scene Graph entities, and
damage you deal from Verse behaves like built-in damage. Damage and healing from Fortnite
weapons reach components on the hit entity **and on its prefab**. All names below are from
the digests. The destructible prop compiled with 0 errors in UEFN (Nov 1 2026); the pool
and `Participants` changes after it come from Epic's release notes.

```verse
using { /UnrealEngine.com/HealthPipeline }     # your entities: components, pools, events, modifiers
using { /Fortnite.com/FortHealthPipeline }     # Fortnite pools: fort_health / fort_shield / fort_overshield
```

### The pieces

| Piece | What it is |
|-------|-----------|
| `health_component` | `class<final_super>(component)` on any entity. Ordered `HealthPools`; `GetHealthPools()`, `GetHealthPool[PoolTagType]`, `AddHealthPool(P)`, `RemoveHealthPool(P)`; `DamageModifiers` / `HealingModifiers`; `OnDamaged` / `OnHealed : listenable(health_adjustment_result)`, `OnDied : listenable(tuple())`; `IsAlive[]` |
| `health_pool_entry{MaxValue, CurrentValue, Tag}` | One pool. `Tag` is its identity (an instance of your `health_pool_tag` subclass), fixed at setup. Its own `DamageModifiers` / `HealingModifiers`; override `CanProcessAdjustment` to make it refuse some entries ("shields refuse penetrating") |
| `fort_health{}` / `fort_shield{}` / `fort_overshield{}` | Fortnite pool presets (tags `fort_health_tag`, `fort_shield_tag`, `fort_overshield_tag`) |
| `health_pool_tag` / `damage_tag` / `healing_tag` | Subclass with `class(health_pool_tag){}` for a pool identity, `class(damage_tag){}` for a damage type (fire, poison, penetrating) |
| `damage_event` / `healing_event` | Scene events you build and deliver with `Target.SendUp(Event)`: `Context := health_adjustment_context{Instigator, Participants}` (was `Contributors`), `Entries := array{health_adjustment_entry{HealthDelta, Categories}}`, optional `Modifiers`; after sending, `Event.Result:?health_adjustment_result` |
| `health_adjustment_result` | `Results:[]health_adjustment_result_entry{HealthDelta, PoolTag, Categories}` per pool touched, `Excess:[]health_adjustment_entry` that no pool absorbed |
| `health_adjustment_modifier` | Your per-hit rule: override `Evaluate(InValue:health_adjustment_entry)<reads>:health_adjustment_entry` and return a new entry; `Context`, `Target`, `Pool` describe the hit being evaluated |

**How a hit is processed** (digest docs): pools in order; for each pool and entry, three
modifier **layers** each fold to one factor — the event's `Modifiers`, the pool's stack,
the component's stack — and the factors **multiply**. A factor of `0` from any layer nullifies
the entry (immunity), a negative one flips damage into healing. The pool absorbs what it can;
the rest unwinds and continues to the next pool; what's left lands in `Result.Excess`.
Example: 70 damage against a 50-point shield with a 2× pool rule and a 3× event rule →
420 applied, the shield absorbs 50, 370 unwinds to about 61.7 for the next pool.

### Example — destructible prop

Put `destructible_component` on an entity with a `mesh_component`. Weapons, explosions and
`DealFire` all damage it, non-fire hits are halved, and it disappears at 0.

```verse
using { /Verse.org/Simulation }
using { /Verse.org/SceneGraph }
using { /UnrealEngine.com/HealthPipeline }
using { /Fortnite.com/FortHealthPipeline }

crate_hp_tag := class(health_pool_tag){}     # identity of our own pool
fire_tag := class(damage_tag){}               # a damage type

# Per-hit rule: halve every hit except fire.
armor_modifier := class(health_adjustment_modifier):
    Evaluate<override>(InValue:health_adjustment_entry)<reads>:health_adjustment_entry =
        Fire := for (C : InValue.Categories, fire_tag[C]) { C }
        if (Fire.Length > 0):
            InValue
        else:
            health_adjustment_entry{HealthDelta := InValue.HealthDelta * 0.5, Categories := InValue.Categories}

# Add to an entity with a mesh; weapons, explosions and Verse damage break it.
destructible_component<public> := class<final_super>(component):
    @editable MaxHealth:float = 150.0
    var LastAttacker:?agent = false

    OnBeginSimulation<override>():void =
        (super:)OnBeginSimulation()
        Health := GetOrAddHealth()
        if (Health.GetHealthPools().Length = 0):
            Health.AddHealthPool(health_pool_entry{MaxValue := MaxHealth, CurrentValue := MaxHealth, Tag := crate_hp_tag{}})
        Health.DamageModifiers.AddModifier(armor_modifier{})      # modifiers run in the order added
        Health.OnDamaged.Subscribe(OnDamaged)
        Health.OnDied.Subscribe(OnDied)

    GetOrAddHealth():health_component =
        if (Existing := Entity.GetComponent[health_component]):
            Existing
        else:
            New := health_component{Entity := Entity}
            Entity.AddComponents(array{New})
            New

    # See who hit us; return false so the health_component still processes the hit.
    OnReceive<override>(SceneEvent:scene_event):logic =
        if (Damage := damage_event[SceneEvent], Agent := Damage.Context.Instigator?.GetComponent[possessable_component].Agent?):
            set LastAttacker = option{Agent}
        false

    OnDamaged(Result:health_adjustment_result):void =
        for (R : Result.Results):
            Print("crate took {R.HealthDelta}")

    OnDied():void =
        Entity.RemoveFromParent()

# Deal fire damage from Verse; same path as weapon damage. SendUp is no_rollback.
DealFire(Target:entity, Amount:float, Instigator:?entity):?health_adjustment_result =
    Event := damage_event:
        Context := health_adjustment_context{Instigator := Instigator}
        Entries := array{health_adjustment_entry{HealthDelta := Amount, Categories := array{fire_tag{}}}}
    Target.SendUp(Event)
    Event.Result

# Read a Fortnite pool on anything that has one.
ReadShield(Target:entity)<decides><transacts>:float =
    Health := Target.GetComponent[health_component]
    Health.GetHealthPool[fort_shield_tag].CurrentValue
```

- **Pools are set in code only.** The `health_component` can still be added in the editor
  (`+ Component` → Health), but its pools can no longer be set in Details or in a Verse
  archetype (`health_component{HealthPools := …}`): use `GetHealthPools`, `GetHealthPool`,
  `AddHealthPool`, `RemoveHealthPool`. Pool values saved on placed entities before the
  change are **dropped**, so a placed destructible needs code like the above or it has no
  pool.
- Fortnite-style stack instead of a custom pool:
  `AddHealthPool(fort_shield{MaxValue := 50.0, CurrentValue := 50.0})`, then `fort_health{…}`.
  Pools take damage **in the order added**.
- `OnReceive` sees the `damage_event` before the `health_component` processes it. Return
  **`false`** or the hit is consumed and never damages the entity.
- A tutorial-style wobble on hit: `keyframed_movement_component` + `oneshot_keyframed_movement_playback_mode{}`
  from an `OnDamaged.Await()` loop (scenegraph `movement_transforms`).

### Recipes

| Build | How |
|-------|-----|
| Armor / barrier | A pool with its own `Tag`, added **before** health; `CanProcessAdjustment` refuses entries it shouldn't block |
| Damage types, resistances, immunities | Tag entries (`Categories := array{fire_tag{}}`); a pool or component modifier returns `HealthDelta * 0.5` (resist) or `0.0` (immune) for that tag |
| Damage over time | A `<suspends>` loop that sends small `damage_event`s every 0.5 s and races a stop event (`async`) |
| Lifesteal | In `OnDamaged`, sum `Result.Results` deltas and send a `healing_event` to the instigator's entity |
| Damage amplification | An event-layer modifier: set `Event.Modifiers` on the sender's `damage_event` (a "berserk" buff) |

### Traps

- **`SendUp` is `no_rollback`.** A `<transacts>` / `<decides>` sender, or a send inside `if (…)`,
  is error 3512. Use a plain function and call it on its own line.
- A zero-delta entry produces **no result entry** (known issue below). Don't count on
  `Results.Length` for a zero hit.
- The offline LSP flags `Health.OnDamaged.Await()` / `OnDied.Await()` as "Unknown member
  `Await`"; the build accepts it (`compile_errors`).

### NPCs

- NPC prefabs show **starting and maximum Overshield, Shield and Health** in Details: set an
  NPC's health there, not in code.
- The health component works on **NPC templates**; it does not work on vehicles or building
  props (Fortnite's own placed props).
- **Wildlife:** `AddHealthPool` / `RemoveHealthPool` have no effect, and the Shield pool
  doesn't absorb damage.

### Known issues

- Rockets ricochet off entities without dealing direct-hit damage.
- Weapons that fire lightweight projectiles (for example Ares' Modular Warforged Assault
  Rifle) don't damage entities.
- Non-ballistic weapons that don't damage entities: Arc-Lightning Gun, Flare Gun, Primal Flame
  Bow, Primal Stink Bow, Pumpkin Launcher, Ripsaw Launcher (the Flare Gun is still named in
  the latest notes; recheck the others in a session).
- Lingering area damage (fire, gas) applies once on entry, not continuously.
- Physics object collisions don't damage entities.
- Fortnite healing items (Slurp Bazooka, Chill Bronco) can't heal entities.
- Hit impact effects are inconsistent on entities.
- Team, friendly-fire and self filtering don't apply to entities. Filter in your own modifier
  or `OnReceive`.
- A health adjustment entry with a zero delta produces no result entry.
- Abilities with a wedge target query don't find Scene Graph entities without an actor, so wedge
  abilities don't damage them.

### This page or the classic one?

| Need | Use |
|------|-----|
| Publish now; players only; read or set health and shield; who eliminated whom | `sys_damage_health` (`fort_character` `Damage`, `SetHealth`, `DamagedEvent`, `EliminatedEvent`) |
| Props or entities that take weapon damage, NPC health / shield, custom pools, per-hit rules, damage types | this page |
