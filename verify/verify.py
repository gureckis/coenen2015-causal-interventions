# /// script
# requires-python = ">=3.10"
# dependencies = ["pandas", "matplotlib"]
# ///
"""Check the data files against numbers reported in Coenen, Rehder & Gureckis (2015).

Run from the repository root:

    uv run verify/verify.py

It prints a table of reported vs. recomputed values and writes
verify/exp1_first_intervention.png.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
rows = []


def check(label, paper, computed):
    rows.append((label, paper, computed))


def as_bool(col):
    return col.astype(str).str.lower().isin(["true", "1", "1.0"])


# ---------------- Experiment 1 ----------------
t1 = pd.read_csv(ROOT / "exp1/data/trials.csv")
p1 = pd.read_csv(ROOT / "exp1/data/problems.csv")
p1["correct"] = as_bool(p1["correct"])
acc = p1.groupby("participant")["correct"].mean()
n_int = t1.groupby(["participant", "blockno"])["trialno"].max().groupby("participant").mean()

check("Exp 1 participants", "105", str(t1["participant"].nunique()))
check("Exp 1 problems per participant", "27", str(int(p1.groupby("participant").size().median())))
check("Exp 1 accuracy: mean, SD, median", "0.87, 0.14, 0.92",
      f"{acc.mean():.3f}, {acc.std():.3f}, {acc.median():.3f}")
check("Exp 1 interventions per problem: mean, SD", "1.56, 0.59",
      f"{n_int.mean():.3f}, {n_int.std():.3f}")

# ---------------- Experiment 2 ----------------
for cond, label, paper_n, paper_first in (("pts_minus", "PTS-", "62", "0.80"), ("pts_equal", "PTS=", "60", "0.92")):
    p2 = pd.read_csv(ROOT / f"exp2/data/{cond}/problems.csv").sort_values(["participant", "blockno"])
    p2["correct"] = as_bool(p2["correct"])
    p2["k"] = p2.groupby("participant").cumcount()
    first = p2[p2.k < 20].groupby("participant")["correct"].mean()
    transfer = p2[p2.k >= 20].groupby("participant")["correct"].mean()
    check(f"Exp 2 {label} participants", paper_n, str(p2["participant"].nunique()))
    check(f"Exp 2 {label} accuracy, first 20 problems", paper_first, f"{first.mean():.3f}")
    check(f"Exp 2 {label} accuracy, 20 transfer problems", "0.88", f"{transfer.mean():.3f}")

# ---------------- Experiment 3 ----------------
t3 = pd.read_csv(ROOT / "exp3/data/trials.csv")
first3 = t3[t3.trialno == 1]
n3 = t3.groupby("delay")["participant"].nunique()
rt = first3.groupby(["delay", "participant"])["rt"].mean().groupby("delay").mean()
check("Exp 3 participants: 4s, 8s, 60s", "98, 98, 99 recruited; 4 excluded",
      ", ".join(str(n3[d]) for d in (4000, 8000, 60000)) + " in the files")
check("Exp 3 mean RT (ms): 4s, 8s, 60s", "2637, 3098, 4327",
      ", ".join(f"{rt[d]:.0f}" for d in (4000, 8000, 60000)))
paper_pct = {4000: "1401 1772 2204 2866 5141", 8000: "1510 1974 2574 3530 6382", 60000: "1874 2587 3561 5050 8850"}
for d in (4000, 8000, 60000):
    pct = np.percentile(first3[first3.delay == d]["rt"], [5, 25, 50, 75, 95])
    check(f"Exp 3 RT percentiles 5/25/50/75/95, {d // 1000}s", paper_pct[d], " ".join(f"{v:.0f}" for v in pct))

w = [max(len(r[i]) for r in rows + [("Check", "Paper", "From these files")]) for i in range(3)]
for r in [("Check", "Paper", "From these files"), tuple("-" * n for n in w)] + rows:
    print("  ".join(c.ljust(n) for c, n in zip(r, w)))

# ---------------- Figure: Exp 1 first intervention by problem ----------------
counts = t1[t1.trialno == 1].groupby(["comparisontype", "intnode"]).size().unstack(fill_value=0)[["N1", "N2", "N3"]]
props = counts.div(counts.sum(axis=1), axis=0)
ink, muted = "#191919", "#666666"
fig, axs = plt.subplots(3, 9, figsize=(15, 6), sharey=True)
for ax, (name, row) in zip(axs.flat, props.iterrows()):
    ax.bar([0, 1, 2], row.values, width=0.6, color="#257de0")
    ax.set_title(name, fontsize=8.5, color=ink)
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(["N1", "N2", "N3"], fontsize=8, color=muted)
    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.5, 1])
    ax.tick_params(length=0, labelsize=8, labelcolor=muted)
    ax.grid(axis="y", color="#e6e6e6", lw=0.6)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
for ax in axs[:, 0]:
    ax.set_ylabel("Proportion", fontsize=8.5, color=muted)
fig.suptitle("Experiment 1: node chosen for the first intervention, by problem (105 participants, 27 problems)",
             fontsize=12, color=ink, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.95))
out = ROOT / "verify/exp1_first_intervention.png"
fig.savefig(out, dpi=130)
print(f"\nwrote {out.relative_to(ROOT)}")
