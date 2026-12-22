# H-F2: do unbalanced matches have fewer cards?

Written on 4 November 2026, before any calculation. The thresholds below do not change after the result.

## Why

The cards model uses the referee only. Over Rounds 11 to 13 it was level with a flat average (MAE 1.645 vs 1.605, 25 matches).
A common belief says that when one team is a clear favourite, it controls the game and there are fewer cards.
If that is true, it is a second signal known before kick-off, next to the referee.

What this test can NOT do: beat the bookmakers on cards. The same bookmakers set the 1X2 prices, so the favourite is most likely
already in the cards price. The goal is a more accurate model, not an edge.

## Data

- Closing 1X2 prices (market average) from football-data.co.uk, Ekstraklasa 2020/21 to 2026/27. Free, results and 1X2 odds only.
- Cards (yellow cards of players, as in the model) and the referee estimate from my own database.
- Imbalance I = |p_home - p_away|, where p are the closing 1X2 probabilities with the margin removed.
- Matches are joined by date and teams. A match that cannot be joined is listed, not guessed.

## Samples

- **Fit:** all seasons before 2026/27 that have cards and a referee estimate in my database.
- **Test:** 2026/27, Rounds 1 to 13 (already played, not used in the fit).
- **Forward:** Rounds 14 to 17, after each round is settled by the engine.

## Thresholds

- **H-F2a (direction, fit sample):** matches in the top third of I have at least 0.30 fewer cards than the bottom third,
  measured on the residual (cards minus referee estimate), so the referee effect is removed first.
- **H-F2b (test sample):** referee estimate + imbalance term (one slope, fitted on the fit sample only) has a lower MAE than the
  referee estimate alone by at least 0.05 cards per match on Rounds 1 to 13 of 2026/27.
- **H-F2c (forward):** on Rounds 14 to 17 the same model is not worse than the referee estimate alone (MAE difference >= 0).

## Verdict

- a fails: REFUTED, the belief does not hold in this league.
- a and b pass, c pending: PROMISING, nothing changes in the model yet.
- a, b and c pass: CONFIRMED. The imbalance term can enter the model only through a separate decision written before a round,
  as with every model change.
- a passes, b fails: the effect exists but is too small to help the prediction.

## Addendum, 22 December 2026, before the calculation

The thresholds above stay as they are. This part fixes how the data are read, and says what the sample can and cannot show.

**What I knew when writing this:** the same question for the Premier League ([H-F2-PL](https://github.com/MR73BIIO/premier-league-model/blob/main/docs/hypotheses/H-F2-PL.md)) was calculated today: 0.65 fewer cards in matches with a clear favourite. For Ekstraklasa I have not put the 1X2 prices next to cards.

**Data as they are**
- Fit: `dowod_kartki/etapA_predykcje_cards.csv`, seasons 2024/25 and 2025/26, 596 matches, with the referee estimate `mu_ref` made only from earlier matches. Season 2023/24 has no such estimate, it was the warm-up.
- Test: Rounds 1 to 13 of 2026/27 as in the engine database, referee estimate = the engine's `ref_lambda`. A match without an estimate is left out and listed. The two Round 4 matches played in December are not in it.
- Forward: Rounds 14 to 17. Round 17 was not run by the engine; its results were loaded on 22 December. Point c is decided on all four rounds, and I also show it without Round 17.
- The fit cards come from a different source than the 2026/27 cards. A constant difference between them does not change the comparison in b and c, because both forecasts carry it.

**Calculation**
- Thirds: all fit matches sorted by I, the lowest 198 and the highest 198 (ties by date, then home team).
- Slope: least squares of the residual on I in the fit sample. Forecast = referee estimate + slope × (I − mean I of the fit sample).
- For information, a 95% interval for a: resampling match days, 10,000 draws, seed 20261222.

**How many matches**
- To detect 0.30 cards with a spread of about 2.2, a test needs about 860 matches per group (5% level, 80% power). There are 198.
- So, following the rule used since 19 December: if a fails and the interval still contains −0.30, the status is NOT ENOUGH DATA, not REFUTED.
- Threshold b is hard to reach. A gain of 0.05 in MAE needs a difference between the thirds of more than one card. A fail in b says little about whether the effect exists.

## Result, 22 December 2026

**Verdict: the effect exists but is too small to help the prediction.** The model does not change.
Script: `measure/hf2_unbalanced.py`, output in [`results/hf2_2026-12-22.txt`](../../results/hf2_2026-12-22.txt).

| Point | Threshold | Result | |
|---|---|---|---|
| a, fit sample, 596 matches | at least 0.30 fewer cards | 0.48 fewer, 95% interval 0.06 to 0.89 | passed |
| b, Rounds 1 to 13, 104 matches | MAE lower by at least 0.05 | MAE higher by 0.015 (1.752 → 1.767) | not passed |
| c, Rounds 14 to 17, 35 matches | MAE not higher | MAE higher by 0.006 (1.781 → 1.787) | not passed |

- Cards per match in the fit sample: 4.44 in the most even third, 3.93 in the third with the clearest favourite.
- The interval in a is wide and only just leaves out zero. The direction is the same as in the Premier League (0.65 fewer), the size is not known well.
- Without Round 17, which the engine did not run, point c has 27 matches and a gain of 0.002, so passed or not passed depends on one round. The verdict does not depend on it, because b failed.
- 12 matches are left out and listed in the output: 8 without a referee estimate, 4 because the engine has the original date of a postponed match.
- As written in the addendum, b was hard to reach with an effect of this size.
