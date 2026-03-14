# Habit Tracker (DLBDSOOFPP01)

A CLI-based habit tracker written in Python.

This project uses:
- **Object-oriented programming (OOP)** for the habit model and data handling
- **Pure analytics functions** for streak calculations
- **JSON persistence** for storing habits and completions locally

The application supports **daily and weekly habits**, stores **timestamps** for habit creation and completion, and includes **demo data** with **5 predefined habits and 4 weeks of tracking data**.

---

## Features

- Create habits
- Edit habits
- Delete habits
- Mark habits as completed
- Prevent duplicate completions in the same period
- Track current and longest streaks
- Show analytics summaries
- Filter habits by periodicity
- Store all data locally in JSON
- Run automated tests with pytest

---

## Project Structure

```text
habit-tracker/
├── data/
│   └── habits.json
├── docs/
│   └── screenshots/
├── src/
│   └── habits/
│       ├── __init__.py
│       ├── __main__.py
│       ├── analytics.py
│       ├── cli.py
│       ├── domain.py
│       ├── repository.py
│       └── service.py
├── tests/
│   ├── test_analytics.py
│   ├── test_repository.py
│   └── test_service.py
├── .gitignore
├── pytest.ini
├── README.md
└── requirements.txt