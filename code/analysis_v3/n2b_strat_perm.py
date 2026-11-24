"""N2b (R2): RT-stratified AUC with permutation inference for three stratification schemes, so that the different 'RT-control' estimands are reported with the same inference.
  terciles_quantile : participant-specific RT terciles from quantile cut points of the analysed trials (scheme of the first manuscript)
  terciles_rank     : participant-specific rank thirds of ln RT among all retained trials (scheme of R1)
  deciles_pairs     : participant-specific RT deciles; the AUC compares only trials of the same decile (pair-weighted), i.e. a finer RT control
Statistic: mean over participants of the stratified AUC. Null: labels shuffled within participant x stratum (RT-label relation preserved), the whole LOSO procedure re-fitted; p = (1 + k) / (1 + 1000)."""
import sys, json, time, numpy as np
sys.path.insert(0, "v2"); from common2 import *
from scipy import stats
NPERM = 1000; SEED0 = 300000
D = load(); keep = D["RT"] >= L0 + B0; sub = D["sub"][keep]; rt = D["RT"][keep]; lrt = np.log(rt); T = targets(D, keep); X = zscore_within(window_mean(D, rows=keep), sub)
def rank_bins(nb, mask):
    b = np.full(len(sub), -1)
    for s in np.unique(sub[mask]):
        m = np.where((sub == s) & mask)[0]; b[m] = np.minimum((np.argsort(np.argsort(lrt[m])) * nb) // len(m), nb - 1)
    return b
def quant_terc(mask):
    b = np.full(len(sub), -1)
    for s in np.unique(sub[mask]):
        idx = np.where((sub == s) & mask)[0]; cuts = np.quantile(rt[idx], [1 / 3, 2 / 3]); b[idx] = np.digitize(rt[idx], cuts)
    return b
def strat_mean(score, y, valid, bins, nb, scheme):
    per = []
    for s in np.unique(sub[valid]):
        if scheme == "deciles_pairs":
            num = den = 0.0
            for q in range(nb):
                m = np.where((sub == s) & valid & (bins == q))[0]; n1 = int((y[m] == 1).sum()); n0 = int((y[m] == 0).sum())
                if n1 >= 1 and n0 >= 1: w = n1 * n0; num += w * roc_auc_score(y[m], score[m]); den += w
            if den > 0: per.append(num / den)
        else:
            vals = []
            for q in range(nb):
                m = np.where((sub == s) & valid & (bins == q))[0]
                if len(np.unique(y[m])) == 2 and min((y[m] == 0).sum(), (y[m] == 1).sum()) >= 5: vals.append(roc_auc_score(y[m], score[m]))
            if vals: per.append(np.mean(vals))
    return float(np.mean(per)), per
R = {}; t0 = time.time()
for tn in ("accuracy", "choice", "confidence"):
    y, valid = T[tn]; a, pooled, sc = loso_auc(X, y, sub, valid); R[tn] = {}
    for scheme, nb, bins in (("terciles_quantile", 3, quant_terc(valid)), ("terciles_rank", 3, rank_bins(3, np.ones(len(sub), bool))), ("deciles_pairs", 10, rank_bins(10, np.ones(len(sub), bool)))):
        obs, per = strat_mean(sc, y, valid, bins, nb, scheme); strata = sub * 100 + bins
        def _one(seed, X=X, y=y, valid=valid, bins=bins, nb=nb, scheme=scheme, strata=strata):
            rng = np.random.default_rng(seed); yp = y.copy()
            for g in np.unique(strata[valid]):
                ii = np.where((strata == g) & valid)[0]; yp[ii] = rng.permutation(y[ii])
            _, _, scp = loso_auc(X, yp, sub, valid); return strat_mean(scp, yp, valid, bins, nb, scheme)[0]
        nulls = np.array(Parallel(n_jobs=NJOBS)(delayed(_one)(SEED0 + i) for i in range(NPERM)))
        tt = stats.ttest_1samp(per, 0.5)
        R[tn][scheme] = dict(mean=obs, n_participants=len(per), ci95_boot=boot_mean_ci(per), p_perm=float((1 + np.sum(nulls >= obs)) / (1 + NPERM)), null_mean=float(nulls.mean()), null_p95=float(np.percentile(nulls, 95)),
                             p_t_onesided=float(tt.pvalue / 2 if tt.statistic > 0 else 1 - tt.pvalue / 2), n_perm=NPERM, seed0=SEED0, per_participant=[float(v) for v in per])
        print(tn, scheme, round(obs, 4), "p_perm", R[tn][scheme]["p_perm"], "p_t", round(R[tn][scheme]["p_t_onesided"], 4), round(time.time() - t0), "s", flush=True)
    json.dump(R, open("v3/results/n2b_strat_perm.json", "w"), indent=1)
print("FINISHED", flush=True)
