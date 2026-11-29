# Docs

Every figure is drawn by a script in [`plots/`](../plots) from the project's DuckDB marts (aggregates only, no exam text).

| Folder | Question it answers | Script |
|---|---|---|
| [`workflow.md`](workflow.md) | How does the pipeline run, end to end? | — |
| [`study_plan/`](study_plan/README.md) | What should I know by which date? | `plots/02_study_plan.py` |
| [`statistics/`](statistics/README.md) | How reliable are the counts, the ranking and P(next mock)? | `plots/03_statistics.py` |
| [`visualization/`](visualization/README.md) | Which exam parts are heaviest, how alike are the mocks, do topics matter? | `plots/04_visualization.py` |
| [`data_modeling/`](data_modeling/README.md) | How are the tables connected, and how much data survives each step? | `plots/05_data_modeling.py` |

The two README charts (`reports/figures/`) come from `plots/01_readme.py`.
