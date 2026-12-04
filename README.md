# Undervisited Radar

Ranks under-visited Roblox games by breakout potential — predicts which sub-25K-visit games are most likely to pass 100K visits within a month.

Entry for the make.fun bounty **"Undervisited Radar: Rank the Next Roblox Breakout"**.

## How it works

`main.py` is a single-file, standard-library-only, fully offline and deterministic program. For each test case it reads `/input/<id>.in` and writes `/output/<id>.out` containing `{"ranked": [...]}` with at most 10 game ids, all with visits < 25,000.

Method:

1. **Platform drift gate** — the median weekly growth of large games (≥25K visits) measures whether the snapshot week is a breakout-capable week at all. If drift is too low, the week is a no-breakout week and the program outputs an empty list.
2. **Candidate scoring** — otherwise, eligible games are scored by sustained growth (recent 3-day level vs earliest non-zero level, plus whole-window log trend) weighted by retention quality (favourites ratio and average session length).
3. **List length by week type** — quiet weeks get a shorter list, viral weeks a longer one, matching the DCG-style scoring.

## License

MIT — see `LICENSE`.
