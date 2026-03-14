from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from habits.domain import Habit, Completion


@dataclass
class HabitData:
    habits: list[Habit]
    completions: list[Completion]
    next_habit_id: int


class JsonRepository:
    """
    Loads/saves all habits + completions to a JSON file.
    Default path: data/habits.json
    """

    def __init__(self, path: str | Path = "data/habits.json"):
        self.path = Path(path)

    def load(self) -> HabitData:
        if not self.path.exists():
            # empty database
            return HabitData(habits=[], completions=[], next_habit_id=1)

        raw = json.loads(self.path.read_text(encoding="utf-8"))
        habits = [Habit.from_dict(h) for h in raw.get("habits", [])]
        completions = [Completion.from_dict(c) for c in raw.get("completions", [])]
        next_id = int(raw.get("next_habit_id", 1))
        return HabitData(habits=habits, completions=completions, next_habit_id=next_id)

    def save(self, data: HabitData) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "next_habit_id": data.next_habit_id,
            "habits": [h.to_dict() for h in data.habits],
            "completions": [c.to_dict() for c in data.completions],
        }
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        tmp.replace(self.path)
