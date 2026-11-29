# Study plan

## Expected coverage by date

![Expected mock vocabulary coverage by date at 10 new cards a day](study_timeline.png)

**How it is built.** Day *d* of the plan = the first `10 × d` cards of the deck, in deck order.
Coverage = share of all vocabulary tokens in the 5 mocks that those words account for
(same definition as the README coverage curve). Plan values live in `config/study_plan.yaml`.

| Milestone | Date | Words | Coverage |
|---|---|---|---|
| mock01 timed baseline | 28 Dec 2026 | 290 | 80% |
| tier A done (rank 300) | 29 Dec 2026 | 300 | 81% |
| tier B done (rank 600) | 28 Jan 2027 | 600 | 93% |
| start of exam month | 1 Mar 2027 | 910 | 98% |

**What it means for the plan**

- The first month does most of the work: 0 → 80%. That is why the baseline mock sits right after tier A.
- After about 800 words (mid-February) each extra word adds almost nothing: the curve is flat at ~98.6%,
  because the last 330 cards are words that never appeared in any mock. February is better spent on
  timed mocks and listening than on new cards.
- The curve is an **upper bound**: it assumes every studied word is remembered. Phase 5b will add the
  actual line (Anki reviews + mock scores) on the same chart.
