"""Assemble the system prompt: persona + live snapshot + day counter (+ active mode)."""
from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path

from . import data_layer, history
from .config import MODES_DIR, PROMPTS_DIR, Config

SYSTEM_PROMPT_PATH = PROMPTS_DIR / "system.md"

VALID_MODES = {"assess", "program", "nutrition", "recovery", "mindset", "checkin", "plateau", "habits"}


def _day_counter(start_date: str) -> str:
    try:
        start = date.fromisoformat(start_date)
    except ValueError:
        return ""
    elapsed = (date.today() - start).days + 1
    return f"Day {elapsed} of 90"


def _compact_workouts(workouts: list[dict]) -> str:
    if not workouts:
        return "(no workouts logged in the last 7 days)"
    lines = []
    for w in workouts:
        d = w.get("date", "?")
        t = w.get("type", "?")
        dur = w.get("duration_min")
        rpe = w.get("rpe")
        notes = w.get("notes", "")
        bits = [f"{d}: {t}"]
        if dur:
            bits.append(f"{dur}min")
        if rpe is not None:
            bits.append(f"RPE {rpe}")
        if notes:
            bits.append(f"— {notes}")
        lines.append(" ".join(bits))
    return "\n".join(lines)


def build_system_prompt(config: Config, mode: str | None = None) -> str:
    persona = SYSTEM_PROMPT_PATH.read_text()
    today = date.today().isoformat()
    counter = _day_counter(config.goal.start_date)

    profile = data_layer.get_profile()
    workouts_7d = history.recent_workouts(7)

    parts = [
        persona,
        "\n---\n",
        "## Live context\n",
        f"- Today: {today}",
        f"- {counter}" if counter else "",
        f"- Goal event: {config.goal.event}",
        f"- Race date: {config.goal.race_date}",
        "\n### Profile snapshot\n```json",
        json.dumps(profile, indent=2, ensure_ascii=False),
        "```",
        "\n### Last 7 days\n",
        _compact_workouts(workouts_7d),
    ]

    if mode and mode in VALID_MODES:
        mode_text = (MODES_DIR / f"{mode}.md").read_text()
        parts.extend(["\n---\n", mode_text])

    return "\n".join(p for p in parts if p)
