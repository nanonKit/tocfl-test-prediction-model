# TOCFL Band A: which words to learn first

> I have about 3 months and 1–2 hours a day to prepare for TOCFL Band A (A1–A2, March 2027), starting from zero Chinese.
> The official list has **1,226 Band A words**. This project uses the 5 official mock tests to decide **which words to learn first**,
> checks that the order beats simple alternatives on unseen tests, and turns it into an Anki deck.

**Status:** pipeline, ranking model and Anki deck done · personal progress tracking starts after the first timed mock (late Dec 2026)

> **This is a showcase repository.** It contains the write-up, results, charts and selected code samples.
> The full pipeline and the product built on it are in a private repository; a code walkthrough is available on request.
> See [LICENSE](LICENSE): viewing only, all rights reserved.

## Results at a glance

| Question | Answer |
|---|---|
| How much of the exam do the official Band A levels cover? | N1 96% of words seen in the mocks · N2 94% · L1 87% · **L2 only 46%** |
| How few words cover most of the exam text? | Top **300** words → **80%** of all vocabulary tokens in the mocks · top 600 → 92% |
| Does a mock-based order beat studying level by level? | Yes, on held-out tests: **59% vs 29%** token coverage with the first 100 words (table below) |
| Words above Band A that keep appearing | **83** words (喔, 嗯, 打掃, 文章, 警察 …) appear in ≥ 2 of 5 mocks → added to the deck |
| Output | Anki deck of **1,309 cards**, ordered by priority, tier A/B/C, English gloss, example sentence, P(appears in next mock), zh-TW audio |

### Ranking evaluation: leave-one-set-out (LOSO)

Each ranker sees 4 mock sets and is scored on the 5th; the table is the mean over the 5 folds.
Metric = **token coverage**: share of the held-out test's Band A word occurrences covered by the top-K words of the ranking.

| Ranker | top 100 | top 200 | top 300 | top 500 | top 700 |
|---|---|---|---|---|---|
| random (mean of 50 shuffles) | 8.1 | 16.3 | 24.3 | 40.7 | 57.6 |
| level_only (N1 → N2 → L1 → L2) | 29.0 | 59.8 | 70.1 | 83.7 | 92.4 |
| **mock_freq** (sets seen, then tokens, then level) | **59.4** | **72.9** | **80.7** | 89.2 | 95.2 |
| empirical Bayes (Beta-binomial prior per level) | 49.9 | 70.9 | 80.2 | 89.6 | 95.2 |

![LOSO token coverage by top-K for four rankers](reports/figures/loso_coverage.png)

- **mock_freq is the chosen ranker**: it ties or beats empirical Bayes everywhere that matters, and it is simpler.
- Empirical Bayes is still used, but only to show a calibrated **P(appears in the next mock)** on each card.
- Leakage check: scoring the ranking on the same sets it was built from gives 83.6% at top 300 vs 80.7% out-of-sample, so LOSO matters but the gap is small.

### Coverage of the chosen order

![Cumulative vocabulary coverage by words learned in deck order](reports/figures/coverage_curve.png)

In-sample curve over all 5 mocks. It levels off at 96% because the rest of the vocabulary is above Band A.

## Data

| Source | Use | Licence |
|---|---|---|
| 5 official SC-TOP Band A mock tests (listening scripts, reading booklets, answer keys) | word occurrences per test item | © SC-TOP, all rights reserved: **not redistributed** |
| Official TOCFL 8,000-word list (2024-09) | levels N1–L5, pinyin, POS, topic | © SC-TOP: **not redistributed** |
| [CC-CEDICT](https://cc-cedict.org/) | English glosses | CC BY-SA 4.0 |

This repository contains aggregates only (counts, coverage rates, charts); no SC-TOP text is reproduced.
The official list was also cross-checked against the TBCL 2026 word list (國家教育研究院): both explain the mock
vocabulary almost equally (96.2% vs 95.7% of occurrences inside Band A), so the ranking does not depend on the list.

## Approach

Full diagrams: [`docs/workflow.md`](docs/workflow.md) · more charts: [`docs/`](docs/README.md) (study plan, statistics, visualization, data modeling)

1. **Extract** (Python): PDF text with PyMuPDF; state-machine parsers for listening scripts, reading booklets and answer keys, validated against the 500 answer-key items.
2. **Pictures**: RapidOCR on reading pictures. Text exists only in Reading Part 2 (34 pictures); every one was corrected by hand, and the raw OCR character error rate against those corrections was 7.9%.
3. **Segment**: CKIP Transformers (BERT, traditional Chinese) → 17,315 tokens.
4. **Match to the official list** (SQL): exact form, then a 2-part split for compounds → 98.4% of word tokens matched.
5. **Model** (DuckDB star schema): `dim_word`, `dim_item`, `fact_item_token`, `mart_word_freq`, `mart_deck`, with 12 data checks that stop the build if any fails.
6. **Evaluate rankers** with LOSO against random and level-order baselines (above).
7. **Deck**: CC-CEDICT gloss matched on traditional form + reading (99.8% of Band A), example sentence from the mocks, genanki `.apkg` with stable IDs so rebuilding keeps review history.

## Key findings → study plan

- **Learn all of N1–L1, but L2 by rank only.** Under half of L2 appears at all; 11% appears in 3+ sets.
- **Carryover is real but limited.** A word unseen in 4 sets shows up in the 5th only 11% of the time; seen in all 4 → 90%.
- **Topic is a weak signal** (55–83% of each topic's words seen), so the deck is not organised by topic.
- **Reading Part 5 is the longest** (112 tokens per item, 6.6% above Band A) → practise reading speed, not only vocabulary.
- **Plan:** tier A (top 300) before the first timed mock in late December; tier B (to 600) by early February; tier C as time allows.

## Validation

| Layer | What | Where |
|---|---|---|
| V1 data | 12 SQL checks (counts reconcile, keys unique, ≥ 97% tokens matched, deck complete) | `sql/02_marts/99_v1_checks.sql` |
| V2 model | LOSO vs random and level-order baselines; calibration of P(next mock) | `reports/loso_results.csv`, [`docs/statistics/`](docs/statistics/README.md) |
| V3 outcome | my own timed mock scores over time | Phase 5b, from Dec 2026 |

## Stack

 Python 3.12 · uv · DuckDB · pandas · SciPy · PyMuPDF · RapidOCR · CKIP Transformers · genanki · ruff

## What is in this repository

```
docs/          workflow, scope and one folder per chart category, each with a write-up and the ERD
reports/       loso_results.csv (LOSO token coverage per ranker, fold and K) and the README charts
plots/         the chart scripts (matplotlib, one shared style)
sql/           code samples: 01_staging (typed loading), 03_analysis (EDA queries), 02_marts/99_v1_checks.sql (data checks)
```

Not included (private): PDF/OCR parsers, segmentation, vocabulary matching, ranking and deck marts,
the empirical-Bayes model code, the evaluation harness and the Anki/product builders.

## Limitations

- **5 mock sets is a small sample.** Ranks inside the long tail (words seen once) are noisy; LOSO SDs are 1–2 points.
- **Mocks may not equal the real exam.** The ranking assumes the official mocks are representative of live tests.
- **Coverage ≠ score.** Knowing the words of a question does not guarantee the right answer; Phase 5b will measure that directly.
- **Listening audio was not transcribed**: the official scripts were used instead, so speech rate and accent are not modelled.
- 1.6% of word tokens remain unmatched to the official list (mostly names and rare compounds).

## Next

- Phase 5b: log timed mock results and Anki reviews, and check whether known-word coverage predicts my score.
