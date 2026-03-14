from __future__ import annotations

from datetime import date, timedelta

from habits.domain import Habit, Completion


def habits_by_periodicity(habits: list[Habit], periodicity: str) -> list[Habit]:
    p = periodicity.lower()
    return [h for h in habits if h.periodicity == p]


def _daily_periods(completions: list[Completion]) -> set[date]:
    return {c.completed_at.date() for c in completions}


def _weekly_periods(completions: list[Completion]) -> set[date]:
    weeks: set[date] = set()
    for c in completions:
        iso = c.completed_at.isocalendar()
        weeks.add(date.fromisocalendar(iso.year, iso.week, 1))  # Monday of ISO week
    return weeks


def _current_streak(periods: set[date], step_days: int) -> int:
    if not periods:
        return 0

    current = max(periods)
    streak = 0

    while current in periods:
        streak += 1
        current -= timedelta(days=step_days)

    return streak


def _longest_streak(periods: set[date], step_days: int) -> int:
    if not periods:
        return 0

    longest = 0
    step = timedelta(days=step_days)

    for start in sorted(periods):
        if start - step in periods:
            continue

        streak = 1
        current = start + step

        while current in periods:
            streak += 1
            current += step

        longest = max(longest, streak)

    return longest


def current_streak_for_habit(habit: Habit, completions: list[Completion]) -> int:
    relevant = [c for c in completions if c.habit_id == habit.id]

    if habit.periodicity == "daily":
        return _current_streak(_daily_periods(relevant), step_days=1)

    return _current_streak(_weekly_periods(relevant), step_days=7)


def longest_streak_for_habit(habit: Habit, completions: list[Completion]) -> int:
    relevant = [c for c in completions if c.habit_id == habit.id]

    if habit.periodicity == "daily":
        return _longest_streak(_daily_periods(relevant), step_days=1)

    return _longest_streak(_weekly_periods(relevant), step_days=7)


def current_streak_overall(habits: list[Habit], completions: list[Completion]) -> int:
    if not habits:
        return 0
    return max(current_streak_for_habit(h, completions) for h in habits)


def longest_streak_overall(habits: list[Habit], completions: list[Completion]) -> int:
    if not habits:
        return 0
    return max(longest_streak_for_habit(h, completions) for h in habits)


def completion_count_for_habit(habit: Habit, completions: list[Completion]) -> int:
    return sum(1 for c in completions if c.habit_id == habit.id)


def completion_count_overall(habits: list[Habit], completions: list[Completion]) -> int:
    habit_ids = {h.id for h in habits}
    return sum(1 for c in completions if c.habit_id in habit_ids)
