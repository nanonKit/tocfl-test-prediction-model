# Statistics

## 1. Level coverage

![Share of each Band A level seen in at least 1 and at least 3 mocks](level_coverage.png)

N1 to L1 words almost all appear (87–96%), so they are learned in full. Only 46% of L2 appears at all and
11% appears often, so L2 is learned in rank order only. This is the main reason a level-by-level plan wastes time.

## 2. Calibration of P(next mock)

![Predicted vs observed probability that a word appears in an unseen mock](eb_calibration.png)

The Anki cards show an empirical-Bayes P(word appears in the next mock). Here it is tested out of sample: for each
mock, the Beta prior is fitted per level on the other 4 mocks, every Band A word gets a prediction, and the predictions
are grouped into 10 equal-count bins. Points on the diagonal = the stated probability is what actually happens.

- All 10 bins sit on or near the diagonal; the 95% intervals cross it in most bins.
- Brier score **0.156** vs **0.247** for always predicting the average rate (44%): a **37% improvement** (Brier skill score).
- Ranking (LOSO table in the README) and calibration are different properties; this chart checks the second.

## 3. Does the Beta-binomial prior fit?

![Observed words by number of mocks seen vs Beta-binomial fit, per level](nsets_fit.png)

Bars = how many words of each level appear in 0–5 of the mocks; dots = what the fitted Beta-binomial expects.
The shapes differ completely by level (N1 piles at 5, L2 at 0, L1 is flat), which is why the prior is fitted
**per level** rather than once for all words. The fit is close in every panel, so the model assumption holds.

## 4. Rank–frequency (Zipf)

![Rank-frequency of words in the mocks on log-log axes](zipf.png)

1,145 official words occur in the mocks; the top few dozen carry a large share of all tokens and 24% occur only once.
The curve is flatter than a classic Zipf slope of −1 at the head (a small, controlled exam vocabulary), but the
long tail is there. A long tail is the statistical reason an **ordered** deck beats an unordered one.

## 5. LOSO by fold

![Held-out coverage for each fold, mock order vs level order](loso_folds.png)

Thin lines are the 5 individual held-out mocks, bold lines their mean. Mock-frequency order beats level order in
**all 25** fold × K comparisons, so the README result is not driven by one easy mock.
