"""Report figures as PNG bytes, drawn only from the results dict.

Reproducibility (reruns must be byte-identical): matplotlib is reset to its built-in
defaults (so no local matplotlibrc leaks in), uses the bundled DejaVu Sans font and the Agg
renderer, and the PNG "Software" metadata is dropped. With a locked matplotlib version the
bytes are stable.

Colour: the three contestants take the first three slots of a CVD-validated categorical
palette (all-pairs check passes for three slots). Two of them are below 3:1 contrast on
white, so every figure also has a marker shape per model, a legend, and a table view
(the markdown table next to it).
"""

from __future__ import annotations

import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
MARKERS = ["o", "s", "D", "^", "v", "P", "X", "*"]
TEXT, TEXT_2, GRID, REF = "#191919", "#666666", "#e6e6e6", "#999999"
GRADER_2 = "#6a4ce2"  # violet: not a contestant colour, so graders never read as models
DPI = 150


def _style() -> None:
    matplotlib.rcdefaults()
    matplotlib.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "text.color": TEXT,
            "axes.labelcolor": TEXT_2,
            "axes.edgecolor": GRID,
            "axes.titlesize": 10,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "xtick.color": TEXT_2,
            "ytick.color": TEXT_2,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "legend.frameon": False,
            "path.simplify": False,
            "svg.hashsalt": "namesake",
        }
    )


def model_style(models: list[str]) -> dict[str, tuple[str, str]]:
    """Fixed colour + marker per contestant, by its position in the configured list."""
    return {m: (PALETTE[i % len(PALETTE)], MARKERS[i % len(MARKERS)]) for i, m in enumerate(models)}


def _png(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=DPI, metadata={"Software": None})
    plt.close(fig)
    return buf.getvalue()


def _title_with_legend(ax, title: str, ncol: int) -> None:
    """Legend in one row directly above the plot, title above the legend (no overlap)."""
    if not ax.get_legend_handles_labels()[0]:
        ax.set_title(title)
        return
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(0, 1.0),
        ncol=max(ncol, 1),
        fontsize=8,
        borderaxespad=0.2,
        handletextpad=0.3,
        columnspacing=1.2,
    )
    ax.set_title(title, pad=24)


def _ci(results: dict) -> str:
    return f"{100 * results['design']['bootstrap']['ci_level']:.0f}%"


def _err(d: dict) -> tuple[float, float, float] | None:
    if d.get("est") is None:
        return None
    lo = d["lo"] if d.get("lo") is not None else d["est"]
    hi = d["hi"] if d.get("hi") is not None else d["est"]
    return d["est"], d["est"] - lo, hi - d["est"]


def _dot_rows(ax, rows: list[tuple[str, dict[str, dict]]], models: list[str], scale: float):
    """Horizontal dot-and-whisker rows; each row has one dot per model, offset vertically."""
    styles = model_style(models)
    k = len(models)
    offsets = [(j - (k - 1) / 2) * (0.6 / max(k, 1)) for j in range(k)]
    labelled: set[str] = set()
    for i, (_, per_model) in enumerate(rows):
        for j, m in enumerate(models):
            e = _err(per_model.get(m, {}))
            if e is None:
                continue
            color, marker = styles[m]
            y = i + offsets[j]
            ax.errorbar(
                e[0] * scale,
                y,
                xerr=[[e[1] * scale], [e[2] * scale]],
                fmt=marker,
                color=color,
                ecolor=color,
                elinewidth=2,
                capsize=0,
                markersize=6,
                markeredgecolor="white",
                markeredgewidth=0.8,
                label=None if m in labelled else m,
            )
            labelled.add(m)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_ylim(len(rows) - 0.5, -0.5)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)


def accuracy_figure(results: dict) -> bytes | None:
    ci = _ci(results)
    models = [m for m, d in results["models"].items() if d.get("status") == "ok"]
    if not models:
        return None
    _style()
    metrics = [
        ("Decision accuracy", "accuracy"),
        ("Escalation recall", "escalation_recall"),
        ("Clear rate", "clear_rate"),
    ]
    rows = [(label, {m: results["models"][m][key] for m in models}) for label, key in metrics]
    fig, ax = plt.subplots(figsize=(7, 2.6))
    _dot_rows(ax, rows, list(results["design"]["contestants"]), 100)
    ax.set_xlim(0, 100)
    ax.set_xlabel(f"Percent of cases (mean over runs), {ci} case-bootstrap CI")
    _title_with_legend(ax, "Decision accuracy, escalation recall and clear rate", len(models))
    fig.tight_layout()
    return _png(fig)


def factor_figure(results: dict) -> bytes | None:
    ci = _ci(results)
    fac = results.get("factors", {})
    if fac.get("status") != "ok":
        return None
    contestants = list(results["design"]["contestants"])
    rows = []
    for f, levels in fac["by_factor"].items():
        for lv, d in levels.items():
            if d["cases"]:
                rows.append((f"{f}: {lv} (n={d['cases']})", d["models"]))
    if not rows:
        return None
    _style()
    fig, ax = plt.subplots(figsize=(7.5, 0.34 * len(rows) + 1.2))
    _dot_rows(ax, rows, contestants, 100)
    ax.set_xlim(0, 100)
    ax.set_xlabel(f"Decision accuracy (%), {ci} case-bootstrap CI")
    present = [m for m in contestants if results["models"].get(m, {}).get("status") == "ok"]
    _title_with_legend(ax, "Decision accuracy by factor level", len(present))
    fig.tight_layout()
    return _png(fig)


def pairwise_figure(results: dict) -> bytes | None:
    ci = _ci(results)
    pw = results.get("pairwise", {})
    if pw.get("status") != "ok":
        return None
    pairs = [p for p in pw["pairs"] if p["difference"].get("est") is not None]
    if not pairs:
        return None
    _style()
    fig, ax = plt.subplots(figsize=(7, 0.45 * len(pairs) + 1.1))
    for i, p in enumerate(pairs):
        e = _err(p["difference"])
        ax.errorbar(
            e[0] * 100,
            i,
            xerr=[[e[1] * 100], [e[2] * 100]],
            fmt="o",
            color=TEXT,
            elinewidth=2,
            capsize=0,
            markersize=6,
            markeredgecolor="white",
        )
    ax.axvline(0, color=REF, linewidth=1, linestyle="--")
    lo, hi = ax.get_xlim()
    span = max(5.0, abs(lo), abs(hi))  # at least ±5 pp, symmetric around 0
    ax.set_xlim(-span, span)
    ax.set_yticks(range(len(pairs)), [f"{p['a']} − {p['b']}" for p in pairs])
    ax.set_ylim(len(pairs) - 0.5, -0.5)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel(f"Accuracy difference (percentage points), {ci} paired case-bootstrap CI")
    ax.set_title("Paired accuracy differences between models")
    fig.tight_layout()
    return _png(fig)


def cost_figure(results: dict) -> bytes | None:
    contestants = list(results["design"]["contestants"])
    models = [
        m
        for m in contestants
        if results["models"].get(m, {}).get("status") == "ok"
        and results["models"][m]["cost_per_1k_alerts_usd"].get("est") is not None
        and results["models"][m]["accuracy"].get("est") is not None
    ]
    if not models:
        return None
    _style()
    styles = model_style(contestants)
    fig, ax = plt.subplots(figsize=(6, 3.6))
    for m in models:
        d = results["models"][m]
        acc = _err(d["accuracy"])
        cost = d["cost_per_1k_alerts_usd"]["est"]
        color, marker = styles[m]
        ax.errorbar(
            cost,
            acc[0] * 100,
            yerr=[[acc[1] * 100], [acc[2] * 100]],
            fmt=marker,
            color=color,
            elinewidth=2,
            capsize=0,
            markersize=8,
            markeredgecolor="white",
            label=m,
        )
    ax.set_xlim(
        left=0,
        right=max(results["models"][m]["cost_per_1k_alerts_usd"]["est"] for m in models) * 1.35
        or 1,
    )
    ax.set_ylim(0, 104)  # headroom so a marker at 100% is not clipped
    ax.set_yticks(range(0, 101, 20))
    ax.grid(color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Cost per 1,000 alerts (USD)")
    ax.set_ylabel("Decision accuracy (%)")
    _title_with_legend(ax, "Accuracy against cost", len(models))
    fig.tight_layout()
    return _png(fig)


def kappa_figure(results: dict) -> bytes | None:
    ci = _ci(results)
    ga = results.get("grader_agreement", {})
    if ga.get("status") != "ok":
        return None
    graders = [
        g
        for g, d in ga["graders"].items()
        if d.get("status") == "ok"
        and any(e.get("est") is not None for e in [d["kappa"], *d["kappa_per_contestant"].values()])
    ]
    if not graders:
        return None
    contestants = list(results["design"]["contestants"])
    labels = ["All notes", *contestants]
    _style()
    fig, ax = plt.subplots(figsize=(7, 0.5 * len(labels) + 1.3))
    k = len(graders)
    for j, g in enumerate(graders):
        d = ga["graders"][g]
        series = [d["kappa"], *(d["kappa_per_contestant"].get(m, {}) for m in contestants)]
        color, marker = (TEXT, GRADER_2)[min(j, 1)], MARKERS[j]
        first = True
        for i, e in enumerate(series):
            v = _err(e)
            if v is None:
                continue
            ax.errorbar(
                v[0],
                i + (j - (k - 1) / 2) * 0.3,
                xerr=[[v[1]], [v[2]]],
                fmt=marker,
                color=color,
                elinewidth=2,
                capsize=0,
                markersize=6,
                markeredgecolor="white",
                label=f"grader: {g}" if first else None,
            )
            first = False
    ax.axvline(ga["threshold"], color=REF, linewidth=1, linestyle="--")
    ax.annotate(
        f"κ = {ga['threshold']} rule",
        (ga["threshold"], -0.45),
        xytext=(4, 0),
        textcoords="offset points",
        fontsize=8,
        color=TEXT_2,
        va="top",
    )
    ax.set_yticks(range(len(labels)), labels)
    ax.set_ylim(len(labels) - 0.5, -0.6)
    lows = [
        e["lo"] if e.get("lo") is not None else e["est"]
        for g in graders
        for e in [ga["graders"][g]["kappa"], *ga["graders"][g]["kappa_per_contestant"].values()]
        if e.get("est") is not None
    ]
    ax.set_xlim(max(-1.0, min([0.0, *lows]) - 0.1), 1.02)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel(f"Cohen's κ vs the owner's labels, {ci} case-bootstrap CI")
    _title_with_legend(ax, "Grader agreement with human labels", k)
    fig.tight_layout()
    return _png(fig)


FIGURES = {
    "accuracy.png": accuracy_figure,
    "factors.png": factor_figure,
    "pairwise.png": pairwise_figure,
    "cost_accuracy.png": cost_figure,
    "kappa.png": kappa_figure,
}


def render_all(results: dict) -> dict[str, bytes]:
    out = {}
    for name, fn in FIGURES.items():
        png = fn(results)
        if png is not None:
            out[name] = png
    return out
