from datetime import datetime

from habits.analytics import (
    current_streak_for_habit,
    longest_streak_for_habit,
    longest_streak_overall,
)
from habits.domain import Habit, Completion


def test_daily_longest_streak_is_historical_longest():
    h = Habit(id=1, name="Daily", periodicity="daily", created_at=datetime(2025, 1, 1, 9, 0))
    completions = [
        Completion(1, datetime(2025, 1, 1, 10, 0)),
        Completion(1, datetime(2025, 1, 2, 10, 0)),
        Completion(1, datetime(2025, 1, 3, 10, 0)),
        Completion(1, datetime(2025, 1, 5, 10, 0)),
    ]
    assert longest_streak_for_habit(h, completions) == 3


def test_daily_current_streak_is_separate_from_longest():
    h = Habit(id=1, name="Daily", periodicity="daily", created_at=datetime(2025, 1, 1, 9, 0))
    completions = [
        Completion(1, datetime(2025, 1, 1, 10, 0)),
        Completion(1, datetime(2025, 1, 2, 10, 0)),
        Completion(1, datetime(2025, 1, 3, 10, 0)),
        Completion(1, datetime(2025, 1, 5, 10, 0)),
    ]
    assert current_streak_for_habit(h, completions) == 1


def test_weekly_longest_streak_handles_year_boundary():
    h = Habit(id=2, name="Weekly", periodicity="weekly", created_at=datetime(2020, 12, 1, 9, 0))
    completions = [
        Completion(2, datetime(2020, 12, 28, 10, 0)),  # ISO week 53 of 2020
        Completion(2, datetime(2021, 1, 4, 10, 0)),    # ISO week 1 of 2021
        Completion(2, datetime(2021, 1, 11, 10, 0)),   # ISO week 2 of 2021
    ]
    assert longest_streak_for_habit(h, completions) == 3


def test_longest_streak_overall_picks_best_habit():
    daily = Habit(id=1, name="Daily", periodicity="daily", created_at=datetime(2025, 1, 1, 9, 0))
    weekly = Habit(id=2, name="Weekly", periodicity="weekly", created_at=datetime(2025, 1, 1, 9, 0))

    completions = [
        Completion(1, datetime(2025, 1, 1, 10, 0)),
        Completion(1, datetime(2025, 1, 2, 10, 0)),
        Completion(2, datetime(2025, 1, 6, 10, 0)),
        Completion(2, datetime(2025, 1, 13, 10, 0)),
        Completion(2, datetime(2025, 1, 20, 10, 0)),
    ]
    assert longest_streak_overall([daily, weekly], completions) == 3
