"""Common plotting style and asset export helpers for blog mini-experiments."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from matplotlib.figure import Figure

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_IMG_ROOT = REPO_ROOT / "assets" / "img"

# Blog theme palette (matches Hydejack accent_color & theme_color in _config.yml)
PALETTE = {
    "teal": "#4fb1ba",      # primary accent
    "navy": "#193747",      # sidebar dark navy
    "coral": "#e06c75",     # contrast highlight / error / failure cases
    "amber": "#d99b26",     # secondary highlight
    "slate": "#64748b",     # neutral baseline
    "light_teal": "#a8dce0",
}

COLOR_CYCLE = [
    PALETTE["teal"],
    PALETTE["navy"],
    PALETTE["coral"],
    PALETTE["amber"],
    PALETTE["slate"],
]


def apply_style() -> None:
    """Apply clean publication/blog-ready Matplotlib styling."""
    import matplotlib.pyplot as plt
    from cycler import cycler

    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 200,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.12,
            "svg.fonttype": "none",  # keep text crisp and selectable in SVG
            "font.family": "sans-serif",
            "font.sans-serif": [
                "AppleSDGothicNeo",
                "Noto Sans KR",
                "Noto Sans",
                "Helvetica",
                "Arial",
                "DejaVu Sans",
            ],
            "axes.unicode_minus": False,
            "axes.prop_cycle": cycler(color=COLOR_CYCLE),
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#334155",
            "axes.linewidth": 0.9,
            "axes.labelsize": 11,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.grid": True,
            "grid.color": "#e2e8f0",
            "grid.linestyle": "--",
            "grid.linewidth": 0.7,
            "grid.alpha": 0.8,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "legend.frameon": False,
            "legend.fontsize": 10,
        }
    )


def asset_dir(category: str, note_slug: str) -> Path:
    """Return (and create) assets/img/<category>/<note_slug>/."""
    target = ASSETS_IMG_ROOT / category / note_slug
    target.mkdir(parents=True, exist_ok=True)
    return target


def save_fig(
    fig: Figure,
    category: str,
    note_slug: str,
    filename: str,
) -> Path:
    """Save a Matplotlib figure directly to assets/img/<category>/<note_slug>/<filename>."""
    out_path = asset_dir(category, note_slug) / filename
    fig.savefig(out_path)
    print(f"[saved] /{out_path.relative_to(REPO_ROOT).as_posix()}")
    return out_path
