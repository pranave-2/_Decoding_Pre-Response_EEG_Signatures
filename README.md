# Reproducibility package, release R2 (response to the 2nd IJIES review of paper 20266918)

*Decoding Pre-Response EEG Signatures of Choice, Accuracy, and Confidence in Perceptual Decision-Making*
Data: OpenNeuro ds002739 (Gherman and Philiastides), DOI 10.18112/openneuro.ds002739.v1.0.0, CC0.

The release is identified by the git **tag `R2`** and the commit it points to (`git rev-parse R2`); the manuscript cites that commit. `MANIFEST.sha256` lists the SHA-256 digest of every file of the release (check with `python code/analysis_v3/verify_manifest.py`).
Release R1 (the package that accompanied the first revision) remains in the history of this repository (commit `fa3f697`).

## 1. Fastest check: regenerate the primary decoding result (no raw EEG, about 10-20 minutes)

```bash
pip install -r environment/requirements.txt          # or: conda env create -f environment/environment.yml
python code/analysis_v3/reproduce_primary.py --perms 1000 --jobs 8
```
It reads `data_manifests/primary_window_features.csv.gz` (the 6,090 retained trials x 53 channels, un-standardized window means of the 600 ms window ending about 150 ms before the response, with labels, RT, run and original trial index),
standardizes each feature within participant, runs the leave-one-subject-out logistic decoder (C = 0.1, balanced class weights, exact Newton solver) and the 1000-permutation test (seeds 100000, 110000, 120000), and compares the outcome with `results/results_final_r2.json`.
It prints `PASS` if the mean AUCs agree to 1e-8 and the permutation p-values are identical. The output is stored in `results/reproduced_primary.json` (the run that accompanies this release is in `results/reproduce_primary_log.txt`).

## 1b. Correspondence with the submitted manuscript

The manuscript (revision of 24 Nov 2026) cites this release by tag `R2` and by the full commit hash of the tagged commit (`git rev-parse R2^{commit}`). The final manuscript files themselves are deliberately *not* part of the tagged commit, because a file cannot contain the hash of the commit that contains it.
```bash
python code/analysis_v3/verify_manifest.py          # every file of the release matches MANIFEST.sha256
python code/analysis_v3/verify_manuscript_tables.py # tables/*.csv (the manuscript's tables), results/results_final_r2.json,
                                                    # predictions/ and permutation/ agree (AUCs, permutation p, Holm p, RT-only and EEG+RT AUCs)
```
`verify_manuscript_tables.py` recomputes the participant-level AUCs from `predictions/participant_level_predictions_primary.csv`, the permutation p-values and 95th percentiles from `permutation/primary_null_distributions.csv`, and the Holm adjustment from the raw permutation p-values, and compares them with Tables 2 and 4 of the manuscript (`tables/table_02*.csv`, `tables/table_04*.csv`) and with the choice increment over response time (0.505 to 0.524, +0.019, permutation p = 0.010, Holm-adjusted p = 0.030).
Known limit of this release: the temporal-isolation analysis of Section 5.4 uses the first nine participants (re-extraction of the 1 kHz epochs for the remaining participants was not finished); `code/analysis_v3/a9_temporal_r2.py` extends it when `extract_temporal.py` has been run for all participants.

## 2. What is in the package

| Path | Content |
|---|---|
| `code/original_analysis/` | scripts of the first submission (`extract.py` streams ds002739 and writes the 250 Hz epoch files; `run_main.py`, plan, figure and document builders) |
| `code/analysis_v2/` | scripts of the R1 analyses a1-a13 (`common2.py` is the single code path for decoder, normalization, permutation tests and bootstrap; `electrodes.json` is required by it) |
| `code/analysis_v3/` | scripts new in R2: `reproduce_primary.py`, `make_primary_features.py`, `make_fold_weights.py`, `n2_tercile_reconcile.py`, `n2b_strat_perm.py`, `n3_alt_windows.py`, `n4_norm_labeled_only.py`, `n5_logvar_diag.py`, `n5b_template_decoder.py`, `a9_temporal_r2.py`, `build_results_r2.py`, `run_all.sh`, `verify_manifest.py` |
| `code/manuscript_build_r2/` | scripts that generate the manuscript, supplement and response letter from `results/results_final_r2.json` (no table entry is typed by hand) |
| `data_manifests/` | `primary_window_features.csv.gz` (primary feature matrix), `trial_manifest.csv` (all 7,377 valid trials with the retained flag), `adjacent_pairs.csv`, `channel_mask.json`, `per_participant_counts.csv`, `calibration_counts_per_participant.csv` |
| `predictions/` | participant-level out-of-participant scores of all primary analyses, comparison-decoder scores, sequential regressors, fold-wise weights of the primary decoder (`primary_fold_weights.csv`, 72 vectors) |
| `permutation/` | null distributions of the primary permutation tests |
| `results/` | every machine-readable result (`results_final_r2.json` merges them; `a*.json` and `n*.json` are the individual outputs) |
| `tables/` | one CSV per manuscript table |
| `configs/` | decoder settings, normalization and RT-regression settings, seeds, selection rules |
| `plan/` | the internal analysis plan, the dated amendments (`AMENDMENTS_R2.md`), and file-system times of plan, scripts and results (`file_times.csv`); the plan was not preregistered and has no external time stamp |
| `environment/` | package versions used (`requirements.txt`, `environment.yml`), Python version, hardware |

No pretrained model is needed: every decoder is re-fitted inside every fold. `predictions/primary_fold_weights.csv` gives the weights of the primary decoder for each held-out participant.

## 3. Full pipeline (needs the raw data, about 38 GB streamed, 4-6 hours)

1. Create a working directory `analysis/` and copy `code/original_analysis/{extract.py,dl.py}` and `code/analysis_v2/` (renamed `v2`) and `code/analysis_v3/` (renamed `v3`) into it.
2. `python extract.py` streams each run of ds002739 from OpenNeuro, decimates to 250 Hz and writes `epochs/sub-XX_run-YY.npz` (the raw files are deleted after use). `python v2/extract_temporal.py` re-extracts the 1 kHz window features for the temporal-support analysis (resumable; 4-6 hours).
3. Run, from `analysis/` with one BLAS thread per worker (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`): `v2/a1_design.py`, `a2_primary.py`, `a2b_tercile_t.py`, `a4_calibration.py`, `a5_rq4.py`, `a6_components.py`, `a8_normalization.py`, `a3_compare.py`, `a7_stimlocked.py`, `a11_choice_controls.py`, `a12_timeres.py`, `a13_grid.py`, `a10_sensitivity.py`, then `v2/build_results.py`;
   then the R2 scripts `v3/n2_tercile_reconcile.py`, `n2b_strat_perm.py`, `n3_alt_windows.py`, `n4_norm_labeled_only.py`, `n5_logvar_diag.py`, `n5b_template_decoder.py`, `a9_temporal_r2.py`, and finally `v3/build_results_r2.py`. `code/analysis_v3/run_all.sh` lists this order.
4. Build the documents: `MS=manuscript_r2 python3 build_r2.py marked|clean`, `build_supplement_r2.py`, `build_response_letter_r2.py` (in `code/manuscript_build_r2/`).

## 4. Known limits

* The dataset's own pre-processing (band-pass type, order, phase; resampling) is not documented in the dataset README or in the original article, and the unfiltered recordings are not released; the temporal-support analyses therefore cover the operations we apply and a proxy for the undocumented filter.
* Raw EEG (38 GB) and the 250 Hz epoch files (0.7 GB) are not included; they can be re-created with the extraction scripts. All analyses that need only the window features can be run from `data_manifests/primary_window_features.csv.gz`.
* The analysis plan was internal and amended; analyses added in response to the reviews are post hoc (see `plan/AMENDMENTS_R2.md`).
