"""Regenerate prompts/story_prompt.yaml from prompts/modules/*.yaml."""

from pathlib import Path
import yaml

from services.prompt_loader import MODULE_ORDER, MOOD_ALIASES, _read_module

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"
MOODS_DIR = PROMPTS_DIR / "moods"
OUT_PATH = PROMPTS_DIR / "story_prompt.yaml"


def _yaml_literal(text: str, indent: int = 2) -> str:
    prefix = " " * indent
    lines = text.strip().splitlines()
    if not lines:
        return "''"
    return "|\n" + "\n".join(f"{prefix}{line}" for line in lines)


def sync_story_prompt() -> None:
    base_modules = [m for m in MODULE_ORDER if m != "07_continuation_rules"]
    base_parts = [_read_module(name) for name in base_modules]
    base_system_prompt = "\n\n".join(p for p in base_parts if p)
    continuation_rules = _read_module("07_continuation_rules")

    mood_names = sorted(
        p.stem for p in MOODS_DIR.glob("*.yaml") if p.stem != "_default"
    )

    initial_user = (
        "ACTIVE MOOD: {mood}\n\n"
        "Begin a new MoodTale story. Open with an irresistible hook. "
        "Honor the mood completely. Output only the story prose — no title, "
        "no labels, no meta commentary."
    )

    continuation_user = (
        "ACTIVE MOOD: {mood}\n\n"
        "CONVERSATION HISTORY:\n{conversation_history}\n\n"
        "LATEST USER INPUT:\n{user_input}\n\n"
        "Continue the story seamlessly from where it left off. "
        "If the user input is short (e.g. 'ok', 'yes', 'continue', 'more'), "
        "advance the narrative naturally without repeating prior events. "
        "Output only the next story segment — no title, no labels, no meta commentary."
    )

    lines = [
        "# MoodTale Prompt System",
        "#",
        "# This file contains the FULL base storytelling prompt.",
        "# Mood-specific layers are appended at runtime from prompts/moods/{mood}.yaml",
        "#",
        "# Source of truth for editing: prompts/modules/*.yaml",
        "# Refresh this file after module edits:",
        "#   python -m services.sync_story_prompt",
        "",
        'version: "2.0"',
        "loader: services.prompt_loader.build_system_prompt",
        "mood_profiles_dir: prompts/moods/",
        "",
        "available_moods:",
    ]
    lines.extend(f"  - {name}" for name in mood_names)
    lines.extend([
        "",
        "module_sources:",
    ])
    lines.extend(f"  - prompts/modules/{name}.yaml" for name in MODULE_ORDER)
    lines.extend([
        "",
        "mood_aliases:",
    ])
    for alias, canonical in sorted(MOOD_ALIASES.items()):
        lines.append(f"  {alias}: {canonical}")

    lines.extend([
        "",
        "system_prompt:",
        _yaml_literal(base_system_prompt),
        "",
        "continuation_rules:",
        _yaml_literal(continuation_rules),
        "",
        "initial_user_message_template:",
        _yaml_literal(initial_user),
        "",
        "continuation_user_message_template:",
        _yaml_literal(continuation_user),
        "",
    ])

    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    sync_story_prompt()
    line_count = len(OUT_PATH.read_text(encoding="utf-8").splitlines())
    print(f"Synced {OUT_PATH} ({line_count} lines)")
