"""Tool schemas + handlers exposed to the model."""
from __future__ import annotations

import json
from typing import Any, Callable

from . import data_layer

# ---------- handlers ----------

def _get_profile() -> str:
    return json.dumps(data_layer.get_profile(), ensure_ascii=False)


def _update_profile(patch: dict) -> str:
    return json.dumps(data_layer.update_profile(patch), ensure_ascii=False)


def _get_plan() -> str:
    return json.dumps(data_layer.get_plan(), ensure_ascii=False)


def _save_plan(plan: dict) -> str:
    data_layer.save_plan(plan)
    return json.dumps({"ok": True, "weeks": len(plan.get("weeks", [])) if isinstance(plan, dict) else 0})


def _log_workout(date: str, workout: dict) -> str:
    return json.dumps(data_layer.log_workout(date, workout), ensure_ascii=False)


def _get_workout(date: str) -> str:
    return json.dumps(data_layer.get_workout(date), ensure_ascii=False)


def _list_workouts(start: str, end: str) -> str:
    return json.dumps(data_layer.list_workouts(start, end), ensure_ascii=False)


def _remember(note: str, category: str = "fact") -> str:
    return json.dumps(data_layer.remember(note, category), ensure_ascii=False)


def _recall(query: str) -> str:
    return json.dumps(data_layer.recall(query), ensure_ascii=False)


HANDLERS: dict[str, Callable[..., str]] = {
    "get_profile": _get_profile,
    "update_profile": _update_profile,
    "get_plan": _get_plan,
    "save_plan": _save_plan,
    "log_workout": _log_workout,
    "get_workout": _get_workout,
    "list_workouts": _list_workouts,
    "remember": _remember,
    "recall": _recall,
}


# ---------- schemas (Ollama tool format) ----------

def _tool(name: str, description: str, properties: dict, required: list[str] | None = None) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required or [],
            },
        },
    }


TOOLS: list[dict] = [
    _tool(
        "get_profile",
        "Return the athlete's current profile (age, sex, weight, baselines, equipment, injuries, goals).",
        {},
    ),
    _tool(
        "update_profile",
        "Deep-merge a patch into the athlete's profile JSON. Use for new measurements, baselines, injuries.",
        {"patch": {"type": "object", "description": "Partial profile to merge in"}},
        ["patch"],
    ),
    _tool(
        "get_plan",
        "Return the current 12-week training plan, if any.",
        {},
    ),
    _tool(
        "save_plan",
        "Overwrite the full 12-week training plan. Use after building a new program.",
        {"plan": {"type": "object", "description": "Full plan object (e.g. {weeks: [...]})"}},
        ["plan"],
    ),
    _tool(
        "log_workout",
        "Append/merge a workout entry for a given date. date can be 'today', 'yesterday', or YYYY-MM-DD.",
        {
            "date": {"type": "string"},
            "workout": {
                "type": "object",
                "description": "Fields like type, duration_min, distance_km, rpe, hr_avg, notes, planned_vs_actual",
            },
        },
        ["date", "workout"],
    ),
    _tool(
        "get_workout",
        "Read the workout log for a given date (today/yesterday/YYYY-MM-DD).",
        {"date": {"type": "string"}},
        ["date"],
    ),
    _tool(
        "list_workouts",
        "List workouts in a date range. Use to review the past week before a check-in.",
        {
            "start": {"type": "string", "description": "Inclusive start date YYYY-MM-DD"},
            "end": {"type": "string", "description": "Inclusive end date YYYY-MM-DD"},
        },
        ["start", "end"],
    ),
    _tool(
        "remember",
        "Save a long-term note (rule, preference, milestone, fact) so future sessions recall it.",
        {
            "note": {"type": "string"},
            "category": {"type": "string", "enum": ["rule", "fact", "preference", "milestone"]},
        },
        ["note"],
    ),
    _tool(
        "recall",
        "Search saved memory notes by substring.",
        {"query": {"type": "string"}},
        ["query"],
    ),
]


def dispatch(name: str, arguments: dict[str, Any]) -> str:
    """Call a tool by name with parsed arguments. Returns a JSON string for the model."""
    handler = HANDLERS.get(name)
    if handler is None:
        return json.dumps({"error": f"unknown tool: {name}"})
    try:
        return handler(**(arguments or {}))
    except TypeError as e:
        return json.dumps({"error": f"bad arguments for {name}: {e}"})
    except Exception as e:  # surfaced back to the model
        return json.dumps({"error": f"{type(e).__name__}: {e}"})
