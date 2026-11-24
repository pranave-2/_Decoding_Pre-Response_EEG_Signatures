"""N5b (R2): is the below-chance log-variance AUC a property of the multivariate logistic fit? A diagonal (template) decoder uses the pooled univariate class differences of the training participants as weights
(w_c = mean over training participants of the participant-level class difference of feature c, features standardized within participant). It has no estimated covariance and cannot invert the sign through collinearity.
Same LOSO splits and 1000-permutation null (labels shuffled within participant, whole procedure repeated), for log variance and mean amplitude, accuracy and confidence."""
import sys, json, numpy as np
sys.path.insert(0, "v2"); from common2 import *
D = load(); keep = D["RT"] >= L0 + B0; sub = D["sub"][keep]; T = targets(D, keep)
s0, e0 = win_idx(L0, B0); seg = D["pre"][keep][:, :, s0:e0].astype(np.float64)
feats = {"logvar": zscore_within(np.log(seg.var(2) + 1e-12), sub), "amplitude": zscore_within(seg.mean(2), sub)}; subs = np.unique(sub)
def template_auc(X, y, valid):
    d = {}
    for s in subs:
        m = (sub == s) & valid; a, b = X[m & (y == 1)], X[m & (y == 0)]
        d[s] = (a.mean(0) - b.mean(0)) if len(a) >= 3 and len(b) >= 3 else None
    sc = np.full(len(y), np.nan)
    for s in subs:
        w = np.mean([d[q] for q in subs if q != s and d[q] is not None], 0); te = (sub == s) & valid; sc[te] = X[te] @ w
    a = subj_auc(sc[valid], y[valid], sub[valid]); return mean_auc(a), a
def one(seed, X, y, valid):
    rng = np.random.default_rng(seed); yp = y.copy()
    for s in subs:
        ii = np.where((sub == s) & valid)[0]; yp[ii] = rng.permutation(y[ii])
    return template_auc(X, yp, valid)[0]
R = {}
for tn in ("accuracy", "confidence"):
    y, valid = T[tn]; R[tn] = {}
    for fn, X in feats.items():
        obs, a = template_auc(X, y, valid); nulls = np.array(Parallel(n_jobs=NJOBS)(delayed(one)(610000 + i, X, y, valid) for i in range(1000)))
        R[tn][fn] = dict(mean_auc=obs, ci95_boot=boot_mean_ci(list(a.values())), n=len(a), n_below_05=int(sum(v < .5 for v in a.values())), null_mean=float(nulls.mean()), null_sd=float(nulls.std(ddof=1)),
                         p_upper=float((1 + np.sum(nulls >= obs)) / 1001), p_lower=float((1 + np.sum(nulls <= obs)) / 1001), n_perm=1000)
        print(tn, fn, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in R[tn][fn].items() if k != 'ci95_boot'}, [round(x, 3) for x in R[tn][fn]['ci95_boot']], flush=True)
json.dump(R, open("v3/results/n5b_template_decoder.json", "w"), indent=1)
