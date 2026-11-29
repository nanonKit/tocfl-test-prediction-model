# docs/data_modeling/: how much data survives each pipeline step (the ERD is mermaid in the README).

import duckdb
import matplotlib.pyplot as plt
import numpy as np

from viz import BLUE, DOCS_DIR, GRAY, TEXT, new_figure, run, set_title, style_axes


def plot_data_quality_funnel(con: duckdb.DuckDBPyConnection) -> plt.Figure:
    """Tokens kept at each step, from CKIP output to tokens matched to the official word list."""
    counts = con.execute("""
        WITH matched AS (
            SELECT COUNT(DISTINCT (source, set_id, section, part, q_no, seq, token_idx)) AS n
            FROM int_token_vocab
            WHERE match_method <> 'unmatched'
        )
        SELECT
            COUNT(*)                                            AS all_tokens,
            COUNT(*) FILTER (WHERE token_class <> 'punct')      AS not_punct,
            COUNT(*) FILTER (WHERE token_class = 'word')        AS words,
            (SELECT n FROM matched)                             AS matched,
            COUNT(*) FILTER (WHERE token_class = 'name')        AS names,
            COUNT(*) FILTER (WHERE token_class = 'number')      AS numbers,
            COUNT(*) FILTER (WHERE token_class = 'foreign')     AS foreign_
        FROM stg_tokens
    """).df().iloc[0]
    steps = [
        ("CKIP tokens", counts["all_tokens"], ""),
        ("minus punctuation", counts["not_punct"], ""),
        ("minus names, numbers, Latin", counts["words"],
         f"{counts['names']} names · {counts['numbers']} numbers · {counts['foreign_']} Latin"),
        ("matched to official list", counts["matched"],
         f"{counts['matched'] / counts['words']:.1%} of word tokens (exact or 2-part split)"),
    ]
    y = np.arange(len(steps))[::-1]

    fig, ax = new_figure(8, 4)
    for row, (label, n, note) in zip(y, steps, strict=True):
        ax.barh(row, n, color=BLUE if label.startswith("matched") else GRAY, height=0.45)
        ax.text(n + 200, row, f"{n:,}", va="center", color=TEXT, fontsize=9)
        if note:
            ax.text(200, row - 0.38, note, va="center", color=TEXT, fontsize=8)
    style_axes(ax, grid_axis="x")
    ax.xaxis.set_major_formatter("{x:,.0f}")
    ax.set(yticks=y, yticklabels=[s[0] for s in steps], ylim=(-0.8, len(steps) - 0.5),
           xlim=(0, counts["all_tokens"] * 1.15),
           xlabel="Tokens")
    set_title(ax, "98% of word tokens reach the model; drops are by design, not by error")
    return fig


if __name__ == "__main__":
    run(DOCS_DIR / "data_modeling", {"data_quality_funnel": plot_data_quality_funnel})
