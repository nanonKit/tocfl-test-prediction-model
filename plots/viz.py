# Shared helpers for every plot script in plots/: paths, DB access, one palette, one look.

import importlib.util
from collections.abc import Callable
from pathlib import Path
from types import ModuleType

import duckdb
import matplotlib.pyplot as plt
import yaml

ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "docs"
REPORTS_DIR = ROOT / "reports"

# Categorical slots in fixed order (validated palette: CVD dE >= 12.6 for the first 3)
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
GRAY = "#9c9c9c"                          # baselines and reference lines, never a series hue
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
SEQUENTIAL = "Blues"                      # one hue, light -> dark, for magnitudes (heatmaps)

# Chinese labels (topic names): first font found wins — Windows, then Linux/macOS, then a Latin fallback
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC", "PingFang TC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

Plot = Callable[[duckdb.DuckDBPyConnection], plt.Figure]


def load_yaml(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_src(module_name: str) -> ModuleType:
    """Import a helper from src/ (e.g. eb.py) without putting src/ on sys.path."""
    spec = importlib.util.spec_from_file_location(module_name, ROOT / "src" / f"{module_name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def new_figure(width: float = 8, height: float = 4.8, ncols: int = 1, **kwargs) -> tuple[plt.Figure, plt.Axes]:
    return plt.subplots(1, ncols, figsize=(width, height), dpi=150, **kwargs)


def style_axes(ax: plt.Axes, grid_axis: str = "y") -> None:
    """Recessive frame: no top/right spines, light grid, muted ticks."""
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=MUTED, labelcolor=TEXT)


def set_title(ax: plt.Axes, title: str) -> None:
    """Left-aligned title that states the finding, not the chart type."""
    ax.set_title(title, loc="left", fontsize=11, color=TEXT)


def save(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    print(f"  saved {path.relative_to(ROOT).as_posix()}")


def run(out_dir: Path, figures: dict[str, Plot]) -> None:
    """Open the database read-only once, draw every figure, save each as <out_dir>/<name>.png."""
    db_path = ROOT / load_yaml(ROOT / "config" / "paths.yaml")["duckdb_path"]
    with duckdb.connect(str(db_path), read_only=True) as con:
        for name, plot in figures.items():
            save(plot(con), out_dir / f"{name}.png")
