---
description: "Custom player characters and outfits (Dec 5 2026 update) — your own skeletal mesh skinned to the Fortnite skeleton as the player's outfit: outfit prefab from a body type template (masculine_/feminine_ medium/large_outfit_template), a Verse class deriving from fort_outfit_cosmetic with Styles → DefaultCosmeticStyle, applying it with fort_cosmetic_loadout_component.SetCosmetic(OutfitCosmeticCategory, …) or a character template (prefab from fort_player_character + Project Settings Character Template Class), movement tuning on the character prefab (fort_locomotion_component, fort_jump_component, fort_sprint_component …), NPC outfits through the Experimental guard_template, Canvas generation, and the publishing rules (engagement payout, Game Details declaration, no selling outfits)"
metadata:
  order: 18
  label: "Custom outfits and player characters"
  default_enabled: false
  load_condition: "Custom player character, custom outfit or skin for players or NPCs, replacing the player's look, own character mesh on the Fortnite skeleton, fort_outfit_cosmetic, cosmetic_loadout_component, SetCosmetic, OutfitCosmeticCategory, Cosmetic API, character template, Fort Player Template, Character Template Class, fort_player_character, guard_template outfit, change walk / sprint / jump speed on the character prefab, Canvas character"
---

## Custom outfits and player characters

The Dec 5 2026 update (UEFN 44) lets an island dress players (and template NPCs) in **its own skeletal mesh**, skinned
to the Fortnite skeleton, and tune the character's movement on a prefab. Sources: Epic's
release notes and the guides *Custom Fortnite Outfits*, *Outfits with the Cosmetic API*,
*Create a Character Template*, *Modify Character Prefab Mechanics*, *Cosmetic Loadout
Components*, *Create a Custom Outfit with Canvas*. Not compiled by us: read every name with
`get_verse_api` first.

> **Publishing.** The release notes call custom **player** outfits production-ready; NPC
> outfits through `guard_template` are **Experimental** (no publishing). Several guide pages
> still carry an Experimental banner, so the digest decides: an `@experimental` line above
> `fort_outfit_cosmetic`, `cosmetic_loadout_component` or the template you use means it
> blocks publishing.

An outfit changes **appearance only**: no animations, abilities or hitbox changes. It holds
one skeletal mesh (no multi-mesh outfits, no facial animation), and no back bling, pickaxe,
emote or wrap.

### The parts

| Part | What it is |
|---|---|
| Outfit prefab | An Entity Prefab made in the prefab editor from a body type template: `masculine_medium_outfit_template`, `feminine_medium_outfit_template`, `masculine_large_outfit_template`, `feminine_large_outfit_template`. Holds the `mesh_component` (your skeletal mesh), `description_component` (name / descriptions) and `icon_component`. Can't be declared in Verse |
| Outfit class | `my_outfit := class<concrete>(fort_outfit_cosmetic)` whose `Styles` maps `DefaultCosmeticStyle` to the prefab **class** |
| Wearer | `fort_cosmetic_loadout_component` on the character entity (subclass of `cosmetic_loadout_component`). Players have it; NPCs only if their template has it (`guard_template`). You can't add it yourself |
| Category | `OutfitCosmeticCategory` — the only category that changes a Fortnite character so far |

```verse
using { /Fortnite.com/Characters }
using { /UnrealEngine.com/Characters/Cosmetics }
using { /UnrealEngine.com/Characters/Cosmetics/Outfits }
using { /Verse.org/SceneGraph }
using { /Verse.org/Simulation }
```

### 1. Mesh and prefab

1. Model or generate a **biped** mesh with the Fortnite skeleton's bone names. The pose is
   copied by bone name: matching bones follow the character (with the template's body
   proportions), other bones stay in reference pose. Build it to the body type you pick.
   Rigging / retargeting: the `animation` skill (`retargeting`).
2. Project Settings → Verse → **Use Skeletal Meshes as Mesh Components** must be on (default
   for new projects, can't be turned off; existing references need the `_asset` suffix, see
   `components`). Turn it on before you set the mesh.
3. Prefab editor → new prefab from the matching body type template (never from
   `fort_outfit_cosmetic_prefab` / `cosmetic_prefab` directly). Remove the placeholder cube
   `mesh_component`, add one with your skeletal mesh, fill `description_component` and
   `icon_component`, save. The prefab's class appears in the Assets digest.

Canvas shortcut: a canvas from **CNV_Character_Template** exports the skeletal mesh,
materials, the outfit prefab and the Verse outfit class in one go.

### 2. The outfit class

```verse
# Values are prefab classes, not instances. Without DefaultCosmeticStyle nothing spawns.
my_outfit<public> := class<concrete>(fort_outfit_cosmetic):
    Styles<override>:[cosmetic_style]castable_concrete_subtype(cosmetic_prefab) = map{DefaultCosmeticStyle => EP_MyOutfit}
```

`EP_MyOutfit` stands for your prefab's generated class (from the Assets digest). Compile.

### 3. Put it on players

**Everyone, from the start (no code):** make an Entity Prefab from `fort_player_character`,
set the outfit in its `fort_cosmetic_loadout_component` (`CosmeticLoadout` →
`OutfitCosmeticCategory`), and pick the prefab as **Character Template Class** (Project
Settings, Brand Selection section). The template applies only to the default pawn (not
*None* / NewtonPawn), and can't be changed during PIE or a connected edit session.

**At runtime, per player:**

```verse
# SetCosmetic has no failure context: bind the loadout in the if, call it after.
DressPlayer(Player : player) : void =
    if:
        Character := Player.GetFortCharacter[]
        CharacterEntity := Character.GetEntity[]
        Loadout := CharacterEntity.GetComponent[fort_cosmetic_loadout_component]
    then:
        Loadout.SetCosmetic(OutfitCosmeticCategory, my_outfit)
```

- Server only; one cosmetic per category; setting the outfit already worn does nothing.
- On a player the outfit is an override that **ends on respawn**: call it again from your
  spawn handler. The locker is never changed, and Verse can't read it or what the player owns.
- No event fires on change; read `Loadout.CosmeticLoadout` for the current one.
- `SetCosmetic` can't clear an outfit back to the locker one (known issue).
- The only Epic-made outfit usable from Verse is `creative_mannequin_outfit`.

### 4. NPCs (Experimental)

NPCs made from the new **guard template** (`guard_template`, Experimental) carry a
`fort_cosmetic_loadout_component`: put a component on the NPC template's root entity that
calls `SetCosmetic` in `OnBeginSimulation`. NPCs from the same `fort_npc_component` are
re-dressed in place and later spawns wear the outfit. AI pawns such as wildlife can't wear
outfits. Epic-made outfits on NPCs go through NPC devices (NPC Spawner), not Verse. Classic
NPC character definitions: the `npc-ai` and `animation` (`npc_characters`) skills.

### 5. Movement on the character prefab

The `fort_player_character` template's components tune movement (cm/s, cm, cm/s²;
`@editable`, minimum 0). Set them in Details on your template prefab, or at runtime through
the components' setters (read their names with `get_verse_api`):

| Component | Fields |
|---|---|
| `fort_locomotion_component` | `WalkSpeed`, `JogSpeed`, `RunSpeed`, `Acceleration`, `AirControl`, `SidewaysSpeedModifier`, `BackwardSpeedModifier` |
| `fort_jump_component` | `JumpVelocity`, `JumpChainInterval`, `JumpChainVelocityScalars` |
| `fort_sprint_component` | `SprintSpeed`, `SprintAcceleration`, `SprintEnergyCost`, `SprintJumpEnergyCost`, `ShoulderBash` |
| `fort_crouch_component` | `CrouchWalkSpeed`, `CrouchJogSpeed`, `CrouchRunSpeed`, … |
| `fort_slide_component`, `fort_swim_component`, `fort_glide_component`, `fort_skydive_component`, `fort_mantle_component`, `fort_hurdle_component`, `fort_boosted_jump_component`, `fort_strafe_component`, `fort_down_but_not_out_component` | see `get_verse_api` |

Removing or disabling a mechanic component removes that move. A fully custom controller
(own gravity and jump) is still `custom_player_controller`.

### Publishing rules (Epic's guide)

- Declare in Creator Portal **Game Details** that the island applies custom outfits to
  players, even if only some players get one.
- An island that replaces players' outfits with custom ones is **not eligible for engagement
  payouts** while that release is live. Islands published before Dec 5 2026 have a grace
  period to Mar 31 2027. Settings like Hide Back Bling / Start with Pickaxe are not affected.
- Never sell a custom outfit as an in-island transaction (rule 1.23), never re-create Item
  Shop cosmetics, and never base an outfit on a real person or someone else's character.
- Islands that turn character templates off (LEGO, Fall Guys, Rocket Racing) can't use
  custom outfits.
