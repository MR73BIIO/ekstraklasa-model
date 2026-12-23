# H-F2F: do matches with a clear favourite have fewer fouls?

Written on 23 December 2026, before any calculation. The thresholds below do not change after the result.

## Questions

1. Do matches with a clear favourite have fewer fouls than even matches?
2. Does this improve my current fouls model (teams + referee)?

What this test does NOT do: it does not compare with fouls prices and does not look for bets.

## What I knew before writing the thresholds

- Premier League ([H-F2-PL](https://github.com/MR73BIIO/premier-league-model/blob/main/docs/hypotheses/H-F2-PL.md)): 2.43 fewer fouls with a clear favourite.
- Ekstraklasa cards ([H-F2](H-F2.md)): 0.48 fewer cards, but no better prediction.
- Fouls in autumn 2026: mean 25.61, standard deviation 5.56 (142 matches). Season means of the archive: 25.76, 24.03, 25.14. I have not put Ekstraklasa fouls next to match odds.

## Data

- Fouls and referees, 2023/24 to 2025/26: private archive, 918 matches, one without fouls and referee. The file is not published, only the results.
- Fouls, autumn 2026/27: engine database, Rounds 1 to 18, 162 matches (a different source than the archive).
- 1X2 odds: closing market average from football-data.co.uk, as in H-F2.
- Edge of the favourite I = |p(home) − p(away)|, with the margin removed.
- Matches are joined by season, home team and away team, because such a pair plays once a season. The date of the odds file sets the order. A match that cannot be joined is listed.

## Calculation

- **League level** as in H-F2-PL: matches of this season from earlier days + 50 × the average of the previous season. 2023/24 has no previous season, so it takes its own average.
- **Point a:** in each season 2023/24 to 2025/26, the third of matches with the lowest I and the third with the highest. Effect = difference of the mean deviations from the league level. 95% interval: resampling match days, 10,000 draws, seed 20261222.
- **Point b:** my fouls model by the engine's formula (mean fouls of both teams + referee effect, K = 5), from earlier days of the same season only. A match counts when both teams have played at least 5 matches. Forecast with the favourite = model + slope × (I − mean I). The slope (least squares on the errors of the model) and the mean I come from earlier seasons only.
- **Point c:** the slope is fixed after point b and written here before Round 19.

## Thresholds

| Point | Matches | Threshold |
|---|---|---|
| **a. The effect is there** | 2023/24 to 2025/26 | at least 1.25 fouls fewer AND the whole interval below 0 |
| **b. It improves my model** | 2024/25, 2025/26 and autumn 2026/27 | MAE lower by at least 0.05 fouls AND a gain in at least 2 of 3 seasons |
| **c. It works forward** | Rounds 19 to 22 | MAE not higher than without the favourite |

1.25 is about half of the Premier League effect, and the smallest difference these data detect with about 80% power.

## How many matches

n per group ≈ 16 × (5.56 / 1.25)² ≈ 317. There are about 306 per group, so just about enough. Point c has only 36 matches: it checks the direction and proves nothing.

## Verdict

- a fails: **REFUTED** if the interval excludes 1.25 fewer fouls. If it does not: **NOT ENOUGH DATA**.
- a passes, b fails: **the effect exists but does not help my model**.
- a and b pass: **PROMISING**, waits for point c.
- a, b and c pass: **CONFIRMED**. A change of the model is still a separate decision before a round.

In Rounds 19 to 22 the engine runs unchanged. The forecast with the favourite is calculated next to it.
