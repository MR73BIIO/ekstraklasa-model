#!/usr/bin/env python3
"""H-F2: do unbalanced matches have fewer cards? Ekstraklasa.

Follows docs/hypotheses/H-F2.md (thresholds of 4 November 2026, addendum of 22 December 2026).
POL.csv is the free file of football-data.co.uk. The engine database is not part of this repository.

  python3 measure/hf2_unbalanced.py --odds POL.csv --db ekstraklasa_master.db
"""
import argparse
import collections
import csv
import datetime as dt
import pathlib
import random
import sqlite3
import statistics as st
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
DRAWS, SEED = 10_000, 20261222
# a word that identifies the club in every source; checked in this order
CLUBS = ("wieczysta", "wisla plock", "wisla", "termalica", "cracovia", "katowice", "gornik", "jagiellonia", "lechia",
         "lech", "legia", "korona", "arka", "motor", "piast", "pogon", "puszcza", "radomiak", "rakow", "stal mielec",
         "widzew", "zaglebie", "slask")


def plain(text):
    text = unicodedata.normalize("NFKD", text.replace("ł", "l").replace("Ł", "L"))
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).lower().split())


def club(name):
    p = plain(name)
    for c in CLUBS:
        if c in p:
            return c
    sys.exit(f"unknown club: {name}")


def load_odds(path):
    odds = {}
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["Season"][:4] not in ("2024", "2025", "2026"):
                continue
            h, d, a = (1 / float(row["AvgC" + x]) for x in "HDA")
            key = row["Season"], club(row["Home"]), club(row["Away"])
            odds[key] = dt.datetime.strptime(row["Date"], "%d/%m/%Y").date(), abs(h - a) / (h + d + a)
    return odds


def join(season, date, home, away, cards, estimate, odds, missing, **extra):
    """A home and an away club meet once per season. The date may differ by one day between sources."""
    found = odds.get((season, club(home), club(away)))
    if found is None or abs((found[0] - date).days) > 1:
        missing.append(f"not joined: {date} {home} - {away}" + (f", odds file says {found[0]}" if found else ""))
        return None
    return dict(date=found[0], home=home, away=away, cards=cards, estimate=estimate, edge=found[1],
                residual=cards - estimate, **extra)


def load_fit(path, odds, missing):
    out = []
    with open(path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["Season"] in ("2024/2025", "2025/2026"):
                out.append(join(r["Season"], dt.date.fromisoformat(r["Date"]), r["Home"], r["Away"],
                                float(r["TGT"]), float(r["mu_ref"]), odds, missing))
    return [m for m in out if m]


def load_season(path, odds, missing):
    db = sqlite3.connect(f"file:{pathlib.Path(path).resolve()}?mode=ro", uri=True)
    estimates = dict(db.execute("SELECT referee_norm, lambda FROM referee_lambda"))
    rows = [(int(r), *rest) for r, *rest in db.execute(
        "SELECT round, substr(date, 1, 10), home, away, cards_total, ref_lambda FROM match_facts "
        "WHERE CAST(round AS INTEGER) <= 17")]
    if not any(r[0] == 17 for r in rows):  # Round 17 straight from the collected API data
        rows += [(17, d, h, a, c, estimates.get(plain(ref or ""))) for d, h, a, c, ref in db.execute(
            "SELECT match_date, home, away, cards_total, referee FROM apif_mecz WHERE round = 'Regular Season - 17'")]
    out = []
    for rnd, date, home, away, cards, estimate in rows:
        if rnd == 4 and date >= "2026-12":
            continue
        if cards is None or estimate is None:
            missing.append(f"no referee estimate: Round {rnd} {home} - {away}")
            continue
        out.append(join("2026/2027", dt.date.fromisoformat(date), home, away, cards, estimate, odds, missing, round=rnd))
    return [m for m in out if m]


def interval(even, favourite):
    days = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
    for i, group in ((0, favourite), (2, even)):
        for m in group:
            days[m["date"]][i] += m["residual"]
            days[m["date"]][i + 1] += 1
    days = [days[d] for d in sorted(days)]
    rng = random.Random(SEED)
    out = []
    for _ in range(DRAWS):
        a, n, b, k = (sum(c) for c in zip(*rng.choices(days, k=len(days))))
        out.append(a / n - b / k)
    out.sort()
    return out[int(0.025 * DRAWS)], out[int(0.975 * DRAWS) - 1]


def main():
    ap = argparse.ArgumentParser(description="H-F2: unbalanced matches and cards")
    ap.add_argument("--odds", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--fit", default=ROOT / "dowod_kartki" / "etapA_predykcje_cards.csv")
    a = ap.parse_args()
    missing = []
    odds = load_odds(a.odds)
    fit = load_fit(a.fit, odds, missing)
    season = load_season(a.db, odds, missing)

    order = sorted(fit, key=lambda m: (m["edge"], m["date"], m["home"]))
    third = len(order) // 3
    even, favourite = order[:third], order[-third:]
    mean = lambda ms, k: st.mean(m[k] for m in ms)
    effect = mean(favourite, "residual") - mean(even, "residual")
    lo, hi = interval(even, favourite)
    centre, middle = mean(fit, "edge"), mean(fit, "residual")
    slope = (sum((m["edge"] - centre) * (m["residual"] - middle) for m in fit)
             / sum((m["edge"] - centre) ** 2 for m in fit))

    print(f"fit: {len(fit)} matches, {third} in each third, spread of the residual {st.stdev(m['residual'] for m in fit):.2f}")
    print(f"cards per match: even {mean(even, 'cards'):.3f}, favourite {mean(favourite, 'cards'):.3f}")
    print(f"residual:        even {mean(even, 'residual'):+.3f}, favourite {mean(favourite, 'residual'):+.3f}")
    print(f"effect {effect:+.3f}, 95% interval [{lo:+.3f}, {hi:+.3f}], slope {slope:+.3f}, mean I {centre:.3f}\n")

    def gain(ms, name):
        e0 = st.mean(abs(m["residual"]) for m in ms)
        e1 = st.mean(abs(m["residual"] - slope * (m["edge"] - centre)) for m in ms)
        print(f"{name}: {len(ms)} matches, MAE referee {e0:.4f}, with I {e1:.4f}, gain {e0 - e1:+.4f}")
        return e0 - e1

    g_test = gain([m for m in season if m["round"] <= 13], "test, Rounds 1-13")
    forward = [m for m in season if m["round"] >= 14]
    g_forward = gain(forward, "forward, Rounds 14-17")
    gain([m for m in forward if m["round"] < 17], "  without Round 17")

    ok = effect <= -0.30, g_test >= 0.05, g_forward >= 0
    print("\n" + "\n".join(f"H-F2{n}: {'passed' if x else 'not passed'}" for n, x in zip("abc", ok)))
    if not ok[0]:
        verdict = "NOT ENOUGH DATA" if lo <= -0.30 else "REFUTED"
    elif not ok[1]:
        verdict = "the effect exists but is too small to help the prediction"
    else:
        verdict = "CONFIRMED" if ok[2] else "a and b passed, c not passed"
    print(f"VERDICT: {verdict}")
    print(f"\nleft out: {len(missing)}")
    for m in missing:
        print("  " + m)


if __name__ == "__main__":
    main()
