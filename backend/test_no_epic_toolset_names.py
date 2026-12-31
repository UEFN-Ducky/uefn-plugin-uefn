"""No Epic toolset name in the skills or the code: name the tool, and point at
``unreal__describe_toolsets`` to find its toolset live. Epic renames and moves toolsets
between UEFN updates; a name written here is wrong after the next one.

``unreal.*`` Python classes are fine (a lowercase method follows the dot), and so are the
names in ``NOT_EPIC``: the reader's own example toolset and an Unreal console command."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPIC_NAME = re.compile(
    r"\b[A-Za-z]+(?:Toolset|ToolSet|Subsystem)\.[A-Z][A-Za-z]+"  # Toolset.Tool
    r"|\b[A-Z][A-Za-z]+\.[A-Z][A-Za-z]*(?:Toolset|ToolSet|Subsystem|Tools|Library|Extensions)\b"  # Module.Class
    r"|PythonScriptingTools"
)
NOT_EPIC = ("AI.MyToolset", "ModelContextProtocol.RefreshTools")


def _named(line: str) -> bool:
    for fine in NOT_EPIC:
        line = line.replace(fine, "")
    return bool(EPIC_NAME.search(line))


def _files():
    yield from (ROOT / "skills").rglob("*.md")
    for folder in ("backend", "listener"):
        yield from (p for p in (ROOT / folder).rglob("*.py") if not p.name.startswith("test_"))


def test_no_epic_toolset_name_in_skills_or_code():
    hits = [
        f"{path.relative_to(ROOT).as_posix()}:{number}: {line.strip()[:160]}"
        for path in _files()
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1)
        if _named(line)
    ]
    assert not hits, "Name the tool, never its toolset (unreal__describe_toolsets finds it):\n" + "\n".join(hits)


# Calls Epic refuses: describe_toolsets wants at least one real name, and a script's own call_tool
# knows only full names (Ducky fills in the toolset of a direct unreal__call_tool, never inside a script).
REFUSED = re.compile(
    r"describe_toolsets\((?:\{\s*\})?\)"
    r"|toolset_names\W{1,4}\[\s*\]"
    r"|\[\s*[\"']Epic's tools[\"']\s*\]"
    r"|await call_tool\(f?[\"'][A-Za-z_]+[\"']"
)


def test_no_example_epic_refuses():
    hits = [
        f"{path.relative_to(ROOT).as_posix()}:{number}: {line.strip()[:160]}"
        for path in (ROOT / "skills").rglob("*.md")
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if REFUSED.search(line)
    ]
    assert not hits, "Find the tool with search_symbols; a script takes its qualified_name:\n" + "\n".join(hits)


# Tools several live toolsets have (UEFN 44): Ducky can't pick one, so the short name alone is "not found".
SHARED = re.compile(r"(toolset_name\W.{0,120})?\btool_name\W{1,6}(?:AddComponent|GetComponents|RemoveComponent|ImportFile|CreateGraph|AddNode|SpawnGraphInstance)\b")


def _without_toolset(text: str) -> list[str]:
    return [m.group(0) for m in SHARED.finditer(text) if not m.group(1)]


def test_a_shared_tool_name_comes_with_its_toolset():
    hits = {
        path.relative_to(ROOT).as_posix(): found
        for path in (ROOT / "skills").rglob("*.md")
        if (found := _without_toolset(path.read_text(encoding="utf-8")))
    }
    assert not hits, f"Add toolset_name (its qualified_name without the last part): {hits}"
    assert _without_toolset('unreal__call_tool({"tool_name": "AddComponent"})') == ['tool_name": "AddComponent']
    assert not _without_toolset('unreal__call_tool({"toolset_name": "<…>", "tool_name": "AddComponent"})')


def test_the_pattern_catches_refused_calls_and_spares_working_ones():
    for refused in ("unreal__describe_toolsets()", "unreal__describe_toolsets({})", '{ "toolset_names": [] }', "toolset_names=[]",
                    "toolset_names=[\"Epic's tools\"]", 'await call_tool("AddToSceneFromClass", …)'):
        assert REFUSED.search(refused), refused
    for fine in ("`unreal__describe_toolsets`", '"toolset_names": ["<name from that list>"]', 'await call_tool("<qualified_name>", …)',
                 "await call_tool(PLACE,", 'unreal__call_tool("ListSkills", {})'):
        assert not REFUSED.search(fine), fine


def test_the_pattern_catches_toolset_names_and_spares_unreal_classes():
    for named in ("EditorToolset.ObjectToolset", "CanvasToolset.RunCard", "UMGEditor.WidgetBlueprintEditorSubsystem",
                  "PythonScriptingTools.execute_python", "SequencerScripting.MovieSceneSectionExtensions"):
        assert _named(named), named
    for fine in ("unreal.EditorActorSubsystem.get_all_level_actors", "unreal.ToolsetRegistry", "MyToolset.find_things",
                 "RunTests AI.MyToolset;quit", "`ModelContextProtocol.RefreshTools`"):
        assert not _named(fine), fine
