"""Figures for the revised manuscript. Editor's format: single-column width, no (a)/(b) panels, no outer borders, all text >= 10 pt (Times New Roman), one figure per image. 600 dpi PNG."""
import json, sys, os, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, "..", "analysis", "v2", "results"); OUT = os.path.join(HERE, "figs"); os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 10, "axes.labelsize": 10, "xtick.labelsize": 10, "ytick.labelsize": 10, "legend.fontsize": 10,
                     "axes.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "mathtext.fontset": "stix", "pdf.fonttype": 42})
CW = 8.1 / 2.54
RF = json.load(open(os.path.join(HERE, "..", "analysis", "v3", "results", "results_final_r2.json"))); M = pd.read_csv(f"{RES}/trial_manifest.csv")
def save(fig, name): fig.savefig(f"{OUT}/{name}.png", dpi=600, bbox_inches="tight", pad_inches=0.03); plt.close(fig)
which = set(sys.argv[1:]) or {"temporal"}

if "window" in which:
    fig, a = plt.subplots(figsize=(CW, 1.75)); a.set_xlim(-0.04, 1.04); a.set_ylim(0, 1); a.axis("off")
    x = lambda t: t / 1000.0                                  # ms -> axis units for an example trial with RT = 1000 ms
    a.plot([0, 1.0], [0.42, 0.42], color="k", lw=0.8)
    a.add_patch(Rectangle((x(1000 - 755), 0.42), x(600), 0.22, fc="#9ecae1", ec="k", lw=0.6)); a.add_patch(Rectangle((x(1000 - 155), 0.42), x(155), 0.22, fc="#e0e0e0", ec="k", lw=0.6, hatch="////"))
    for xx, lab in ((0, "Stimulus"), (1.0, "Response")): a.plot([xx, xx], [0.34, 0.5], color="k", lw=1); a.text(xx, 0.28, lab, ha="center", va="top")
    a.text(x(1000 - 455), 0.53, "Window, L", ha="center", va="center"); a.annotate("", xy=(x(1000 - 155), 0.70), xytext=(1.0, 0.70), arrowprops=dict(arrowstyle="<->", lw=0.7)); a.text(x(1000 - 77), 0.76, "Buffer, B", ha="center", va="bottom")
    a.text(0.5, 0.0, "time after stimulus onset", ha="center", va="bottom", style="italic")
    save(fig, "fig_window")
if "rt" in which:
    rt = M.RT.values; fig, a = plt.subplots(figsize=(CW, 2.2)); a.hist(rt, bins=np.arange(325, 1525, 25), color="#6baed6", ec="k", lw=0.3)
    a.axvline(750, color="r", lw=1, ls="--"); a.set_ylim(0, 640); a.set_xlabel("Response time (ms)"); a.set_ylabel("Trials")
    a.text(735, 600, f"RT = 750 ms:\n{100 * RF['a1_design']['window']['retention']:.1f}% kept", color="r", va="top", ha="right")
    save(fig, "fig_rt")
if "ratings" in which:
    c, acc = M.confidence.values, M.accuracy.values; fig, a = plt.subplots(figsize=(CW, 2.2)); xs = np.arange(1, 10); wd = 0.38
    a.bar(xs - wd / 2, [np.mean(c[acc == 1] == r) for r in xs], wd, color="#6baed6", ec="k", lw=0.4, label="Correct"); a.bar(xs + wd / 2, [np.mean(c[acc == 0] == r) for r in xs], wd, color="#fd8d3c", ec="k", lw=0.4, label="Incorrect")
    a.set_xticks(xs); a.set_xlabel("Confidence rating"); a.set_ylabel("Proportion of trials"); a.legend(frameon=False, loc="upper left"); save(fig, "fig_ratings")
if "aucs" in which:
    A2 = RF["a2_primary"]; fig, a = plt.subplots(figsize=(CW, 2.5)); rng = np.random.default_rng(0)
    for i, (nm, lab) in enumerate((("choice", "Choice"), ("accuracy", "Accuracy"), ("confidence", "Confid."))):
        u = A2[nm]["uncorrected"]; v = np.array(list(u["per_participant"].values()))
        a.boxplot([v], positions=[i], widths=0.45, showfliers=False, medianprops=dict(color="k"), boxprops=dict(lw=0.6), whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6))
        a.scatter(i + rng.uniform(-0.12, 0.12, len(v)), v, s=8, color="#2171b5", zorder=3); a.hlines(u["mean"], i - 0.3, i + 0.3, color="#d94801", lw=1.6)
    a.axhline(0.5, color="gray", lw=0.7, ls="--"); a.set_xticks(range(3)); a.set_xticklabels(["Choice", "Accuracy", "Confid."]); a.set_ylabel("Held-out AUC"); save(fig, "fig_aucs")
print("figs:", sorted(which))

# ----------------------------------------------------------------------------------------------------------------- figures that depend on later analyses
def _hl(a, y=0.5): a.axhline(y, color="gray", lw=0.7, ls="--")
if "temporal" in which:
    A9 = RF["a9_temporal"]; names = [n for n in A9["variant_names"][1:] if n in A9["variants"]["choice"]]; lab = {"V1_boxcar": "Raw mean", "V2_causal_decim": "Causal decim.", "V3_trunc_decim": "Truncated decim.", "P0_zerophase_full": "Band-pass zero-ph.", "P1_causal": "Band-pass causal", "P2_zerophase_trunc": "Band-pass trunc."}
    fig, a = plt.subplots(figsize=(CW, 3.0)); cols = {"choice": "#1f77b4", "accuracy": "#d62728", "confidence": "#2ca02c"}; ys = np.arange(len(names))[::-1]
    for k, t in enumerate(("choice", "accuracy", "confidence")):
        d = [A9["variants"][t][n]["diff_vs_V0"] for n in names]; off = (k - 1) * 0.22
        a.errorbar([x["mean"] for x in d], ys + off, xerr=[[x["mean"] - x["ci95"][0] for x in d], [x["ci95"][1] - x["mean"] for x in d]], fmt="o", ms=3.5, color=cols[t], lw=0.9, capsize=1.5, label=t.capitalize())
    a.axvline(0, color="gray", lw=0.7, ls="--"); a.set_yticks(ys); a.set_yticklabels([lab[n] for n in names]); a.set_xlabel("AUC change vs. primary features"); a.legend(frameon=False, loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=3, columnspacing=0.8, handletextpad=0.2)
    save(fig, "fig_temporal")
if "timeres" in which:
    A12 = RF["a12_timeres"]; xs = np.array(A12["starts"]) + 50; fig, a = plt.subplots(figsize=(CW, 2.6)); cols = {"choice": "#1f77b4", "accuracy": "#d62728", "confidence": "#2ca02c"}
    for t in ("choice", "accuracy", "confidence"):
        m = np.array([w["mean"] for w in A12[t]["raw"]]); se = np.array([w["se"] for w in A12[t]["raw"]]); a.plot(xs, m, color=cols[t], lw=1.2, label=t.capitalize()); a.fill_between(xs, m - se, m + se, color=cols[t], alpha=0.15, lw=0)
    _hl(a); a.axvspan(-150, 0, color="#e0e0e0", alpha=0.6, lw=0); a.set_xlabel("Window centre re. response (ms)"); a.set_ylabel("Held-out AUC"); a.legend(frameon=False, loc="upper left"); a.set_ylim(0.46, 0.60); save(fig, "fig_timeres")
if "stim" in which:
    A7 = RF["a7_stimlocked"]; taus = A7["taus"]; fig, a = plt.subplots(figsize=(CW, 2.8)); cols = {"choice": "#1f77b4", "accuracy": "#d62728", "confidence": "#2ca02c"}
    for t in ("choice", "accuracy", "confidence"):
        for dk, ls in (("delta0", "-"), ("delta150", ":")):
            a.plot(taus, [A7[dk][t][str(x)]["mean"] for x in taus], color=cols[t], lw=1.2, ls=ls, marker="o", ms=2.5, label=t.capitalize() if dk == "delta0" else None)
    _hl(a); a.set_xlabel("Decision time after stimulus (ms)"); a.set_ylabel("Held-out AUC"); a.legend(frameon=False, loc="upper left", ncol=1); save(fig, "fig_stim")
if "pattern" in which:
    from scipy.interpolate import griddata
    A11 = RF["a11_choice_controls"]; names = A11["pattern_names"]; xy = np.array([A11["channel_xy"][n] for n in names]); v = np.array(A11["patterns"]["choice"]); v = v / np.max(np.abs(v))
    fig, a = plt.subplots(figsize=(CW, 3.0)); gx, gy = np.meshgrid(np.linspace(-0.55, 0.55, 220), np.linspace(-0.55, 0.55, 220)); gz = griddata(xy, v, (gx, gy), method="cubic"); gz[np.hypot(gx, gy) > 0.5] = np.nan
    im = a.imshow(gz, extent=(-0.55, 0.55, -0.55, 0.55), origin="lower", cmap="RdBu_r", vmin=-1, vmax=1); a.scatter(xy[:, 0], xy[:, 1], s=6, c="k"); th = np.linspace(0, 2 * np.pi, 200)
    a.plot(0.5 * np.cos(th), 0.5 * np.sin(th), "k", lw=0.8); a.plot([-0.06, 0, 0.06], [0.5, 0.56, 0.5], "k", lw=0.8); a.axis("off")
    for n_ in ("C3", "C4", "CPz", "Cz"):
        if n_ in names: i = names.index(n_); a.text(xy[i, 0], xy[i, 1] - 0.045, n_, ha="center", va="top", fontsize=10)
    cb = fig.colorbar(im, ax=a, fraction=0.046, pad=0.02); cb.ax.tick_params(labelsize=10); cb.set_label("Normalized pattern", fontsize=10); save(fig, "fig_pattern")
if "twostage" in which:
    S = np.load(f"{RES}/scores_primary.npz"); sc = S["accuracy_raw"]; acc = S["acc"]; conf = S["conf"]; low, high = conf <= 3, conf >= 7
    cells = [("C/L", (acc == 1) & low), ("C/H", (acc == 1) & high), ("I/L", (acc == 0) & low), ("I/H", (acc == 0) & high)]; fig, a = plt.subplots(figsize=(CW, 2.5)); data = [sc[m] for _, m in cells]
    vp = a.violinplot(data, showmeans=False, showmedians=True, showextrema=False, widths=0.8)
    for b_ in vp["bodies"]: b_.set_facecolor("#9ecae1"); b_.set_edgecolor("k"); b_.set_linewidth(0.5); b_.set_alpha(0.9)
    vp["cmedians"].set_color("k"); vp["cmedians"].set_linewidth(0.6); a.set_ylim(-1.5, 1.6); a.set_xticks(range(1, 5)); a.set_xticklabels([f"{c[0]}\n({len(d)})" for c, d in zip(cells, data)]); a.set_ylabel("Decoder score"); save(fig, "fig_twostage")
