from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta
from typing import Optional

from dateutil import parser as dateparser

from habits.domain import Habit, Completion, Periodicity
from habits.repository import JsonRepository, HabitData
from habits import analytics


class HabitService:
    """
    Business logic:
    - create, edit, delete habits
    - complete habits (stores date + time)
    - prevents duplicate completion in same period
    - analytics wrappers
    - seeds demo data required by the assignment
    """

    def __init__(self, repo: JsonRepository):
        self.repo = repo

    def _load(self) -> HabitData:
        return self.repo.load()

    def _save(self, data: HabitData) -> None:
        self.repo.save(data)

    def list_habits(self) -> list[Habit]:
        return self._load().habits

    def create_habit(self, name: str, periodicity: Periodicity) -> Habit:
        if periodicity not in ("daily", "weekly"):
            raise ValueError("periodicity must be 'daily' or 'weekly'")

        cleaned_name = name.strip()
        if not cleaned_name:
            raise ValueError("name cannot be empty")

        data = self._load()
        habit = Habit(
            id=data.next_habit_id,
            name=cleaned_name,
            periodicity=periodicity,
            created_at=datetime.now(),
        )
        data.habits.append(habit)
        data.next_habit_id += 1
        self._save(data)
        return habit

    def edit_habit(
        self,
        habit_id: int,
        name: Optional[str] = None,
        periodicity: Optional[Periodicity] = None,
    ) -> Habit:
        if name is None and periodicity is None:
            raise ValueError("Provide name and/or periodicity.")

        if periodicity is not None and periodicity not in ("daily", "weekly"):
            raise ValueError("periodicity must be 'daily' or 'weekly'")

        data = self._load()

        for index, habit in enumerate(data.habits):
            if habit.id == habit_id:
                new_name = habit.name if name is None else name.strip()
                if not new_name:
                    raise ValueError("name cannot be empty")

                new_periodicity = habit.periodicity if periodicity is None else periodicity

                updated = replace(
                    habit,
                    name=new_name,
                    periodicity=new_periodicity,
                )
                data.habits[index] = updated
                self._save(data)
                return updated

        raise ValueError(f"Habit id {habit_id} not found")

    def delete_habit(self, habit_id: int) -> None:
        data = self._load()
        if not any(h.id == habit_id for h in data.habits):
            raise ValueError(f"Habit id {habit_id} not found")

        data.habits = [h for h in data.habits if h.id != habit_id]
        data.completions = [c for c in data.completions if c.habit_id != habit_id]
        self._save(data)

    def complete_habit(self, habit_id: int, completed_at_str: Optional[str] = None) -> Completion:
        data = self._load()
        habit = next((h for h in data.habits if h.id == habit_id), None)
        if habit is None:
            raise ValueError(f"Habit id {habit_id} not found")

        completed_at = dateparser.parse(completed_at_str) if completed_at_str else datetime.now()

        existing = [c for c in data.completions if c.habit_id == habit_id]

        if habit.periodicity == "daily":
            same_day = any(c.completed_at.date() == completed_at.date() for c in existing)
            if same_day:
                raise ValueError("Already completed this habit today.")
        else:
            y, w, _ = completed_at.isocalendar()
            same_week = any(
                c.completed_at.isocalendar().year == y and c.completed_at.isocalendar().week == w
                for c in existing
            )
            if same_week:
                raise ValueError("Already completed this habit this week.")

        completion = Completion(habit_id=habit_id, completed_at=completed_at)
        data.completions.append(completion)
        self._save(data)
        return completion

    def current_streak_overall(self) -> int:
        data = self._load()
        return analytics.current_streak_overall(data.habits, data.completions)

    def longest_streak_overall(self) -> int:
        data = self._load()
        return analytics.longest_streak_overall(data.habits, data.completions)

    def current_streak_for_habit(self, habit_id: int) -> int:
        data = self._load()
        habit = next((h for h in data.habits if h.id == habit_id), None)
        if habit is None:
            raise ValueError(f"Habit id {habit_id} not found")
        return analytics.current_streak_for_habit(habit, data.completions)

    def longest_streak_for_habit(self, habit_id: int) -> int:
        data = self._load()
        habit = next((h for h in data.habits if h.id == habit_id), None)
        if habit is None:
            raise ValueError(f"Habit id {habit_id} not found")
        return analytics.longest_streak_for_habit(habit, data.completions)

    def completion_count_for_habit(self, habit_id: int) -> int:
        data = self._load()
        habit = next((h for h in data.habits if h.id == habit_id), None)
        if habit is None:
            raise ValueError(f"Habit id {habit_id} not found")
        return analytics.completion_count_for_habit(habit, data.completions)

    def analytics_summary(self, periodicity: str = "all") -> dict:
        if periodicity not in ("all", "daily", "weekly"):
            raise ValueError("periodicity must be 'all', 'daily', or 'weekly'")

        data = self._load()
        habits = data.habits if periodicity == "all" else analytics.habits_by_periodicity(data.habits, periodicity)
        completions = [c for c in data.completions if c.habit_id in {h.id for h in habits}]

        return {
            "habit_count": len(habits),
            "completion_count": analytics.completion_count_overall(habits, completions),
            "current_streak_overall": analytics.current_streak_overall(habits, completions),
            "longest_streak_overall": analytics.longest_streak_overall(habits, completions),
        }

    def habit_analytics(self, habit_id: int) -> dict:
        data = self._load()
        habit = next((h for h in data.habits if h.id == habit_id), None)
        if habit is None:
            raise ValueError(f"Habit id {habit_id} not found")

        return {
            "habit_id": habit.id,
            "name": habit.name,
            "periodicity": habit.periodicity,
            "completion_count": analytics.completion_count_for_habit(habit, data.completions),
            "current_streak": analytics.current_streak_for_habit(habit, data.completions),
            "longest_streak": analytics.longest_streak_for_habit(habit, data.completions),
        }

    def seed_demo(self, overwrite: bool = False) -> None:
        """
        Creates 5 predefined habits and ~4 weeks of sample completion data.
        - At least one daily and one weekly.
        """
        current = self.repo.load()
        if (current.habits or current.completions) and not overwrite:
            return

        habits: list[Habit] = []
        now = datetime.now()

        predefined = [
            ("Drink Water", "daily"),
            ("Read 10 Pages", "daily"),
            ("Meditate", "daily"),
            ("Gym Session", "weekly"),
            ("Clean Room", "weekly"),
        ]

        next_id = 1
        for name, p in predefined:
            habits.append(
                Habit(
                    id=next_id,
                    name=name,
                    periodicity=p,  # type: ignore[arg-type]
                    created_at=now - timedelta(days=28),
                )
            )
            next_id += 1

        completions: list[Completion] = []
        start = (now - timedelta(days=27)).replace(hour=18, minute=0, second=0, microsecond=0)

        daily_ids = [h.id for h in habits if h.periodicity == "daily"]
        for i in range(28):
            day_dt = start + timedelta(days=i)

            for hid in daily_ids:
                if hid == daily_ids[0]:
                    if i % 7 != 0:
                        completions.append(Completion(habit_id=hid, completed_at=day_dt))
                elif hid == daily_ids[1]:
                    if i % 2 == 0:
                        completions.append(Completion(habit_id=hid, completed_at=day_dt + timedelta(minutes=15)))
                else:
                    if i % 7 in (1, 3, 4, 6):
                        completions.append(Completion(habit_id=hid, completed_at=day_dt + timedelta(minutes=30)))

        weekly_ids = [h.id for h in habits if h.periodicity == "weekly"]
        for week in range(4):
            wk_dt = start + timedelta(days=7 * week)
            wk_dt = wk_dt + timedelta(days=3)
            for hid in weekly_ids:
                completions.append(Completion(habit_id=hid, completed_at=wk_dt + timedelta(hours=1)))

        data = HabitData(habits=habits, completions=completions, next_habit_id=next_id)
        self.repo.save(data)
