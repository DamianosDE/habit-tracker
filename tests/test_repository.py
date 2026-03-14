from datetime import datetime
from pathlib import Path

from habits.domain import Habit, Completion
from habits.repository import JsonRepository, HabitData


def test_load_returns_empty_database_when_file_is_missing(tmp_path: Path):
    repo = JsonRepository(tmp_path / "habits.json")
    data = repo.load()

    assert data.habits == []
    assert data.completions == []
    assert data.next_habit_id == 1


def test_save_and_load_round_trip(tmp_path: Path):
    repo = JsonRepository(tmp_path / "habits.json")

    habit = Habit(
        id=1,
        name="Drink Water",
        periodicity="daily",
        created_at=datetime(2025, 1, 1, 9, 0),
    )
    completion = Completion(
        habit_id=1,
        completed_at=datetime(2025, 1, 1, 18, 30),
    )

    original = HabitData(
        habits=[habit],
        completions=[completion],
        next_habit_id=2,
    )

    repo.save(original)
    loaded = repo.load()

    assert len(loaded.habits) == 1
    assert len(loaded.completions) == 1
    assert loaded.next_habit_id == 2
    assert loaded.habits[0].name == "Drink Water"
    assert loaded.completions[0].habit_id == 1
