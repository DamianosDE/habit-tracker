from pathlib import Path

import pytest

from habits.repository import JsonRepository
from habits.service import HabitService


def test_create_habit_persists(tmp_path: Path):
    repo = JsonRepository(tmp_path / "habits.json")
    svc = HabitService(repo)

    habit = svc.create_habit("Test Daily", "daily")
    habits = svc.list_habits()

    assert habit.id == 1
    assert len(habits) == 1
    assert habits[0].name == "Test Daily"
    assert habits[0].periodicity == "daily"


def test_edit_habit_updates_name_and_periodicity(tmp_path: Path):
    repo = JsonRepository(tmp_path / "habits.json")
    svc = HabitService(repo)

    habit = svc.create_habit("Read", "daily")
    updated = svc.edit_habit(habit.id, name="Read Book", periodicity="weekly")

    assert updated.name == "Read Book"
    assert updated.periodicity == "weekly"


def test_delete_habit_removes_habit_and_completions(tmp_path: Path):
    repo = JsonRepository(tmp_path / "habits.json")
    svc = HabitService(repo)

    habit = svc.create_habit("Test Daily", "daily")
    svc.complete_habit(habit.id, "2025-01-01 10:00")
    svc.delete_habit(habit.id)

    data = repo.load()
    assert data.habits == []
    assert data.completions == []


def test_cannot_complete_missing_habit(tmp_path: Path):
    repo = JsonRepository(tmp_path / "habits.json")
    svc = HabitService(repo)

    with pytest.raises(ValueError):
        svc.complete_habit(999, "2025-01-01 10:00")


def test_cannot_complete_daily_habit_twice_same_day(tmp_path: Path):
    repo = JsonRepository(tmp_path / "habits.json")
    svc = HabitService(repo)

    h = svc.create_habit("Test Daily", "daily")
    svc.complete_habit(h.id, "2025-01-01 10:00")

    with pytest.raises(ValueError):
        svc.complete_habit(h.id, "2025-01-01 18:00")


def test_cannot_complete_weekly_habit_twice_same_week(tmp_path: Path):
    repo = JsonRepository(tmp_path / "habits.json")
    svc = HabitService(repo)

    h = svc.create_habit("Test Weekly", "weekly")
    svc.complete_habit(h.id, "2025-01-06 10:00")

    with pytest.raises(ValueError):
        svc.complete_habit(h.id, "2025-01-08 12:00")


def test_habit_analytics_returns_expected_values(tmp_path: Path):
    repo = JsonRepository(tmp_path / "habits.json")
    svc = HabitService(repo)

    h = svc.create_habit("Test Daily", "daily")
    svc.complete_habit(h.id, "2025-01-01 10:00")
    svc.complete_habit(h.id, "2025-01-02 10:00")
    svc.complete_habit(h.id, "2025-01-03 10:00")
    svc.complete_habit(h.id, "2025-01-05 10:00")

    result = svc.habit_analytics(h.id)

    assert result["completion_count"] == 4
    assert result["current_streak"] == 1
    assert result["longest_streak"] == 3


def test_seed_demo_creates_five_habits_and_demo_data(tmp_path: Path):
    repo = JsonRepository(tmp_path / "habits.json")
    svc = HabitService(repo)

    svc.seed_demo(overwrite=True)
    data = repo.load()

    assert len(data.habits) == 5
    assert len(data.completions) == 62
    assert data.next_habit_id == 6
