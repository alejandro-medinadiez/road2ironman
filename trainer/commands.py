"""Non-chat CLI subcommands: `log` and `summary`."""
from __future__ import annotations

import argparse
from datetime import date, timedelta

from rich.console import Console
from rich.table import Table

from . import data_layer

console = Console()


def log_workout_cli(args: argparse.Namespace) -> int:
    workout: dict = {"type": args.type_}
    if args.duration is not None:
        workout["duration_min"] = args.duration
    if args.distance is not None:
        workout["distance_km"] = args.distance
    if args.rpe is not None:
        workout["rpe"] = args.rpe
    if getattr(args, "hr_avg", None) is not None:
        workout["hr_avg"] = args.hr_avg
    if args.notes:
        workout["notes"] = args.notes

    saved = data_layer.log_workout(args.date, workout)
    console.print(f"[green]✓[/green] logged {saved.get('type')} for {saved['date']}")
    return 0


def summary_cli(args: argparse.Namespace) -> int:
    end = date.today()
    start = end - timedelta(days=args.days - 1)
    workouts = data_layer.list_workouts(start.isoformat(), end.isoformat())

    if not workouts:
        console.print(f"[yellow]no workouts logged in the last {args.days} days[/yellow]")
        return 0

    table = Table(title=f"Last {args.days} days")
    table.add_column("date", style="cyan")
    table.add_column("type")
    table.add_column("duration", justify="right")
    table.add_column("distance", justify="right")
    table.add_column("RPE", justify="right")
    table.add_column("notes", overflow="fold")

    total_min = 0
    by_type: dict[str, int] = {}
    for w in workouts:
        dur = w.get("duration_min")
        total_min += dur or 0
        t = w.get("type", "?")
        by_type[t] = by_type.get(t, 0) + (dur or 0)
        table.add_row(
            w.get("date", "?"),
            t,
            f"{dur}m" if dur else "—",
            f"{w.get('distance_km')}km" if w.get("distance_km") else "—",
            str(w.get("rpe")) if w.get("rpe") is not None else "—",
            w.get("notes", ""),
        )

    console.print(table)
    console.print(f"\n[bold]Total:[/bold] {total_min} min across {len(workouts)} sessions")
    if by_type:
        breakdown = "  ".join(f"[cyan]{k}[/cyan] {v}m" for k, v in sorted(by_type.items()))
        console.print(f"By type: {breakdown}")
    return 0
