# road2ironman

Local-first personal trainer agent for an Ironman 70.3 in 90 days.
Powered by Ollama + `qwen3.5:9b-q4_K_M`.

## Quick start

```bash
# 1. dependencies (managed by uv)
uv sync

# 2. make sure ollama is running and the model is pulled
ollama serve &        # in another terminal
ollama pull qwen3.5:9b-q4_K_M

# 3. scaffold the data folder (profile, plan, memory, history)
uv run trainer init

# 4. fill in data/profile.json with your real stats, then start coaching
uv run trainer chat
```

## CLI

| Command | What it does |
| --- | --- |
| `uv run trainer init` | Scaffolds `data/` (idempotent). |
| `uv run trainer chat` | Interactive REPL with the coach. |
| `uv run trainer log --date today --type run --duration 45 --rpe 7 --notes "..."` | One-shot workout entry without opening chat. |
| `uv run trainer summary --days 7` | Prints recent training digest (no model call). |

### In-chat mode commands

Inside `chat`, switch coaching modes by typing one of:

`/assess` `/program` `/nutrition` `/recovery` `/mindset` `/checkin` `/plateau` `/habits`

`/exit` quits.

## Layout

- `config/model.yaml` — model, host, sampling, history caps, goal dates.
- `prompts/system.md` — the coach persona.
- `prompts/modes/*.md` — one file per mode (mapped from `prompts.md`).
- `data/profile.json` — your stats. Edit by hand or let the coach update it.
- `data/plan.json` — the 12-week program (built by `/program`).
- `data/workouts/YYYY-MM-DD.json` — one file per training day.
- `data/history.jsonl` — every chat turn, append-only.
- `data/memory.json` — long-term facts the coach has chosen to remember.

## How it works

- The coach persona (`prompts/system.md`) is augmented every turn with a live snapshot of `data/profile.json`, the last 7 days of workouts, today's date, and a "Day X of 90" counter.
- Slash commands like `/assess` swap in a mode prompt from `prompts/modes/<mode>.md` for the next turn only.
- The model uses native Ollama tool calling against 9 tools defined in `trainer/tools.py`: `get_profile`, `update_profile`, `get_plan`, `save_plan`, `log_workout`, `get_workout`, `list_workouts`, `remember`, `recall`.
- Every chat turn (user, assistant, tool call, tool result) is appended to `data/history.jsonl`. After ~40 raw turns, the runtime asks the model itself to summarize older history into bullets so context stays bounded.

## Versioning your training

Your training history lives in `data/`. It's tracked in git on purpose.
Commit checkpoints with:

```bash
git add data/ && git commit -m "log: $(date +%F)"
```
