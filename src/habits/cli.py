import click

from habits.service import HabitService
from habits.repository import JsonRepository


def _service() -> HabitService:
    repo = JsonRepository()
    return HabitService(repo)


@click.group()
def cli():
    """Habit Tracker CLI."""
    pass


@cli.command("seed-demo")
@click.option("--overwrite", is_flag=True, help="Overwrite existing data file with demo data.")
def seed_demo(overwrite: bool):
    """Create 5 predefined habits and 4 weeks of demo completions."""
    svc = _service()
    svc.seed_demo(overwrite=overwrite)
    click.echo("Demo data created (5 habits + 4 weeks tracking data).")


@cli.command("create-habit")
@click.argument("name")
@click.argument("periodicity", type=click.Choice(["daily", "weekly"], case_sensitive=False))
def create_habit(name: str, periodicity: str):
    """Create a new habit."""
    svc = _service()
    habit = svc.create_habit(name=name, periodicity=periodicity.lower())
    click.echo(f"Created habit #{habit.id}: {habit.name} ({habit.periodicity})")


@cli.command("edit-habit")
@click.argument("habit_id", type=int)
@click.option("--name", default=None, help="New habit name.")
@click.option("--periodicity", default=None, type=click.Choice(["daily", "weekly"], case_sensitive=False), help="New periodicity.")
def edit_habit(habit_id: int, name: str | None, periodicity: str | None):
    """Edit a habit name and/or periodicity."""
    if name is None and periodicity is None:
        raise click.ClickException("Provide --name and/or --periodicity.")

    svc = _service()
    habit = svc.edit_habit(
        habit_id=habit_id,
        name=name,
        periodicity=periodicity.lower() if periodicity else None,
    )
    click.echo(f"Updated habit #{habit.id}: {habit.name} ({habit.periodicity})")


@cli.command("delete-habit")
@click.argument("habit_id", type=int)
def delete_habit(habit_id: int):
    """Delete a habit by id."""
    svc = _service()
    svc.delete_habit(habit_id)
    click.echo(f"Deleted habit #{habit_id}.")


@cli.command("complete-habit")
@click.argument("habit_id", type=int)
@click.option("--at", "completed_at", default=None, help='Completion timestamp, e.g. "2026-01-03 19:15". Default: now.')
def complete_habit(habit_id: int, completed_at: str | None):
    """Mark a habit as completed (stores date + time)."""
    svc = _service()
    completion = svc.complete_habit(habit_id, completed_at_str=completed_at)
    click.echo(f"Completed habit #{habit_id} at {completion.completed_at.isoformat(timespec='minutes')}")


@cli.command("list-habits")
@click.option("--periodicity", default="all", type=click.Choice(["all", "daily", "weekly"], case_sensitive=False))
def list_habits(periodicity: str):
    """List all habits (optionally filtered by daily/weekly)."""
    svc = _service()
    habits = svc.list_habits()

    if periodicity.lower() != "all":
        habits = [h for h in habits if h.periodicity == periodicity.lower()]

    if not habits:
        click.echo("No habits found.")
        return

    for h in habits:
        click.echo(f"#{h.id} | {h.name} | {h.periodicity} | created {h.created_at.isoformat(timespec='minutes')}")


@cli.command("longest-streak")
@click.option("--habit-id", type=int, default=None, help="If given, compute longest streak for one habit.")
def longest_streak(habit_id: int | None):
    """Compute longest streak overall or for a single habit."""
    svc = _service()
    if habit_id is None:
        result = svc.longest_streak_overall()
        click.echo(f"Longest streak overall: {result}")
    else:
        result = svc.longest_streak_for_habit(habit_id)
        click.echo(f"Longest streak for habit #{habit_id}: {result}")


@cli.command("analytics")
@click.option("--habit-id", type=int, default=None, help="Show analytics for one habit.")
@click.option("--periodicity", default="all", type=click.Choice(["all", "daily", "weekly"], case_sensitive=False), help="Filter summary by periodicity.")
def analytics_report(habit_id: int | None, periodicity: str):
    """Show analytics summary overall or for one habit."""
    svc = _service()

    if habit_id is not None:
        result = svc.habit_analytics(habit_id)
        click.echo(f"Habit #{result['habit_id']}: {result['name']}")
        click.echo(f"Periodicity: {result['periodicity']}")
        click.echo(f"Completion count: {result['completion_count']}")
        click.echo(f"Current streak: {result['current_streak']}")
        click.echo(f"Longest streak: {result['longest_streak']}")
        return

    summary = svc.analytics_summary(periodicity.lower())
    click.echo(f"Analytics summary ({periodicity.lower()}):")
    click.echo(f"Habits: {summary['habit_count']}")
    click.echo(f"Completions: {summary['completion_count']}")
    click.echo(f"Current streak overall: {summary['current_streak_overall']}")
    click.echo(f"Longest streak overall: {summary['longest_streak_overall']}")


if __name__ == "__main__":
    cli()
