# Undervisited Radar: rank the Roblox games under 25,000 visits most likely to
# pass 100,000 visits within 30 days of the snapshot.
#
# Reads one snapshot JSON ({"snapshot_date": ..., "games": [...]}) and answers
# {"ranked": [ids]} with at most 10 ids, likeliest first. Runs under the
# program/v1 harness: for each case it reads /input/<id>.in and writes
# /output/<id>.out (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override the
# mounts); with no input files present it reads stdin and writes stdout.
# Offline, deterministic, standard library only.
#
# Method, calibrated on the kit's 12 public practice snapshots (whose outcomes
# are published): the simulation's week kind shows in the platform drift, the
# median week-on-week growth of established games (>= 25,000 visits). A week
# drifting under 0.90 is a week where nothing breaks out, answered with an
# empty list. Otherwise each eligible game is scored by sustained growth
# (recent level vs its first nonzero days, and the log trend over the whole
# window), staying power (favorites share and session length) and recent
# level, and the list length follows the week kind: quiet 6, normal 8,
# viral 10.
import json
import math
import os
import sys


def drift_of(games):
    ds = []
    for g in games:
        if g["visits"] >= 25000:
            d = g["daily_visits"]
            n = len(d)
            a = sum(d[-7:]) / 7.0
            b = sum(d[:n - 7]) / max(1, n - 7) if n > 7 else a
            ds.append(a / max(b, 5.0))
    if not ds:
        return 1.0
    ds.sort()
    return ds[len(ds) // 2]


def game_score(g):
    d = g["daily_visits"]
    n = len(d)
    nz = [v for v in d if v > 0]
    r3 = sum(d[-3:]) / 3.0
    f3 = sum(nz[:3]) / max(1, min(3, len(nz))) if nz else 0.0
    mult = r3 / max(f3, 20.0)
    xs = list(range(n))
    ys = [math.log1p(v) for v in d]
    mx = sum(xs) / n
    my = sum(ys) / n
    den = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den if den else 0.0
    fav = g["favorites"] / max(g["visits"], 1)
    return (
        math.log(max(mult, 0.05))
        + 3.0 * slope
        + 0.5 * math.log(g["avg_session_min"] + 2.0)
        + 1.5 * fav
        + 0.3 * math.log1p(r3)
    )


def rank(snapshot):
    games = snapshot["games"]
    drift = drift_of(games)
    if drift < 0.90:
        return []
    k = 6 if drift < 0.985 else (8 if drift < 1.10 else 10)
    scored = [
        (game_score(g), g["id"]) for g in games if g["visits"] < 25000
    ]
    scored.sort(key=lambda t: (-t[0], t[1]))
    return [gid for _, gid in scored[:k]]


def answer(snapshot):
    return json.dumps({"ranked": rank(snapshot)})


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    cases = []
    if os.path.isdir(in_dir):
        cases = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if cases:
        os.makedirs(out_dir, exist_ok=True)
        for name in cases:
            with open(os.path.join(in_dir, name), encoding="utf-8") as fh:
                snapshot = json.load(fh)
            out_path = os.path.join(out_dir, name[: -len(".in")] + ".out")
            with open(out_path, "w", encoding="utf-8") as fh:
                fh.write(answer(snapshot) + "\n")
    else:
        snapshot = json.load(sys.stdin)
        sys.stdout.write(answer(snapshot) + "\n")


if __name__ == "__main__":
    main()
