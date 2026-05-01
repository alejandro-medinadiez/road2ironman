from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "model.yaml"
DATA_DIR = ROOT / "data"
PROMPTS_DIR = ROOT / "prompts"
MODES_DIR = PROMPTS_DIR / "modes"


@dataclass
class GoalConfig:
    event: str
    start_date: str
    race_date: str


@dataclass
class HistoryConfig:
    raw_turns: int
    summarize_threshold: int


@dataclass
class Config:
    model: str
    host: str
    options: dict[str, Any]
    history: HistoryConfig
    goal: GoalConfig

    @classmethod
    def load(cls, path: Path = CONFIG_PATH) -> "Config":
        raw = yaml.safe_load(path.read_text())
        return cls(
            model=raw["model"],
            host=raw["host"],
            options=raw.get("options", {}),
            history=HistoryConfig(**raw["history"]),
            goal=GoalConfig(**raw["goal"]),
        )
