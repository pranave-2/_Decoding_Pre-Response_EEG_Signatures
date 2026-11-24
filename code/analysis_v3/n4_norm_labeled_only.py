"""N4 (R2): do the trials that carry no label for the target (ratings 4-6 for the confidence target) influence the standardization fit?
Canonical: every feature standardized within participant over ALL retained trials (medium-confidence trials included in the normalization batch only).
Variant 'labeled_only': for the confidence target the normalization batch is restricted to the trials that are analysed for that target (ratings 1-3 and 7-9); for choice and accuracy every retained trial carries a label, so both are identical.
Also reported: the same comparison for the RT-residualized (flexible) features."""
import sys, json, numpy as np
sys.path.insert(0, "v2"); from common2 import *
D = load(); keep = D["RT"] >= L0 + B0; sub = D["sub"][keep]; rt = D["RT"][keep]; T = targets(D, keep); Xraw = window_mean(D, rows=keep)
Xcan = zscore_within(Xraw, sub); y, valid = T["confidence"]; R = {}
Xlab = np.full_like(Xraw, np.nan)
for s in np.unique(sub):
    m = sub == s; ml = m & valid; mu, sd = Xraw[ml].mean(0), Xraw[ml].std(0) + 1e-12; Xlab[m] = (Xraw[m] - mu) / sd
a0, p0, sc0 = loso_auc(Xcan, y, sub, valid); a1, p1, sc1 = loso_auc(Xlab, y, sub, valid)
ks = sorted(set(a0) & set(a1)); d = np.array([a1[k] - a0[k] for k in ks])
R["confidence"] = dict(canonical=summarize_auc(a0), labeled_only=summarize_auc(a1), diff=float(d.mean()), diff_ci95=boot_mean_ci(d), max_abs_participant_diff=float(np.abs(d).max()), n=len(d),
                       score_corr=float(np.corrcoef(sc0[valid], sc1[valid])[0, 1]), n_medium_trials=int((~valid).sum()), n_labeled_trials=int(valid.sum()))
Bflex = rt_basis(np.log(rt), sub, 5)
ra0, _, _ = loso_auc(residualize(Xcan, sub, Bflex), y, sub, valid); ra1, _, _ = loso_auc(residualize(Xlab, sub, Bflex), y, sub, valid)
R["confidence"]["resid_flex_canonical"] = mean_auc(ra0); R["confidence"]["resid_flex_labeled_only"] = mean_auc(ra1)
print(json.dumps({k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk in ('mean', 'ci95_boot')}) for k, v in R["confidence"].items()}, indent=1))
json.dump(R, open("v3/results/n4_norm_labeled_only.json", "w"), indent=1)
