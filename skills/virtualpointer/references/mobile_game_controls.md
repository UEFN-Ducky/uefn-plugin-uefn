---
description: "End-to-end recipe for custom mobile game controls: only your game's buttons while playing (move stick left; jump/attack/defend right), custom SVG→PNG icons, W_TouchLayout with DeveloperLayoutButtonProxy, HUD Controller override, hiding every unused default button, removing stray Input Trigger device buttons, Verse input mapping per button, exact Python/Epic MCP calls and the traps that break each step"
metadata:
  label: "Custom mobile game controls (full recipe)"
---

# Custom mobile game controls — full recipe

Goal: while playing, a touch player sees **only the game's own buttons**: the move stick
on the left, and jump / attack / defend on the right, each with its own icon. No Reload,
Sprint, Backpack, Map, Autofire, and no stray "hand" buttons.

Never build the controls as a Verse canvas or as UMG buttons over the HUD. Fortnite's
own touch buttons already reach Verse input events, support multi-touch, and respect the
safe area. Restyle and place those buttons, and hide the rest. The widget
rules are in `touch_layout_override`.

## 0. Map each game action to a Fortnite button

Each on-screen button is a Fortnite **touch action**. Verse reads it through the matching
`/Fortnite.com/Input` `Character` action. Decide the mapping first:

| Game action | Touch `action` (Python enum `unreal.VerseSubscribableInputAction`) | Verse action | Mapping context |
| --- | --- | --- | --- |
| Move | `MOVE_STICK` | `Character.Move` | `Character.TraversalMapping` |
| Jump | `JUMP` | `Character.Jump` | `Character.TraversalMapping` |
| Primary attack (punch / fire) | `SHOOT` | `Character.WeaponPrimary` | `Character.RangedWeaponMapping` |
| Secondary attack (kick / alt) | `SECONDARY_ABILITY` | `Character.WeaponSecondary` | `Character.RangedWeaponMapping` |
| Defend / use | `INTERACT` | `Character.Interact` | `Character.InteractMapping` |
| Crouch / drop | `CROUCH` | `Character.Crouch` | `Character.TraversalMapping` |

Enum values on this build: `ALTERNATE_USE BACKPACK CROUCH INTERACT JUMP MAP_PING MOVE_STICK
RELOAD SECONDARY_ABILITY SHOOT SPRINT TOGGLE_AUTOFIRE TOGGLE_MAP VEHICLE_*`. Read them live
with `[m for m in dir(unreal.VerseSubscribableInputAction) if m.isupper()]`.

**Check this first:** each Verse action must be subscribed. A button whose action nothing
subscribes to may be hidden by the engine.

```verse
if (PI := GetPlayerInput[Player]):
    PI.AddInputMapping(Character.TraversalMapping)
    PI.AddInputMapping(Character.RangedWeaponMapping)
    PI.AddInputMapping(Character.InteractMapping)
    PI.GetInputEvents(Character.WeaponPrimary).TriggerActivationEvent.Subscribe(OnPunch)
    # … one Subscribe per action in the table; keep each cancelable per player
```

`RangedWeaponMapping` also contains `Reload`. That is fine, because the layout below hides the Reload button.

## 1. Icons: SVG → PNG → UI texture

1. **Draw** one SVG per button: a 256×256 viewBox, a bold silhouette, a thick dark
   outline, one strong colour per action (attack red, kick orange, jump blue, defend teal,
   crouch purple). Keep the art inside about 85% of the canvas, because the button ring frames it.
2. **Render** to PNG at 256 px with `resvg_py` (`pip install resvg_py` into the chat's
   sandbox, then use `PYTHONPATH`). `cairosvg` needs a cairo DLL that Windows lacks, so skip it.
3. **Import** to `<content_root>/UI/Touch/T_Touch_<Name>`. Set these, then save:
   ```python
   t.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
   t.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
   t.set_editor_property('never_stream', True)
   t.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
   ```

## 2. The layout widget (`W_TouchLayout`)

1. **Create** a User Widget `<content_root>/UI/Touch/W_TouchLayout` with a **Canvas Panel**
   root (`Root_Canvas`).
2. **Add** one `DeveloperLayoutButtonProxy`
   (`/Script/CRD_HUDController.DeveloperLayoutButtonProxy`) per Fortnite button. That
   includes every button you hide, because a button you don't add keeps its default
   place and stays visible. Give each a clear name such as `Punch_Shoot` or `Hide_Reload`.
3. **Set `action`, position and size in Python.** `build_widget_tree` creates the proxies but **drops `action`
   and the canvas slot position and size** on this class, so set them afterwards:

   ```python
   P = '<content_root>/UI/Touch/W_TouchLayout'
   wbp = unreal.load_asset(P)
   def proxy(name):
       return unreal.find_object(None, f'{P}.W_TouchLayout:WidgetTree.{name}')
   A = unreal.VerseSubscribableInputAction
   LAYOUT = {  # name: (action, anchor, position, size)
       'Move_Stick':     (A.MOVE_STICK,        (0, 1), (300, -290), 320),
       'Punch_Shoot':    (A.SHOOT,             (1, 1), (-290, -260), 200),
       'Kick_Secondary': (A.SECONDARY_ABILITY, (1, 1), (-500, -170), 160),
       'Jump_Jump':      (A.JUMP,              (1, 1), (-170, -470), 160),
       'Block_Interact': (A.INTERACT,          (1, 1), (-460, -400), 140),
       'Crouch_Crouch':  (A.CROUCH,            (1, 1), (-100, -120), 120),
   }
   for name, (act, (ax, ay), (x, y), size) in LAYOUT.items():
       b = proxy(name); b.set_editor_property('action', act)
       s = b.get_editor_property('slot')
       s.set_anchors(unreal.Anchors(unreal.Vector2D(ax, ay), unreal.Vector2D(ax, ay)))
       s.set_alignment(unreal.Vector2D(0.5, 0.5))
       s.set_position(unreal.Vector2D(x, y)); s.set_size(unreal.Vector2D(size, size))
   ```
   Lay it out like a fighting game. The stick is anchored bottom-left. The main attack is the biggest
   button, under the right thumb. Secondary attack, jump and defend sit in an arc around it,
   and crouch goes in the corner. Keep the buttons at least 20 px apart.
4. **Set the flags and icons with Epic `ObjectToolset`.** The bool flags (`bOverrideIcon`, `bHideFromLayout`,
   `bApplyCanvasTransform`, `bRespectPlayerTransform`) are **not visible to Python**. Use
   `unreal__call_tool` → `EditorToolset.ObjectToolset` `SetProperties` with
   `{instance:{refPath:"<P>.W_TouchLayout:WidgetTree.Punch_Shoot"}, values:"{\"bOverrideIcon\":true}"}`
   (`values` is a **JSON string**), then read them back with `GetProperties`.
   Set the icon in Python: `b.get_editor_property('icon_brush')`, then
   `brush.set_editor_property('resource_object', tex)`, then write the brush back. Don't set
   `image_size`, because it raises a type error. The default size is fine.
5. **Hide everything else.** Add a proxy for `RELOAD`, `SPRINT`, `BACKPACK`, `MAP_PING`,
   `TOGGLE_MAP`, `TOGGLE_AUTOFIRE` and `ALTERNATE_USE`, and give each `bHideFromLayout: true`.
   - Don't set `bApplyCanvasTransform` on a hidden proxy. Its EditCondition refuses the
     write while `bHideFromLayout` is true.
   - Never hide an action the game needs.
6. **Compile and save:** `unreal.BlueprintEditorLibrary.compile_blueprint(wbp)`, then check
   that `status == BS_UP_TO_DATE`, then save.

## 3. Turn it on: HUD Controller

1. **Place** a **HUD Controller** device, or reuse the one already in the level.
2. **Set the layout.** `overrideTouchControlLayout` takes a class: `W_TouchLayout_C`.
   - `SetClassicDeviceOption` **refuses asset values**. Use `ObjectToolset` `SetProperties` on the device actor:
     `values:"{\"overrideTouchControlLayout\":\"<P>.W_TouchLayout_C\"}"`.
   - Read it back with `GetProperties`.
3. **Set the device options.**
   - `enabledDuringPhase` = Always, so the layout also applies in the lobby and pre-game.
   - Set Show Contextual Controls deliberately. Hiding it can hide `INTERACT` if defend is on Interact.
4. **Save** the level.

`ListClassicDeviceOptions` / `SetClassicDeviceOption` take
`devicePath: {refPath: <actor path>}` (not `device`). They live in
`CreativeDeviceTools.CreativeDeviceSubsystem`.

## 4. Remove the stray buttons (the step everyone misses)

The layout only controls **Fortnite's default buttons**. These devices add **their own** touch
buttons on top, which show as a hand icon with text such as "Punch" or "Jump":

| Source | What appears on mobile | Fix |
| --- | --- | --- |
| **Input Trigger** device (Creative Input Action, Custom 1–16) | A hand button with the HUD Description, while the device is enabled | If Verse reads input itself, set `Enabled at Game Start` and `Show On HUD` to `False` on every Input Trigger. Delete the devices only when the person asks. |
| Input Trigger with Standard Action missing on mobile | A generated custom button | Same as above |
| Button / Conditional Button / Item Granter interact | A contextual interact button near the device | Expected; leave it |

Census them all in one Python pass. Then switch each one off with `SetClassicDeviceOption`.
Python's `set_user_option_value` needs a runtime player controller and won't work in the editor.

```python
acts = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
        if a.get_class().get_name() == 'Device_InputTrigger_C']
for a in acts:
    v = a.get_user_option_values()
    print(a.get_path_name(), v['HUD Description'], v['Show On HUD'], v['Enabled at Game Start'])
```

Before you disable a trigger, check `Content/Verse` for `input_trigger_device`. If Verse uses one, its
buttons are intended: give it a custom icon instead (`Mobile Icon`), or move that action to the
`Character.*` mapping.

## 5. Verify

1. **Compile check:** `W_TouchLayout` compiles to `BS_UP_TO_DATE`, and `EditorToolset.AssetToolset`
   `ValidateAssets {assetPaths:[P]}` returns 0 errors and 0 warnings.
2. **Property read-back:** `GetProperties` confirms the HUD Controller's
   `overrideTouchControlLayout`, and `bHideFromLayout` / `bOverrideIcon` on each proxy.
3. **Stray buttons:** the Input Trigger census shows `Show On HUD False` and `Enabled at Game Start False`.
4. **Visual check:** use Mobile Preview, picking a phone model, for placement against the safe zone. Use
   UE Remote to try real touch. Only the custom buttons should show while playing.

## Symptom → cause

| Symptom | Cause | Fix |
| --- | --- | --- |
| Default Reload / Sprint / Map still visible | No hidden proxy for that action | Add a proxy with `bHideFromLayout` true |
| Hand-icon "Punch" / "Jump" buttons | Input Trigger devices enabled with Show On HUD | Section 4 |
| Custom button missing | Nothing subscribes its Verse action, or it is hidden by Contextual Controls | Subscribe the action. Check `INTERACT` against the HUD Controller's contextual setting |
| Buttons in default spots, new icons only | `bApplyCanvasTransform` false | Set it true on each shown proxy |
| Layout ignored | HUD Controller off, or the wrong phase | `enabledDuringPhase` Always, override set to the `_C` class |
| Every proxy is Jump at the canvas origin | `build_widget_tree` dropped `action` and the slot | Section 2 step 3 |
