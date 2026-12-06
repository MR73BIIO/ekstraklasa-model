# Timeline

## July 2026: the question and the first trap
- Start: can the referee and the teams predict cards and fouls better than a coin flip?
- Several seasons of history, a statistical model per target. Hold-out on a season the model has not seen.
- Result: the referee survives on cards, referee and teams on fouls, corners show nothing (used as a negative control).
- An xG strategy showed +96% ROI. The xG was measured after the match. Without the leak it did not work. Lesson: first check what was known before kick-off.
- Another league tested: player features did not help (difference below the standard error).

## August 2026: real prices and the pipeline
- Odds for cards from 5 Polish bookmakers found on public match pages and saved automatically before the match and at kick-off.
- Rounds 1 to 3 on real prices: a small positive start that disappeared round by round.
- The pipeline built step by step: seed of the round, referees, odds, results, statistics, consolidation, settlement.
- Round 6: first round with odds captured on time, first clean measurement of closing line value: about 0. Verdict: no edge on the cards market.

## September 2026: players and context
- Player IDs found in the line-up pages. Line-ups, events with minutes and 434 player profiles linked by ID.
- Four fixes of the line-up parser (IDs, duplicates on pages after the match, Polish inflection of team names, artefact IDs).
- Rounds 7 to 9 confirm the verdict: one sharp round, one quiet, one calm. The model aims at the middle.
- Match card with Host and Judge. Rules written from forward tests: a yellow is not a red, context works only with material.
- Coaches, weather and table position added as context, not as model inputs.
- Hypothesis about young players tested in four variants and rejected.

## October 2026: checks and automation
- Three more hypotheses rejected on 599 matches: national team break, rule change between seasons, coaches taking off booked players.
- The season correction checked against an independent source of referee averages: correct.
- Fouls per player per match from a second source, matched with my profiles by name.
- The match pages changed their structure mid-weekend. The scrapers were fixed, and a match is now saved only after the final whistle.
- One script per round: `stan` shows what is complete, `rozlicz` runs the whole settlement.
- Round 10: 9 of 9 matches complete. Model 3.61 cards per match, reality 4.89. A rule for round 11 was written before it: if round 11 is again about 4.5 per match, the season correction changes.
- Round 11 (17–18 October): planned as the first round where the whole chain would run by itself, from the match list to the verdict.
- Round 11 (17–18 October): all 9 matches settled, with no missing outcomes. The K11 audit added common-sample comparisons for cards and fouls. The cards model had lower MAE than the constant baseline on 8 matched games; for fouls, the constant baseline had lower MAE than both the full and referee-only models. One round is not enough to establish a durable advantage, and the pre-defined R1 condition was not met, so the model remained unchanged.
- Round 12 (23–25 October): the whole chain ran by itself. Prediction committed at 14:00:05 before the first match at 18:00, 9 of 9 matches settled, verdict published by the engine at 20:15:33. The closing market beat the model on cards in this round. A hypothesis that the lower team fouls more was written down before the round and rejected on 88 matches.
- Round 13 (30 October – 2 November): prediction committed at 14:00:05 before the first match at 18:00, 9 of 9 matches settled, verdict computed by the engine on 2 November at 23:15. The closing market beat the model on cards again, and the constant beat it on error. The process did not hold: three code changes and two manual inputs during the round, all caused by changes on the scraped match pages. Result: refuted under its own rules.

## November 2026: a new data source
- The player layer moved to a structured statistics API. Checked on Round 13 against the old source: team statistics identical in 9 of 9 matches, minutes complete where the old source had 51 gaps.
- Rounds 1 to 12 loaded from the new source: 106 of 106 matches, 4,991 player rows. Team totals compared, not overwritten.
- Rounds 11 to 13 together: the market is ahead on cards (log-loss 0.699 vs 0.734, 23 matches); on fouls the referee-based models are ahead of the constant (4.18 vs 4.62, 24 matches).
- Round 14: first round on the new data source. The odds page changed its layout during the round, one manual commit of the verdict. Refuted under its own rules, 5 of 7 conditions.
- Cards odds moved to an odds API (one bookmaker, Superbet) from Round 15. No more pasted links.
- Round 15: the first round the engine ran from the fixture list to the verdict with no code change and no manual input. 7 of 7 conditions. The constant was more accurate than the model on cards.
- Round 16 (27–30 November): prediction committed on 27 November at 14:00, verdict on 30 November at 21:45. 7 of 7 conditions again. First round where the cards model beat the constant and the market. One round, so mostly a record, not a result.
- Model card written after Round 16.

## December 2026: a gap, on purpose
- The paid statistics plan ended on 3 December. Only Round 17, Round 18 and two postponed matches were left before the winter break, so I did not renew it. The engine did not run Round 17: no prediction, no verdict. The gap is recorded, not filled in afterwards.
- Match data (line-ups, minutes, player statistics, events) and the full price history of the cards market are still collected every morning on free plans, outside the engine.
- Check: the closing cards prices rebuilt from the price history match the prices the engine saved in Round 16 (one match, two lines checked).

