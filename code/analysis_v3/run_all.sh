#!/bin/sh
# Order of the analyses (see README, section 3). Run from the working directory `analysis/` that contains extract.py, dl.py, v2/ and v3/ and the epoch files.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for s in a1_design a2_primary a2b_tercile_t a4_calibration a5_rq4 a6_components a8_normalization a3_compare a7_stimlocked a11_choice_controls a12_timeres a13_grid a10_sensitivity; do python3 v2/$s.py || exit 1; done
python3 v2/build_results.py
python3 v3/make_primary_features.py && python3 v3/make_fold_weights.py
for s in n2_tercile_reconcile n2b_strat_perm n3_alt_windows n4_norm_labeled_only n5_logvar_diag n5b_template_decoder a9_temporal_r2; do python3 v3/$s.py || exit 1; done
python3 v3/build_results_r2.py
