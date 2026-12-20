"""Run with uv run --with matplotlib --with pyyaml python figures.py --help."""

import argparse
import csv
import json
from pathlib import Path
from statistics import mean

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml
from matplotlib.patches import FancyArrowPatch, Rectangle

INK = "#10243a"
PAPER = "#FCF9F2"
BLUE = "#29597a"
MUTED = "#465d6c"
ORANGE = "#C23B1D"
GREEN = "#087466"
RULE = "#bed0d1"
CLOUD = {"gemini-4-hydrogen": (1.50, 0.075, 7.50), "gemini-4-neon": (3, 0.15, 15)}
# Google Cloud Model Garden, global standard USD per million tokens, 2026-12-20.
# https://cloud.google.com/model-garden/pricing
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": MUTED,
        "ytick.color": INK,
        "font.size": 12,
        "axes.edgecolor": RULE,
    }
)


def canvas(n, title, caption):
    fig = plt.figure(figsize=(14, 8), facecolor=PAPER)
    fig.text(
        0.055,
        0.925,
        f"DATUM    /    PLE                                             FIG. 0{n}",
        fontsize=11,
        weight="bold",
        color=ORANGE,
    )
    fig.text(0.055, 0.832, title, fontsize=26, weight="bold")
    fig.text(0.055, 0.78, caption, fontsize=13, color=MUTED)
    return fig


def save(fig, path):
    fig.savefig(path, dpi=140, facecolor=fig.get_facecolor())
    plt.close(fig)


def architecture(out):
    f = canvas(
        1,
        "How Datum checks an engineering deliverable",
        "Gemini 4 Hydrogen works in two separate conversations. The evaluator controls every task operation.",
    )
    ax = f.add_axes([0, 0, 1, 1], frameon=False, xlim=(0, 1400), ylim=(0, 800))
    ax.axis("off")

    def label(x, y, s, **kw):
        ax.text(x, y, s, va="center", **kw)

    def line(x, y, u, v, c=INK):
        ax.plot([x, u], [y, v], lw=1.5, color=c, solid_capstyle="butt")

    def arrow(x, y, u, v, c=INK):
        ax.add_patch(
            FancyArrowPatch(
                (x, y),
                (u, v),
                color=c,
                arrowstyle="-|>",
                mutation_scale=14,
                lw=1.5,
                shrinkA=0,
                shrinkB=0,
            )
        )

    def stage(x, no, head, body):
        y = 385
        line(x, y + 164, x + 263, y + 164)
        label(x, y + 139, no, weight="bold", size=11, color=ORANGE)
        label(x, y + 103, head, size=16, weight="bold")
        label(x, y + 44, body, size=12, color=MUTED, linespacing=1.52)

    stage(
        78,
        "01",
        "Read the brief",
        "Identify output paths, units,\nsource pages and constraints.\nSave them in a checkpoint.",
    )
    stage(
        407,
        "02",
        "Build the files",
        "Read drawings and tables.\nRun calculations and write\nthe requested deliverables.",
    )
    stage(
        737,
        "03",
        "Reopen each file",
        "Check paths and structure.\nInspect formulas, IFC units\nand document contents.",
    )
    stage(
        1065,
        "04",
        "Review the work",
        "Start a fresh conversation.\nCheck a critical result against\nits source before approval.",
    )
    for x in (348, 677, 1007):
        arrow(x, 488, x + 49, 488)
    line(1198, 378, 1198, 329, ORANGE)
    line(1198, 329, 537, 329, ORANGE)
    arrow(537, 329, 537, 378, ORANGE)
    line(867, 378, 867, 329, ORANGE)
    label(
        867,
        304,
        "Return specific defects for repair  /  up to two model reviews",
        ha="center",
        size=11,
        weight="bold",
        color=ORANGE,
    )
    ax.add_patch(Rectangle((78, 121), 1250, 127, facecolor=INK))
    for x, top, bottom in [
        (108, "Harness", "Plan, check and summarize"),
        (543, "Evaluator", "Relay WebSocket requests"),
        (965, "Task container", "Files, shell and MCP apps"),
    ]:
        label(x, 204, top, color=PAPER, weight="bold", size=16)
        label(x, 162, bottom, color="#dbe9ed", size=12)
    for x in (390, 816):
        arrow(x, 194, x + 101, 194, PAPER)
        arrow(x + 101, 171, x, 171, PAPER)
    label(
        78,
        65,
        "The final message goes to the evaluator with the saved outputs. Short tasks can skip the second conversation.",
        size=12,
        color=MUTED,
    )
    save(f, out / "01-architecture.png")


def load_run(label, path, expected, rates):
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = raw["tasks"]
    if len(rows) != 29 or {r["id"] for r in rows} != expected or not raw["complete"]:
        raise ValueError(f"{label} requires one complete 29-task results.json.")
    model = raw["model"].split("/")[-1]
    if model not in rates:
        raise ValueError(f"{model} needs three per-million USD prices in --rates.")
    i, c, o = rates[model]
    if not all(type(x) in (float, int) and 0 <= x < 1e6 for x in (i, c, o)):
        raise ValueError("Invalid rates")
    scores = {}
    costs = {}
    for r in rows:
        if not r["measured"] or not 0 <= r["score"] <= 1:
            raise ValueError("Unmeasured or invalid score for " + r["id"])
        t = r.get("tokens") or {}
        inp, cached, output = t.get("input"), t.get("cache", 0), t.get("output", 0)
        if (
            not all(type(n) is int and n >= 0 for n in (inp, cached, output))
            or not inp
            or cached > inp
        ):
            raise ValueError("Missing or invalid live token data for " + r["id"])
        costs[r["id"]] = ((inp - cached) * i + cached * c + output * o) / 1_000_000
        scores[r["id"]] = r["score"]
    if abs(mean(scores.values()) - raw["score"]) > 2e-6:
        raise ValueError("Aggregate does not match per-task scores")
    return {
        "label": label,
        "model": model,
        "judge": raw["judge_model"],
        "revision": raw.get("tasks_revision", ""),
        "mean": mean(scores.values()),
        "cost": mean(costs.values()),
        "scores": scores,
        "costs": costs,
        "rows": rows,
    }


def outcome(r):
    if r["kind"] == "harness":
        return "Harness error"
    if r["score"] == 0:
        return "Zero credit"
    if r["score"] < 1:
        return "Partial credit"
    return "Full credit"


def render(out, runs, tasks):
    primary = runs[0]
    if len({r["judge"] for r in runs}) > 1 or len({r["revision"] for r in runs}) > 1:
        raise ValueError("Compare runs with a common judge and dataset revision.")
    if len({r["label"] for r in runs}) != len(runs) or len(runs) > 7:
        raise ValueError("Give up to seven distinct short labels.")
    f = canvas(
        2,
        "Dev score versus estimated inference cost",
        "Each point averages the same 29 tasks. Higher scores and lower costs are preferred.",
    )
    ax = f.add_axes([0.095, 0.18, 0.53, 0.50], facecolor=PAPER)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color=RULE, alpha=0.6)
    ax.set_axisbelow(True)
    ax.set_xlabel("Estimated model cost per task (USD)", labelpad=12)
    ax.set_ylabel("Mean normalized score", labelpad=12)
    ax.set_xlim(0, max(0.01, max(r["cost"] for r in runs) * 1.15))
    ax.set_ylim(-0.02, 1.04)
    for j, r in enumerate(runs):
        color = (ORANGE, BLUE, GREEN, "#754D8E", "#8B6626", INK, "#407F89")[j]
        ax.scatter(
            [r["cost"]],
            [r["mean"]],
            s=170,
            edgecolor=PAPER,
            lw=1.2,
            color=color,
            zorder=3,
        )
        y = 0.65 - 0.077 * j
        f.text(0.67, y, r["label"][:29], color=color, weight="bold", size=13)
        f.text(
            0.67,
            y - 0.03,
            f"{r['mean']:.3f} mean    /    USD {r['cost']:.3f} per task",
            color=MUTED,
            size=11,
        )
    f.text(
        0.055,
        0.055,
        "Token estimate for the recorded trials only. Excludes judge, infrastructure and unreported retries.",
        color=MUTED,
        size=11,
    )
    save(f, out / "02-score-cost.png")
    groups = sorted({t["domain"].split()[0] for t in tasks})
    categories = ["Harness error", "Zero credit", "Partial credit", "Full credit"]
    colors = [ORANGE, "#E9A457", BLUE, GREEN]
    domain = {t["id"]: t["domain"].split()[0] for t in tasks}
    f = canvas(
        3,
        "Where the 29 dev tasks lost credit",
        f"{primary['label']}   /   Each task is counted once. Harness errors take precedence over score bands.",
    )
    ax = f.add_axes([0.18, 0.25, 0.73, 0.42], facecolor=PAPER)
    ax.spines[:].set_visible(False)
    for y, d in enumerate(groups):
        by_group = [r for r in primary["rows"] if domain[r["id"]] == d]
        start = 0
        for col, cat in zip(colors, categories):
            n = sum(outcome(r) == cat for r in by_group)
            if n:
                ax.barh(y, n, left=start, color=col, height=0.65, edgecolor=PAPER, lw=2)
                ax.text(
                    start + n / 2,
                    y,
                    str(n),
                    ha="center",
                    va="center",
                    color=INK if col == colors[1] else "white",
                    weight="bold",
                )
                start += n
        ax.text(start + 0.1, y, f"{start} tasks", va="center", color=MUTED)
    ax.set_yticks(range(len(groups)), groups)
    ax.set_xlim(0, max(sum(d == g for d in domain.values()) for g in groups) + 1.5)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0, pad=14)
    for j, cat in enumerate(categories):
        f.text(
            0.09 + 0.213 * j,
            0.152,
            "■  " + cat,
            weight="bold",
            color=colors[j] if j != 1 else "#975300",
            size=12,
        )
    f.text(
        0.055,
        0.055,
        "Partial credit means a score strictly between 0 and 1. Use verifier evidence to identify the underlying causes.",
        color=MUTED,
        size=11,
    )
    save(f, out / "03-outcomes.png")
    with (out / "task-review.csv").open("w", encoding="utf-8", newline="") as stream:
        w = csv.writer(stream)
        w.writerow(
            [
                "Task",
                "Discipline",
                "Outcome",
                "Score",
                "Estimated USD",
                "Root cause",
                "Evidence",
                "Proposed fix",
            ]
        )
        for r in primary["rows"]:
            w.writerow(
                [
                    r["id"],
                    domain[r["id"]],
                    outcome(r),
                    r["score"],
                    round(primary["costs"][r["id"]], 6),
                    "",
                    "",
                    "",
                ]
            )
    with (out / "comparison.md").open("w", encoding="utf-8") as stream:
        stream.write(
            "| Run | Model | Judge | Tasks | Mean score | USD/task | Wins / ties / losses vs first |\n|---|---|---|---:|---:|---:|---:|\n"
        )
        for j, r in enumerate(runs):
            diff = [r["scores"][k] - v for k, v in primary["scores"].items()]
            comp = (
                "—"
                if j == 0
                else f"{sum(x > 0 for x in diff)} / {diff.count(0)} / {sum(x < 0 for x in diff)}"
            )
            stream.write(
                f"| {r['label']} | {r['model']} | {r['judge']} | 29 | {r['mean']:.4f} | {r['cost']:.4f} | {comp} |\n"
            )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--kit", type=Path, help="Google Research PLE checkout")
    ap.add_argument(
        "--run",
        action="append",
        nargs=2,
        metavar=("LABEL", "RESULTS_JSON"),
        help="First run is primary. Repeat for comparisons.",
    )
    ap.add_argument(
        "--rates",
        type=Path,
        help="Override prices with JSON mapping bare model names to [uncached, cached, output] USD per million.",
    )
    a = ap.parse_args()
    if a.run:
        if not a.kit:
            ap.error("Specify --kit with --run.")
        tasks = yaml.safe_load(
            (a.kit / "eval/dev_set.yaml").read_text(encoding="utf-8")
        )["tasks"]
        expected = {t["id"] for t in tasks}
        rates = CLOUD | (
            json.loads(a.rates.read_text(encoding="utf-8")) if a.rates else {}
        )
        runs = [load_run(label, path, expected, rates) for label, path in a.run]
        if (a.out / "task-review.csv").exists():
            ap.error("Use a new --out directory to preserve existing review notes.")
    a.out.mkdir(parents=True, exist_ok=True)
    architecture(a.out)
    if a.run:
        render(a.out, runs, tasks)


if __name__ == "__main__":
    main()
