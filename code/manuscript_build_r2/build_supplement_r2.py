"""Supplementary material (docx): tables S1-S12 generated from results_final.json and the per-participant CSV files. Text 11 pt, tables 10 pt."""
import json, os, sys, glob, datetime
import numpy as np, pandas as pd
import docx
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
HERE = os.path.dirname(os.path.abspath(__file__)); AN = os.path.join(HERE, "..", "analysis"); RES = os.path.join(AN, "v2", "results"); RES3 = os.path.join(AN, "v3", "results")
RF = json.load(open(f"{RES3}/results_final_r2.json")); A1, A2, A3, A4, A5 = (RF.get(k, {}) for k in ("a1_design", "a2_primary", "a3_compare", "a4_calibration", "a5_rq4"))
A6, A7, A8, A9, A10, A11, A12, A13 = (RF.get(k, {}) for k in ("a6_components", "a7_stimlocked", "a8_normalization", "a9_temporal", "a10_sensitivity", "a11_choice_controls", "a12_timeres", "a13_grid"))
d = docx.Document(); st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(11)
sec = d.sections[0]; sec.left_margin = sec.right_margin = Cm(1.9); sec.top_margin = sec.bottom_margin = Cm(2.0)
f3 = lambda x: f"{x:.3f}"; f2 = lambda x: f"{x:.2f}"
def H(t): p = d.add_paragraph(); r = p.add_run(t); r.bold = True; r.font.size = Pt(12); p.paragraph_format.space_before = Pt(10); return p
def P(t, size=11, italic=False): p = d.add_paragraph(); r = p.add_run(t); r.font.size = Pt(size); r.italic = italic; return p
def table(title, rows, widths=None, size=10):
    H(title); t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, c in enumerate(row):
            cell = t.cell(i, j); cell.text = ""; run = cell.paragraphs[0].add_run(str(c)); run.font.size = Pt(size); run.bold = (i == 0)
            if widths: cell.width = Cm(widths[j])
    d.add_paragraph()
P("Supplementary Material (R2) to: Decoding Pre-Response EEG Signatures of Choice, Accuracy, and Confidence in Perceptual Decision-Making", 12)
P("All numbers are generated from results_final_r2.json by the scripts in the reproducibility package (release R2). Tables S1–S18 are referenced from the manuscript; S13–S18 are new in R2.", italic=True)
# S1 provenance
prov = []
for f, what in (("research_paper_draft.pdf", "Original unfinished draft (no results)"), ("analysis/extract.py", "Epoch extraction script"), ("analysis/ANALYSIS_PLAN.md", "Internal analysis plan (last edit = second amendment)"), ("analysis/run_main.py", "Main analysis script"),
                ("analysis/results.json", "Main results (first submitted manuscript)"), ("analysis/rq4_extra.py", "Sequential interaction analysis script"), ("analysis/results_rq4_interaction.json", "Sequential interaction results"), ("analysis/dir_control.py", "Stimulus-direction control script"),
                ("analysis/results_dir_control.json", "Stimulus-direction results"), ("analysis/extra_analyses.py", "Time-resolved and RT-tercile script"), ("analysis/results_extra.json", "Time-resolved and RT-tercile results"), ("analysis/extra2.py", "Calibration-definition sensitivity script (300 permutations)"),
                ("analysis/results_extra2.json", "Calibration-definition sensitivity results"), ("analysis/compare_decoders.py", "Comparison-decoder script (second amendment)"), ("analysis/results_compare.json", "Comparison-decoder results"), ("journal_submission/Revised_Manuscript.docx", "Manuscript submitted to the journal")):
    p = os.path.join(HERE, "..", f)
    if os.path.exists(p):
        import subprocess; b = subprocess.run(["stat", "-f", "%SB|%Sm", "-t", "%Y-%m-%d %H:%M", p], capture_output=True, text=True).stdout.strip().split("|"); prov.append([f, what, b[0], b[1]])
table("Table S1. File-system times of the plan, scripts, and result files (the only available evidence of order; no external time stamp, plan edited in place)", [["File", "Content", "Created", "Last modified"]] + prov, [4.7, 6.5, 2.9, 2.9], 9)
# S2 retention grid and AUC grid
Ls, Bs = A1["grid_L"], A1["grid_B"]
rows = [["L \\ B (ms)"] + [str(b) for b in Bs]] + [[str(L)] + [f"{100 * A1['retention_grid'][i][j]:.1f}% ({A1['retention_trials_grid'][i][j]})" for j in range(len(Bs))] for i, L in enumerate(Ls)]
table("Table S2a. Retention (percent and number of trials) for every window of the grid; the selected window is L = 600 ms, B = 150 ms", rows, None, 8)
if A13:
    for nm in ("choice", "accuracy", "confidence"):
        rows = [["L \\ B (ms)"] + [str(b) for b in Bs]] + [[str(L)] + [("–" if A13["auc"][nm][i][j] is None else f3(A13["auc"][nm][i][j])) for j in range(len(Bs))] for i, L in enumerate(Ls)]
        table(f"Table S2b. Mean held-out-participant AUC for {nm} over the window grid (descriptive; not used for selection; – = retention below 50%)", rows, None, 9)
# S3 per participant
P3 = pd.read_csv(f"{RES}/per_participant_counts.csv"); rows = [["Participant", "Valid", "Retained", "Retention", "Choice AUC", "Accuracy AUC", "Confidence AUC", "Incorr./high"]]
for _, r in P3.iterrows():
    s = str(int(r.participant)); rows.append([s, int(r.n_valid), int(r.n_retained), f"{100 * r.retention:.0f}%"] + [f3(A2[t]["uncorrected"]["per_participant"].get(s, float("nan"))) for t in ("choice", "accuracy", "confidence")] + [int(r.n_incorrect_high)])
table("Table S3. Per-participant trial counts, retention, and out-of-participant AUC (primary decoder)", rows, None, 9)
# S4 comparison decoders
if A3:
    rows = [["Decoder (features|model)", "Spec", "Choice raw", "Choice resid", "Acc. raw", "Acc. resid", "Conf. raw", "Conf. resid", "Non-conv."]]
    for k in A3["raw"]["choice"]:
        row = [k, ""]
        for t in ("choice", "accuracy", "confidence"):
            row += [f3(A3["raw"][t][k]["mean"]), f3(A3["resid"][t][k]["mean"])]
        row.append(str(sum(A3["raw"][t][k]["n_conv_warnings"] for t in ("choice", "accuracy", "confidence")))); rows.append(row)
    table("Table S4a. Comparison decoders: mean held-out-participant AUC on raw and flexibly RT-residualized features", rows, None, 8)
    rows = [["Model", "Specification"]] + [[k, v] for k, v in A3["spec"].items()]
    table("Table S4b. Decoder specifications (scikit-learn 1.0.2 unless stated; primary decoder = exact Newton solver for the same objective)", rows, [2.5, 15], 8)
    rows = [["Target / variant", "Decoder", "Diff. to primary", "90% CI", "Wilcoxon p", "Holm p", "Verdict (margin ±0.02)"]]
    for var in ("raw", "resid"):
        for t in ("choice", "accuracy", "confidence"):
            for k, v in A3[var][t].items():
                if k == "amp|lr": continue
                rows.append([f"{t}/{var}", k, f"{v['diff_vs_primary']:+.4f}", f"[{v['diff_ci90'][0]:+.3f}, {v['diff_ci90'][1]:+.3f}]", f"{v['p_wilcoxon']:.3f}", f"{v['p_holm']:.3f}", v["verdict"]])
    table("Table S4c. Differences from the primary decoder with equivalence verdicts", rows, None, 8)
# S5 solver validation
rows = [["Target", "Mean AUC (Newton)", "Mean AUC (scikit-learn)", "|difference|", "Max participant |difference|", "Score correlation", "Max |coefficient difference|"]]
for t, v in RF.get("solver_validation", {}).items(): rows.append([t, f"{v['mean_auc_fast']:.5f}", f"{v['mean_auc_sklearn']:.5f}", f"{v['abs_diff_mean_auc']:.2e}", f"{v['max_abs_diff_participant_auc']:.2e}", f"{v['score_corr']:.7f}", f"{v['coef_max_abs_diff_full_data']:.2e}"])
table("Table S5. Validation of the exact Newton solver against scikit-learn's L2 logistic regression (lbfgs, balanced class weights, C = 0.1)", rows, None, 9)
# S6 calibration counts
C6 = pd.read_csv(f"{RES}/calibration_counts_per_participant.csv")
for nm in C6.contrast.unique():
    if ":" in nm: continue
    sub = C6[C6.contrast == nm]; rows = [["Participant", "Positive-class trials", "Negative-class trials", "Evaluable"]] + [[int(r.participant), int(r.n_pos), int(r.n_neg), "yes" if r.evaluable else "no"] for _, r in sub.iterrows()]
    table(f"Table S6. Class counts per held-out participant for the contrast {nm.replace('_', ' ')} (evaluable = at least 3 trials per class)", rows, [3, 4, 4, 3], 9)
# S7 GEE
if A5:
    rows = [["Model", "Term", "β", "SE robust", "p robust", "SE bias-reduced", "p (t, 23 df)", "95% CI (bias-reduced)", "Odds ratio [95% CI]"]]
    for k, v in A5["gee"].items():
        for term, r in v.items():
            if term == "Intercept": continue
            orr = "" if r["odds_ratio"] is None else f"{r['odds_ratio']:.2f} [{r['odds_ratio_ci95_bias_reduced'][0]:.2f}, {r['odds_ratio_ci95_bias_reduced'][1]:.2f}]"
            rows.append([k, term, f"{r['b']:.4f}", f"{r['se_robust']:.4f}", f"{r['p_robust']:.3f}", f"{r['se_bias_reduced']:.4f}", f"{r['p_bias_reduced_t23']:.3f}", f"[{r['ci95_bias_reduced'][0]:.3f}, {r['ci95_bias_reduced'][1]:.3f}]", orr])
    table(f"Table S7. Sequential GEE models ({A5['n_pairs']} trial pairs, {A5['n_participants']} participants; formulas in Section 4.4; S = neural state, C = reported confidence, Sf = state from the RT-residualized decoder)", rows, None, 8)
    rows = [["Model", "Coefficient", "Point estimate", "Bootstrap 95% interval", "Bootstrap p (two-sided)", "Replicates used / failed"]] + [[k, v["coef"], f"{v['point']:.4f}", f"[{v['ci95'][0]:.3f}, {v['ci95'][1]:.3f}]", f"{v['p_two_sided']:.3f}", f"{v['n_valid']} / {v.get('n_failed', '')}"] for k, v in A5["bootstrap"].items()]
    table(f"Table S7b. Participant bootstrap that re-fits the decoder ({A5['nboot']} resamples)", rows, None, 9)
# S8 stimulus-locked
if A7:
    rows = [["δ (ms)", "τ (ms)", "Target", "Trials", "Mean AUC", "p (one-sided t-test)", "Holm p"]]
    for dk in ("delta0", "delta150"):
        for t in ("choice", "accuracy", "confidence"):
            for tau in A7["taus"]:
                v = A7[dk][t][str(tau)]; rows.append([dk[5:], tau, t, v["n_trials"], f3(v["mean"]), f"{v['p_t']:.3f}", f"{v['p_holm_over_tau']:.3f}"])
    table("Table S8. Stimulus-locked, causally available decoding (window = 300 ms ending at τ; trials with no response by τ + δ)", rows, None, 8)
# S9 temporal
if A9.get("variants"):
    names = A9["variant_names"]; rows = [["Variant", "Choice AUC (Δ [95% CI])", "Accuracy AUC (Δ [95% CI])", "Confidence AUC (Δ [95% CI])", "Rel. RMS diff. of features", "Within-participant feature correlation"]]
    for nm in [x for x in names if x == names[0] or x in A9["variants"]["choice"]]:
        row = [nm]
        for t in ("choice", "accuracy", "confidence"):
            v = A9["variants"][t].get(nm) or dict(mean=[x for x in A9["variants"][t].values()][0]["mean_V0_same_rows"]); dd = v.get("diff_vs_V0"); row.append(f"{v['mean']:.4f}" + ("" if dd is None else f" ({dd['mean']:+.4f} [{dd['ci95'][0]:+.4f}, {dd['ci95'][1]:+.4f}])"))
        sim = A9["feature_similarity_to_V0"].get(nm); row += [("" if sim is None else f"{sim['relative_rms_difference']:.4f}"), ("" if sim is None else f"{sim['mean_within_participant_correlation']:.5f}")]; rows.append(row)
    table(f"Table S9a. Primary AUCs under operations that use no sample after the window end ({A9['variant_sample']['V1_boxcar']['n_trials']} trials with all variants available)", rows, None, 8)
rows = [["Operation", "Support (ms, |h| > 0.001 of peak)", "Share of kernel weight after window end", "…beyond 3 ms", "…beyond 150 ms"]] + [[o["operation"], f"{o['support_ms_abs_h_above_1e3']:.0f}", f"{100 * o['share_L1_after_window_end']:.3f}%", f"{100 * o['share_L1_after_window_end_beyond_3ms']:.3f}%", f"{100 * o['share_L1_after_window_end_beyond_150ms']:.4f}%"] for o in A9.get("analytic", [])]
table("Table S9b. Analytic temporal support of the operations that we control (effective kernel of 'operation, then 600 ms window mean')", rows, None, 9)
# S10 normalization
if A8:
    R8 = A8["results"]; names = list(R8["choice"].keys()); rows = [["Variant", "Choice", "Accuracy", "Confidence", "Δ choice [95% CI]", "Δ accuracy [95% CI]", "Δ confidence [95% CI]"]]
    for nm in names:
        row = [nm]
        for t in ("choice", "accuracy", "confidence"): row.append(f3(R8[t][nm]["mean"]))
        for t in ("choice", "accuracy", "confidence"):
            dd = R8[t][nm].get("diff_vs_canonical"); row.append("" if dd is None else f"{dd['mean']:+.4f} [{dd['ci95'][0]:+.4f}, {dd['ci95'][1]:+.4f}]")
        rows.append(row)
    table("Table S10. Normalization and RT-regression variants (mean held-out-participant AUC; differences relative to the canonical retained-trial batch normalization)", rows, None, 8)
    P = [[k, v] for k, v in A8["descriptions"].items()]; table("Table S10b. Definitions of the variants", [["Variant", "Definition"]] + P, [4, 14], 8)
# S11 sensitivity
if A10:
    rows = [["Analysis", "Observed", "95% interval", "Minimum detectable effect (80% power)"]]
    for t, v in A10["group_mean_auc"].items(): rows.append([f"{t}: mean participant AUC", f3(v["observed"]), f"[{v['observed_ci95'][0]:.3f}, {v['observed_ci95'][1]:.3f}]", f3(v["mde80"])])
    for t, v in A10["calibration_contrasts"].items(): rows.append([f"{t}: pooled AUC", f3(v["pooled_auc"]), f"[{v['ci95'][0]:.3f}, {v['ci95'][1]:.3f}]", "n/a" if v["mde80"] is None else f3(v["mde80"])])
    for t, v in A10["sequential"].items(): rows.append([f"GEE {t}", f"{v['b']:.4f}", f"[{v['ci95'][0]:.3f}, {v['ci95'][1]:.3f}]", f"b = {v['mde80_coef']:.3f}" + ("" if v["mde80_odds_ratio_per_sd"] is None else f" (OR {v['mde80_odds_ratio_per_sd']:.2f}/SD)")])
    table("Table S11. Observed effects, interval estimates, and minimum detectable effects (definitions in Section 4.4; permutation null percentiles are rejection thresholds, not power)", rows, None, 9)
# S12 time-resolved
if A12:
    rows = [["Window (ms re. response)", "Choice AUC (p, Holm p)", "Accuracy AUC (p, Holm p)", "Confidence AUC (p, Holm p)", "Accuracy resid. AUC (Holm p)"]]
    for i, s0 in enumerate(A12["starts"]):
        row = [f"[{s0}, {s0 + 100})"]
        for t in ("choice", "accuracy", "confidence"):
            w = A12[t]["raw"][i]; row.append(f"{w['mean']:.3f} ({w['p_t']:.3f}, {w['p_holm']:.3f})")
        w = A12["accuracy"]["resid_flex"][i]; row.append(f"{w['mean']:.3f} ({w['p_holm']:.3f})"); rows.append(row)
    table("Table S12. Time-resolved response-locked decoding in 100 ms windows (retained trials with RT ≥ 750 ms; one-sided t-test p and Holm p over the 14 windows)", rows, None, 8)

# ================================================================================ new in R2: S13-S18
N2 = RF["n2_tercile_reconcile"]; N2B = RF["n2b_strat_perm"]; N3 = RF["n3_alt_windows"]; N5 = RF["n5_logvar_diag"]; N5B = RF["n5b_template_decoder"]; A2_ = RF["a2_primary"]
rows = [["Target", "Normalization batch", "Tercile definition", "Mean AUC", "n participants", "One-sided t-test p", "95% bootstrap interval"]]
for t in ("accuracy", "choice", "confidence"):
    for k, v in N2[t].items():
        nb, td = [x.strip() for x in k.split("|")]; rows.append([t, nb, td, f3(v["mean"]), v["n"], f"{v['p_t_onesided']:.4f}", f"[{v['ci95'][0]:.3f}, {v['ci95'][1]:.3f}]"])
table("Table S13a. Reconciliation of the RT-tercile result of the first submitted manuscript (accuracy 0.517, one-sided t-test p = 0.030): the same estimate under the normalization batch and tercile definition of each version", rows, None, 8)
rows = [["Target", "Stratification", "Mean AUC [95% interval]", "Permutation p", "Null mean", "t-test p (one-sided)"]]
for t in ("choice", "accuracy", "confidence"):
    for k, v in N2B[t].items(): rows.append([t, k.replace("_", " "), f"{v['mean']:.3f} [{v['ci95_boot'][0]:.3f}, {v['ci95_boot'][1]:.3f}]", f"{v['p_perm']:.3f}", f"{v['null_mean']:.3f}", f"{v['p_t_onesided']:.3f}"])
table("Table S13b. RT-stratified AUC with permutation inference (labels shuffled within participant and stratum; whole LOSO re-fitted; 1000 permutations; seed 300000)", rows, None, 8)
rows = [["L, B (ms)", "Trials (retention)", "Choice AUC (perm. p)", "Accuracy AUC (perm. p)", "Confidence AUC (perm. p)", "Choice resid. (p)", "Accuracy resid. (p)", "Confidence resid. (p)"]]
for k, v in N3.items():
    def c(t): return f"{v[t]['mean']:.3f}" + (f" ({v[t]['perm']['p_mean']:.3f})" if "perm" in v[t] else "")
    def r(t): return f"{v[t]['resid_flex']['mean']:.3f} ({v[t]['resid_flex']['perm']['p_mean']:.3f})" if "resid_flex" in v[t] else "–"
    rows.append([f"{v['L']}, {v['B']}", f"{v['n_trials']} ({100 * v['retention']:.1f}%)", c("choice"), c("accuracy"), c("confidence"), r("choice"), r("accuracy"), r("confidence")])
table("Table S14. Window-selection sensitivity: windows that satisfy B >= 100 ms with their retention; permutation tests (1000) and flexible RT residualization for the two windows that meet the 80% retention criterion with L = 600 ms", rows, None, 8)
rows = [["Target / features", "Mean AUC", "Pooled AUC", "Swapped-label deviation", "Participants < 0.5", "Score SD per participant (mean, range)", "Weight vs held-out effect r [95% CI]", "Sign agreement", "Permutation null mean (5th pct.)", "Lower-tail p", "Two-sided p"]]
for t in ("accuracy", "confidence"):
    for f_, v in N5[t].items():
        pr = v.get("perm"); w = v["weight_vs_heldout_effect_corr"]
        rows.append([f"{t}, {f_}", f"{v['mean_auc']:.4f}", f"{v['pooled_auc']:.4f}", f"{v['flip_identity_max_abs_dev']:.0e}", f"{v['n_below_05']}/{v['n']}", f"{v['score_sd_per_participant']['mean']:.3f} ({v['score_sd_per_participant']['min']:.3f}–{v['score_sd_per_participant']['max']:.3f})",
                     f"{w['mean']:.3f} [{w['ci95'][0]:.3f}, {w['ci95'][1]:.3f}]", f"{v['sign_agreement_with_other_participants']['mean']:.3f}", "–" if pr is None else f"{pr['null_mean']:.4f} ({pr['null_p05']:.4f})", "–" if pr is None else f"{pr['p_lower_tail']:.3f}", "–" if pr is None else f"{pr['p_two_sided']:.3f}"])
table("Table S15a. Diagnostics for the below-chance log-variance decoder (mean-amplitude decoder for reference); 1000 permutations of the whole LOSO procedure, seed 510000", rows, None, 7)
rows = [["Target / features", "Template-decoder AUC [95% interval]", "Participants < 0.5", "Null mean (SD)", "Upper-tail p", "Lower-tail p"]]
for t in ("accuracy", "confidence"):
    for f_, v in N5B[t].items(): rows.append([f"{t}, {f_}", f"{v['mean_auc']:.4f} [{v['ci95_boot'][0]:.3f}, {v['ci95_boot'][1]:.3f}]", f"{v['n_below_05']}/{v['n']}", f"{v['null_mean']:.4f} ({v['null_sd']:.4f})", f"{v['p_upper']:.3f}", f"{v['p_lower']:.3f}"])
table("Table S15b. Template decoder (weights = pooled univariate class differences of the training participants; no estimated covariance); 1000 permutations, seed 610000", rows, None, 8)
C6_ = RF["a6_components"]
rows = [["Features", "Choice AUC (perm. p)", "Accuracy AUC (perm. p)", "Confidence AUC (perm. p)"]]
for k in ("CPP-like (mean, slope)", "LRP-like (mean, slope)", "CPP-like + LRP-like", "RT only (flexible)", "CPP-like + LRP-like + RT", "Whole-scalp (primary)"):
    row = [k]
    for t in ("choice", "accuracy", "confidence"):
        if k == "Whole-scalp (primary)": row.append(f"{A2_[t]['uncorrected']['mean']:.3f} ({A2_[t]['uncorrected']['perm']['p_mean']:.3f})")
        else:
            v = C6_[t][k]; row.append(f"{v['mean']:.3f}" + ("" if "perm" not in v else f" ({v['perm']['p_mean']:.3f})"))
    rows.append(row)
table("Table S16. Component baselines (CPP-like: CPz, CP1, CP2; LRP-like: C3/C4, C5/C6, CP3/CP4, CP5/CP6 differences) and the whole-scalp decoder on the same retained trials and splits", rows, None, 9)
if A9.get("variants") and "P4_zerophase_future_part" in A9["variants"]["choice"]:
    rows = [["Variant (participants)", "Choice AUC [Δ vs primary, 95% CI]", "Accuracy AUC [Δ]", "Confidence AUC [Δ]"]]
    for nm in ("P3_zerophase_inside_part", "P4_zerophase_future_part"):
        row = [f"{nm} ({A9['variant_sample'][nm]['n_participants']})"]
        for t in ("choice", "accuracy", "confidence"):
            v = A9["variants"][t][nm]; dd = v["diff_vs_V0"]; row.append(f"{v['mean']:.4f} [{dd['mean']:+.4f}, {dd['ci95'][0]:+.4f} to {dd['ci95'][1]:+.4f}]")
        rows.append(row)
    table("Table S17. Exact split of the zero-phase proxy band-pass window mean into the part from samples inside the window (P3) and the part from samples after the window end (P4)", rows, None, 8)
if A9.get("variants"):
    rows = [["Variant", "Participants", "Trials"] + [f"{t} per-participant AUC range" for t in ("choice", "accuracy", "confidence")]]
    for nm in A9["variant_names"][1:]:
        if nm not in A9["variants"]["choice"]: continue
        row = [nm, A9["variant_sample"][nm]["n_participants"], A9["variant_sample"][nm]["n_trials"]]
        for t in ("choice", "accuracy", "confidence"):
            v = list(A9["variants"][t][nm]["per_participant"].values()); row.append(f"{min(v):.3f}–{max(v):.3f}")
        rows.append(row)
    table("Table S18. Temporal-processing variants: number of participants and trials, and the range of participant-level AUCs", rows, None, 9)
# ---- curated material moved out of the main text
import re as _re, importlib
Lg = importlib.import_module("manuscript_rev_long")
strip = lambda t: _re.sub(r"\{[STFE]:[^}]+\}", "the corresponding item", _re.sub(r"<[^>]+>", "", t)).replace("&lt;", "<").replace("&gt;", ">")
H("Additional tables and figures moved from the main text")
k = 18
for b in Lg.BLOCKS:
    if b[0] == "tbl" and b[5] in ("related", "cells"):
        k += 1; table(f"Table S{k}. " + strip(b[1]), [[strip(str(c)) for c in r] for r in b[2]], None, 9)
    elif b[0] == "fig" and b[3] in ("rt", "ratings", "aucs", "temporal", "stim", "pattern", "twostage"):
        k += 1; d.add_picture(os.path.join(HERE, "figs", b[1]), width=Cm(8.5)); d.add_paragraph(f"Figure S{k}. " + strip(b[2]))
out = os.path.join(HERE, "Supplementary_Material_R2.docx"); d.save(out); print("saved", out)
