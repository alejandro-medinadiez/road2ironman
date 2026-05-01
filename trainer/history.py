"""Append-only conversation history (data/history.jsonl) + sliding-window builder."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from .data_layer import HISTORY_PATH


def append(entry: dict[str, Any]) -> None:
    entry = {"ts": datetime.now().isoformat(timespec="seconds"), **entry}
    HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY_PATH.open("a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def read_all() -> list[dict]:
    if not HISTORY_PATH.exists():
        return []
    out = []
    for line in HISTORY_PATH.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def to_message(entry: dict) -> dict | None:
    """Convert a history entry into an Ollama chat message. Drops summaries."""
    role = entry.get("role")
    if role not in {"user", "assistant", "tool"}:
        return None
    msg = {"role": role, "content": entry.get("content", "")}
    if entry.get("tool_calls"):
        msg["tool_calls"] = entry["tool_calls"]
    if entry.get("tool_name"):
        msg["name"] = entry["tool_name"]
    return msg


def build_window(raw_turns: int, summary: str | None) -> list[dict]:
    """Return the last `raw_turns` exchanges (excluding summaries) plus an optional summary system msg."""
    entries = [e for e in read_all() if e.get("role") in {"user", "assistant", "tool"}]
    tail = entries[-raw_turns:]
    msgs = []
    if summary:
        msgs.append({
            "role": "system",
            "content": "Conversation summary so far (older turns):\n" + summary,
        })
    for e in tail:
        m = to_message(e)
        if m is not None:
            msgs.append(m)
    return msgs


def latest_summary() -> str | None:
    for entry in reversed(read_all()):
        if entry.get("role") == "summary":
            return entry.get("content")
    return None


def needs_resummarize(threshold: int) -> bool:
    entries = [e for e in read_all() if e.get("role") in {"user", "assistant"}]
    last_sum_at = 0
    for i, e in enumerate(read_all()):
        if e.get("role") == "summary":
            last_sum_at = i
    return len(entries) - last_sum_at >= threshold


def save_summary(text: str) -> None:
    append({"role": "summary", "content": text})


def recent_workouts(n_days: int = 7) -> list[dict]:
    from datetime import date, timedelta
    from .data_layer import list_workouts
    end = date.today()
    start = end - timedelta(days=n_days - 1)
    return list_workouts(start.isoformat(), end.isoformat())
