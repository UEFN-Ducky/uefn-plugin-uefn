---
description: "Loot pools — /UnrealEngine.com/LootPools + /Fortnite.com/LootPools: weighted loot tables that return item entities (weighted_loot_pool, weighted_loot_entry_item, weighted_loot_entry_pool for nested tables, MaxSelectionCount), how many items per roll (loot_roll_calculator_fixed), weights that depend on who opens it (loot_weight_calculator), Fortnite's own chest / rare chest / ammo box / supply drop / food box loot (fort_loot_pool_*), lootable_component / basic_lootable_component on an entity, the private Options / SourceLootPools and their accessors (AddOption / GetOptions, AddLootPool / RemoveLootPool / GetLootPools), and a chest-button device"
metadata:
  order: 14
  label: "Loot pools (weighted loot tables)"
  default_enabled: false
  load_condition: "Loot tables, loot pools, drop chances, weighted or rare drops, chests that give random items, enemies that drop loot, loot boxes, supply drops, fishing rewards, random item rewards, LootPools, loot_pool, weighted_loot_pool, SelectLoot, fort_loot_pool_chest, AddOption, AddLootPool, Options or SourceLootPools not accessible"
---

## Loot pools — weighted loot tables

A loot pool picks **item entities** by weight. You ask it for loot, it returns new entities,
you add them to the scene. Never build a random item picker by hand or with Item Granter
devices when a pool does it.

> Read the API from the digest before you write: `get_verse_api("weighted_loot_pool")`,
> `get_verse_api("loot_context")`. Loot pools are **Experimental**: an `@experimental` line
> above a name in the digest means islands that use it cannot be published yet; if that
> line is gone, they can.

> **Fields are private now (Dec 5 2026 update).** `weighted_loot_pool.Options` and
> `basic_lootable_component.SourceLootPools` can't be set in an archetype or read directly.
> Use the accessors from Epic's Loot Pools API page: `AddOption(Option)<transacts>` and
> `GetOptions()<reads>` on the pool (plus a `<decides>` remove; Epic's page names it
> inconsistently, so take its name from `get_verse_api("weighted_loot_pool")`), and
> `AddLootPool(Pool)<transacts>`, `RemoveLootPool[Pool]`, `GetLootPools()<reads>` on the
> lootable component.

```verse
using { /Fortnite.com/Devices }
using { /Fortnite.com/Characters }
using { /Fortnite.com/LootPools }        # fort_loot_pool_chest and the other Fortnite pools
using { /UnrealEngine.com/LootPools }    # loot_pool, weighted_loot_pool, entries, calculators
using { /Verse.org/Simulation }
using { /Verse.org/SceneGraph }
```

### The parts

| Type | What it is |
|------|------------|
| `loot_pool` | Base class. `SelectLoot[Context]` returns `[]entity`; fails when it cannot pick. |
| `weighted_loot_pool` | Picks from its options by weight; fill them with `AddOption(Entry)`, read them with `GetOptions()`. `RollCalculator` = how many picks per call (default 1). |
| `weighted_loot_entry_item` | One option: `EntityType` (an item or any entity class) is created when picked. |
| `weighted_loot_entry_pool` | One option that rolls another `Pool` (nested tables). |
| `WeightCalculator` | On every entry. `loot_weight_calculator_fixed{Weight := 10.0}`; default weight is 1.0. Weight 0.0 or less is never picked. |
| `MaxSelectionCount` | On every entry: `option{1}` = at most once per call; `false` = no limit. |
| `loot_roll_calculator_fixed{Rolls := 3}` | Three picks per call. |
| `loot_context{Instigator := option{Entity}}` | Who the loot is for. Calculators receive it. |
| `fort_loot_pool_chest`, `fort_loot_pool_chest_rare`, `fort_loot_pool_ammo_box`, `fort_loot_pool_ammo_box_rare`, `fort_loot_pool_supply_drop`, `fort_loot_pool_food_box` | Fortnite's own loot. Use alone or as an entry in your table. |
| `basic_lootable_component` | Put on an entity; give it pools with `AddLootPool(Pool)` (`RemoveLootPool[Pool]`, `GetLootPools()`); call `SelectLoot[option{Entity}]`. |

Weights are relative. If they add up to 100 they read as percentages (10 / 50 / 40).

### A button that gives loot

Each row of `Options` is filled in the Details panel: pick the item entity type and its weight.
(Compiled with `Options := Entries` before the fields went private; rewritten for
`AddOption` from Epic's API page, so compile it before relying on it.)

```verse
# One row of the loot table.
loot_option := class<concrete>:
    @editable
    ItemType : castable_concrete_subtype(entity) = entity

    @editable
    Weight : type{_X : float where 0.0 <= _X, _X <= Inf} = 1.0

loot_button_device := class(creative_device):

    @editable
    RollButton : button_device = button_device{}

    @editable
    Options : []loot_option = array{}

    # Items handed out per press.
    @editable
    Rolls : type{_X : int where 0 <= _X} = 1

    var Pool : loot_pool = weighted_loot_pool{}

    OnBegin<override>()<suspends> : void =
        NewPool := weighted_loot_pool{RollCalculator := loot_roll_calculator_fixed{Rolls := Rolls}}
        for (Option : Options):
            NewPool.AddOption(weighted_loot_entry_item{EntityType := Option.ItemType, WeightCalculator := loot_weight_calculator_fixed{Weight := Option.Weight}})
        set Pool = NewPool
        RollButton.InteractedWithEvent.Subscribe(OnRoll)

    OnRoll(Agent : agent) : void =
        if:
            Character := Agent.GetFortCharacter[]
            Holder := Character.GetEntity[]
            Sim := Holder.GetSimulationEntity[]
            Loot := Pool.SelectLoot[loot_context{Instigator := option{Holder}}]
        then:
            Sim.AddEntities(Loot)                       # loot is not in the world until added
            for (Item : Loot):
                Item.SetGlobalTransform(Holder.GetGlobalTransform())
```

`Weight` and `Rolls` use the same number types as the calculators' fields; a plain `float`
or `int` field does not fit them.

### Nested tables, once-per-drop rewards, Fortnite loot

```verse
MakeNestedPool(Common : []weighted_loot_entry, Rare : []weighted_loot_entry) : loot_pool =
    RareTable := weighted_loot_pool{}
    for (Entry : Rare) do RareTable.AddOption(Entry)
    RareRoll := weighted_loot_entry_pool:
        Pool := RareTable
        WeightCalculator := loot_weight_calculator_fixed{Weight := 5.0}
        MaxSelectionCount := option{1}          # at most one rare roll per call
    Table := weighted_loot_pool{}
    for (Entry : Common) do Table.AddOption(Entry)
    Table.AddOption(RareRoll)
    Table.AddOption(weighted_loot_entry_pool{Pool := fort_loot_pool_chest{}})   # Fortnite's chest loot as one option
    Table
```

### Loot that depends on who opens it

Subclass the calculator; `GetWeight` runs once per `SelectLoot` call.

```verse
vip_weight := class(loot_weight_calculator):
    Vips : []entity = array{}
    GetWeight<override>(Context : loot_context)<transacts> : float =
        if (Who := Context.Instigator?, Vips.Find[Who]):
            10.0
        else:
            1.0
```

`loot_roll_calculator` works the same way with `GetRollCount`.

### Rules

- `SelectLoot[...]` is failable: call it with square brackets inside `if`.
- The returned entities exist but are **not in the scene**: `AddEntities` them, then place them.
- A weighted pool with no options fails. Never write `Options :=` or `SourceLootPools :=`: they are private (`compile_errors`). An entry whose loot cannot be made adds nothing but still uses a roll.
- Custom items and weapons are entities too: put their prefab class in `EntityType`. → scenegraph `custom_items`, `custom_weapons`.
- Our inventory and economy packs stay the owner of what a player holds; a pool only decides **what drops**.
