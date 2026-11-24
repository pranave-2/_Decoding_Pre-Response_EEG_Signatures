"""Merge the R1 result file with the R2 analyses into one authoritative file (results_final_r2.json) that the manuscript, supplement and response letter read.
Sections replaced or added in R2: a9_temporal (all 24 participants, 8 variants), n2 (tercile reconciliation), n2b (stratified permutation), n3 (alternative windows), n4 (labeled-only normalization), n5/n5b (log-variance diagnostics), sesoi."""
import json, os, sys, datetime
from statistics import NormalDist
HERE = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.join(HERE, "..", "v2", "results"); V3 = os.path.join(HERE, "results")
R = json.load(open(f"{V2}/results_final.json"))
def load(f): return json.load(open(f"{V3}/{f}")) if os.path.exists(f"{V3}/{f}") else None
a9 = load("a9_temporal_r2.json")
if a9: R["a9_temporal_r1"] = R["a9_temporal"]; R["a9_temporal"] = a9
for key, f in (("n2_tercile_reconcile", "n2_tercile_reconcile.json"), ("n2b_strat_perm", "n2b_strat_perm.json"), ("n3_alt_windows", "n3_alt_windows.json"), ("n4_norm_labeled_only", "n4_norm_labeled_only.json"), ("n5_logvar_diag", "n5_logvar_diag.json"), ("n5b_template_decoder", "n5b_template_decoder.json")):
    R[key] = load(f)
d = 2 ** 0.5 * NormalDist().inv_cdf(0.55); R["sesoi"] = dict(auc=0.55, cohens_d=d, best_case_balanced_accuracy=NormalDist().cdf(d / 2), equivalence_margin=0.02)
R["_provenance_r2"] = dict(created=datetime.datetime.now().isoformat(timespec="seconds"), python=sys.version.split()[0], note="a2..a13 sections are unchanged from release R1 (analysis/v2); a9 and n* sections are new in R2 (analysis/v3)")
miss = [k for k, v in R.items() if v is None]; assert not miss, miss
json.dump(R, open(f"{V3}/results_final_r2.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("merged", len(R), "sections; a9 participants:", R["a9_temporal"].get("n_participants_temporal"))
