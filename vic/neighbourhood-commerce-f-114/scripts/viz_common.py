#!/usr/bin/env python3
"""Shared design tokens and cartographic helpers for F-114 figures.

The palette and typefaces mirror Fusion Victoria's public editorial theme
(``data-theme="vic"``): deep purple ink, blue links, a lavender paper surface,
Newsreader display type and Outfit sans text. Data colours are additional and
chosen for colour-independent legibility.
"""
from __future__ import annotations

import os
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, "assets", "fonts", "static")

# Fusion Victoria editorial tokens, read from the deployed global stylesheet.
INK = "#32105A"
BLUE = "#003C71"
PAPER = "#F8F5FB"
WHITE = "#FFFFFF"
MUTED = "#54465F"
LINE = "#DED6E7"
ACCENT_GREY = "#A8A8AD"

# Data colours. Established/contemporary is a blue/terracotta pair that also
# separates in greyscale and for the common forms of colour blindness.
ESTABLISHED = "#003C71"
CONTEMPORARY = "#A34A38"
NEW_ACCESS = "#007A6A"
NEW_ACCESS_LIGHT = "#7FC8BC"
HYPOTHETICAL = "#C2185B"

# Sequential purple ramp for walking-distance bands.
BAND_COLORS = {
    "within_400m": "#3F007D",
    "400_800m": "#6A51A3",
    "800_1600m": "#9E9AC8",
    "beyond_1600m": "#DADAEB",
    "unresolved_network": "#D9D9D9",
}
BAND_LABELS = {
    "within_400m": "Within 400 m",
    "400_800m": "400–800 m",
    "800_1600m": "800–1,600 m",
    "beyond_1600m": "Beyond 1,600 m",
    "unresolved_network": "Unresolved network",
}
BAND_EDGES = {
    "within_400m": "#3F007D",
    "400_800m": "#6A51A3",
    "800_1600m": "#9E9AC8",
    "beyond_1600m": "#B9AED0",
    "unresolved_network": "#A8A8AD",
}

RETAIL_COLORS = {
    "supermarket": INK,
    "standalone_convenience": CONTEMPORARY,
    "distributed_grocery": CONTEMPORARY,
    "petrol_convenience": ACCENT_GREY,
}
RETAIL_MARKERS = {
    "supermarket": "o",
    "standalone_convenience": "s",
    "distributed_grocery": "s",
    "petrol_convenience": "D",
}
RETAIL_LABELS = {
    "supermarket": "Supermarket",
    "standalone_convenience": "Standalone convenience shop",
    "distributed_grocery": "Distributed convenience shop",
    "petrol_convenience": "Petrol-associated convenience",
}


def register_fonts() -> None:
    for name in os.listdir(FONT_DIR):
        if name.lower().endswith(".ttf"):
            fm.fontManager.addfont(os.path.join(FONT_DIR, name))


def set_style() -> None:
    register_fonts()
    plt.rcParams.update({
        "font.family": "Outfit",
        "font.sans-serif": ["Outfit", "DejaVu Sans"],
        "font.serif": ["Newsreader", "DejaVu Serif"],
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.edgecolor": LINE,
        "axes.linewidth": 0.8,
        "figure.facecolor": WHITE,
        "axes.facecolor": WHITE,
        "savefig.facecolor": WHITE,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.08,
        "legend.frameon": False,
        "figure.dpi": 100,
        "svg.fonttype": "path",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })


def title_block(fig, kicker: str, title: str, subtitle: str | None = None,
                x: float = 0.055, y: float = 0.965, title_size: float = 23,
                subtitle_size: float = 11, width: float = 0.9) -> None:
    fig.text(x, y, kicker.upper(), family="Outfit", size=8.5, weight="bold",
             color=BLUE, ha="left", va="top")
    fig.text(x, y - 0.032, title, family="Newsreader", size=title_size,
             weight="bold", color=INK, ha="left", va="top")
    if subtitle:
        wrapped = textwrap.fill(subtitle, width=118)
        fig.text(x, y - 0.032 - (title_size / 620), wrapped, family="Outfit",
                 size=subtitle_size, color=MUTED, ha="left", va="top",
                 linespacing=1.3)


def attribution(fig, text: str, x: float = 0.055, y: float = 0.018,
                size: float = 6.6) -> None:
    fig.text(x, y, text, family="Outfit", size=size, color=MUTED,
             ha="left", va="bottom", linespacing=1.35)


def source_note(fig, text: str, x: float = 0.945, y: float = 0.018,
                size: float = 6.6) -> None:
    fig.text(x, y, text, family="Outfit", size=size, color=MUTED,
             ha="right", va="bottom", linespacing=1.35)


def north_arrow(ax, x: float = 0.925, y: float = 0.905, size: float = 0.055) -> None:
    """Draw a simple north arrow in axes coordinates."""
    ax.annotate(
        "", xy=(x, y + size), xytext=(x, y),
        xycoords="axes fraction", arrowprops=dict(arrowstyle="-|>", color=INK,
                                                  linewidth=1.6, mutation_scale=12),
        zorder=20,
    )
    ax.text(x, y + size + 0.012, "N", transform=ax.transAxes, ha="center",
            va="bottom", family="Outfit", size=9, weight="bold", color=INK,
            zorder=20)


def scale_bar(ax, length_m: int, x: float = 0.07, y: float = 0.07,
              height_m: float | None = None, label: str | None = None) -> None:
    """Draw a metric scale bar in data coordinates (projected CRS)."""
    if height_m is None:
        height_m = max(40, length_m * 0.025)
    x0, y0 = ax.transLimits.inverted().transform((x, y))
    # Alternating blocks give a clear scale without relying on colour.
    n = 4
    seg = length_m / n
    for i in range(n):
        ax.add_patch(Rectangle(
            (x0 + i * seg, y0), seg, height_m,
            facecolor=INK if i % 2 == 0 else WHITE,
            edgecolor=INK, linewidth=0.7, zorder=19,
        ))
    ax.text(x0, y0 + height_m * 1.9, label or f"{length_m / 1000:g} km",
            family="Outfit", size=8, color=INK, ha="left", va="bottom", zorder=20)


def add_map_frame(ax) -> None:
    for spine in ax.spines.values():
        spine.set_color(LINE)
        spine.set_linewidth(0.8)
    ax.set_xticks([])
    ax.set_yticks([])


def save_figure(fig, outbase: str, formats: tuple[str, ...] = ("png", "pdf", "svg"),
                dpi: int = 300) -> list[str]:
    os.makedirs(os.path.dirname(outbase), exist_ok=True)
    written = []
    for fmt in formats:
        path = f"{outbase}.{fmt}"
        fig.savefig(path, format=fmt, dpi=dpi,
                    bbox_inches="tight", pad_inches=0.1,
                    facecolor=fig.get_facecolor())
        written.append(path)
    return written


def format_pct(value: float, digits: int = 1) -> str:
    if 0 < abs(value) < 0.001:
        return f"{value * 100:.2f}%"
    return f"{value * 100:.{digits}f}%"


def fmt_int(value: float) -> str:
    return f"{value:,.0f}"
