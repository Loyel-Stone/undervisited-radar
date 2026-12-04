# Undervisited Radar

Ranks under-visited Roblox games by breakout potential — predicts which sub-25K-visit games are most likely to pass 100K visits within a month.

Entry for the make.fun bounty **"Undervisited Radar: Rank the Next Roblox Breakout"**.

## How it works

`main.py` is a single-file, standard-library-only, fully offline and deterministic program. For each test case it reads `/input/<id>.in` and writes `/output/<id>.out` containing `{"ranked": [...]}` with at most 10 game ids, all with visits < 25,000.

Method:

1. **Platform drift gate** — the median second-half/first-half daily-visits ratio of established games (≥25K visits) measures whether the snapshot week can produce breakouts at all. Below 0.90 the week is a no-breakout week and the program outputs an empty list, the only answer that scores in such a week.
2. **Candidate scoring** — each eligible game is scored by feasibility (its recent daily level, grown at its damped whole-window log trend over 30 days, divided by the visits it still needs to reach 100,000), weighted by sustained growth (recent level vs earliest non-zero level, so one-day spikes count for little) and by staying power (favorites share and average session length).
3. **List length by week type** — quiet weeks get 6 picks, normal weeks 8, viral weeks 10, following the drift.

## License

MIT — see `LICENSE`.
