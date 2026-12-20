---
description: "What is new or changed in Verse, and the names that do not exist — first verse_digest_changes() for the installed build, then the rules agents get wrong: client prediction (<predicts>, dictate), chat channels, Unarmed, marketplace, LLM NPCs, ability templates, held items, UMG event fields, text chat, subscribable events, quests (Progression API), health and damage pipeline, clock / timer, Last[], has_tags, vehicle fuel, pointer input, loot pools (AddOption / AddLootPool accessors), perception handles, camera modifier pieces (dampen modifiers and far clipping gone), day sequence device, SpatialMath migration (X/Y/Z → Forward/Left/Up), Map API, health pipeline publishable (pools in code, Participants), BitShiftLeft / BitShiftRight, first over a generator, skeletal mesh _asset rename, UI module clash, entity names, Scene Graph input and navigation"
metadata:
  order: 2
  label: "What changed, and names that do not exist"
  default_enabled: false
  load_condition: "What is new in Verse or UEFN, what changed after a Fortnite update, a name from a tutorial or an older island that no longer compiles, voice or text chat channels, punch / FPS melee, V-Bucks entitlements, talking LLM NPCs, ability templates, held items, UMG button/event fields, loot pools, perception, camera modifiers, X/Y/Z vector3 or SpatialMath deprecation, minimap / map layers, SourceLootPools or Options not accessible, DetectedEntity type errors, FarClippingPlaneDistance or dampen modifier unknown, Contributors on health_adjustment_context, Script error 3509 on an SK_ mesh, 3588 on UI, 3502 on first, bit shifts"
---

## What changed, and names that do not exist

**Start with the installed build, not this page.** Fortnite updates change the Verse API,
and this page is written by hand.

1. `verse_digest_changes()` lists what the newest Fortnite build on this PC added, removed
   and changed, and which names are no longer experimental. Narrow it with a word:
   `verse_digest_changes("camera")`.
2. `get_verse_api("<name>")` gives the definition with its doc comments.
3. The digest wins over every skill page. A name that is not in the digest does not exist
   in this build; a name with `@experimental` above it blocks publishing.

Below: one rule per feature, with the page that has the code. Names marked "does not
exist" were copied from Epic pages or guessed by agents and fail with E3506.

### Client prediction

- **`<predicts>`**: chosen member functions run on the player's client right away and on
  the server too, so input, movement, sound and particles respond with no round trip.
  Only input events (`GetPlayerInput[P].GetInputEvents(Action)`) and component
  `TickEvents.PrePhysics` / `PostPhysics` start it; fields it touches are `<predicts>`;
  rewards, damage and device calls go in `dictate:` (server only). Off when Enable Physics
  (Beta) is on. → `predicts`

### Spatial maths and maps

- **SpatialMath**: new code imports `/Verse.org/SpatialMath` (`Forward`, `Left`, `Up`).
  `/UnrealEngine.com/Temporary/SpatialMath` (`X`, `Y`, `Z`) is deprecated; Epic APIs take
  both for now (`TeleportTo`, `Respawn(Transform)`, `SpawnProp`, `GetGlobalViewTransform`,
  `keyframe_delta.DeltaTransform`), and the old module will warn on every use. Y → `Left`
  is negated for positions and directions, never for scales. `vector2` / `vector2i` live in
  `/UnrealEngine.com/Temporary/UI`. → `spatial_math_migration`
- **Map API**: `/Fortnite.com/UI/Map` `map_layer` per `agent_group`, `AddMapLayer` on the
  simulation entity, re-added every round. → `map_api`

### Chat, voice, text

- **Squad voice** = `/Verse.org/Chat` `voice_channel` + `AddChatChannel` on
  `GetSimulationEntity[]`. The speaking check is `IsMemberSpeaking` (`IsSpeaking`
  does not exist). Never build a custom radio. → `sys_chat_channels`
- **Text chat** = `text_channel(member)` + `has_text_member_info` (`CanSend` = read-only,
  `MessageStyle`), `text_message_style{TextColor, ContextMessage}`, `AddChatChannel` /
  `GetTextChannels` on `GetSimulationEntity[]`. Verse cannot send or read messages.
  → `sys_text_chat`, template `team_text_chat`
- **Talking NPCs** = `/UnrealEngine.com/Conversations` `persona_component` on an
  `npc_behavior`: `SetPersonality[Msg]`, `PromptToTalk[Msg, Channel]`, structured output
  `GetAISession().RegisterAction(Def, Required, struct, Callback)`, one-shot
  `Session.Prompt(Msg, struct)`, with an `agent_group` + `voice_channel` and
  `Player.SetConversationTarget`. `AppendToPersonality`, `RegisterPromptBinding` and
  `ResponseType` do not exist. Build `<localizes>` messages before a `[ ]` call (E3512).
  Ready-made: `verse_template_apply("llm_npc_shopkeeper")`, `verse_template_apply("llm_npc")`. → the `conversations` skill

### Items, weapons, abilities

- **Punch / FPS melee** = grant `Unarmed_Creative_V1_Common{}` and place
  `gameplay_camera_first_person_device` with Epic `ListDeviceAssets` → `AddToSceneFromAsset`. → scenegraph `itemization`
- **Ability templates**: `x := class(fort_template_ability):` (no type arguments),
  `Targets := array{…}` (`Any` → list `Neutral` etc.); `ability_context.Instigator` and
  projectile `GetInstigator[]` are `entity` (cast `agent[...]`); `Ability.Use(...)` is
  `no_rollback` (never inside `if`); wedge `Angle` is in radians; open enums need `_ =>`.
  → scenegraph `custom_abilities`, `template_abilities`
- **Held items**: `held_item_template`, hold poses with
  `fort_item_owner_pose_modifier_component`. → scenegraph `held_items`
- **Prefabs inherit their parent class**: a prefab made from a weapon or item template is a
  subclass of that template in Verse. → scenegraph `custom_weapons`, `custom_items`
- **Loot pools**: weighted loot tables that return item entities (`weighted_loot_pool`,
  `SelectLoot[loot_context{…}]`, Fortnite's own `fort_loot_pool_chest`). Never an Item
  Granter chain for random drops. `weighted_loot_pool.Options` and
  `basic_lootable_component.SourceLootPools` are private: fill them with `AddOption` /
  `AddLootPool` and read them with `GetOptions()` / `GetLootPools()`. → `sys_loot_pools`

### Events, quests, health, time

- **Events are subscribable**: `event(t)` implements `listenable(t)`, so
  `MyEvent.Subscribe(Handler)` returns a `cancelable` (UMG event fields too). Delete any own
  `Subscribe` extension on `event` (ambiguous overload); `Await` loops keep working.
  `MakeProxyListenable(L)` wraps a listenable so callers can't cast it back.
  → `events_subscriptions`
- **UMG event fields** are creatable; bind `OnButtonClicked` (not `OnClicked`). They reflect
  as `event(tuple())`. The field tools open the widget's editor once so fields reach Verse
  (`verse_ready`). → `umg_verse_field_events`
- **Quests (Progression API)**: `quest := class<abstract>(objective)`;
  `Quest.Join(Participant, Info)` / `Abandon` (`JoinQuest` / `AbandonQuest` do not exist);
  `progress_objective` (`SetProgress`, `SetRequiredProgress`); `basic_quest` auto-completes
  and grants its `quest_reward`s; `fort_quest_collection` shows quests in the Fortnite quest
  UI. → `sys_quests`
- **Health and damage pipeline** (out of Experimental, publishable):
  `/UnrealEngine.com/HealthPipeline` (`health_component`, `health_pool_entry`,
  `damage_event` / `healing_event` sent with `entity.SendUp`, `health_adjustment_modifier`)
  and `/Fortnite.com/FortHealthPipeline`. Built-in weapon damage hits Scene Graph entities.
  Pools are set **in code** (`AddHealthPool`, `GetHealthPools`, …), not in Details or
  archetypes; `health_adjustment_context` contributors are now `Participants`.
  `AddModifier(Modifier)` takes the modifier only; modifiers run in the order added.
  → `sys_health_pipeline`
- **Time**: the `clock` interface, global `SecondsSinceEpochClock`, the `playable` interface
  and `timer` (count up or down, `PlayRate`). → `sys_rounds_timers`, `sys_time_tracking`
- **Day and night from Verse**: `day_sequence_device` (`DayNightCycleMode`,
  `DayNightCycleTime`, sun, fog, sky and cloud fields, `FadeIn` / `FadeOut`). → `devices`

### Language and modules

- **Bit shifts**: `BitShiftLeft[Value, Count]` / `BitShiftRight[Value, Count]` — `<decides>`, so square
  brackets (parentheses: error 3511); they fail on a negative count, and overflow is a runtime error. → `datatypes`
- A `first(X : Xs) { X }` over a **generator alone** can now fail: it can't be the right side
  of `set` or a map key (3502). Bind it first: `Value := first{…}`, then use `Value`.
  → `compile_errors`
- A field initializer may read a preceding `<final>` field (the offline LSP still flags it;
  the UEFN build accepts it); `Array.Last[]` / `Array.Last[N]`. → `classes`, `datatypes`
- **Name clash (3588):** a local named `Last`, `Distance` (or another extension name) is
  ambiguous inside a class; rename it (`PrevTime`, `LastLogin`, `BoomLength`).
  → `compile_errors`
- **Short forms**: `if. C then X`, `spawn. F()`, `array. X`, `option. X`, `F of type:` + an
  indented archetype block, an indented `array:` block = an array, and the
  `first(X : Xs) { X }` macro. → `syntax`
- **LSP lags the compiler**: the Problems panel flags every `listenable.Await()` and a
  preceding `<final>` field init. The UEFN build accepts them, so trust
  `workspace_compile_verse`. → `compile_errors`
- **Tags**: creative objects implement `has_tags` (`AddTag`, `ContainsTag[]`,
  `RemoveTag[]`). `GetCreativeObjectsWithTag`, the tag-instance overload of
  `FindCreativeObjectsWithTag`, `tag_view`, `tag_search_criteria` and `GetTags` are
  deprecated: pass the tag **type**. → `classes`
- **Modules**: modules holding reflected assets default to project-wide accessibility (new
  name clashes possible); at most six persistent `weak_map` vars per island.
  → `modules`, `persistence`, `compile_errors`
- **Entitlements / V-Bucks** = `using { /UnrealEngine.com/Marketplace }` (`MakePriceVBucks`,
  `BuyOffer`, `GrantEntitlement`); `/Fortnite.com/Marketplace` is deprecated aliases. Island
  Coins stay in `economy` / `GetCurrencyProvider`. → `sys_marketplace`

### Devices, input, UI

- `fort_vehicle` fuel (`GetFuelRemaining`, `GetFuelCapacity`, `SetFuelRemaining`,
  `FuelUsageDriving/Boosting/Idle` + `SetFuelUsage*`); `teleporter_device` is `enableable`
  and teleports props; `SprintedEvent` fires on sprint input;
  `cinematic_sequence_device.GetSequenceLength`. → `devices`
- Input actions (`Move`, `Interact`, `PointerSelect`, `PointerZoom`, `PointerRotate`): read
  each in the digest; one with `@experimental` above it blocks publishing.
  → `sys_input_devices`, `virtualpointer`
- Safe Zone widget in UMG. → `umg_layout`
- `basic_interactable_component.OnStarted` runs when a hold **starts**; on-completion logic
  belongs in `SucceededEvent`. → scenegraph `components`

### Scene Graph

- **Cameras** (out of Experimental) are built from small modifier pieces stacked in order
  (attach to entity, boom arm, offset, collision push, set, framing; field of view is
  Experimental). `fort_orbit_camera_modifier`, `fort_fixed_angle_camera_modifier`,
  `fort_fixed_point_camera_modifier`, the dampen translation / rotation modifiers, modifier
  positions, `FieldOfViewDegrees` and `FarClippingPlaneDistance` do not exist;
  `NearClippingPlaneDistance` is an option (`option{10.0}`). Angles are radians. A
  user-written modifier implements `modifier(camera_state)`. → scenegraph `cameras`
- **Perception**: sight, hearing and touch as emitter + detector components with filtered
  subscriptions. Events carry **handles**: `DetectedEntity.GetEntity[]`,
  `Emitter.GetComponent[]`, `Detector.GetCurrentSightData[Emitter]`. → scenegraph `perception`
- **Skeletal meshes as mesh components** (on for new projects, can't be undone): the
  component is named after the asset (`SK_Hero`), the asset becomes `SK_Hero_asset`; old
  references fail with 3509 until you add `_asset`. → scenegraph `components`
- A project module or folder named `UI` is ambiguous (3588) in files that use
  `/Verse.org/SceneGraph`: qualify it with your project path. → `compile_errors`
- Entity and prefab names should be Verse identifiers (`Door_01`, not `Door 01` /
  `1stDoor` / `Door-A`). → scenegraph SKILL.md
- Adding a component that already belongs to another entity logs an error (future: fails):
  create a new one per entity. → scenegraph `components`
- **Input on entities** and **navigation paths** (`FindPath`) are Experimental.
  → scenegraph `input`, `navigation`
