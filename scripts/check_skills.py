#!/usr/bin/env python3
"""Checks the skills in this repository.

- Every `skills/<name>/SKILL.md` has YAML frontmatter with a `name` equal to
  its directory (lowercase, hyphenated, at most 64 characters) and a
  non-empty `description` of at most 1024 characters.
- Every relative Markdown link in a skill resolves to a file.
- Every crisp-mcp tool a skill names is one crisp-mcp actually exposes.
- The plugin manifests and `.mcp.json` are valid JSON with their required keys.

Exits non-zero, listing every problem, when any check fails.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The crisp-mcp tool contract (Crisp: docs/mcp.md).
TOOLS = frozenset(
    {
        "crisp_status",
        "validate_recipe",
        "save_recipe",
        "list_recipes",
        "get_recipe",
        "publish_recipe",
        "search_server",
    }
)

NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Backticked identifiers shaped like a crisp-mcp tool name.
TOOL_LIKE = re.compile(r"`(crisp_[a-z_]+|[a-z]+_recipes?|search_[a-z_]+)`")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def frontmatter(text: str) -> dict[str, str] | None:
    """Parses `key: value` frontmatter between leading `---` lines."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        key, sep, value = line.partition(":")
        if sep and key.strip() and not key.startswith(" "):
            fields[key.strip()] = value.strip()
    return None


def check_skill(skill_md: Path) -> list[str]:
    """Returns the problems with one skill."""
    problems: list[str] = []
    where = skill_md.relative_to(ROOT)
    text = skill_md.read_text(encoding="utf-8")
    fields = frontmatter(text)
    if fields is None:
        return [f"{where}: missing or unterminated frontmatter"]
    name = fields.get("name", "")
    directory = skill_md.parent.name
    if name != directory:
        problems.append(f"{where}: name {name!r} does not match directory {directory!r}")
    if not NAME.match(name) or len(name) > 64:
        problems.append(f"{where}: name {name!r} must be lowercase-hyphenated, at most 64 chars")
    description = fields.get("description", "")
    if not description:
        problems.append(f"{where}: description is empty")
    elif len(description) > 1024:
        problems.append(f"{where}: description is {len(description)} chars (max 1024)")
    for markdown in sorted(skill_md.parent.rglob("*.md")):
        problems.extend(check_markdown(markdown))
    return problems


def check_markdown(markdown: Path) -> list[str]:
    """Returns broken relative links and unknown tool names in a file."""
    problems: list[str] = []
    where = markdown.relative_to(ROOT)
    text = markdown.read_text(encoding="utf-8")
    for target in LINK.findall(text):
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            continue
        path = (markdown.parent / target.split("#", 1)[0]).resolve()
        if not path.exists():
            problems.append(f"{where}: link {target!r} does not resolve")
    for tool in TOOL_LIKE.findall(text):
        if tool not in TOOLS:
            problems.append(f"{where}: {tool!r} is not a crisp-mcp tool")
    return problems


def check_json(relative: str, required: tuple[str, ...]) -> list[str]:
    """Returns the problems with one JSON file."""
    path = ROOT / relative
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return [f"{relative}: {error}"]
    return [f"{relative}: missing {key!r}" for key in required if key not in data]


def main() -> int:
    """Runs every check and reports."""
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    problems: list[str] = [] if skills else ["skills/: no skills found"]
    for skill_md in skills:
        problems.extend(check_skill(skill_md))
    problems.extend(check_markdown(ROOT / "README.md"))
    problems.extend(check_json(".claude-plugin/plugin.json", ("name", "description")))
    problems.extend(check_json(".claude-plugin/marketplace.json", ("name", "owner", "plugins")))
    problems.extend(check_json(".mcp.json", ("mcpServers",)))
    for problem in problems:
        print(f"check_skills: {problem}", file=sys.stderr)
    if problems:
        print(f"check_skills: FAILED with {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(f"check_skills: ok ({len(skills)} skills)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
