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

## Versioning your training

Your training history lives in `data/`. It's tracked in git on purpose.
Commit checkpoints with:

```bash
git add data/ && git commit -m "log: $(date +%F)"
```
