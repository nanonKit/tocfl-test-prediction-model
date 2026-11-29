# Scope

## Goal
Decide which TOCFL Band A words a beginner should learn first, from the official mock tests, and check that
the order beats simple alternatives on mocks the ranking has not seen.

## In scope
- 5 official SC-TOP Band A mock tests: listening scripts, reading booklets, answer keys
- Official word list (華語八千詞表, 2024-09) for levels; TBCL 2026 as a cross-check
- Word ranking, leave-one-set-out evaluation, calibrated P(word appears in the next mock)
- A personal Anki deck and a study plan derived from the ranking

## Out of scope
- Speaking and Writing tests
- Unofficial question sources
- Redistributing any SC-TOP text: the repo publishes code and aggregates only

## Success metrics
- Model: token coverage of the held-out mock at top-K (LOSO, 5 folds) above random and level-order baselines
- Outcome (Phase 5b): personal timed mock scores, from the late-December baseline to the exam

## Constraints
- 5 official mock sets only
- Study time 1–2 h a day; exam in March 2027
