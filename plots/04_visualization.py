# docs/visualization/: which exam parts are heaviest, how alike are the mocks, do topics matter?

import duckdb
import matplotlib.pyplot as plt
import numpy as np

from viz import (
    AQUA,
    BLUE,
    DOCS_DIR,
    ORANGE,
    SEQUENTIAL,
    TEXT,
    new_figure,
    run,
    set_title,
    style_axes,
)

SECTION_LABEL = {"listening": "L", "reading": "R"}
CLOSE_POINTS = 10                        # "close to the average" for the topic chart


def plot_vocab_load_by_part(con: duckdb.DuckDBPyConnection) -> plt.Figure:
    """Two panels on one shared y-axis (no dual axis): tokens per item, and share above Band A."""
    parts = con.execute("""
        SELECT
            f.section,
            f.part,
            i.part_name,
            COUNT(*) * 1.0 / COUNT(DISTINCT f.item_id)                  AS tokens_per_item,
            100.0 * COUNT(*) FILTER (WHERE w.level_order >= 5) / COUNT(*) AS pct_above_band_a
        FROM fact_item_token AS f
        JOIN dim_word AS w ON w.entry_id = f.entry_id
        JOIN (SELECT DISTINCT section, part, part_name FROM dim_item) AS i
            ON i.section = f.section AND i.part = f.part
        GROUP BY f.section, f.part, i.part_name
        ORDER BY f.section DESC, f.part DESC
    """).df()
    labels = [f"{SECTION_LABEL[s]}{p} {n}" for s, p, n in zip(parts["section"], parts["part"], parts["part_name"],
                                                               strict=True)]
    colors = [BLUE if s == "reading" else AQUA for s in parts["section"]]
    y = np.arange(len(parts))

    fig, (left, right) = new_figure(10, 4.8, ncols=2, sharey=True, gridspec_kw={"width_ratios": [3, 2]})
    for ax, column, fmt, xlabel in [(left, "tokens_per_item", "%.0f", "Vocabulary tokens per question"),
                                    (right, "pct_above_band_a", "%.1f%%", "Tokens above Band A (%)")]:
        bars = ax.barh(y, parts[column], color=colors, height=0.7)
        ax.bar_label(bars, fmt=fmt, padding=3, color=TEXT, fontsize=9)
        style_axes(ax, grid_axis="x")
        ax.set_xlabel(xlabel)
        ax.margins(x=0.15)
    left.set(yticks=y, yticklabels=labels)
    fig.suptitle("Reading Part 5 is the heaviest part: long texts and the most words above Band A",
                 x=0.01, ha="left", fontsize=11, color=TEXT)
    return fig


def plot_set_overlap(con: duckdb.DuckDBPyConnection) -> plt.Figure:
    """Jaccard overlap of the Band A words used by each pair of mocks (diagonal = 1)."""
    pairs = con.execute("""
        WITH set_words AS (
            SELECT DISTINCT f.set_id, f.entry_id
            FROM fact_item_token AS f
            JOIN dim_word AS w ON w.entry_id = f.entry_id
            WHERE w.is_band_a
        )
        SELECT
            a.set_id AS set_a,
            b.set_id AS set_b,
            COUNT(*) FILTER (WHERE a.entry_id = b.entry_id) * 1.0
              / (COUNT(DISTINCT a.entry_id) + COUNT(DISTINCT b.entry_id)
                 - COUNT(*) FILTER (WHERE a.entry_id = b.entry_id))     AS jaccard
        FROM set_words AS a
        JOIN set_words AS b ON TRUE
        GROUP BY a.set_id, b.set_id
    """).df()
    matrix = pairs.pivot(index="set_a", columns="set_b", values="jaccard")
    off_diag = matrix.to_numpy()[~np.eye(len(matrix), dtype=bool)]

    fig, ax = new_figure(6, 5.2)
    shown = matrix.mask(np.eye(len(matrix), dtype=bool))             # diagonal (= 1) would dominate the scale
    ax.imshow(shown, cmap=SEQUENTIAL, vmin=0, vmax=1)
    for i in range(len(matrix)):
        for j in range(len(matrix)):
            ax.text(j, i, "—" if i == j else f"{matrix.iloc[i, j]:.2f}", ha="center", va="center",
                    fontsize=10, color=TEXT)
    ax.set(xticks=range(len(matrix)), yticks=range(len(matrix)),
           xticklabels=matrix.columns, yticklabels=matrix.index)
    ax.tick_params(length=0, labelcolor=TEXT)
    for side in ax.spines.values():
        side.set_visible(False)
    set_title(ax, f"Any two mocks share only {off_diag.min():.2f} to {off_diag.max():.2f} of their words")
    return fig


def plot_topic_coverage(con: duckdb.DuckDBPyConnection) -> plt.Figure:
    """Share of each official topic's Band A words that appear in any mock."""
    topics = con.execute("""
        SELECT
            COALESCE(topic, '(none)')                                     AS topic,
            COUNT(*)                                                      AS n_words,
            100.0 * COUNT(*) FILTER (WHERE n_sets > 0) / COUNT(*)         AS pct_seen
        FROM mart_word_freq
        WHERE is_band_a
        GROUP BY ALL
        ORDER BY pct_seen
    """).df()
    overall = con.execute("""
        SELECT 100.0 * COUNT(*) FILTER (WHERE n_sets > 0) / COUNT(*) FROM mart_word_freq WHERE is_band_a
    """).fetchone()[0]
    y = np.arange(len(topics))

    fig, ax = new_figure(8, 5.2)
    ax.barh(y, topics["pct_seen"], color=BLUE, height=0.7)
    for row, (pct, n) in enumerate(zip(topics["pct_seen"], topics["n_words"], strict=True)):
        ax.text(102, row, f"{pct:.0f}%  (n={n})", va="center", color=TEXT, fontsize=9)   # label column, clear of bars
    ax.axvline(overall, color=ORANGE, linestyle="--", linewidth=1.2)
    ax.text(overall, len(topics) - 0.3, f"all Band A {overall:.0f}%", ha="center", color=TEXT, fontsize=9)
    style_axes(ax, grid_axis="x")
    ax.set(yticks=y, yticklabels=topics["topic"], xlim=(0, 125), xticks=range(0, 101, 20),
           xlabel="Words seen in any mock (%)")
    close = int(((topics["pct_seen"] - overall).abs() <= CLOSE_POINTS).sum())
    set_title(ax, f"Topic is a weak signal: {close} of {len(topics)} topics are within "
                  f"{CLOSE_POINTS} points of the average")
    return fig


if __name__ == "__main__":
    run(DOCS_DIR / "visualization", {
        "vocab_load_by_part": plot_vocab_load_by_part,
        "set_overlap_heatmap": plot_set_overlap,
        "topic_coverage": plot_topic_coverage,
    })
