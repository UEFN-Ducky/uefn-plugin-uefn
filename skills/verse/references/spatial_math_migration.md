---
description: "SpatialMath migration (Dec 5 2026 update, UEFN 44): /UnrealEngine.com/Temporary/SpatialMath (X/Y/Z, left-handed) is deprecated for /Verse.org/SpatialMath (Forward/Left/Up, right-handed) — the import swap, X → Forward, Y → Left with the sign flipped for positions / directions / offsets but never for scales, Z → Up, the function rename table (MakeRotationDegrees, V * Rotation, Invert, GetForwardAxis, DistanceForwardLeft, CrossProductLeftHanded…), the Epic APIs that take the new types since that update (TeleportTo, Respawn(transform), SpawnProp, GetGlobalViewTransform, keyframe_delta.DeltaTransform), FromVector3 / FromScalarVector3 / FromRotation / FromTransform at the boundaries, ambiguity fixes, vector2 / vector2i now in /UnrealEngine.com/Temporary/UI (and the Distance ambiguity known issue), persisted vector3 fields (keep the old type until the next update, V3645)"
metadata:
  order: 6
  label: "SpatialMath migration (X/Y/Z → Forward/Left/Up)"
  default_enabled: false
  load_condition: "Writing or fixing Verse that uses vector3, rotation or transform; a file that imports /UnrealEngine.com/Temporary/SpatialMath; X/Y/Z fields; migrating to /Verse.org/SpatialMath or Forward/Left/Up; a deprecation warning on SpatialMath; FromVector3 / FromTransform; ambiguous vector3 / rotation / transform / IdentityRotation / Distance; vector2 Distance ambiguous with /UnrealEngine.com/Temporary/UI; persisted vector3 fields; TeleportTo / Respawn / SpawnProp / keyframe_delta with the new types"
---

## SpatialMath migration — X/Y/Z → Forward/Left/Up

Epic is retiring `/UnrealEngine.com/Temporary/SpatialMath`. Its replacement,
`/Verse.org/SpatialMath`, is the module Scene Graph has always used. Source: Epic's
*SpatialMath Migration Guide* and the Dec 5 2026 (UEFN 44) release notes. The new module's
names below were checked against a Verse digest; the Epic API overloads were not.

| Build | What happens |
|---|---|
| **UEFN 44** (Dec 5 2026) | Both modules work with no warning. Epic APIs gain overloads that take the new types; the old overloads stay. Migrate file by file. Keep persisted `vector3` fields on the old type. |
| **UEFN 45** (Mar 4 2027, planned) | Every use of the old module warns and names the replacement. Persisted `vector3` fields can be retyped; saved values convert on load. |

**Rule for new code:** `using { /Verse.org/SpatialMath }` and `vector3{Forward, Left, Up}`.
Use the old module only at a call that still has no new overload (see below), and convert
there.

### Fields and the sign rule

The old module is left-handed (X forward, **Y right**, Z up). The new one is right-handed
(Forward, **Left**, Up). So `Left = -Y`.

| Old | New | Negate? |
|---|---|---|
| `X` | `Forward` | no |
| `Y` | `Left` | **yes** for positions, directions, offsets, velocities; **no** for scales and other per-axis magnitudes (sizes, extents) |
| `Z` | `Up` | no |

```verse
# before
using { /UnrealEngine.com/Temporary/SpatialMath }
Offset := vector3{X := 100.0, Y := 50.0, Z := 20.0}       # 50 cm to the right
Size := vector3{X := 2.0, Y := 1.0, Z := 1.0}             # a scale
Turned := Rot.RotateVector(Offset)

# after
using { /Verse.org/SpatialMath }
Offset := vector3{Forward := 100.0, Left := -50.0, Up := 20.0}   # position: Left = -Y
Size := vector3{Forward := 2.0, Left := 1.0, Up := 1.0}          # scale: never negate
Turned := Offset * Rot
```

`transform` keeps `Translation`, `Rotation`, `Scale`: Translation follows the position rule,
Scale the scale rule. `rotation` is still axis + angle, but the angle sign is right-handed.

### Function map

| Old (`/UnrealEngine.com/Temporary/SpatialMath`) | New (`/Verse.org/SpatialMath`) |
|---|---|
| `V.X` / `V.Y` / `V.Z` | `V.Forward` / `-V.Left` (positions) or `V.Left` (scales) / `V.Up` |
| `DistanceXY`, `DistanceSquaredXY`, `LengthXY`, `LengthSquaredXY` | `DistanceForwardLeft`, `DistanceSquaredForwardLeft`, `LengthForwardLeft`, `LengthSquaredForwardLeft` (ignore Up) |
| `CrossProduct` | `CrossProduct` (now right-handed) or `CrossProductLeftHanded` (the old result) |
| `MakeRotation(Axis, AngleRadians)` | `MakeRotationRadians(Axis, Angle)` / `MakeRotationDegrees(Axis, Angle)`. **Negate the angle** to keep the same turn: a positive angle around Up turns Forward toward Left |
| `MakeRotationFromYawPitchRollDegrees` | same name; `MakeRotationFromYawPitchRollRadians` added. Also `MakeRotationFromEulerDegrees(LeftAxisAngle, UpAxisAngle, ForwardAxisAngle)` |
| `Rotation.RotateVector(V)` | `V * Rotation` |
| `Rotation.UnrotateVector(V)` | `V * Rotation.Invert()` |
| `A.RotateBy(B)` | `A * B` (A applies first) |
| `A.UnrotateBy(B)` | `A * B.Invert()` |
| `ApplyYaw` / `ApplyPitch` / `ApplyRoll` | `Rotation * MakeRotationFromYawPitchRollRadians(…)` |
| `ApplyWorldRotationX/Y/Z` | `Rotation * MakeRotationRadians(<Forward / Left / Up axis>, Angle)`, angle sign mirrored |
| `ApplyLocalRotationY/Z` | `MakeRotationRadians(…) * Rotation` |
| `GetAngle()` | `GetAngleRadians()` / `GetAngleDegrees()` |
| `AngularDistance` | `AngularDistanceRadians` / `AngularDistanceDegrees` |
| `GetYawPitchRollDegrees()` → `[]float`, `YPR[0]` | returns `tuple(float, float, float)`, `YPR(0)` (no `if` needed) |
| `MakeShortestRotationBetween(RotA, RotB)` | `RotA.Invert() * RotB` (the `vector3` overload keeps its name) |
| `MakeComponentWiseDeltaRotation` | no direct equivalent |
| `GetLocalForward()` / `GetLocalRight()` / `GetLocalUp()` | `GetForwardAxis()` / `-GetLeftAxis()` / `GetUpAxis()` |
| `TransformVector(T, V)` | `V * T` |
| `TransformVectorNoScale(T, V)` | `V * T.Rotation + T.Translation` |
| `Slerp` | `Slerp(InitialRotation, FinalRotation, Ratio)`, same behaviour |

Unchanged names: the operators, `Distance`, `DistanceSquared`, `DotProduct`, `Lerp`,
`Length`, `MakeUnitVector`, `IsAlmostEqual`, `IsAlmostZero`, `IsFinite`, `ReflectVector`,
`IdentityRotation`, `DegreesToRadians`, `RadiansToDegrees`.

Hand-written rotation maths is where migrations go wrong: check every converted rotation
in a session (a mirrored yaw looks right until something turns).

### Epic APIs since UEFN 44

New overloads that take `/Verse.org/SpatialMath` types (the old ones still work):

| API | New form |
|---|---|
| `fort_character.TeleportTo[Position, Rotation]`, `fort_vehicle.TeleportTo[…]` | same shape, new types |
| `fort_character.GetViewLocation()` / `GetViewRotation()` | `GetGlobalViewTransform()` |
| `agent.Respawn(Position, Rotation)` | `agent.Respawn(Transform)` |
| `SpawnProp`, `SpawnParticleSystem` | same shapes, new types (`SpawnProp(transform)` too) |
| `creative_object.GetTransform()` | `GetGlobalTransform()`, plus `SetGlobalTransform(Transform)` |
| `MakeNavigationTarget(Position)` | same shape, new type |
| `keyframe_delta.DeltaLocation` / `DeltaRotation` / `DeltaScale` | `DeltaTransform` (the old fields default to identity) |

Still old-only in UEFN 44, new overloads planned for UEFN 45: `creative_object.MoveTo(Position,
Rotation, Time)` and `creative_object.TeleportTo[Position, Rotation]` (so
`creative_prop.TeleportTo` too). Read every overload with `get_verse_api` before you rely on
it: these come from Epic's guide, and the digest of the installed build decides.

### Converting at a boundary

The old module has two-way converters, chosen by argument type (they warn from UEFN 45, so
treat them as temporary):

| Function | For | Left |
|---|---|---|
| `FromVector3(V)` | positions, directions, offsets | negated |
| `FromScalarVector3(V)` | scales, sizes, magnitudes | kept |
| `FromRotation(R)` | rotations | handedness converted |
| `FromTransform(T)` | transforms (Translation as a position, Scale as a magnitude) | — |

Prefer one module per file and convert where the two meet.

### Ambiguity (3588 / 3518)

A file that imports both modules sees two `vector3`, `rotation`, `transform`,
`IdentityRotation`, `Distance`… Pick one:

- one module per file, converting at the boundary;
- qualify: `(/Verse.org/SpatialMath:)vector3`, `(/UnrealEngine.com/Temporary/SpatialMath:)IdentityRotation()`;
- import the parent (`using { /Verse.org }`) and write `SpatialMath.vector3`.

**Known issue (UEFN 44):** `vector2` and `vector2i` now live in `/UnrealEngine.com/Temporary/UI`
(the old names are aliases, nothing to migrate). A file that imports **both**
`/UnrealEngine.com/Temporary/UI` and `/UnrealEngine.com/Temporary/SpatialMath` gets an
ambiguous-call error on `vector2` functions such as `Distance`. Drop the old SpatialMath
import (UI files rarely need it) or qualify: `(/UnrealEngine.com/Temporary/UI:)Distance(A, B)`.

### Persistence and `@editable`

- Published persistable types are checked on Launch Session, Push Changes and publish; a
  published field cannot change type. `rotation` and `transform` are not persistable in
  either module; `vector2` / `vector2i` need nothing.
- **Persisted `vector3` fields keep the old type through UEFN 44.** Retyping one fails with
  **V3645**. From UEFN 45 you may retype it and saved values migrate on load.
- Retyping an `@editable` `vector3` resets the values set in the editor: write them down
  first and re-enter them (with Left negated for positions).

### Migrating one file

1. Swap the `using`; let the build list every `X`/`Y`/`Z` it no longer knows.
2. Rename fields with the sign rule; positions and directions get `Left := -Y`.
3. Replace functions with the table; negate rotation angles built from an axis.
4. Calls into Epic APIs: use the new overload, or `FromVector3` / `FromTransform` where there
   is none yet.
5. `workspace_compile_verse`, then one live run that checks positions and turn directions.
