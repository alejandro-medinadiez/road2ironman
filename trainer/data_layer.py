"""Read/write helpers for everything under data/."""
from __future__ import annotations

import json
from datetime import date as _date
from pathlib import Path
from typing import Any

from .config import DATA_DIR

PROFILE_PATH = DATA_DIR / "profile.json"
PLAN_PATH = DATA_DIR / "plan.json"
MEMORY_PATH = DATA_DIR / "memory.json"
HISTORY_PATH = DATA_DIR / "history.jsonl"
WORKOUTS_DIR = DATA_DIR / "workouts"


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    text = path.read_text().strip()
    if not text:
        return default
    return json.loads(text)


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def deep_merge(base: dict, patch: dict) -> dict:
    out = dict(base)
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def resolve_date(d: str) -> str:
    if d in ("today", "", None):
        return _date.today().isoformat()
    if d == "yesterday":
        from datetime import timedelta
        return (_date.today() - timedelta(days=1)).isoformat()
    return d


# ---------- profile ----------

def get_profile() -> dict:
    return _read_json(PROFILE_PATH, {})


def update_profile(patch: dict) -> dict:
    merged = deep_merge(get_profile(), patch)
    _write_json(PROFILE_PATH, merged)
    return merged


# ---------- plan ----------

def get_plan() -> dict:
    return _read_json(PLAN_PATH, {})


def save_plan(plan: dict) -> dict:
    _write_json(PLAN_PATH, plan)
    return plan


# ---------- workouts ----------

def workout_path(date_str: str) -> Path:
    return WORKOUTS_DIR / f"{date_str}.json"


def get_workout(date: str) -> dict:
    return _read_json(workout_path(resolve_date(date)), {})


def log_workout(date: str, workout: dict) -> dict:
    d = resolve_date(date)
    existing = _read_json(workout_path(d), {})
    merged = deep_merge(existing, workout)
    merged["date"] = d
    _write_json(workout_path(d), merged)
    return merged


def list_workouts(start: str, end: str) -> list[dict]:
    s, e = resolve_date(start), resolve_date(end)
    if not WORKOUTS_DIR.exists():
        return []
    out = []
    for p in sorted(WORKOUTS_DIR.glob("*.json")):
        date_str = p.stem
        if s <= date_str <= e:
            out.append(_read_json(p, {}))
    return out


# ---------- memory ----------

def get_memory() -> list[dict]:
    return _read_json(MEMORY_PATH, [])


def remember(note: str, category: str = "fact") -> dict:
    from datetime import datetime
    entry = {
        "ts": datetime.now().isoformat(timespec="seconds"),
        "category": category,
        "note": note,
    }
    mem = get_memory()
    mem.append(entry)
    _write_json(MEMORY_PATH, mem)
    return entry


def recall(query: str) -> list[dict]:
    q = query.lower()
    return [e for e in get_memory() if q in e["note"].lower() or q in e.get("category", "").lower()]


# ---------- init ----------

DEFAULT_PROFILE = {
    "name": "",
    "age": None,
    "sex": "",
    "height_cm": None,
    "weight_kg": None,
    "body_fat_pct": None,
    "training_history": "",
    "current_activity": "",
    "injuries": [],
    "equipment": {
        "swim": [],
        "bike": [],
        "run": [],
        "strength": [],
    },
    "baselines": {
        "swim_400m_seconds": None,
        "bike_ftp_watts": None,
        "run_5k_seconds": None,
    },
    "schedule": {
        "days_per_week": None,
        "session_minutes": None,
    },
    "goals": {
        "event": "Ironman 70.3",
        "race_date": None,
        "primary_goal": "finish",
    },
}


def init_data() -> dict[str, str]:
    """Create empty data files if missing. Idempotent. Returns what was touched."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    WORKOUTS_DIR.mkdir(parents=True, exist_ok=True)
    touched: dict[str, str] = {}

    if not PROFILE_PATH.exists():
        _write_json(PROFILE_PATH, DEFAULT_PROFILE)
        touched["profile.json"] = "created"
    if not PLAN_PATH.exists():
        _write_json(PLAN_PATH, {})
        touched["plan.json"] = "created"
    if not MEMORY_PATH.exists():
        _write_json(MEMORY_PATH, [])
        touched["memory.json"] = "created"
    if not HISTORY_PATH.exists():
        HISTORY_PATH.touch()
        touched["history.jsonl"] = "created"
    if not (WORKOUTS_DIR / ".gitkeep").exists():
        (WORKOUTS_DIR / ".gitkeep").touch()
        touched["workouts/.gitkeep"] = "created"

    return touched
