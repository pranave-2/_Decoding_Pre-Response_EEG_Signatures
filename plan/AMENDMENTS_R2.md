# Amendments for revision R2 (post hoc, responding to Review-2)
All analyses below were added after seeing the R1 reviews; none was preregistered.
- n2_tercile_reconcile / n2b_strat_perm: reconcile tercile stratification (R1 explanation corrected), permutation inference for stratified AUC.
- n3_alt_windows: nine window/buffer settings (B=100 vs 150 etc.).
- n4_norm_labeled_only: normalization using labeled trials only.
- n5_logvar_diag / n5b_template_decoder: log-variance diagnostics replacing the "known artifact" claim.
- primary_window_features.csv.gz, primary_fold_weights.csv, reproduce_primary.py: exact reproduction of the primary result without raw EEG.
- a9_temporal_r2.py: causal/truncated filter sensitivity and inside/after-window split (needs the 1 kHz re-extraction; see README).
- SESOI AUC 0.55 and equivalence margin ±0.02 were set by the analysts.
