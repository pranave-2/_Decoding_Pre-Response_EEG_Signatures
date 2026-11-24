"""N3 (R2): window-selection sensitivity. The retention-only rule (B >= 100 ms, retention >= 80 %, largest L, ties -> largest B) selects (600, 150); (600, 100) also satisfies the criteria with MORE trials.
For both windows (and the other grid windows that meet the stated criteria) the full primary analysis is repeated: canonical normalization, mean AUC with bootstrap interval, 1000-permutation test, and flexible-RT residualization."""
import sys, json, time, numpy as np
sys.path.insert(0, "v2"); from common2 import *
D = load(); R = {}; t0 = time.time()
grid = [(600, 150), (600, 100), (500, 100), (500, 150), (500, 200), (400, 100), (400, 150), (400, 200), (400, 250)]
for (L, B) in grid:
    keep = D["RT"] >= L + B; sub = D["sub"][keep]; rt = D["RT"][keep]; T = targets(D, keep); X = zscore_within(window_mean(D, L, B, rows=keep), sub)
    Bflex = rt_basis(np.log(rt), sub, 5); Xr = residualize(X, sub, Bflex)
    ret = float(keep.mean()); out = dict(L=L, B=B, retention=ret, n_trials=int(keep.sum()), meets_B_ge_100=B >= 100, meets_80=ret >= 0.8, per_participant_retention_median=float(np.median([ (rt_s := D["RT"][D["sub"] == s]) is not None and (rt_s >= L + B).mean() for s in np.unique(D["sub"])])))
    full = (L, B) in ((600, 150), (600, 100))
    for tn, (y, valid) in T.items():
        a, p, sc = loso_auc(X, y, sub, valid); r = dict(summarize_auc(a)); r["pooled_auc"] = p
        if full:
            pt = perm_test(X, y, sub, valid, mean_auc(a), p, n=1000, seed0=410000 + 100 * L + B); pt.pop("null_means"); pt.pop("null_pooled"); r["perm"] = pt
            ar, pr, _ = loso_auc(Xr, y, sub, valid); r["resid_flex"] = dict(summarize_auc(ar)); r["resid_flex"]["pooled_auc"] = pr
            ptr = perm_test(Xr, y, sub, valid, mean_auc(ar), pr, n=1000, seed0=420000 + 100 * L + B); ptr.pop("null_means"); ptr.pop("null_pooled"); r["resid_flex"]["perm"] = ptr
        out[tn] = r
    R[f"{L}_{B}"] = out
    print(L, B, out["n_trials"], {tn: round(out[tn]["mean"], 4) for tn in T}, {tn: out[tn].get("perm", {}).get("p_mean") for tn in T}, round(time.time() - t0), "s", flush=True)
    json.dump(R, open("v3/results/n3_alt_windows.json", "w"), indent=1)
print("FINISHED", flush=True)
