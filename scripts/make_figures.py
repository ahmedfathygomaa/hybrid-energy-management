"""Draw the README figures from results/*.csv (no model, data set or checkpoint is needed).

Usage:  python scripts/make_figures.py
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
INK, SUB, GRID, GREY = "#191919", "#666666", "#e6e6e6", "#b8b8b8"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": INK,
                     "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
                     "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left", "savefig.dpi": 160, "savefig.facecolor": "white"})


def read(name):
    with open(ROOT / "results" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(fig, name):
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=.15)
    plt.close(fig)
    print(name)


def bars(ax, names, values, colors, title, err=None):
    y = range(len(names))[::-1]
    ax.barh(y, values, height=.56, color=colors, zorder=2)
    if err:
        ax.errorbar(values, y, xerr=err, fmt="none", ecolor=INK, elinewidth=1, zorder=3)
    for i, v, e in zip(y, values, err or [0] * len(values)):
        ax.text(v + e + .18, i, f"{v:.2f}", va="center")
    ax.set(yticks=list(y), yticklabels=names, xlabel="Saving vs. no battery (%)", title=title, xlim=(0, max(values) * 1.13))
    ax.grid(axis="x", color=GRID, lw=.8, zorder=0)
    ax.tick_params(length=0)


def savings():
    show = [("Perfect-information bound (not implementable)", "Perfect information\n(upper bound)", GREY), ("Time-aware reserve rule", "Time-aware reserve rule\n(no forecast, no NN, no RL)", ORANGE),
            ("MPC (neural forecast, no RL)", "MPC with neural forecast\n(no RL)", AQUA), ("Hierarchical MPC + PPO (hybrid)", "Hybrid: MPC + PPO", BLUE), ("Adaptive rule", "Adaptive rule", GREY)]
    d = {(r["cohort"][6], r["system"]): float(r["saving_pct"]) for r in read("ideal_zero_shot.csv")}
    fig, ax = plt.subplots(1, 2, figsize=(12, 3.7), sharey=True, sharex=True)
    for a, k, t in zip(ax, "RS", ("Cohort R: 8 homes, real power (primary)", "Cohort S: 51 homes, apparent power (replication)")):
        bars(a, [n for _, n, _ in show], [d[k, s] for s, _, _ in show], [c for *_, c in show], t)
    ax[0].set_xlim(0, 15)
    fig.suptitle("Independent validation on IDEAL: the three main systems save practically the same (simulated bills)", x=.01, ha="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    save(fig, "savings_ideal.png")


def equivalence():
    rows = read("hybrid_differences_all_datasets.csv")
    fig, ax = plt.subplots(1, 2, figsize=(12, 3.7), sharey=True, sharex=True)
    for a, c, t in zip(ax, ("Hybrid - MPC without RL", "Hybrid - reserve rule"), ("Hybrid − MPC without RL", "Hybrid − time-aware reserve rule")):
        z = [r for r in rows if r["comparison"] == c]
        a.axvspan(-.25, .25, color=GRID, alpha=.6, lw=0)
        a.axvline(0, color=SUB, lw=1)
        for i, r in enumerate(z[::-1]):
            m, lo, hi = (float(r[x]) for x in ("difference_eur_per_month", "ci95_low", "ci95_high"))
            col = ORANGE if "apparent" in r["data"] else BLUE
            a.plot([lo, hi], [i, i], color=col, lw=2, solid_capstyle="round")
            a.plot(m, i, "o", color=col, ms=9, mec="white", mew=1.5)
            a.text(m, i + .2, f"{m:+.3f}".replace("-", "−"), ha="center", va="bottom", fontsize=9, bbox=dict(fc="#f0f0f0", ec="none", pad=.6))
        a.set(yticks=range(len(z)), yticklabels=[r["data"].replace(" (", "\n(").replace("phase 5", "phase 5, B2 hybrid") for r in z[::-1]], ylim=(-.5, len(z) - .3), xlabel="€ per month (negative: hybrid cheaper)", title=t)
        a.tick_params(length=0)
    fig.suptitle("Every 95% interval contains zero: superiority of the hybrid is not shown", x=.01, ha="left", fontsize=12, fontweight="bold")
    fig.legend(handles=[Line2D([], [], color=BLUE, lw=2, marker="o", label="Active / real power"), Line2D([], [], color=ORANGE, lw=2, marker="o", label="Apparent power"),
                        plt.Rectangle((0, 0), 1, 1, color=GRID, alpha=.6, label="±0.25 €/month equivalence margin")], loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(.55, -.07))
    fig.tight_layout()
    save(fig, "equivalence.png")


def sealed():
    show = [("Perfect-information bound (not implementable)", "Perfect information (upper bound)", GREY), ("Adaptive rule", "Adaptive rule (no learning)", ORANGE), ("LightGBM + PPO", "LightGBM + PPO", BLUE), ("PPO without forecast", "PPO without forecast", BLUE),
            ("Fixed rule", "Fixed rule (no learning)", ORANGE), ("Peak-focused TCN + PPO (hybrid at that stage)", "Hybrid of that stage: TCN + PPO", BLUE), ("TCN + TQC", "TCN + TQC", BLUE)]
    d = {r["system"]: r for r in read("uci_sealed_test.csv")}
    fig, ax = plt.subplots(figsize=(8.6, 3.7))
    bars(ax, [n for _, n, _ in show], [float(d[s]["saving_pct"]) for s, *_ in show], [c for *_, c in show], "Sealed UCI test (last 5%, 72 days, opened once): a simple rule beat the hybrid", [float(d[s]["saving_seed_sd"]) for s, *_ in show])
    ax.title.set_position((-.4, 1)); ax.set_title(ax.get_title(loc="left"), loc="left", x=-.42)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c, label=l) for c, l in ((BLUE, "Uses RL"), (ORANGE, "Rule, no learning"), (GREY, "Bound"))], frameon=False, loc="lower right", title="Line: ± SD over 5 seeds", title_fontsize=9, fontsize=9, bbox_to_anchor=(1.22, 0))
    save(fig, "sealed_test.png")


def architecture():
    fig, ax = plt.subplots(figsize=(13, 5.4))
    ax.set(xlim=(0, 15), ylim=(0, 6.2)); ax.axis("off")

    def box(x, y, w, h, title, body, c):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=.02,rounding_size=.12", fc=c + "16", ec=c, lw=1.5))
        n = body.count("\n") + 1
        ax.text(x + w / 2, y + h / 2 + .13 * n, title, ha="center", va="center", fontweight="bold", fontsize=9.5)
        ax.text(x + w / 2, y + h / 2 - .17, body, ha="center", va="center", fontsize=8.5, color=SUB, linespacing=1.35)

    def arrow(a, b, t="", at=None, ha="center"):
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=SUB, lw=1.4, shrinkA=0, shrinkB=0))
        if t:
            ax.text(*at, t, ha=ha, va="center", fontsize=8.5)

    box(.1, 3.6, 2.2, 1.5, "Inputs", "past load, calendar,\n28-day profile", "#8c8c8c")
    box(3.1, 4.4, 2.5, 1.25, "Quantile neural net", "next 24 h: 96 slots\n× 7 quantiles", BLUE)
    box(3.1, 2.8, 2.5, 1.1, "Minute network", "first 30 minutes", BLUE)
    box(6.3, 4.4, 2.3, 1.25, "Calibration", "conformal,\npast 56 days", BLUE)
    box(9.3, 3.6, 2.4, 1.6, "Explicit MPC", "energy reserve and\ngrid target, every 15 min", AQUA)
    box(12.5, 3.6, 2.4, 1.6, "Battery and grid", "1-min tracking,\n5 kWh / 2.5 kW limits", "#8c8c8c")
    box(8.6, .5, 3.8, 1.45, "PPO agent", "every 4 h: adjusts peak target, reserve,\nrisk level, discharge slope, charge level", ORANGE)
    arrow((2.35, 4.6), (3.05, 4.95)); arrow((2.35, 3.95), (3.05, 3.5)); arrow((5.65, 5.02), (6.25, 5.02)); arrow((8.65, 4.85), (9.25, 4.6), "quantiles", (9.2, 5.42))
    arrow((5.65, 3.35), (9.25, 3.95), "first two slots", (6.35, 3.22)); arrow((11.75, 4.4), (12.45, 4.4), "target", (12.1, 4.62))
    arrow((10.5, 2.0), (10.5, 3.55), "setting\ncorrections", (10.62, 2.75), "left"); arrow((13.7, 3.55), (12.45, 1.3), "state of charge,\nmonthly peak", (13.35, 2.2), "left"); arrow((7.3, 4.35), (8.95, 2.0), "forecast summary", (8.0, 2.55), "right")
    ax.text(.1, 1.15, "With a zero PPO action the system is exactly the MPC,\nso the contribution of RL can be measured on its own.\nThe reserve rule drops the forecast, the networks and PPO.", fontsize=9, va="center", linespacing=1.5)
    ax.text(5.85, 5.95, "Supervised learning (frozen)", ha="center", fontweight="bold", color=INK); ax.text(10.5, .18, "Reinforcement learning", ha="center", fontweight="bold", color=INK)
    save(fig, "architecture.png")


if __name__ == "__main__":
    architecture(); savings(); equivalence(); sealed()
