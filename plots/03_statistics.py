# docs/statistics/: how reliable are the counts, the ranking and P(next mock)?

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import betabinom

from viz import (
    AQUA,
    BLUE,
    DOCS_DIR,
    GRAY,
    MUTED,
    ORANGE,
    REPORTS_DIR,
    TEXT,
    load_src,
    new_figure,
    run,
    set_title,
    style_axes,
)

eb = load_src("eb")                      # same Beta-binomial code as src/09 and src/10
BAND_A_LEVELS = ["N1", "N2", "L1", "L2"]
N_BINS = 10                              # calibration bins (equal-count)
OFTEN = 3                                # "seen often" = in at least 3 of the 5 mocks


def band_a_words(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    return con.execute("""
        SELECT entry_id, level, level_order, n_sets, n_tokens
        FROM mart_word_freq
        WHERE is_band_a
    """).df()


def plot_level_coverage(con: duckdb.DuckDBPyConnection) -> plt.Figure:
    """Share of each Band A level that appears in >= 1 and >= 3 of the 5 mocks."""
    words = band_a_words(con)
    stats = (words.assign(seen=words["n_sets"] >= 1, seen3=words["n_sets"] >= OFTEN)
             .groupby(["level_order", "level"])[["seen", "seen3"]].mean().mul(100)
             .reset_index().sort_values("level_order", ascending=False))
    y = np.arange(len(stats))
    height = 0.38

    fig, ax = new_figure()
    for offset, column, color, label in [(height / 2, "seen", BLUE, "in ≥ 1 of 5 mocks"),
                                         (-height / 2, "seen3", AQUA, f"in ≥ {OFTEN} of 5 mocks")]:
        bars = ax.barh(y + offset, stats[column], height=height - 0.04, color=color, label=label)
        ax.bar_label(bars, fmt="%.0f%%", padding=3, color=TEXT, fontsize=9)
    style_axes(ax, grid_axis="x")
    ax.set(yticks=y, yticklabels=stats["level"], xlim=(0, 105), xlabel="Share of the level's words (%)")
    set_title(ax, "Learn N1 to L1 in full; under half of L2 appears in any mock")
    ax.legend(frameon=False, loc="lower right")
    return fig


def loso_calibration(words: pd.DataFrame, presence: pd.DataFrame) -> pd.DataFrame:
    """For each held-out set: fit the prior per level on the other sets, predict, compare with reality."""
    sets = sorted(presence["set_id"].unique())
    rows = []
    for held_out in sets:
        train = presence[presence["set_id"] != held_out].groupby("entry_id").size()
        test = set(presence.loc[presence["set_id"] == held_out, "entry_id"])
        w = words.assign(x=words["entry_id"].map(train).fillna(0).astype(int))
        n = len(sets) - 1
        for _, group in w.groupby("level_order"):
            alpha, beta = eb.fit_beta_prior(group["x"].to_numpy(), n)
            rows.append(pd.DataFrame({
                "p_pred": eb.posterior_mean(group["x"], n, alpha, beta),
                "appeared": group["entry_id"].isin(test),
            }))
    return pd.concat(rows, ignore_index=True)


def plot_eb_calibration(con: duckdb.DuckDBPyConnection) -> plt.Figure:
    """Predicted P(appears in an unseen mock) vs observed rate, in equal-count bins, with 95% intervals."""
    presence = con.execute("""
        SELECT DISTINCT f.entry_id, f.set_id
        FROM fact_item_token AS f
        JOIN dim_word AS w ON w.entry_id = f.entry_id
        WHERE w.is_band_a
    """).df()
    pred = loso_calibration(band_a_words(con), presence)
    pred["bin"] = pd.qcut(pred["p_pred"], N_BINS, duplicates="drop")
    bins = pred.groupby("bin", observed=True).agg(p_pred=("p_pred", "mean"), observed=("appeared", "mean"),
                                                  n=("appeared", "size"))
    ci = 1.96 * np.sqrt(bins["observed"] * (1 - bins["observed"]) / bins["n"])
    brier = ((pred["p_pred"] - pred["appeared"]) ** 2).mean()

    fig, ax = new_figure(6, 5.4)
    ax.plot([0, 1], [0, 1], color=GRAY, linestyle="--", linewidth=1)
    ax.text(0.62, 0.55, "perfect calibration", color=MUTED, fontsize=9, rotation=0)
    ax.errorbar(bins["p_pred"], bins["observed"], yerr=ci, fmt="o", color=BLUE, ecolor=BLUE,
                elinewidth=1, capsize=3, markersize=7, markeredgecolor="white", markeredgewidth=1.5)
    ax.text(0.02, 0.93, f"LOSO, {len(pred):,} word-by-held-out-set pairs · Brier score {brier:.3f}",
            color=TEXT, fontsize=9, transform=ax.transAxes)
    style_axes(ax, grid_axis="both")
    ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Predicted P(word appears in the unseen mock)",
           ylabel="Observed share that appeared")
    set_title(ax, "P(next mock) on the cards is calibrated")
    return fig


def plot_nsets_fit(con: duckdb.DuckDBPyConnection) -> plt.Figure:
    """Observed number of words by sets-seen (0-5) vs the fitted Beta-binomial prior, per level."""
    words = band_a_words(con)
    n = con.execute("SELECT COUNT(DISTINCT set_id) FROM stg_answer_keys").fetchone()[0]
    x = np.arange(n + 1)
    fig, axes = new_figure(10, 3.6, ncols=len(BAND_A_LEVELS), sharey=True)
    for ax, level in zip(axes, BAND_A_LEVELS, strict=True):
        counts = words.loc[words["level"] == level, "n_sets"]
        alpha, beta = eb.fit_beta_prior(counts.to_numpy(), n)
        observed = counts.value_counts().reindex(x, fill_value=0)
        expected = len(counts) * betabinom.pmf(x, n, alpha, beta)
        ax.bar(x, observed, color=BLUE, width=0.7, label="observed")
        ax.plot(x, expected, "o", color=ORANGE, markersize=6, markeredgecolor="white", label="Beta-binomial fit")
        style_axes(ax)
        ax.set(xticks=x, xlabel="Mocks the word appears in")
        ax.set_title(f"{level} (alpha={alpha:.2f}, beta={beta:.2f})", fontsize=10, color=TEXT)
    axes[0].set_ylabel("Words")
    axes[-1].legend(frameon=False, loc="upper right", fontsize=8)
    fig.suptitle("The per-level prior follows the data: L2 piles up at 0, N1 at 5",
                 x=0.01, ha="left", fontsize=11, color=TEXT)
    return fig


def plot_zipf(con: duckdb.DuckDBPyConnection) -> plt.Figure:
    """Rank-frequency of every official word seen in the mocks, log-log, with a slope -1 reference."""
    freq = con.execute("""
        SELECT n_tokens
        FROM mart_word_freq
        WHERE n_tokens > 0
        ORDER BY n_tokens DESC
    """).df()["n_tokens"].to_numpy()
    rank = np.arange(1, len(freq) + 1)

    fig, ax = new_figure()
    ax.loglog(rank, freq[0] / rank, color=GRAY, linestyle="--", linewidth=1)
    ax.loglog(rank, freq, color=BLUE, linewidth=2)
    once = int((freq == 1).sum())
    ax.text(0.97, 0.9, f"{once} of {len(freq):,} words ({once / len(freq):.0%}) occur only once",
            ha="right", color=TEXT, fontsize=9, transform=ax.transAxes)
    ax.text(rank[30], freq[0] / rank[30] * 1.4, "Zipf slope -1", color=MUTED, fontsize=9)
    style_axes(ax, grid_axis="both")
    ax.set(xlabel="Rank (log)", ylabel="Occurrences in the 5 mocks (log)")
    set_title(ax, "A short head and a long tail: why a small, ordered deck pays off")
    return fig


def plot_loso_folds(con: duckdb.DuckDBPyConnection) -> plt.Figure:
    """Each held-out set as a thin line, the mean as a bold line: mock order vs level order."""
    results = pd.read_csv(REPORTS_DIR / "loso_results.csv")
    fig, ax = new_figure()
    for ranker, color, label in [("mock_freq", BLUE, "mock_freq"), ("level_only", AQUA, "level order")]:
        r = results[results["ranker"] == ranker].assign(cov=lambda d: d["token_coverage"] * 100)
        for _, fold in r.groupby("held_out"):
            ax.plot(fold["k"], fold["cov"], color=color, linewidth=1, alpha=0.35)
        mean = r.groupby("k")["cov"].mean()
        ax.plot(mean.index, mean, color=color, linewidth=2.5, marker="o", markersize=5, label=f"{label} (mean)")
    wide = results.pivot_table(index=["held_out", "k"], columns="ranker", values="token_coverage")
    wins = int((wide["mock_freq"] > wide["level_only"]).sum())
    ax.text(0.97, 0.06, f"mock_freq ahead in {wins} of {len(wide)} fold-by-K cells",
            ha="right", color=TEXT, fontsize=9, transform=ax.transAxes)
    style_axes(ax)
    ax.set(ylim=(0, 100), xticks=sorted(results["k"].unique()),
           xlabel="Top-K words learned", ylabel="Held-out token coverage (%)")
    set_title(ax, "Every held-out mock agrees: thin lines = single folds")
    ax.legend(frameon=False, loc="center right")
    return fig


if __name__ == "__main__":
    run(DOCS_DIR / "statistics", {
        "level_coverage": plot_level_coverage,
        "eb_calibration": plot_eb_calibration,
        "nsets_fit": plot_nsets_fit,
        "zipf": plot_zipf,
        "loso_folds": plot_loso_folds,
    })
