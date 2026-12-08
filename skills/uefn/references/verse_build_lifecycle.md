---
description: "Verse build wait, digest vs VM relink, VERSE_DEAD, the 9002/9000 digest-deadlock recovery, the older-build VerseVM session toggle (Verse Reload off), deleted .verse files (3000), asset redirectors into Verse (Reflect UE Redirectors into Verse Manifest), Data Recovery placeholders that block saving, diagnostics for incrementally skipped packages"
metadata:
  order: 9
  label: "Verse build lifecycle"
  default_enabled: false
  load_condition: "WinError 10054 on compile, STALE REFLECTION / no compiled hash, Script error 9002/9000, Script linking is incomplete, VERSE_DEAD component, a new mesh/prefab class is missing from the digest, VerseVM / BPVM, Verse Reload / push Verse changes unavailable, or Script error 3000 Error getting text contents of snippet, renaming / moving / deleting an asset Verse uses, a deprecation warning for an old asset name, Data Recovery placeholder blocks save, cannot save level after a Verse class was renamed or deleted"
---

# Verse build lifecycle

UEFN compiles and relinks Verse **asynchronously**. The MCP socket going away
during a build is expected. Patching a digest is forbidden and does not help.

## `WinError 10054` means the build started

```
Error executing tool workspace_compile_verse:
[WinError 10054] An existing connection was forcibly closed by the remote host
```

UEFN tears down the bridge socket **because it is now compiling and relinking**.
This is not a dropped connection and not a failure.

1. **Do not retry** `workspace_compile_verse`. Retrying restarts the cycle.
2. Wait minutes (a large project takes minutes, not 30 seconds).
3. Poll a **read-only** signal: `list_verse_types` / `search_verse_digest` /
   `workspace_list_verse_errors`. Never send another mutator while waiting.
4. The build is done when the new class names appear (or Problems is clean).

The same wait applies to a user clicking **Build Verse Code** in UEFN.

## `STALE REFLECTION` — no compiled hash on a placed device

Wiring `@editable` (including new arrays like `Triggers`) before that wait
finishes fails with:

```
Field 'Triggers' is in Verse source but has no compiled hash on this device yet.
STALE REFLECTION — run Verse build in UEFN, then reload_listener, then retry ONCE.
```

The host already does compile + `reload_listener` + **one** retry. A second
identical failure is not a cue to call `wire_verse_device_array` again.

1. Do **not** hammer `wire_*` / `set_verse_editable`.
2. Wait for the build (same 10054 wait as above).
3. `get_verse_editables` on **that one** device — wire only if `mangled_name` is set.
4. Still no hash after a finished build → the build did not land (compile errors or
   still linking). Check `workspace_compile_verse` output, wait, re-run step 3 on the
   **same** device. Never place a second copy: a duplicate has the same stale class
   and the existing instance gets the hashes the moment the build finishes.

## Digest regenerated ≠ Verse VM relinked

`Assets.digest.verse` updating (or `list_verse_types` listing a new class) does
**not** mean the live Verse VM has linked that class.

Epic `EntityEditor.SceneGraphEditorSubsystem` add-component (via `unreal__call_tool`) can still fail with:

```
create_asset_component_from_asset_path failed for '…'. The asset must live in
the PROJECT's own content (it needs a digest-generated Verse class) — Fortnite
/Game content will not work.
```

even after the digest is correct. That needs **another Verse build** (and the
10054 wait), not a retry of the SceneGraphEditorSubsystem add-component call and not a digest edit.

## `VERSE_DEAD_*` components

The SceneGraphEditorSubsystem add-component call can return a broken component:

- `class`: `VERSE_DEAD_Prefabs-Chunks-…`
- `class_path`: `/Engine/Transient.VERSE_DEAD_…`

That is a stale class after a VM relink. Check `class_path` on every result.

Recover: `reload_listener` → wait for it → destroy the temp entity (SceneGraphEditorSubsystem) → recreate
the entity → add the component again (SceneGraphEditorSubsystem). Do not keep attaching to the dead
component.

## Digest deadlock (9002 → 9000 cascade)

A Verse file that `using` / constructs a class that does not exist yet fails
the build. The build is the only thing that regenerates the digest that would
define that class. First failure:

```
Script error 9002: Unable to import resolve '/Project/…/EP_Thing.EP_Thing_C'.
```

Then every later error becomes:

```
Script error 9000: SolarisRuntime is provided with a set of new link tasks,
but a previous link task did not complete successfully: Unable to import resolve '…'
```

Unrelated assets look broken. **Do not patch the digest.** Break the cycle from
the Verse side, in this order:

1. **Comment out** the problem Verse: the `using { … }` imports and every
   reference to the unresolvable classes. The file must compile with those
   references absent.
2. **Rebuild Verse and wait** (10054 = started). The build now succeeds, so
   UEFN regenerates the digest at the new asset paths.
3. **Confirm the digest is fresh** with `list_verse_types` /
   `search_verse_digest` for one of the new class names. Do not skip this —
   it is what proves step 2 worked.
4. **Uncomment** the imports and references, then rebuild again. Only now do
   they resolve, because the classes exist in the regenerated digest.

After step 4, a fresh digest still does not mean the VM relinked. If
the SceneGraphEditorSubsystem add-component call rejects a class that `list_verse_types` already shows,
build once more — do not retry the attach in a loop.

## Prefabs and linking

`create_prefab_from_entities` saves the asset immediately. Its Verse class
appears in `Assets.digest.verse` only after the next Verse build, and is
usable by SceneGraphEditorSubsystem add-component / `using` only after the VM relinks (another
build if the first one only refreshed the digest).

Prefab packaging is five serial calls, **one per assistant message**:
Epic `EntityEditor.SceneGraphEditorSubsystem` via `unreal__call_tool` (tool names from
`unreal__describe_toolsets`): create root entity → create child entity → add component →
`create_prefab_from_entities` → destroy the temp instance (SceneGraphEditorSubsystem). The removed
Ducky entity tools no longer exist.
`save_directory` every 5–10 prefabs. Never `execute_python` loops that
package many prefabs in one script — that freezes UEFN.

## VerseVM session toggle

The **Session** menu has a toggle that runs your sessions on the new **VerseVM**
instead of the BPVM, to test an island against it early (Epic's "New Virtual Machine",
roadmap Q4 2026). While it is **On**:

- **Verse Reload is disabled** — that is Ducky's `workspace_push_verse_changes`; it
  fails. Build and restart the session instead, or switch the toggle back to Off.
- **Live Edit** does not carry Verse properties to the server (only BPVM does).

The toggle only changes where your sessions run; the compiler and digests are the same.

## Deleted `.verse` file still in the build (3000)

"Error getting text contents of snippet `…/Verse/X/file.verse`" — the file was deleted on
disk while UEFN was open. Put it back, then delete it through Epic
`SolarisEditor.VerseSourceEditorSubsystem.Delete` (it tells the build), or restart UEFN. Epic
`SolarisEditor.VerseSourceEditorSubsystem` `WriteFile` / `Delete` keep the build's file list right.

## Asset redirectors into Verse

Enable **Project Settings → Reflect UE Redirectors into Verse Manifest**. Then UEFN checks
Verse code and prefabs before an asset change:

- **Rename / move:** the redirector generates a Verse **alias under the old name**; code
  still compiles, with a **deprecation warning** per reference. Update each reference to the
  new Assets-digest name, then `fixup_redirectors`.
- **Delete:** the dialog offers **Replace References** (leaves a redirector, references stay
  valid) or **Force Delete** (breaks them).
- **Fix Up Redirectors** keeps a redirector that Verse or a prefab still uses.
- Fixed with it: material redirectors now get aliases, the `*_asset` manifest/digest entry
  gets one, aliases keep the target's access specifier, and renames detect generated Verse
  types used by other packages.

Without the setting the older behavior applies (redirector, rebuild, re-search the digest).

## Data Recovery placeholders block saving

When a placed object's **Verse class can't be found** (class renamed, moved, deleted, or
Verse doesn't compile), UEFN keeps the object as a **placeholder** with its saved values
instead of dropping it — and **blocks saving until it is fixed**. The **Data Recovery**
tool opens by itself (or Tools → Data Recovery): replace the missing class or delete the
object there.

Agent order: "can't save" / save refused after a Verse change → `workspace_list_verse_errors`
→ fix the code or restore the class name → `workspace_compile_verse` → placeholders resolve
on relink. Only if the class is really gone, ask the user before replacing or deleting the
object in Data Recovery (never pick for them). Never force a level save around it.

## Incremental build diagnostics

Verse build diagnostics are now also shown for packages that incremental compilation
skipped. Errors that appear after in untouched files were there before — fix them,
don't revert your edit.

## Related

- Serial editor ops: SERIAL: one mutating/editor call per assistant message.
- Digest search (read-only): `skill_read_subskill("verse", "digests")`
