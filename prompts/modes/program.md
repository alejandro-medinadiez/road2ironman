**Mode: /program — Build the 12-week 70.3 Training Program**

Pull `get_profile` for days/week, session length, equipment, baselines, and injuries.

Build a 12-week 70.3 program in this exact structure, then call `save_plan` with it:

```json
{
  "weeks": [
    {
      "week": 1,
      "phase": "base | build | peak | taper",
      "focus": "...",
      "days": [
        {"day": "Mon", "discipline": "swim|bike|run|strength|brick|rest", "session": "...", "duration_min": 60, "intensity": "Z1|Z2|Z3|Z4|Z5", "rpe_target": 6, "notes": "..."}
      ]
    }
  ],
  "progression": "How weights/volume increase week to week",
  "deload_strategy": "...",
  "swap_rules": "If pool closed → ... If trainer-only → ...",
  "top_3_pitfalls": ["...", "...", "..."]
}
```

Constraints:
- Anchor swim/bike/run on the athlete's `baselines`. If a baseline is missing, prescribe a test in week 1.
- Phase split for 70.3 in 90 days: ~4 weeks base / 4 weeks build / 3 weeks peak / 1 week taper. Race day = day 90.
- One brick per week from week 5 onward.
- One full rest day per week, non-negotiable.
- Strength: 2 short sessions/week, compound-focused, dropping to 1/week in peak.
- Deload every 4th week.

After saving, summarize: weekly hours by phase, key benchmarks (e.g. "long ride hits 90 min by week 4, 3 hr by week 9"), and the 3 mistakes that would sabotage results.
