"""N5 (R2): empirical diagnostics for the below-chance AUCs of the log-variance decoder (accuracy, confidence), against the primary mean-amplitude decoder as reference.
(a) label orientation: train on swapped labels, evaluate against the original labels and verify AUC -> 1 - AUC; (b) 1000-permutation null of the same procedure (lower-tail and two-sided p); (c) feature scaling: SD of the standardized features and of the transferred scores per held-out participant;
(d) held-out-participant shift: per-participant mean score relative to the training scores, and pooled vs participant-wise AUC; (e) polarity heterogeneity: for every channel the fraction of the OTHER participants whose class difference has the sign of the held-out participant's difference,
and the correlation between the training decoder's weight vector and the held-out participant's channel-wise class differences (positive = transferable pattern)."""
import sys, json, time, numpy as np
sys.path.insert(0, "v2"); from common2 import *
from scipy import stats
D = load(); keep = D["RT"] >= L0 + B0; sub = D["sub"][keep]; rt = D["RT"][keep]; T = targets(D, keep)
s0, e0 = win_idx(L0, B0); seg = D["pre"][keep][:, :, s0:e0].astype(np.float64)
feats = {"logvar": zscore_within(np.log(seg.var(2) + 1e-12), sub), "amplitude": zscore_within(seg.mean(2), sub)}
subs = np.unique(sub); R = {}
def chan_d(X, y, m):
    a, b = X[m & (y == 1)], X[m & (y == 0)]
    if len(a) < 3 or len(b) < 3: return None
    return (a.mean(0) - b.mean(0)) / np.sqrt(0.5 * (a.var(0, ddof=1) + b.var(0, ddof=1)) + 1e-12)
t0 = time.time()
for tn in ("accuracy", "confidence"):
    y, valid = T[tn]; R[tn] = {}
    for fn, X in feats.items():
        a, pooled, sc = loso_auc(X, y, sub, valid); yv = y.copy()
        scf_v = loso_scores(X[valid], 1 - y[valid], sub[valid]); af = subj_auc(scf_v, y[valid], sub[valid])       # trained on SWAPPED labels, evaluated against the ORIGINAL labels: must give 1 - AUC exactly
        r = dict(mean_auc=mean_auc(a), pooled_auc=pooled, flipped_labels_mean_auc=mean_auc(af), flip_identity_max_abs_dev=float(max(abs(a[k] + af[k] - 1) for k in a)), n_below_05=int(sum(v < .5 for v in a.values())), n=len(a),
                 feature_sd_range=[float(X[valid].std(0).min()), float(X[valid].std(0).max())])
        # (c)/(d) score scale and shift per held-out participant
        sd_sc, mu_sc, mu_diff = [], [], []
        for s in subs:
            m = (sub == s) & valid
            if m.sum() < 10: continue
            sd_sc.append(float(sc[m].std())); mu_sc.append(float(sc[m].mean()))
            if len(np.unique(y[m])) == 2: mu_diff.append(float(sc[m & (y == 1)].mean() - sc[m & (y == 0)].mean()))
        tr_sd = float(np.std(sc[valid]))
        r.update(score_sd_per_participant=dict(mean=float(np.mean(sd_sc)), min=float(np.min(sd_sc)), max=float(np.max(sd_sc))), participant_mean_score_sd=float(np.std(mu_sc, ddof=1)), within_participant_class_score_difference_mean=float(np.mean(mu_diff)),
                 pooled_minus_participant_auc=float(pooled - mean_auc(a)))
        # (e) polarity heterogeneity and pattern transfer
        sign_agree, pat_corr = [], []
        for s in subs:
            m = (sub == s) & valid; te_d = chan_d(X, y, m)
            others = [chan_d(X, y, (sub == q) & valid) for q in subs if q != s]; others = [o for o in others if o is not None]
            if te_d is None or not others: continue
            pooled_sign = np.sign(np.mean(others, 0)); sign_agree.append(float(np.mean(np.sign(te_d) == pooled_sign)))
            tr = (sub != s) & valid; w = FastLR().fit(X[tr], y[tr]).beta[:-1]; pat_corr.append(float(np.corrcoef(w, te_d)[0, 1]))
        r.update(sign_agreement_with_other_participants=dict(mean=float(np.mean(sign_agree)), n=len(sign_agree)), weight_vs_heldout_effect_corr=dict(mean=float(np.mean(pat_corr)), frac_negative=float(np.mean(np.array(pat_corr) < 0)), ci95=boot_mean_ci(pat_corr), n=len(pat_corr)))
        # (b) permutation null (whole procedure, labels shuffled within participant)
        if fn == "logvar":
            pt = perm_test(X, y, sub, valid, mean_auc(a), pooled, n=1000, seed0=510000)
            nm = np.array(pt.pop("null_means")); pt.pop("null_pooled")
            r["perm"] = dict(pt, p_lower_tail=float((1 + np.sum(nm <= mean_auc(a))) / 1001), p_two_sided=float(min(1, 2 * min((1 + np.sum(nm <= mean_auc(a))) / 1001, (1 + np.sum(nm >= mean_auc(a))) / 1001))), null_p05=float(np.percentile(nm, 5)))
        R[tn][fn] = r
        print(tn, fn, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k in ("mean_auc", "pooled_auc", "flip_identity_max_abs_dev", "n_below_05")}, r["sign_agreement_with_other_participants"]["mean"], r["weight_vs_heldout_effect_corr"]["mean"], round(time.time() - t0), "s", flush=True)
        json.dump(R, open("v3/results/n5_logvar_diag.json", "w"), indent=1)
print("FINISHED", flush=True)
