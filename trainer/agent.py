"""Interactive coach loop. Builds messages, calls Ollama with tools, dispatches tool calls, persists everything."""
from __future__ import annotations

import json
import uuid

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from . import history, tools
from .config import Config
from .ollama_client import OllamaCoach
from .prompt_builder import VALID_MODES, build_system_prompt

console = Console()


HELP = (
    "Mode commands: /assess /program /nutrition /recovery /mindset /checkin /plateau /habits\n"
    "Other:        /help  /exit"
)


def _normalize_tool_calls(raw_calls) -> list[dict]:
    """Ollama returns tool_calls as model objects; coerce to plain dicts."""
    out = []
    for c in raw_calls or []:
        if isinstance(c, dict):
            fn = c.get("function") or {}
        else:
            fn = getattr(c, "function", None)
            fn = (fn.__dict__ if fn and not isinstance(fn, dict) else fn) or {}
        name = fn.get("name") if isinstance(fn, dict) else getattr(fn, "name", None)
        args = fn.get("arguments") if isinstance(fn, dict) else getattr(fn, "arguments", None)
        if isinstance(args, str):
            try:
                args = json.loads(args) if args else {}
            except json.JSONDecodeError:
                args = {}
        out.append({"name": name, "arguments": args or {}})
    return out


def _maybe_summarize(client: OllamaCoach, config: Config) -> None:
    if not history.needs_resummarize(config.history.summarize_threshold):
        return
    entries = history.read_all()
    raw = "\n".join(
        f"[{e.get('role')}] {e.get('content','')[:300]}"
        for e in entries
        if e.get("role") in {"user", "assistant"}
    )
    prompt = (
        "Summarize the conversation below into 6-10 dense bullet points capturing: "
        "athlete decisions, plan changes, injuries, milestones, agreed habits. Skip pleasantries.\n\n"
        + raw
    )
    summary = client.quick(prompt, system="You compress training-coach conversations into terse, factual notes.")
    history.save_summary(summary)


def run_chat() -> int:
    config = Config.load()
    client = OllamaCoach(config)
    session_id = uuid.uuid4().hex[:8]
    pending_mode: str | None = None

    console.print(Panel.fit(
        f"[bold]road2ironman coach[/bold] · model={config.model} · session={session_id}\n{HELP}",
        border_style="cyan",
    ))

    while True:
        try:
            user = console.input("[bold green]you›[/bold green] ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]bye.[/dim]")
            return 0
        if not user:
            continue

        # Slash commands
        if user.startswith("/"):
            cmd = user[1:].split()[0].lower()
            if cmd in {"exit", "quit"}:
                console.print("[dim]bye.[/dim]")
                return 0
            if cmd == "help":
                console.print(HELP)
                continue
            if cmd in VALID_MODES:
                pending_mode = cmd
                console.print(f"[cyan]→ mode: {cmd}[/cyan]")
                rest = user[len(cmd) + 1:].strip()
                if not rest:
                    console.print("[dim]Send your next message and the coach will answer in this mode.[/dim]")
                    continue
                user = rest
            else:
                console.print(f"[red]unknown command: /{cmd}[/red]\n{HELP}")
                continue

        history.append({"role": "user", "content": user, "session_id": session_id, "mode": pending_mode})

        # Build messages
        system_prompt = build_system_prompt(config, mode=pending_mode)
        summary = history.latest_summary()
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(history.build_window(config.history.raw_turns, summary))

        # Tool-call loop: keep going until model returns no tool calls
        for _ in range(8):
            resp = client.chat(messages, tools=tools.TOOLS)
            msg = resp["message"] if isinstance(resp, dict) else resp.message
            content = msg.get("content", "") if isinstance(msg, dict) else getattr(msg, "content", "")
            raw_calls = msg.get("tool_calls") if isinstance(msg, dict) else getattr(msg, "tool_calls", None)
            calls = _normalize_tool_calls(raw_calls)

            if not calls:
                if content:
                    console.print(Panel(Markdown(content), border_style="magenta", title="coach"))
                history.append({"role": "assistant", "content": content, "session_id": session_id})
                messages.append({"role": "assistant", "content": content})
                break

            # Persist + replay the assistant tool-call turn
            assistant_turn = {
                "role": "assistant",
                "content": content or "",
                "tool_calls": [
                    {"function": {"name": c["name"], "arguments": c["arguments"]}}
                    for c in calls
                ],
            }
            messages.append(assistant_turn)
            history.append({**assistant_turn, "session_id": session_id})

            for c in calls:
                result = tools.dispatch(c["name"], c["arguments"])
                console.print(f"[dim]· tool {c['name']}({json.dumps(c['arguments'])[:80]}) → {result[:120]}[/dim]")
                tool_msg = {"role": "tool", "content": result, "name": c["name"]}
                messages.append(tool_msg)
                history.append({**tool_msg, "tool_name": c["name"], "session_id": session_id})
        else:
            console.print("[red]tool-call loop exceeded 8 iterations — bailing out[/red]")

        pending_mode = None
        _maybe_summarize(client, config)

    return 0
