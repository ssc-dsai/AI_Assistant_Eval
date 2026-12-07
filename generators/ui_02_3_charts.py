"""Draw the UI-02.3 charts. Values sit on or between visible gridlines so that 1% accuracy is possible."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter, MultipleLocator

from common import test_dir

D = test_dir("UI-02.3") / "input"
BLUE, ORANGE, AQUA, VIOLET, INK, MUTED = "#257de0", "#f47230", "#00b894", "#6a4ce2", "#191919", "#666666"
plt.rcParams.update({"font.family": "Helvetica", "font.size": 12, "axes.edgecolor": "#999", "axes.labelcolor": INK, "text.color": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True})


def line():
    q = ["Q1", "Q2", "Q3", "Q4"]
    s = {"Series A": ([62, 70, 84, 78], BLUE, "o"), "Series B": ([54, 66, 60, 72], ORANGE, "s"), "Series C": ([40, 46, 52, 50], VIOLET, "^")}
    fig, ax = plt.subplots(figsize=(10, 6.6))
    for name, (v, c, m) in s.items():
        ax.plot(q, v, color=c, marker=m, lw=2, ms=8, label=name)
        ax.annotate(name, (3, v[-1]), xytext=(12, -4), textcoords="offset points")
    ax.set(ylim=(30, 90), ylabel="Service requests (thousands)")
    ax.yaxis.set_major_locator(MultipleLocator(10)); ax.yaxis.set_minor_locator(MultipleLocator(2))
    ax.grid(axis="y", which="major", color="#bbb", lw=.8); ax.grid(axis="y", which="minor", color="#e6e6e6", lw=.6)
    ax.set_title("Service requests by quarter, fiscal year 2025-26", loc="left", fontweight="bold", pad=14)
    ax.legend(frameon=False, loc="upper left", ncols=3); ax.margins(x=.1)
    fig.tight_layout(); fig.savefig(D / "a-line-chart.png", dpi=180); plt.close(fig)


def bars():
    fy = ["FY2023", "FY2024", "FY2025", "FY2026"]
    seg = {"Hardware": ([30, 28, 35, 38], BLUE), "Cloud services": ([15, 24, 30, 42], ORANGE), "Licences": ([25, 26, 20, 28], AQUA), "Support": ([20, 17, 25, 12], VIOLET)}
    fig, ax = plt.subplots(figsize=(10, 7)); base = np.zeros(4)
    for name, (v, c) in seg.items():
        ax.bar(fy, v, .5, bottom=base, color=c, label=name, edgecolor="white", linewidth=1.5); base += v
    ax.set(ylim=(0, 130), ylabel="Spending ($ millions)")
    ax.yaxis.set_major_locator(MultipleLocator(10)); ax.yaxis.set_minor_locator(MultipleLocator(2))
    ax.grid(axis="y", which="major", color="#bbb", lw=.8); ax.grid(axis="y", which="minor", color="#e9e9e9", lw=.6)
    h, l = ax.get_legend_handles_labels(); ax.legend(h[::-1], l[::-1], framealpha=1, edgecolor="white", loc="upper left")
    ax.set_title("IT spending by category", loc="left", fontweight="bold", pad=14)
    fig.tight_layout(); fig.savefig(D / "b-stacked-bars.png", dpi=180); plt.close(fig)


def scatter():
    r = np.random.default_rng(2303)
    x = r.uniform(3, 97, 70); y = 10 ** (0.9 + 0.006 * x + r.normal(0, .13, 70))
    ox, oy = [20, 45, 80], [3000, 700, 9000]
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.scatter(np.r_[x, ox], np.r_[y, oy], s=46, color=BLUE, edgecolor="white", linewidth=1)
    ax.set_yscale("log"); ax.set(xlim=(0, 100), ylim=(1, 20000), xlabel="Concurrent users", ylabel="Response time (ms, logarithmic scale)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}")); ax.xaxis.set_major_locator(MultipleLocator(10)); ax.xaxis.set_minor_locator(MultipleLocator(5))
    ax.grid(which="major", color="#bbb", lw=.8); ax.grid(which="minor", color="#e6e6e6", lw=.6)
    ax.set_title("Response time against concurrent users", loc="left", fontweight="bold", pad=14)
    fig.tight_layout(); fig.savefig(D / "c-log-scatter.png", dpi=180); plt.close(fig)
    print("largest ordinary point:", y.max())


if __name__ == "__main__":
    line(); bars(); scatter()
