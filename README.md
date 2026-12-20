# UEFN

Everything for the UEFN editor in one plugin: actors, assets, data tables, editor control, level design and worldgen, materials, modeling, Niagara VFX, Scene Graph, Verse (digests, compile, UMG, New-file templates), animation and retargeting, MetaHuman, physics, Virtual Pointer, testing, UEFN Logs and NPC AI recipes. Bundles every UEFN skill, all MIT.

Since 1.1.0 this one plugin replaces UEFN Animation, Level Design, Materials, Modeling, Niagara, Scene Graph, Verse, Testing, Physics, Virtual Pointer, MetaHuman, UEFN Logs and the NPC AI & Enemies skill. Each part's code is a package under `backend/` (Animation's Unreal handlers are in `listener/`, Verse templates in `templates/`).

Tests: `py -m pytest -q --import-mode=importlib backend`

Desktop plugin for [UEFN-Ducky](https://github.com/UEFN-Ducky/UEFN-Ducky) (`uefn`).
Install or update from **Settings → Store** in the app — do not install from a zip by hand.

## Build

The Store ships this plugin compiled and signed (UEFN Ducky 1.2.357 or newer):

```bash
py scripts/release.py --publish --changelog "…"   # commit + push, compiled build, upload, publish
py scripts/build_zip.py --compiled                 # compiled zip only, to test
py scripts/build_zip.py                            # readable zip (release.py --plain ships it: escape hatch only)
```

Builds go only through the UEFN Ducky build engine (the UEFN-Ducky checkout next to this repo, or `DUCKY_REPO`), never Nuitka or zig by hand. The engine builds for every x86-64 CPU and then disassembles the backend: it refuses a build with AVX, AVX-512, BMI or any other instruction some PCs lack, and so does the Store on upload. Skills and `assets/` ship as files and load in both builds.

Before a release, install the readable and the compiled zip into a throwaway Ducky and check both register the same tools and workflow nodes, and that they still work after the plugin reloads. After it, check the download with the start-up license check (signature, id and version, compiled), not only the signature.

## Credits

Parts of the `verse` skill draw on [verse-skill](https://github.com/magnusenebakk-epic/verse-skill) by **Magnus Enebakk (@enebz2)**. That includes the `predicts` page, which is based on his client-prediction, effects and input references. Thank you, Magnus.

## Upstream skill packs

Skill packs from other repos are listed in [`upstream-skills.json`](upstream-skills.json), one entry each. Once a day the `sync upstream skills` workflow (shared, in [UEFN-Ducky/plugin-build](https://github.com/UEFN-Ducky/plugin-build/tree/main/upstream_skills)) checks each listed repo for a new commit. When one moved, it copies that pack into `skills/<pack>/` (credit in its header, commit in `UPSTREAM.json`) and runs the security gate. Hidden characters, homoglyphs, HTML, encoded blobs and injection phrasing block the update. Shell commands, tool names and unknown links are flagged. Then it opens or updates the `upstream-skills` pull request. Review it, merge it, then release to the Store. To pull from another repo, add an entry. To pull now, run the workflow by hand.

## License

MIT. Copyright (c) 2026 Mindful Path Company, LLC. See [LICENSE](LICENSE).
