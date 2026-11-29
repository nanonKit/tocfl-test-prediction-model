# docs/study_plan/: expected vocabulary coverage by calendar date.

import duckdb
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from viz import (
    BLUE,
    DOCS_DIR,
    GRAY,
    GRID,
    MUTED,
    ROOT,
    TEXT,
    load_yaml,
    new_figure,
    run,
    set_title,
    style_axes,
)

PLAN = load_yaml(ROOT / "config" / "study_plan.yaml")
TIER_CUTS = {"A": 300, "B": 600}         # deck_rank cut-offs, same as mart_deck


def deck_coverage(con: duckdb.DuckDBPyConnection) -> pd.Series:
    """Share (%) of all vocabulary tokens in the mocks covered after learning the first N deck cards."""
    deck = con.execute("""
        SELECT deck_rank, n_tokens
        FROM mart_deck
        ORDER BY deck_rank
    """).df()
    total = con.execute("SELECT COUNT(*) FROM fact_item_token").fetchone()[0]
    return pd.Series(deck["n_tokens"].cumsum().to_numpy() / total * 100, index=deck["deck_rank"])


def plot_study_timeline(con: duckdb.DuckDBPyConnection) -> plt.Figure:
    """Expected coverage by calendar date at a fixed number of new cards per day."""
    coverage = deck_coverage(con)
    days = pd.date_range(PLAN["start_date"], PLAN["exam_month_end"], freq="D")
    learned = [min((i + 1) * PLAN["new_cards_per_day"], len(coverage)) for i in range(len(days))]
    timeline = pd.DataFrame({"date": days, "words": learned})
    timeline["coverage"] = coverage.loc[timeline["words"]].to_numpy()

    fig, ax = new_figure()
    ax.axvspan(pd.Timestamp(PLAN["exam_month_start"]), pd.Timestamp(PLAN["exam_month_end"]),
               color=GRID, alpha=0.6, linewidth=0)
    ax.text(pd.Timestamp(PLAN["exam_month_start"]) + pd.Timedelta(days=3), 8, "exam month",
            color=MUTED, fontsize=9)
    ax.plot(timeline["date"], timeline["coverage"], color=BLUE, linewidth=2)

    baseline = timeline.loc[timeline["date"] == pd.Timestamp(PLAN["baseline_mock_date"])].iloc[0]
    ax.axvline(baseline["date"], color=GRAY, linestyle="--", linewidth=1)
    ax.annotate(f"mock01 baseline\n{baseline['words']} words · {baseline['coverage']:.0f}%",
                xy=(baseline["date"], baseline["coverage"]), xytext=(-8, -110), textcoords="offset points",
                ha="right", color=TEXT, fontsize=9)
    for tier, cut in TIER_CUTS.items():
        row = timeline.loc[timeline["words"] >= cut].iloc[0]
        ax.plot([row["date"]], [row["coverage"]], marker="o", markersize=7, color=BLUE,
                markeredgecolor="white", markeredgewidth=2)
        ax.annotate(f"tier {tier} done {row['date']:%d %b}", xy=(row["date"], row["coverage"]),
                    xytext=(8, -18), textcoords="offset points", color=TEXT, fontsize=9)

    style_axes(ax)
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set(ylim=(0, 100), xlim=(days[0], days[-1]),
           xlabel="Date", ylabel="Mock vocabulary tokens covered (%)")
    set_title(ax, f"At {PLAN['new_cards_per_day']} new cards a day, tier B is done before February")
    return fig


if __name__ == "__main__":
    run(DOCS_DIR / "study_plan", {"study_timeline": plot_study_timeline})
