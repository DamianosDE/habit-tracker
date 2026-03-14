from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal


Periodicity = Literal["daily", "weekly"]


@dataclass(frozen=True)
class Habit:
    id: int
    name: str
    periodicity: Periodicity
    created_at: datetime

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "periodicity": self.periodicity,
            "created_at": self.created_at.isoformat(),
        }

    @staticmethod
    def from_dict(d: dict) -> "Habit":
        return Habit(
            id=int(d["id"]),
            name=str(d["name"]),
            periodicity=str(d["periodicity"]),
            created_at=datetime.fromisoformat(d["created_at"]),
        )


@dataclass(frozen=True)
class Completion:
    habit_id: int
    completed_at: datetime

    def to_dict(self) -> dict:
        return {
            "habit_id": self.habit_id,
            "completed_at": self.completed_at.isoformat(),
        }

    @staticmethod
    def from_dict(d: dict) -> "Completion":
        return Completion(
            habit_id=int(d["habit_id"]),
            completed_at=datetime.fromisoformat(d["completed_at"]),
        )
