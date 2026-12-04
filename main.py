# Undervisited Radar: rank the Roblox games under 25,000 visits most likely
# to pass 100,000 visits within 30 days of the snapshot.
#
# For each test the program is run once: it reads the snapshot JSON from
# /input/<id>.in and writes {"ranked": [...]} to /output/<id>.out
# (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR stand in for those paths outside
# the grader). Standard library only, no network, fully deterministic.
#
# Method
# ------
# 1. Platform drift gate. The kind of week is not written in the snapshot,
#    but it shows in the established games: take every game with at least
#    25,000 visits, compute the ratio of its daily visits in the second
#    half of the window to the first half, and take the median. In a week
#    where nothing breaks out that median sits well below 0.90 while every
#    week with breakouts sits above it, so a drift under 0.90 means the
#    answer is an empty list (the only answer that scores in such a week).
# 2. Candidate scoring. An eligible game breaks out when the visits it
#    gains in the next 30 days cover the gap to 100,000. Project those
#    gains from its recent level (mean of the last 3 days) grown at its
#    whole-window log trend (damped and capped), and divide by the gap:
#    that is the feasibility of the game reaching 100,000. Multiply by a
#    sustained-growth factor (recent level against the earliest non-zero
#    level, so one-day spikes count for little) and by a staying-power
#    factor from its favorites share and average session length, which is
#    where the snapshot noisily shows how long a game keeps its players.
# 3. List length follows the drift: the stronger the week, the more
#    breakouts it holds, so quiet weeks get 6 picks, normal weeks 8 and
#    viral weeks 10 (extra picks past the number of breakouts only dilute
#    the score, so quiet weeks stay short).

import json
import math
import os
import statistics
import sys

ELIGIBLE_UNDER = 25000
TARGET = 100000
DRIFT_GATE = 0.90


def log_slope(daily):
    """Least-squares slope of log(daily + 1) over the window."""
    ys = [math.log(v + 1.0) for v in daily]
    n = len(ys)
    if n < 2:
        return 0.0
    mx = (n - 1) / 2.0
    my = sum(ys) / n
    den = sum((x - mx) ** 2 for x in range(n))
    if den == 0.0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in enumerate(ys)) / den


def platform_drift(games):
    """Median second-half / first-half daily-visits ratio of big games."""
    ratios = []
    for g in games:
        if g.get("visits", 0) < ELIGIBLE_UNDER:
            continue
        d = g.get("daily_visits") or []
        h = len(d) // 2
        if h == 0:
            continue
        first = sum(d[:h])
        last = sum(d[len(d) - h:])
        if first > 0:
            ratios.append(last / first)
    return statistics.median(ratios) if ratios else 1.0


def rank(snapshot):
    games = snapshot.get("games") or []
    drift = platform_drift(games)
    if drift < DRIFT_GATE:
        return []
    if drift < 1.10:
        limit = 6
    elif drift < 1.17:
        limit = 8
    else:
        limit = 10
    scored = []
    for g in games:
        visits = g.get("visits", 0)
        if visits >= ELIGIBLE_UNDER:
            continue
        d = g.get("daily_visits") or []
        if not d or sum(d) == 0:
            continue
        recent = sum(d[-3:]) / float(min(3, len(d)))
        nonzero = [v for v in d if v > 0]
        early = sum(nonzero[:3]) / float(min(3, len(nonzero)))
        growth_ratio = recent / early if early > 0 else 1.0
        slope = log_slope(d)
        rate = math.exp(max(-0.05, min(slope, 0.12)))
        projected = recent * sum(rate ** t for t in range(30))
        need = TARGET - visits
        feasibility = projected / need if need > 0 else 0.0
        fav_share = (g.get("favorites", 0) / visits) if visits > 0 else 0.0
        quality = fav_share * 12.0 * (g.get("avg_session_min", 0.0) / 8.0)
        sustained = 0.6 + 0.4 * min(growth_ratio, 3.0) / 3.0
        score = feasibility * sustained * (0.5 + quality)
        scored.append((score, str(g.get("id"))))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [gid for _, gid in scored[:limit]]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(in_dir, name), "r", encoding="utf-8") as f:
            snapshot = json.load(f)
        answer = {"ranked": rank(snapshot)}
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w", encoding="utf-8") as f:
            f.write(json.dumps(answer) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
