# Model card: cards and fouls in the Polish Ekstraklasa

State after Round 16 of the 2026/27 season (1 December 2026).

The model predicts the number of yellow cards and fouls in every Ekstraklasa match. An engine on a small server seals each prediction before the first kick-off, settles the matches from a statistics API and writes the verdict by rules fixed before the round. Since Round 15 it runs a whole round with no manual step. The cards model is still not better than the league average over several rounds.

## What it is for

- **For:** measuring how much the referee and the teams explain about cards and fouls, using only what is known before kick-off. Keeping an honest record of every round, failures included.
- **Not for:** betting. The bookmakers' cards market has been better than the model in most rounds. The goal is a more accurate model, not an edge.
- **Scope:** Ekstraklasa 2026/27, rounds 11 onwards in the engine. Fitted on rounds 1 to 14 (124 matches).

## How it predicts

**Cards** = the referee's average cards per match from his history (λ) + one league-wide correction (δ), computed from history at the moment of the seal.

```
cards = λ_referee + δ
```

Example from Round 15: referee λ = 3.94, δ = −0.87 (117 matches), prediction 3.07. The cards model knows nothing about the teams, what is at stake or the line-ups.

**Fouls** have three variants, all computed side by side: full model (teams + referee), referee alone, league constant (25.4 fouls per match).

**Baselines** for cards: the league constant (3.73 cards per match) and the market (Superbet over/under line, probability without the margin).

The model can change only through rule R1, written before a round, and only from the next round.

## Data

Everything comes in automatically. Since Round 15 no link is pasted by hand.

| What | Source | Use |
|---|---|---|
| Fixtures and kick-off times | API-Football fixture list | seed of the round |
| Referees | official PZPN appointments (API only as backup) | model input |
| Cards odds | OddsPapi, Superbet: opening from Thursday, closing 25 min before kick-off | comparison only |
| Result, cards, fouls | API-Football after the match | settlement |
| Line-ups and minutes | API-Football: starting eleven, substitutes, minutes | process checks and context |
| Player cards and fouls | API-Football | context, future hypothesis H-F3 |
| Weather | Open-Meteo at kick-off time | observation only |

- **A card** is a yellow card of a player. Bench and staff cards do not count. The market counts yellow + red, so the market comparison uses its definition.
- **Minutes:** a team plays 990 minutes in total; less only after a red card for a player.
- **Known source change:** rounds 1 to 12 came from scraped match pages, from Round 13 from the API. The API has about +0.1 yellow per match (106 matches compared). δ was not adjusted for that.

## How it is checked

Rules for every round are committed before the seed. The result cannot change them.

1. Seed: 9 matches from the fixture list.
2. Referees from 72 h before kick-off.
3. Opening odds from 30 h before the first match, every hour.
4. Seal: the prediction with its sha256 hash, committed at the latest 4 h before the first kick-off.
5. Closing odds 25 min before each match.
6. Settlement about 2h45 after each match; after 72 h without data an explicit NO DATA.
7. Verdict computed once, with its hash, committed.

**Engine conditions** (one "life" per round in my public log): W1 no manual input · W2 prediction committed before the first kick-off · W4 every match settled or NO DATA · W6 no code change and no manual commit from seed to verdict · market for at least 7 of 9 matches before the seal · 11 starters on both sides in 9 of 9 matches · team statistics and player minutes in 9 of 9 matches.

**Verdict rules:** R1 recalibration of δ only if a normal round averages 4.5 cards or more · R2 cards MAE · R3 fouls MAE · R4 log-loss against the closing market. One round (9 matches) says almost nothing: even a perfect model would have a cards MAE of about 1.4 to 1.5 by chance alone.

## Results

**Cards, mean absolute error per match (lower is better):**

| Rounds | Model | Constant | Opening market | Matches |
|---|---|---|---|---|
| 17 | not evaluated | | | engine stopped, see Limitations |
| 16 | **1.19** | 1.30 | 1.38 | 9 (market 8) |
| 15 | 1.68 | **1.47** | 1.62 | 9 (market 8) |
| 14 | 2.55 | **2.48** | no data (0/9) | 9 |
| 11–13 | 1.645 | **1.605** | – | 25 |

**Against the closing market, log-loss over/under (lower is better):**

| Rounds | Model | Market | Matches |
|---|---|---|---|
| 16 | **0.675** | 0.698 | 9 |
| 15 | 0.864 | **0.712** | 9 |
| 11–13 | 0.734 | **0.699** | 23 |

**Fouls, MAE per match:**

| Rounds | Full model | Referee alone | Constant |
|---|---|---|---|
| 16 | **3.64** | 4.21 | 4.29 |
| 15 | 6.41 | **5.90** | 6.76 |
| 14 | **4.23** | 5.30 | 4.61 |
| 11–13 | referee-based models **4.18** | | 4.62 |

Round 16 is the first round where the cards model beat both the constant and the market. It is one round, and 1.19 is below the chance floor, so part of it is luck. Over rounds 11 to 15 the constant was more accurate, and the market better than the model. The model's predictions stay between about 3 and 4.6 cards, while real matches range from 0 to 9: the referee explains only part of the spread.

## The engine

| Round | Code changes | Manual inputs | Result in the log |
|---|---|---|---|
| 16 | 0 | 0 | CONFIRMED 7/7 |
| 15 | 0 | 0 | CONFIRMED 7/7 |
| 14 | 0 | 1 | REFUTED 5/7 (odds page changed its layout, manual verdict commit) |
| 13 | 3 | 2 | REFUTED 3/7 (fragile player data source) |

## Limitations

- **The cards model sees only the referee.** No teams, stakes, game state or line-ups.
- **Small sample.** 9 matches per round, about 60 matches in the engine so far.
- **Referees with short histories.** Some have fewer than 10 matches in the fouls data.
- **One bookmaker.** From Round 15 the market is Superbet only. It publishes cards prices on Thursday around noon and in Rounds 15 and 16 did not move them until kick-off, so the "closing" price was the Thursday price. In Round 17 it moved them before kick-off in 5 of 9 matches, every time towards more cards.
- **Market method changed.** Rounds 11 to 14 used the average of at least 2 bookmakers from a scraped page, from Round 15 one bookmaker via an odds API.
- **Paid data.** The engine depends on a paid statistics API for fixtures, line-ups and settlement. When the plan ended (3 December 2026), the engine stopped: Round 17 has no prediction and no verdict.

## Next

Each idea is written down with its thresholds before any calculation.

| Id | Question | Status |
|---|---|---|
| H-F2 | Do matches with a clear favourite (1X2 prices) have fewer cards? | done 22 December: 0.48 fewer cards, but no better prediction in 2026/27; not in the model, [result](hypotheses/H-F2.md#result-22-december-2026) |
| H-F2F | Do matches with a clear favourite have fewer fouls, and does that improve the fouls model? | done 23 December: NOT ENOUGH DATA (0.80 fewer fouls, interval includes zero), [result](hypotheses/H-F2F.md#result-23-december-2026) |
| H-F3 | Does the foul rate of the starting eleven (fouls per 90 of each player) predict fouls and cards? | idea; needs a second seal after line-ups |
| H-RK | Cards against matches with a similar market line | idea |
| B | A second bookmaker that moves cards prices on match day | postponed |

H-F3 would move the model from the referee to the players. The foul rate of players is stable between rounds: top quarter 1.87, middle 1.15, bottom quarter 0.42 fouls per 90 minutes (rounds 1–13, held in Round 14).

## Versions

predykcja_kolejki 1.1 · werdykt_kolejki 2.2 · engine tick 012 · OddsPapi collector 001 · rules REGULY_K16.

---

Marcin Ruszczak · PL · DE · RU · EN
