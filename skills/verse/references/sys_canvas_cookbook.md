---
description: "UI cookbook — UMG trees for shop, inventory, HUD corner, modal, tabs, progress bar and item grid, each with its fields and animations; replaces the old Verse canvas cookbook (Verse canvases are never used)"
metadata:
  order: 35
  label: "UI cookbook — UMG compositions (no Verse canvas)"
  default_enabled: false
  load_condition: "Inventing any screen — shop, inventory, HUD, modal, tabs, item grid, progress bar, board — or meeting old *_canvas_builder code"
---

## UI cookbook — UMG compositions

**No Verse canvas, ever** (`ui`). Each composition below is a Widget Blueprint tree for
`build_widget_tree`, the Verse fields Verse sets, and the animations that make it feel
alive. Kit project: use the kit composite first (`verse_ui_kit`) and only borrow the
fields and animations from here. Design direction and checklist: `ui_design`.

### Universal recipe

1. `build_widget_tree` the `UW_<Category>_<Name>` (root `CanvasPanel Root_Canvas`, `SafeZone` under it — `umg_layout`).
2. `add_verse_field` for every value Verse changes; `bind_verse_field` to the widget property.
3. `create_widget_animation` + `add_animation_keys` for open, hover, press and value bumps (`umg_animations`), then prove they play.
4. Buttons: Custom Buttons / kit buttons, `OnButtonClicked` → one `event` field (`sys_custom_buttons`).
5. Verse build, then the type is in the Assets digest; show it with `AddWidget` (`sys_hud_template`, `sys_ui_menus`).

| Mode | Use |
|------|-----|
| `ui_input_mode.None` | HUD, board with Creative-device input |
| `ui_input_mode.All` | Anything clickable; remove on close |

### A. Corner HUD cluster (wallet, XP)

```
CanvasPanel Root_Canvas
  SafeZone Root_Safe                      stretch full
    StackBox Wallet_Stack                 anchor bottom-right, vertical
      Overlay Coins_Row > Image Coins_Icon, Text Coins_Text
      Overlay Gems_Row  > Image Gems_Icon,  Text Gems_Text
```

Fields: `CoinsText`, `GemsText` (`message`). Animation `Anim_CoinBump` on `Coins_Text`
(Scale 1 → 1.25 @0.08 → 1 @0.2) replayed by an int field `CoinBump` (0 then 1).

### B. Modal (dim + panel)

```
CanvasPanel Root_Canvas
  Image Dim_Image                          stretch full, black 0.6 alpha
  Overlay Panel_Overlay                    centre anchor
    Image Panel_Bg
    StackBox Panel_Stack (vertical) > Text Title_Text, Text Body_Text, StackBox Actions_Stack
      CustomButton Confirm_Button, CustomButton Cancel_Button
```

Fields: `TitleText`, `BodyText`, `PopupState` (float), `OnChoice` (`event(int)`: 1 confirm,
2 cancel). Animations: `Anim_PopIn` on `Panel_Overlay` (pop-in preset), `Anim_DimIn` on
`Dim_Image` (Opacity 0 → 1 @0.15), both played by `PopupState`.

### C. Shop / inventory list

Fixed rows, never built per item. `UW_Shop_OfferRow` (one Custom Button with icon, name,
price) placed N times in a `StackBox`. Screen fields per row (`Row1TitleText`,
`Row1PriceText`, `Row1Icon`, `IsRow1Visible`) and one `OnRowClicked(int)`. More items than
rows → paging (`umg_recipes` 4). Row hover: small-button hover preset on the row's content.

### D. Item slot grid

`UniformGridPanel Slots_Grid` with R × C pre-placed `UW_Inv_Slot` widgets (icon + qty).
Screen fields `Slot<N>Icon` (texture), `Slot<N>QtyText`, `IsSlot<N>Filled` → Visibility.
Generate the fields and bindings for all N in one Epic `execute_python` script (`await call_tool`), not one call each.

### E. Progress bar

```
Overlay Bar_Overlay
  Image Bar_Bg
  Image Bar_Fill                            material with a Fill scalar (umg_ui_materials)
```

Field `XpProgress` (float 0..1) bound through `Conv_SetScalarParameter` to `Fill`. No material?
Bind it to `Bar_Fill` RenderTransform Scale.X with pivot (0, 0.5).

### F. Tabs

`StackBox Tab_Stack` of Custom Buttons + a `WidgetSwitcher Page_Switcher`. Fields `ActiveTab`
(int) bound to the switcher's `ActiveWidgetIndex`, `TabAnim` (int, 0 then 1) plays
`Anim_TabIn` (tab-change preset). Each tab button gets the hover preset and `OnButtonClicked`
→ `OnTabClicked(int)`.

### G. Toast / banner

`Overlay Toast_Overlay` top-centre with `Text Toast_Text`. Fields `ToastText`,
`ToastState` (float). `Anim_Toast`: Translation.Y -80 → 6 @0.2 → 0 @0.3, Opacity 0 → 1 @0.15;
Verse sets 1.0, sleeps, sets 2.0 to reverse. Kit project: the kit toast instead.

### If it does not show

1. The widget class is in the Assets digest and the instance is per player.
2. `GetPlayerUI[Player]` succeeded and `AddWidget` ran.
3. The root is visible: no animation leaves it at opacity 0 or scale 0 when it never plays.
4. The field you set is bound (`list_widget_bindings`) and the default isn't hiding the part.
5. `.All` menus: Desired Focus Widget set, so gamepad works (`umg_navigation`).

### Related

- Show / update per player → `sys_hud_template`, `sys_hud`
- Menus, Back, close → `sys_ui_menus`
- Buttons → `sys_custom_buttons`
- Animations → `umg_animations`
- Board games on screen → `sys_minigame_overlay`
