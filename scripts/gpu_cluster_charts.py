"""Charts for hugo/content/projects/gpu-cluster/.

Re-run after changing prices:
    python scripts/gpu_cluster_charts.py

Prices are October 2026 used-market asking prices, USD. FP64 figures are
spec-sheet peak *vector* FP64 (no FP64 tensor-core numbers), so every card is
compared on the same footing.
"""
import logging
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)

OUT = Path(__file__).resolve().parent.parent / "hugo/content/projects/gpu-cluster"

ACCENT = "#0071df"   # --accent
OTHER = "#8b9198"    # neutral for everything that isn't ours
INK = "#13161a"      # --text
MUTED = "#4e5358"    # --text-muted
GRID = "#dbdee1"     # --border
BG = "#fdfdfd"       # --bg

plt.rcParams.update({
    "font.family": ["IBM Plex Sans", "Helvetica", "Arial", "sans-serif"],
    "font.size": 11,
    "svg.fonttype": "none",
    "text.color": INK,
    "axes.labelcolor": MUTED,
    "axes.edgecolor": GRID,
    "xtick.color": MUTED,
    "ytick.color": INK,
    "figure.facecolor": BG,
    "axes.facecolor": BG,
})

# (name, FP64 TFLOPS, typical, low, high used price USD). October 2026 asking
# prices on eBay and used-GPU trackers (bestvaluegpu, gpudojo, dealhunter,
# pcprice.watch, Caladan Semi, compute.exchange; Q3 index for A100 80GB).
# low/high is the spread across sources, not a quartile range.
CARDS = [
    ("V100 16GB SXM2", 7.8, 140, 140, 230),
    ("V100 32GB SXM2", 7.8, 700, 650, 1000),
    ("A100 40GB SXM4", 9.7, 2500, 2350, 3000),
    ("A100 80GB SXM4", 9.7, 7000, 5000, 9500),
    ("H100 80GB SXM5", 33.5, 20000, 14000, 27000),
    ("RTX 3090", 0.56, 1300, 1100, 1600),
    ("RTX 4090", 1.29, 2900, 2800, 3000),
    ("RTX 5090", 1.64, 3800, 3800, 5900),
    ("L40S", 1.43, 7300, 6750, 8750),
]
PRICE = {c[0]: c[2:] for c in CARDS}

# Roughly 30 FP64 TFLOPS of hardware: (name, TFLOPS, card, count, extra USD, ours).
# V100: 4 cards + one 4-GPU NVLink carrier board (~$750). Everything else: cards only.
ENTRY = [
    ("4× V100 16GB + NVLink board", "V100 16GB SXM2", 4, 750, True),
    ("4× A100 40GB SXM4", "A100 40GB SXM4", 4, 0, False),
    ("1× H100 80GB SXM5", "H100 80GB SXM5", 1, 0, False),
    ("19× RTX 5090", "RTX 5090", 19, 0, False),
]
TFLOPS = {c[0]: c[1] for c in CARDS}


def style(ax):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def hbars(ax, labels, values, highlight, fmt, pad):
    colors = [ACCENT if h else OTHER for h in highlight]
    bars = ax.barh(labels, values, color=colors, height=0.62)
    ax.invert_yaxis()
    for bar, v, h in zip(bars, values, highlight):
        ax.text(bar.get_width() + pad, bar.get_y() + bar.get_height() / 2, fmt(v),
                va="center", fontsize=10.5, color=INK if h else MUTED,
                fontweight="bold" if h else "normal")
    for lbl, h in zip(ax.get_yticklabels(), highlight):
        if h:
            lbl.set_fontweight("bold")


def fp64_per_kusd():
    # Dot = typical price, whisker = spread of asking prices across sources.
    rows = sorted(((n, f / t * 1000, f / hi * 1000, f / lo * 1000)
                   for n, f, t, lo, hi in CARDS), key=lambda r: -r[1])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for y, (n, v, vlo, vhi) in enumerate(rows):
        ours = n == "V100 16GB SXM2"
        c = ACCENT if ours else OTHER
        ax.plot([vlo, vhi], [y, y], color=c, linewidth=2, solid_capstyle="round", zorder=2)
        for x in (vlo, vhi):
            ax.plot([x, x], [y - 0.18, y + 0.18], color=c, linewidth=2, zorder=2)
        ax.scatter(v, y, s=55, color=c, linewidths=0, zorder=3)
        ax.text(vhi * 1.12, y, f"{v:.1f}", va="center", fontsize=10.5,
                color=INK if ours else MUTED, fontweight="bold" if ours else "normal")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.get_yticklabels()[0].set_fontweight("bold")
    ax.invert_yaxis()
    style(ax)
    ax.set_xscale("log")
    ax.set_xlim(0.1, 110)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:g}"))
    ax.set_xlabel("FP64 TFLOPS per $1,000 (log scale; dot = typical price, line = price range)")
    fig.tight_layout()
    fig.savefig(OUT / "fp64-per-dollar.svg")
    plt.close(fig)


def entry_cost():
    rows = []
    for name, card, count, extra, ours in ENTRY:
        t, lo, hi = PRICE[card]
        rows.append((f"{name}  ({count * TFLOPS[card]:.0f} TFLOPS)",
                     count * t + extra, count * lo + extra, count * hi + extra, ours))
    fig, ax = plt.subplots(figsize=(8, 3.2))
    hbars(ax, [r[0] for r in rows], [r[1] for r in rows], [r[4] for r in rows],
          lambda v: "", 0)
    for y, (_, v, lo, hi, ours) in enumerate(rows):
        c = INK if ours else MUTED
        ax.plot([lo, hi], [y, y], color=c, linewidth=1.5, zorder=3)
        for x in (lo, hi):
            ax.plot([x, x], [y - 0.16, y + 0.16], color=c, linewidth=1.5, zorder=3)
        ax.text(max(hi, v) + 1500, y, f"${v:,.0f}", va="center", fontsize=10.5, color=c,
                fontweight="bold" if ours else "normal")
    style(ax)
    ax.set_xlabel("Cost of ~30 FP64 TFLOPS (USD; bar = typical, line = range)")
    ax.xaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"${x / 1000:,.0f}k" if x else "$0"))
    ax.set_xlim(0, 128000)
    fig.tight_layout()
    fig.savefig(OUT / "cost-30-tflops.svg")
    plt.close(fig)


def scale():
    # Peak FP64 of the whole machine. Public figures; GPU count × 7.8 or 9.7.
    rows = [
        ("University group, up to 4× V100 (shared)", 31.2, False),
        ("Our cluster: 8× V100, owned", 62.4, True),
        ("PPPL Traverse (184× V100)", 1435, False),
        ("NERSC Perlmutter (6,144× A100)", 59600, False),
    ]
    fig, ax = plt.subplots(figsize=(8, 3.1))
    hbars(ax, [r[0] for r in rows], [r[1] for r in rows], [r[2] for r in rows],
          lambda v: f"{v:,.0f}" if v >= 100 else f"{v:g}", 0)
    for t in ax.texts:  # log axis: offset labels multiplicatively
        x, y = t.get_position()
        t.set_position((x * 1.25, y))
    style(ax)
    ax.set_xscale("log")
    ax.set_xlim(1, 400000)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.set_xlabel("Peak FP64 TFLOPS of the whole machine (log scale)")
    fig.tight_layout()
    fig.savefig(OUT / "scale.svg")
    plt.close(fig)


def topology():
    # Read from `nvidia-smi topo -m`: NV2 inside each group, PCIe switch between them.
    groups = {"Group A": [0, 4, 6, 7], "Group B": [1, 2, 3, 5]}
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.4, 5.3)
    ax.axis("off")
    corners = [(0, 1), (1, 1), (0, 0), (1, 0)]
    for gi, (gname, ids) in enumerate(groups.items()):
        x0, y0 = 0.9 + gi * 5.2, 2.2
        pos = [(x0 + cx * 2.2, y0 + cy * 2.0) for cx, cy in corners]
        ax.add_patch(plt.Rectangle((x0 - 0.75, y0 - 0.65), 3.7, 3.3, facecolor="none",
                                   edgecolor=GRID, linewidth=1.2, zorder=0))
        ax.text(x0 - 0.65, y0 + 2.75, f"{gname}: NVLink, 47 GB/s per pair (measured)",
                fontsize=10, color=MUTED, va="bottom")
        for i in range(4):
            for j in range(i + 1, 4):
                ax.plot(*zip(pos[i], pos[j]), color=ACCENT, linewidth=2, zorder=1)
        for (x, y), gpu in zip(pos, ids):
            ax.add_patch(plt.Rectangle((x - 0.45, y - 0.3), 0.9, 0.6, facecolor=BG,
                                       edgecolor=INK, linewidth=1.2, zorder=2))
            ax.text(x, y, f"GPU {gpu}", ha="center", va="center", fontsize=10, zorder=3)
        ax.plot([x0 + 1.1, 5.0], [y0 - 0.65, 0.55], color=OTHER, linewidth=1.5,
                linestyle=(0, (4, 3)), zorder=1)
    ax.add_patch(plt.Rectangle((3.6, -0.05), 2.8, 0.6, facecolor=BG, edgecolor=OTHER,
                               linewidth=1.2))
    ax.text(5.0, 0.25, "PCIe switch → host", ha="center", va="center", fontsize=10,
            color=MUTED)
    ax.text(5.0, 1.15, "PCIe 3.0 x8: 6.6 GB/s (measured)", ha="center", fontsize=10, color=MUTED)
    fig.tight_layout()
    fig.savefig(OUT / "nvlink-topology.svg")
    plt.close(fig)


def nvlink_speedup():
    # Measured, one job sharded over one NVLink group of 4 vs the same job on 1 GPU.
    # 3D: JAX port of a 3D spectral turbulence code, nonlinear term split over GPUs.
    # 2D: our Hasegawa-Wakatani solver, slab-decomposed FFT. Both FP64.
    panels = [
        ("3D spectral turbulence code", ["64", "128", "256"], [1.5, 2.85, 3.3],
         "modes per direction (nmax)"),
        ("2D drift-wave turbulence solver", ["512²", "1024²", "2048²", "4096²"],
         [1.15, 1.42, 1.49, 1.78], "grid"),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.6), sharey=True,
                             gridspec_kw={"width_ratios": [3, 4]})
    for ax, (title, xs, ys, xlabel) in zip(axes, panels):
        bars = ax.bar(xs, ys, color=ACCENT, width=0.6)
        ax.axhline(4, color=OTHER, linewidth=1, linestyle=(0, (4, 3)))
        ax.axhline(1, color=GRID, linewidth=1, zorder=0)
        for b, v in zip(bars, ys):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.08, f"{v:g}×",
                    ha="center", va="bottom", fontsize=10.5, color=INK)
        ax.set_title(title, fontsize=11, loc="left", color=INK)
        ax.set_xlabel(xlabel)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(axis="x", length=0, colors=INK)
        ax.set_ylim(0, 4.4)
    axes[0].set_ylabel("Speed-up on 4 GPUs vs 1")
    axes[0].tick_params(axis="y", colors=MUTED)
    axes[1].text(len(panels[1][1]) - 0.5, 4.05, "perfect scaling", ha="right", va="bottom",
                 fontsize=9, color=MUTED)
    fig.tight_layout()
    fig.savefig(OUT / "nvlink-speedup.svg")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fp64_per_kusd()
    entry_cost()
    scale()
    topology()
    nvlink_speedup()
    print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
