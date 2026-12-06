# ekstraklasa-model

[![DOI](https://zenodo.org/badge/1418580832.svg)](https://doi.org/10.5281/zenodo.23363157)

![Ekstraklasa match model](docs/img/cover.png)

How many cards and fouls will a match in the Polish Ekstraklasa have, and what really moves that number?

I started this in July 2026 as a betting question. It became a measurement project. The model is built from the referee, the teams and the players on the pitch, and every idea has to beat a simple baseline on matches it has not seen. Most ideas did not.

This repo shows the method, what survived, what was rejected, and why.

## Short version

- **The referee is the only signal that survived every test.** 28 referees, from 3.94 to 5.51 cards per match in their history.
- **On a hold-out season the referee model is right more often than the league average:** 66.2% vs 60.9% on 204 decisions out of 297 matches. With a stricter threshold: 79% on 57 decisions.
- **It does not beat the bookmakers.** On the first clean test with real prices before the match (28 bets) the closing line value was about zero (raw −0.2%, adjusted −0.4%). The cards market in Ekstraklasa is priced well.
- **Fouls are not cards.** Matches with 28 to 33 fouls ended with 1 to 4 cards. A nervous match in fouls does not mean a nervous match in cards.
- **Cards jump a lot from round to round** (2.56, 5.25, 3.1, 3.5 per match in rounds 6 to 9). One round says almost nothing about the model.
- **Several attractive ideas were tested and rejected:** young players get more cards, national team breaks, a rule change between seasons, coaches taking off booked players, an xG strategy with +96% ROI. The details are in [`docs/findings.md`](docs/findings.md).

## What the model looks at

| Layer | What | Status |
|---|---|---|
| Referee | cards and fouls per match from his history (λ), corrected to the current season | in the model |
| Teams | fouls of both teams | in the fouls model, not in the cards model (overfits on cards) |
| Players | 434 player profiles, and from November per-match player statistics for 115 matches: minutes, fouls committed and drawn, cards, duels, passes | basis for the fouls model and for scouting |
| Context | coach under pressure, derby, cup match in the week, weather | collected, tested match by match, not in the model |
| Market | over/under lines for cards: 5 Polish bookmakers until Round 14, Superbet through an odds API from Round 15 | used only to check the model, never as an input |

What the model is, how it is checked and its results round by round: [`docs/model_card.md`](docs/model_card.md).
How it is built and the rules I follow: [`docs/method.md`](docs/method.md).
All findings with numbers and sample sizes: [`docs/findings.md`](docs/findings.md).
How the project went, month by month: [`docs/timeline.md`](docs/timeline.md).

## Rules I keep

- **No look-ahead.** Only what is known before kick-off goes into a prediction. Fouls of the match itself are used for fitting, never for the prediction of that match.
- **Baseline first.** A new signal has to beat the referee alone, or it is out.
- **The price decides, not the history.** A model that fits the past but does not beat the closing price has no edge.
- **Predictions are written before the match.** From round 11 every round is committed here before the first kick-off, and the result is added after the round.
- **Small samples stay small.** A rule from 2 or 12 matches is a hypothesis, not a finding.

## What is not here

- No raw data from the sources. The data comes from public match pages and one paid statistics service, and it is not mine to share. Here are only my own predictions, results and calculations.
- No betting advice. This is a measurement project.
- The code runs on my server and is not published in this repo yet.


## Current status

- Rounds 11 to 16 ran through the engine, each prediction committed before the first kick-off.
- Rounds 15 and 16: the whole round ran with no code change and no manual input, 7 of 7 conditions. Manual steps per round went 5, 1, 0, 0 from Round 13 to 16.
- Round 16 was the first round where the cards model beat both the league average and the market (MAE 1.19 vs 1.30 vs 1.38). One round, below the chance floor of about 1.4. Over rounds 11 to 15 the average was more accurate and the market better than the model.
- The model was not changed: the R1 condition was not met in any round.
- Round 17 is not evaluated. The paid statistics plan ended on 3 December and I did not renew it for the last rounds before the winter break. No prediction was sealed before the first kick-off, so there is nothing to judge. Match data and odds are still collected, on free plans, outside the engine.
- Next: the winter break (the league returns on 30 January 2027) for the hypotheses in the model card, each written down with its thresholds before any calculation.

---

Marcin Ruszczak · PL · DE · RU · EN
