#!/usr/bin/env python3
"""H-F2F: do matches with a clear favourite have fewer fouls? Ekstraklasa.

Follows docs/hypotheses/H-F2F.md, committed before this script was run. POL.csv is the free file of
football-data.co.uk. The archive of fouls and the engine database are not part of this repository.

  python3 measure/hf2f_fouls.py --odds POL.csv --archive ARCHIVE.csv --db ekstraklasa_master.db
"""
import argparse
import collections
import csv
import datetime as dt
import itertools
import pathlib
import random
import sqlite3
import statistics as st
import sys

import hf2_unbalanced as hf2

FIT_SEASONS = ("2023/2024", "2024/2025", "2025/2026")
AUTUMN = "2026/2027"
WEIGHT_SEASON, K_REFEREE, MIN_PLAYED = 50, 5, 5
DRAWS, SEED = 10_000, 20261222
MIN_EFFECT, MIN_GAIN, MIN_SEASONS = 1.25, 0.05, 2


def club(name):
    p = hf2.plain(name)
    for c in ("ruch", "warta", "lks lodz", "lks"):
        if p.startswith(c):
            return c.split()[0]
    return hf2.club(name)


def load_odds(path):
    odds = {}
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["Season"] not in FIT_SEASONS + (AUTUMN,):
                continue
            h, d, a = (1 / float(row["AvgC" + x]) for x in "HDA")
            key = row["Season"], club(row["Home"]), club(row["Away"])
            if key in odds:
                sys.exit(f"two matches for {key}")
            odds[key] = dt.datetime.strptime(row["Date"], "%d/%m/%Y").date(), abs(h - a) / (h + d + a)
    return odds


def load(a, missing):
    rows = []
    with open(a.archive, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            y = int(r["Season"].split()[-1][:2])
            season = f"20{y}/20{y + 1}"
            if season in FIT_SEASONS:
                rows.append((season, r["HomeTeam"], r["AwayTeam"], r["Referee"], r["HF"], r["AF"]))
    db = sqlite3.connect(f"file:{pathlib.Path(a.db).resolve()}?mode=ro", uri=True)
    autumn = {}
    for h, w, ref, hf, af in db.execute(
            "SELECT m.home, m.away, m.referee_norm, s.fouls_home, s.fouls_away FROM matches m "
            "JOIN match_stats s USING (match_uid) WHERE CAST(m.round AS INTEGER) <= 18"):
        autumn[club(h), club(w)] = (AUTUMN, h, w, ref, hf, af)
    for h, w, ref, hf, af in db.execute("SELECT home, away, referee, fouls_home, fouls_away FROM apif_mecz"):
        autumn.setdefault((club(h), club(w)), (AUTUMN, h, w, ref, hf, af))  # rounds not yet in the engine tables
    rows += autumn.values()

    odds, out = load_odds(a.odds), []
    for season, h, w, ref, hf, af in rows:
        found = odds.get((season, club(h), club(w)))
        if found is None or hf in (None, "") or af in (None, ""):
            missing.append(f"{season} {h} - {w}: " + ("no odds" if found is None else "no fouls"))
            continue
        hf, af = float(hf), float(af)
        out.append(dict(season=season, date=found[0], edge=found[1], home=club(h), away=club(w),
                        referee=hf2.plain(ref or ""), hf=hf, af=af, fouls=hf + af))
    return out


def add_forecasts(matches):
    """'level' = league level, 'model' = the engine's formula, both from earlier days only."""
    prior = None
    for season in sorted({m["season"] for m in matches}):
        games = sorted((m for m in matches if m["season"] == season), key=lambda m: m["date"])
        average = st.mean(m["fouls"] for m in games)
        prior = average if prior is None else prior
        seen, team, referee = [], collections.defaultdict(list), collections.defaultdict(list)
        for _, day in itertools.groupby(games, key=lambda m: m["date"]):
            day = list(day)
            for m in day:
                m["level"] = (sum(seen) + WEIGHT_SEASON * prior) / (len(seen) + WEIGHT_SEASON)
                h, w, r = team[m["home"]], team[m["away"]], referee[m["referee"]] if m["referee"] else []
                m["model"] = None
                if min(len(h), len(w)) >= MIN_PLAYED:
                    effect = (st.mean(r) - st.mean(seen)) * len(r) / (len(r) + K_REFEREE) if r else 0.0
                    m["model"] = st.mean(h) + st.mean(w) + effect
            for m in day:
                seen.append(m["fouls"])
                team[m["home"]].append(m["hf"])
                team[m["away"]].append(m["af"])
                if m["referee"]:
                    referee[m["referee"]].append(m["fouls"])
        prior = average


def interval(even, favourite):
    days = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
    for i, group in ((0, favourite), (2, even)):
        for m in group:
            days[m["date"]][i] += m["fouls"] - m["level"]
            days[m["date"]][i + 1] += 1
    days = [days[d] for d in sorted(days)]
    rng = random.Random(SEED)
    out = []
    for _ in range(DRAWS):
        a, n, b, k = (sum(c) for c in zip(*rng.choices(days, k=len(days))))
        out.append(a / n - b / k)
    out.sort()
    return out[int(0.025 * DRAWS)], out[int(0.975 * DRAWS) - 1]


def line(matches):
    """Least squares of the model error on I: slope and mean I."""
    centre = st.mean(m["edge"] for m in matches)
    middle = st.mean(m["fouls"] - m["model"] for m in matches)
    return (sum((m["edge"] - centre) * (m["fouls"] - m["model"] - middle) for m in matches)
            / sum((m["edge"] - centre) ** 2 for m in matches)), centre


def main():
    ap = argparse.ArgumentParser(description="H-F2F: favourite and fouls")
    for x in ("--odds", "--archive", "--db"):
        ap.add_argument(x, required=True)
    a = ap.parse_args()
    missing = []
    matches = load(a, missing)
    add_forecasts(matches)

    deviation = lambda ms: st.mean(m["fouls"] - m["level"] for m in ms)
    even, favourite = [], []
    print("a. season     matches  even    favourite  effect   (deviation from the league level)")
    for season in FIT_SEASONS:
        games = sorted((m for m in matches if m["season"] == season), key=lambda m: (m["edge"], m["date"], m["home"]))
        third = len(games) // 3
        e, f = games[:third], games[-third:]
        even += e
        favourite += f
        print(f"   {season}  {len(games):5d}  {deviation(e):+6.3f}     {deviation(f):+6.3f}  {deviation(f) - deviation(e):+6.3f}")
    effect = deviation(favourite) - deviation(even)
    lo, hi = interval(even, favourite)
    print(f"   fouls per match: even {st.mean(m['fouls'] for m in even):.2f}, "
          f"favourite {st.mean(m['fouls'] for m in favourite):.2f}, {len(even)} matches in each group")
    print(f"   effect {effect:+.3f}, 95% interval [{lo:+.3f}, {hi:+.3f}]")

    ready = [m for m in matches if m["model"] is not None]
    print("\nb. season     matches  MAE level  MAE model  with I    gain    slope")
    gains, positive = [], 0
    for season in FIT_SEASONS[1:] + (AUTUMN,):
        slope, centre = line([m for m in ready if m["season"] < season])
        games = [m for m in ready if m["season"] == season]
        base = [abs(m["fouls"] - m["model"]) for m in games]
        new = [abs(m["fouls"] - m["model"] - slope * (m["edge"] - centre)) for m in games]
        g = [x - y for x, y in zip(base, new)]
        gains += g
        positive += st.mean(g) > 0
        level = st.mean(abs(m["fouls"] - m["level"]) for m in games)
        print(f"   {season}  {len(games):5d}     {level:6.3f}     {st.mean(base):6.3f}  {st.mean(new):6.3f}  {st.mean(g):+6.3f}  {slope:+6.2f}")
    gain = st.mean(gains)
    error = st.stdev(gains) / len(gains) ** 0.5
    print(f"   all          {len(gains):5d}  gain {gain:+.4f}, standard error {error:.4f}")
    slope, centre = line(ready)
    print(f"\nc. for Rounds 19 to 22: slope {slope:.4f}, mean I {centre:.4f} (from {len(ready)} matches)")

    ok_a = effect <= -MIN_EFFECT and hi < 0
    ok_b = gain >= MIN_GAIN and positive >= MIN_SEASONS
    print(f"\nH-F2Fa: {'passed' if ok_a else 'not passed'}\nH-F2Fb: {'passed' if ok_b else 'not passed'} ({positive} of 3 seasons)")
    if ok_a:
        verdict = "PROMISING, waits for point c" if ok_b else "the effect exists but does not help my model"
    else:
        verdict = "NOT ENOUGH DATA" if lo <= -MIN_EFFECT else "REFUTED"
    print(f"VERDICT: {verdict}\n\nleft out: {len(missing)}")
    for m in missing:
        print("  " + m)


if __name__ == "__main__":
    main()
