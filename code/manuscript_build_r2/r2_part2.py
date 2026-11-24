# Part 2 of manuscript_r2 (condensed): Methods 4.4-4.5 and Results 5.1-5.3. Executed in the namespace of manuscript_r2.
_d = 2 ** 0.5 * NormalDist().inv_cdf(0.55); _ba = NormalDist().cdf(_d / 2)
A(H2("Additional analyses", "tmethods"))
A(PP("<b>Components and time course.</b> CPP-like (mean amplitude and slope over CPz, CP1, CP2) and LRP-like (C3/C4, C5/C6, CP3/CP4, CP5/CP6 differences) baselines were evaluated on the same trials and splits. "
     "The decoding was repeated in 100 ms windows between −750 and −50 ms, and in a stimulus-locked setting with a 300 ms window ending 400 to 1100 ms after onset and a processing latency of 0 or 150 ms."))
A(PP("<b>Calibration (RQ3).</b> Accuracy was crossed with low and high confidence, giving four cells. For each contrast we report class counts per held-out participant, the number of evaluable participants (both classes present, at least 3 trials per class), the pooled AUC with participant-bootstrap intervals, "
     "and a permutation test whose statistic is the pooled AUC of the contrast (labels shuffled within participant inside the contrast, whole procedure re-fitted); participants lacking a class contribute to the pooled AUC and are not evaluable for participant-level means. "
     "A four-way classifier and a two-stage analysis (accuracy-decoder score of incorrect/high against incorrect/low trials) were added. The feasibility rule (at least 100 incorrect/high trials and no participant above 25%) shows that the analysis is possible, not that it is powered."))
A(PP("<b>Sequential effects (RQ4).</b> For consecutive retained trials N and N+1 in a run, the neural confidence state <i>S</i> is the out-of-participant high-versus-low decoder score on trial N and <i>C</i> is reported confidence, both z-scored within participant. "
     "Choice repetition was modeled by a logistic generalized estimating equation (GEE) with participant clusters and an exchangeable working correlation,"))
A(EQ("logit P(repeat) = β<sub>0</sub> + β<sub>1</sub><i>S</i> + β<sub>2</sub><i>D</i> + β<sub>3</sub><i>A</i> + β<sub>4</sub><i>T</i>", "eq_gee1"))
A(PP("where <i>D</i> indicates a repeated motion direction, <i>A</i> is accuracy on trial N, and <i>T</i> is ln RT on trial N; the benchmark model replaces <i>S</i> by <i>C</i>. Log RT and accuracy on trial N+1 were modelled with identity and logit links,"))
A(EQ("ln RT<sub>N+1</sub> = β<sub>0</sub> + β<sub>1</sub><i>S</i> + β<sub>2</sub><i>T</i> + β<sub>3</sub><i>A</i>;  logit P(accurate<sub>N+1</sub>) = β<sub>0</sub> + β<sub>1</sub><i>S</i> + β<sub>2</sub><i>A</i> + β<sub>3</sub><i>T</i>", "eq_gee2"))
A(PP("<i>S</i> is a generated regressor, so with 24 clusters we report robust and bias-reduced (Mancl and DeRouen {Mancl}, <i>t</i> on 23 degrees of freedom) inference and a participant bootstrap (500 resamples) that re-fits the decoder in every resample."))
A(PP("<b>Sensitivity.</b> A non-significant result is not evidence of absence. For every null claim we report an interval and the minimum detectable effect at 80% power (Hanley and McNeil {Hanley} for pooled contrasts; permutation null plus 0.84 standard errors for mean AUCs). "
     f"The smallest effect of interest is AUC 0.55, which for equal-variance normal scores corresponds to <i>d</i> = {_d:.2f} and a best-case single-trial balanced accuracy of {100 * _ba:.1f}%; an effect below it could not support individual-level detection of overconfidence, the application that motivates RQ3, and it exceeds all three primary effects. "
     "The equivalence margin for classifier comparisons is ±0.02 AUC {Schuirmann,Lakens}, smaller than the weakest primary effect above chance (0.027); both are stated conventions and not empirically derived bounds. The permutation 95th percentile is a rejection threshold and not a power estimate."))
A(H2("Plan provenance and reproducibility", "provenance"))
A(PP("The analyses followed an internal plan document that has no external time stamp and was edited in place. File-system times (Supplementary Table S1) show that the plan was created before the full-sample run, that the stimulus-locked, time-resolved, and tercile analyses came later, and that the comparison decoders were added as a second amendment. "
     "The plan was not preregistered, and the flexible RT control, matching, component baselines, and all analyses added in response to the reviews are post hoc. "
     f"A versioned package (release {REL['tag']}, commit {REL['commit']}) contains the executable pipeline, plan, environment, channel mask, trial and pair indices, primary feature matrix, seeds, selection rules, fold-wise weights, predictions, permutation statistics, and table-generation scripts, and its verification scripts reproduce the primary result and check the tables of this manuscript against the stored predictions and permutation distributions."))

# ============================================================================================== 5 Results
A(H1("Results", "results"))
A(H2("Behaviour and retention", "behavior"))
A(PP(f"The analysis includes {A1['n_subjects']} participants, {A1['n_runs']} runs, and {n(nall)} valid trials. Accuracy averaged {100 * beh['acc_mean']:.1f}% (SD {100 * beh['acc_sd']:.1f}), close to the calibrated target, and mean RT was {beh['rt_mean']:.0f} ms. "
     f"Confidence was higher on correct than on incorrect trials ({beh['conf_correct']:.2f} versus {beh['conf_incorrect']:.2f}), and RT was negatively related to confidence (mean within-participant Spearman ρ = {f2(beh['rt_conf_rho'])}) and to accuracy (ρ = {f2(beh['rt_acc_rho'])}). "
     f"The selected window retained {n(nret)} trials. They are slower, less accurate ({100 * cc_all['acc_ret']:.1f}% versus {100 * cc_all['acc_exc']:.1f}%), and less confident ({cc_all['conf_ret']:.2f} versus {cc_all['conf_exc']:.2f}) than the {n(cc_all['n_exc'])} excluded trials. "
     f"Retention was very uneven: the median participant retained {100 * rp['median']:.1f}% of valid trials, but {rp['n_below_50']} participants retained less than half and participant {rp['argmin']} only {100 * rp['min']:.1f}%, so participants contributed {rp['n_retained_min']} to {rp['n_retained_max']} trials (median {rp['n_retained_median']:.0f}; Supplementary Table S3). "
     f"The results therefore describe mostly slower responders' slower trials. The incorrect/high cell contains {ca['IH']} trials, contributed by {A4['IH_participants']} of {A1['n_subjects']} participants with no participant contributing more than {100 * A4['IH_max_share']:.1f}%."))
A(H2("RQ1 and RQ2: choice, accuracy, and confidence", "primary"))
A(PP(f"Out-of-participant decoding of choice was above chance (mean AUC {f3(U['choice']['mean'])}, SD {f3(U['choice']['sd'])}, 95% interval {ci(U['choice']['ci95_boot'])}; {U['choice']['n_above']} of {U['choice']['n']} participants above 0.5; permutation {pf(U['choice']['perm']['p_mean'])}), "
     f"as was accuracy ({f3(U['accuracy']['mean'])}, SD {f3(U['accuracy']['sd'])}, {ci(U['accuracy']['ci95_boot'])}; {U['accuracy']['n_above']} of {U['accuracy']['n']}; {pf(U['accuracy']['perm']['p_mean'])}) and confidence, high versus low "
     f"({f3(U['confidence']['mean'])}, SD {f3(U['confidence']['sd'])}, {ci(U['confidence']['ci95_boot'])}; {U['confidence']['n_above']} of {U['confidence']['n']}; {pf(U['confidence']['perm']['p_mean'])}) ({{T:primary}}). "
     f"The permutation null had a mean of {f3(U['choice']['perm']['null_mean'])} and a 95th percentile of {f3(U['choice']['perm']['null_p95'])} for choice ({f3(U['accuracy']['perm']['null_p95'])} for accuracy and {f3(U['confidence']['perm']['null_p95'])} for confidence), "
     f"and the Holm-adjusted <i>p</i>-values of the three primary tests were {pp(hol['choice'])}, {pp(hol['accuracy'])}, and {pp(hol['confidence'])}. "
     f"Within-participant cross-validation yielded {f3(U['choice']['within_participant_10fold']['mean'])}, {f3(U['accuracy']['within_participant_10fold']['mean'])}, and {f3(U['confidence']['within_participant_10fold']['mean'])}, higher than the out-of-participant values, which suggests that part of the information is participant-specific."))
A(T("Primary decoding performance (AUC, retrospective window)", [["", "Choice", "Accuracy", "Confidence"],
    ["LOSO mean (SD)"] + [f"{f3(U[t]['mean'])} ({f3(U[t]['sd'])})" for t in TG],
    ["95% interval"] + [ci(U[t]['ci95_boot']) for t in TG],
    ["Participants above 0.5"] + [f"{U[t]['n_above']}/{U[t]['n']}" for t in TG],
    ["Permutation <i>p</i>"] + [pp(U[t]['perm']['p_mean']) for t in TG],
    ["Holm-adjusted <i>p</i>"] + [pp(hol[t]) for t in TG],
    ["Null 95th percentile"] + [f3(U[t]['perm']['null_p95']) for t in TG],
    ["LOSO pooled AUC"] + [f3(U[t]['pooled_auc']) for t in TG],
    ["Shrinkage LDA"] + [f3(U[t]['lda']['mean']) for t in TG],
    ["<i>C</i> = 0.01 / 1"] + [f"{f3(U[t]['C0.01']['mean'])} / {f3(U[t]['C1.0']['mean'])}" for t in TG],
    ["Within-participant 10-fold"] + [f3(U[t]['within_participant_10fold']['mean']) for t in TG]], [2.6, 1.95, 1.95, 1.95], "primary"))

# ---- 5.3 response-time control: estimands, uncorrected and Holm-corrected inference
A(H2("Response-time control: estimands and inference", "rtcontrol"))
TQ = {t: N2B[t]["terciles_quantile"] for t in TG}; TR = {t: N2B[t]["terciles_rank"] for t in TG}; TD = {t: N2B[t]["deciles_pairs"] for t in TG}
def hl(getp): return dict(zip(TG, holm([getp(t) for t in TG])))
H_ = {"unc": hol, "rl": hl(lambda t: RL[t]["perm"]["p_mean"]), "rx": hl(lambda t: RX[t]["perm"]["p_mean"]), "inc": hl(lambda t: I_[t]["p_perm_rt_stratified"]), "tq": hl(lambda t: TQ[t]["p_perm"]), "tr": hl(lambda t: TR[t]["p_perm"]), "td": hl(lambda t: TD[t]["p_perm"]), "mt": hl(lambda t: MT[t]["perm_draw1"]["p_mean"])}
ABSTRACT = ABSTRACT.replace("@@HOLM_INC@@", f"p = {H_['inc']['choice']:.3f}")
assert len(ABSTRACT.split()) <= 150, len(ABSTRACT.split())
RTQ = N2["accuracy"]["all_trials_batch(first manuscript) | quantile_cuts(first manuscript)"]; RTQc = N2["accuracy"]["retained_batch(canonical) | quantile_cuts(first manuscript)"]
A(PP(f"Response time alone predicted accuracy (AUC {f3(P_['accuracy']['rt_only_flex']['mean'])} with the flexible RT term) and confidence ({f3(P_['confidence']['rt_only_flex']['mean'])}) better than the EEG did, but not choice ({f3(P_['choice']['rt_only_flex']['mean'])}). "
     "The analyses in {T:rtctl} and {T:rtinf} answer different questions and do not all agree. "
     f"<b>Residualization</b> asks whether the features carry information that is not a function of RT. Choice decoding was unchanged (AUC {f3(RL['choice']['mean'])}, {pf(RL['choice']['perm']['p_mean'])}; spline {f3(RX['choice']['mean'])}, {pf(RX['choice']['perm']['p_mean'])}), whereas accuracy decoding fell to chance ({f3(RL['accuracy']['mean'])}, {pf(RL['accuracy']['perm']['p_mean'])}; spline {f3(RX['accuracy']['mean'])}, {pf(RX['accuracy']['perm']['p_mean'])}) "
     f"and so did confidence decoding ({f3(RL['confidence']['mean'])}, {pf(RL['confidence']['perm']['p_mean'])}; spline {f3(RX['confidence']['mean'])}, {pf(RX['confidence']['perm']['p_mean'])}). "
     f"<b>Incremental prediction</b> asks whether EEG adds to RT. A decoder with EEG and flexible RT predicted accuracy no better than RT alone (AUC {f3(I_['accuracy']['auc_eeg_plus_rt'])} versus {f3(I_['accuracy']['auc_rt_only'])}; difference {sg(I_['accuracy']['delta'])}, {ci(I_['accuracy']['delta_ci95_boot'])}; RT-stratified permutation {pf(I_['accuracy']['p_perm_rt_stratified'])}) "
     f"or confidence ({f3(I_['confidence']['auc_eeg_plus_rt'])} versus {f3(I_['confidence']['auc_rt_only'])}; {sg(I_['confidence']['delta'])}, {pf(I_['confidence']['p_perm_rt_stratified'])}), and added {sg(I_['choice']['delta'])} for choice ({f3(I_['choice']['auc_eeg_plus_rt'])} versus {f3(I_['choice']['auc_rt_only'])}; {ci(I_['choice']['delta_ci95_boot'])}; improvement in {I_['choice']['n_participants_improved']} of {I_['choice']['n']} participants; {pf(I_['choice']['p_perm_rt_stratified'])}, Holm-adjusted {pf(H_['inc']['choice'])}). The statement that EEG did not add to RT therefore applies to accuracy and confidence only: for choice the increment is small but remains significant after Holm correction over the three targets (Table 4), although it is not robust to joint matching on RT and stimulus direction or to a 100 ms buffer."))
A(PP(f"<b>Stratification</b> asks whether the scores discriminate within RT bins, and for accuracy its result depends on the bins. Within participant-specific terciles with quantile cut points the accuracy AUC was {f3(TQ['accuracy']['mean'])} ({ci(TQ['accuracy']['ci95_boot'])}; one-sided <i>t</i>-test on participant AUCs {pf(TQ['accuracy']['p_t_onesided'])}, "
     f"permutation {pf(TQ['accuracy']['p_perm'])}, Holm-adjusted {pf(H_['tq']['accuracy'])}), with terciles of the within-participant RT rank {f3(TR['accuracy']['mean'])} (<i>t</i>-test {pf(TR['accuracy']['p_t_onesided'])}, permutation {pf(TR['accuracy']['p_perm'])}), "
     f"and with deciles, which leave less RT variation within a bin, {f3(TD['accuracy']['mean'])} (<i>t</i>-test {pf(TD['accuracy']['p_t_onesided'])}, permutation {pf(TD['accuracy']['p_perm'])}). "
     "The accuracy effect within coarse terciles is thus nominally significant by <i>t</i>-test for one definition, not significant by permutation or after correction, and it shrinks as the bins become finer, as expected if it reflects RT variation inside the bins; it is not zero by every criterion, so we do not claim that it vanishes under every RT control. "
     f"With the normalization and cut points of the first version of this manuscript the tercile result is reproduced exactly ({f3(RTQ['mean'])}, <i>t</i>-test {pf(RTQ['p_t_onesided'])}); with the present normalization the same cut points give {f3(RTQc['mean'])} ({pf(RTQc['p_t_onesided'])}), so the difference to the rank-based value is due to the tercile definition and not to the normalization (Supplementary Table S13). "
     f"For choice the stratified AUC was {f3(TQ['choice']['mean'])}, {f3(TR['choice']['mean'])}, and {f3(TD['choice']['mean'])} (permutation {pp(max(TQ['choice']['p_perm'], TR['choice']['p_perm'], TD['choice']['p_perm']))} or smaller), highest in the fastest tercile ({f3(P_['choice']['rt_tercile_stratified']['by_tercile'][0])}, versus {f3(P_['choice']['rt_tercile_stratified']['by_tercile'][1])} and {f3(P_['choice']['rt_tercile_stratified']['by_tercile'][2])}); "
     f"confidence showed no effect in any scheme ({f3(TQ['confidence']['mean'])}, {f3(TR['confidence']['mean'])}, {f3(TD['confidence']['mean'])})."))
A(PP(f"<b>Matching</b> equalized the classes within participant, RT decile, and (for choice) stimulus direction. The matched choice AUC was {f3(MT['choice']['auc_mean_over_draws'])} (SD {f3(MT['choice']['auc_sd_over_draws'])} over 10 draws; {n(MT['choice']['n_trials_per_draw'])} trials per draw; permutation {pf(MT['choice']['perm_draw1']['p_mean'])}), "
     f"and the matched accuracy and confidence AUCs were {f3(MT['accuracy']['auc_mean_over_draws'])} ({pf(MT['accuracy']['perm_draw1']['p_mean'])}) and {f3(MT['confidence']['auc_mean_over_draws'])} ({pf(MT['confidence']['perm_draw1']['p_mean'])}). "
     "Matching uses fewer trials, so the non-significant matched choice result is not evidence of absence ({S:sens_results}), but the evidence that the choice effect is independent of RT and stimulus direction jointly is weak. "
     "Taken together, for confidence no analysis shows EEG information beyond RT; for accuracy the evidence is absent under residualization, incremental prediction, and matching and borderline under coarse stratification; for choice it persists under residualization and stratification and EEG adds a small increment to flexible RT, but not under joint matching."))
A(T("Response-time control: estimates (mean participant AUC)", [["Analysis", "Choice", "Accuracy", "Confid."],
    ["Uncorrected"] + [f3(U[t]['mean']) for t in TG],
    ["RT only, linear"] + [f3(P_[t]['rt_only_linear']['mean']) for t in TG],
    ["RT only, flexible"] + [f3(P_[t]['rt_only_flex']['mean']) for t in TG],
    ["Residualized, linear"] + [f3(RL[t]['mean']) for t in TG],
    ["Residualized, spline"] + [f3(RX[t]['mean']) for t in TG],
    ["EEG + RT, flexible"] + [f3(I_[t]['auc_eeg_plus_rt']) for t in TG],
    ["Increment over RT only"] + [sg(I_[t]['delta']) for t in TG],
    ["Terciles, cut points"] + [f3(TQ[t]['mean']) for t in TG],
    ["Terciles, rank thirds"] + [f3(TR[t]['mean']) for t in TG],
    ["Deciles, same-bin pairs"] + [f3(TD[t]['mean']) for t in TG],
    ["RT-matched"] + [f3(MT[t]['auc_mean_over_draws']) for t in TG]], [3.0, 1.7, 1.7, 1.7], "rtctl"))
A(T("Response-time control: permutation <i>p</i>, uncorrected / Holm-adjusted over the three targets", [["Analysis", "Choice", "Accuracy", "Confid."],
    ["Uncorrected"] + [f"{pp(U[t]['perm']['p_mean'])} / {pp(H_['unc'][t])}" for t in TG],
    ["Residualized, linear"] + [f"{pp(RL[t]['perm']['p_mean'])} / {pp(H_['rl'][t])}" for t in TG],
    ["Residualized, spline"] + [f"{pp(RX[t]['perm']['p_mean'])} / {pp(H_['rx'][t])}" for t in TG],
    ["Increment over RT"] + [f"{pp(I_[t]['p_perm_rt_stratified'])} / {pp(H_['inc'][t])}" for t in TG],
    ["Terciles, cut points"] + [f"{pp(TQ[t]['p_perm'])} / {pp(H_['tq'][t])}" for t in TG],
    ["Terciles, rank thirds"] + [f"{pp(TR[t]['p_perm'])} / {pp(H_['tr'][t])}" for t in TG],
    ["Deciles, same-bin pairs"] + [f"{pp(TD[t]['p_perm'])} / {pp(H_['td'][t])}" for t in TG],
    ["RT-matched"] + [f"{pp(MT[t]['perm_draw1']['p_mean'])} / {pp(H_['mt'][t])}" for t in TG]], [2.4, 1.9, 1.9, 1.9], "rtinf"))
