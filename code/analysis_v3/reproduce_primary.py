"""Regenerate the primary decoding results (Table 'Primary decoding performance') and the 1000-permutation inference from the primary feature matrix, WITHOUT the raw EEG.
Usage (from the repository root):   python code/analysis_v3/reproduce_primary.py [--perms 1000] [--jobs 8]
Inputs : data_manifests/primary_window_features.csv.gz   (6,090 retained trials x 53 channels, un-standardized window means, labels, RT, trial indices)
         results/results_final_r2.json                    (reported values; read only for the comparison)
Method : features standardized within participant over the retained trials (labels never used); L2 logistic regression (C = 0.1, balanced class weights, exact Newton solver) in leave-one-subject-out validation;
         participant-level AUC; permutation: labels shuffled within participant, whole LOSO re-fitted, p = (1 + k) / (1 + 1000); seeds 100000 / 110000 / 120000 for choice / accuracy / confidence (as in code/analysis_v2/a2_primary.py)."""
import argparse, json, os, sys, time
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "analysis_v2"))
ap = argparse.ArgumentParser(); ap.add_argument("--perms", type=int, default=1000); ap.add_argument("--jobs", type=int, default=8); ap.add_argument("--targets", default="choice,accuracy,confidence"); a = ap.parse_args()
os.environ["NJOBS"] = str(a.jobs)
import common2 as C
df = pd.read_csv(os.path.join(ROOT, "data_manifests", "primary_window_features.csv.gz")); chs = [c for c in df.columns if c.startswith("ch_")]
sub = df.participant.values; X = C.zscore_within(df[chs].values.astype(float), sub)
conf = df.confidence.values; hl = (conf <= 3) | (conf >= 7)
T = dict(choice=((df.choice.values == 2).astype(int), np.ones(len(df), bool)), accuracy=(df.accuracy.values.astype(int), np.ones(len(df), bool)), confidence=((conf >= 7).astype(int), hl))
ref = json.load(open(os.path.join(ROOT, "results", "results_final_r2.json")))["a2_primary"]
out = {}; ok = True; t0 = time.time()
for ti, tn in enumerate(a.targets.split(",")):
    y, valid = T[tn]; auc, pooled, sc = C.loso_auc(X, y, sub, valid); s = C.summarize_auc(auc)
    pt = C.perm_test(X, y, sub, valid, s["mean"], pooled, n=a.perms, seed0=100000 + 10000 * list(T).index(tn))
    r = ref[tn]["uncorrected"]; d_auc = abs(s["mean"] - r["mean"]); d_p = abs(pt["p_mean"] - r["perm"]["p_mean"]) if a.perms == 1000 else float("nan")
    out[tn] = dict(mean_auc=s["mean"], sd=s["sd"], ci95_boot=s["ci95_boot"], n_above_05=s["n_above"], pooled_auc=pooled, perm_p_mean=pt["p_mean"], null_mean=pt["null_mean"], null_p95=pt["null_p95"], reported_mean_auc=r["mean"], reported_perm_p=r["perm"]["p_mean"], abs_diff_auc=d_auc, abs_diff_p=d_p)
    good = d_auc < 1e-8 and (a.perms != 1000 or d_p < 1e-12); ok &= good
    print(f"{tn:10s} AUC {s['mean']:.4f} (reported {r['mean']:.4f})  perm p {pt['p_mean']:.4f} (reported {r['perm']['p_mean']:.4f})  {'OK' if good else 'MISMATCH'}  [{time.time() - t0:.0f} s]", flush=True)
json.dump(out, open(os.path.join(ROOT, "results", "reproduced_primary.json"), "w"), indent=1)
print("PASS: reproduces the reported primary results" if ok else "FAIL: differences found; see results/reproduced_primary.json")
sys.exit(0 if ok else 1)
