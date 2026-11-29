# README figures (reports/figures/): LOSO ranker comparison + coverage curve of the chosen ranking.

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

from viz import (
    AQUA,
    BLUE,
    GRAY,
    MUTED,
    ORANGE,
    REPORTS_DIR,
    TEXT,
    new_figure,
    run,
    set_title,
    style_axes,
)

COLORS = {"mock_freq": BLUE, "empirical_bayes": ORANGE, "level_only": AQUA, "random": GRAY}
LABELS = {"mock_freq": "mock_freq (chosen)", "empirical_bayes": "empirical Bayes",
          "level_only": "level order", "random": "random"}
MILESTONES = [300, 600]                  # tier A / tier B cut-offs in the deck


def plot_loso(con: duckdb.DuckDBPyConnection) -> plt.Figure:
    """Mean token coverage of the held-out set by top-K, one line per ranker (from src/09)."""
    results = pd.read_csv(REPORTS_DIR / "loso_results.csv")
    mean = results.groupby(["ranker", "k"])["token_coverage"].mean().mul(100).unstack("ranker")
    fig, ax = new_figure()
    for ranker, color in COLORS.items():                      # fixed order = fixed colors
        ax.plot(mean.index, mean[ranker], color=color, linewidth=2, marker="o", markersize=5,
                linestyle="--" if ranker == "random" else "-", label=LABELS[ranker])
    ax.annotate(f"top 100: {mean.loc[100, 'mock_freq']:.0f}% vs {mean.loc[100, 'level_only']:.0f}%",
                xy=(100, mean.loc[100, "mock_freq"]), xytext=(108, 90), color=TEXT, fontsize=9,
                arrowprops={"arrowstyle": "-", "color": MUTED, "linewidth": 0.8})
    style_axes(ax)
    ax.set(xlim=(80, 720), ylim=(0, 100), xticks=mean.index,
           xlabel="Top-K words learned", ylabel="Held-out token coverage (%)")
    set_title(ax, "Mock-frequency order beats level order on unseen mocks (LOSO, 5 folds)")
    ax.legend(frameon=False, loc="lower right")
    return fig


def plot_coverage_curve(con: duckdb.DuckDBPyConnection) -> plt.Figure:
    """Cumulative share of all vocabulary tokens in the 5 mocks covered by the first N Band A words.
    The denominator includes above-Band-A words, so the curve tops out below 100%."""
    words = con.execute("""
        SELECT mvp_rank, n_tokens
        FROM mart_word_freq
        WHERE is_band_a
        ORDER BY mvp_rank
    """).df()
    total_tokens = con.execute("SELECT COUNT(*) FROM fact_item_token").fetchone()[0]
    words["coverage"] = words["n_tokens"].cumsum() / total_tokens * 100

    fig, ax = new_figure()
    ax.plot(words["mvp_rank"], words["coverage"], color=BLUE, linewidth=2)
    for n in MILESTONES:
        y = words.loc[words["mvp_rank"] == n, "coverage"].iloc[0]
        ax.plot([n], [y], marker="o", markersize=7, color=BLUE, markeredgecolor="white", markeredgewidth=2)
        ax.annotate(f"{n} words → {y:.0f}%", xy=(n, y), xytext=(n + 40, y - 12), color=TEXT, fontsize=9)
    style_axes(ax)
    ax.set(xlim=(0, len(words)), ylim=(0, 100),
           xlabel="Words learned, in deck order", ylabel="Mock vocabulary tokens covered (%)")
    set_title(ax, "300 Band A words cover 80% of all vocabulary in the mocks")
    return fig


if __name__ == "__main__":
    run(REPORTS_DIR / "figures", {"loso_coverage": plot_loso, "coverage_curve": plot_coverage_curve})
