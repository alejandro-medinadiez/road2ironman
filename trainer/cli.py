"""CLI entry point — argparse dispatch for init / chat / log / summary."""
from __future__ import annotations

import argparse
import sys

from . import data_layer


def cmd_init(args: argparse.Namespace) -> int:
    touched = data_layer.init_data()
    if not touched:
        print("data/ already initialized — nothing to do")
        return 0
    for name, action in touched.items():
        print(f"  {action}: data/{name}")
    print("\nNext: edit data/profile.json with your real stats, then run `python -m trainer chat`.")
    return 0


def cmd_chat(args: argparse.Namespace) -> int:
    from .agent import run_chat
    return run_chat()


def cmd_log(args: argparse.Namespace) -> int:
    from .commands import log_workout_cli
    return log_workout_cli(args)


def cmd_summary(args: argparse.Namespace) -> int:
    from .commands import summary_cli
    return summary_cli(args)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="trainer", description="road2ironman personal trainer agent")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="Scaffold data/ with empty profile, plan, memory, history")

    sub.add_parser("chat", help="Interactive coach REPL")

    log = sub.add_parser("log", help="Log a workout without opening chat")
    log.add_argument("--date", default="today")
    log.add_argument("--type", required=True, dest="type_", help="swim / bike / run / strength / brick / rest")
    log.add_argument("--duration", type=int, help="minutes")
    log.add_argument("--distance", type=float, help="km (or m for swim)")
    log.add_argument("--rpe", type=int, help="1-10")
    log.add_argument("--hr-avg", type=int, dest="hr_avg")
    log.add_argument("--notes", default="")

    summ = sub.add_parser("summary", help="Print recent training digest (no model call)")
    summ.add_argument("--days", type=int, default=7)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    handlers = {
        "init": cmd_init,
        "chat": cmd_chat,
        "log": cmd_log,
        "summary": cmd_summary,
    }
    return handlers[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
