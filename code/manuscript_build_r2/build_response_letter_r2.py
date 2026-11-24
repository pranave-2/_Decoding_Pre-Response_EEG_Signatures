"""Point-by-point response letter (docx) for the 2nd review of IJIES paper 20266918 (revision R2). Reviewer comments are quoted verbatim from review_comments_r2.json; locations come from numbers.json (written by build_r2.py); numbers from results_final_r2.json via manuscript_r2."""
import json, os, sys
import docx
from docx.shared import Pt, Cm, RGBColor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import manuscript_r2 as M
RC = json.load(open(f"{HERE}/review_comments_r2.json")); NUM = json.load(open(f"{HERE}/numbers.json"))
def L(k): return NUM.get(k) or "the Supplementary Material"
f3, f2, sg, pf, ci, n = M.f3, M.f2, M.sg, M.pf, M.ci, M.n
import re
def plain(t): return re.sub(r"<[^>]+>", "", t).replace("&lt;", "<").replace("&gt;", ">")
def pfp(p): return plain(pf(p))
d = docx.Document(); st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(11)
sec = d.sections[0]; sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = sec.bottom_margin = Cm(2.0)
def _res(t): return re.sub(r"\{L\('([^']+)'\)\}", lambda m: L(m.group(1)), t)
def para(text, bold=False, italic=False, color=None, indent=0, size=11, before=0, after=4):
    p = d.add_paragraph(); p.paragraph_format.left_indent = Cm(indent); p.paragraph_format.space_before = Pt(before); p.paragraph_format.space_after = Pt(after)
    r = p.add_run(_res(text)); r.bold = bold; r.italic = italic; r.font.size = Pt(size)
    if color: r.font.color.rgb = RGBColor(*color)
    return p
def labelled(label, text, indent=0):
    p = d.add_paragraph(); p.paragraph_format.left_indent = Cm(indent); p.paragraph_format.space_after = Pt(4); r = p.add_run(label + " "); r.bold = True; p.add_run(_res(text))
def item(title, quote, response, changes):
    para(title, bold=True, before=8); para(quote, italic=True, indent=0.6, color=(0x33, 0x33, 0x33)); labelled("Response.", response); labelled("Changes in the manuscript.", changes)

U, TQ, TR, TD, I_, RL, RX, MT = M.U, M.TQ, M.TR, M.TD, M.I_, M.RL, M.RX, M.MT
H_ = M.H_; N3 = M.N3; W100 = M.W100; N4 = M.N4; N5 = M.N5; N5B = M.N5B; A9 = M.A9; VT = M.VT; an = M.an; REL = M.REL; pv = M.pv; G = M.G
RTQ, RTQc = M.RTQ, M.RTQc
nT = A9["n_participants_temporal"]; who = "all 24 participants" if nT == 24 else f"{nT} of the 24 participants"
dec3 = ("V1_boxcar", "V2_causal_decim", "V3_trunc_decim")
mx_mean = max(abs(VT[t][v]["diff_vs_V0"]["mean"]) for t in VT for v in dec3); mx_part = max(VT[t][v]["diff_vs_V0"]["max_abs_participant_diff"] for t in VT for v in dec3)
HAS34 = "P4_zerophase_future_part" in VT["choice"]

para("Response to the Reviewers (2nd review, revision R2)", bold=True, size=14, after=2)
para("Paper ID 20266918: Decoding Pre-Response EEG Signatures of Choice, Accuracy, and Confidence in Perceptual Decision-Making", bold=True)
para("International Journal of Intelligent Engineering and Systems", italic=True)
para("We thank the reviewers and the editor for the detailed comments. We answer the eight numbered comments of the 3rd reviewer, the six additional comments, and the editor's requests point by point. "
     "All modifications and additions relative to the previous revision (R1) are marked in red font in the revised manuscript; a clean copy and the Supplementary Material (Tables S1–S18) are provided. "
     "Section, table, and figure numbers below refer to the revised manuscript. Every number in the manuscript, supplement, and this letter is generated from one machine-readable result file by the scripts of the reproducibility package "
     f"(release {REL['tag']}, commit {REL['commit']}, {REL['url']}).", after=6)
para("Summary of the main changes", bold=True, before=4)
for t in (
    f"Temporal support. The 1 kHz re-extraction now covers {who} (R1: 9). We state the phase, order, support, and edge handling of the decimation filter we apply (" + L('T:ops') + "), report that the type, order, and phase of the supplied band-pass are documented neither in the dataset README nor in the original article, and test causal, truncated, and window-split variants of the operations that we can test ({L('S:temporal')}).",
    "Response-time conclusions. R1 stated that accuracy and confidence information vanished under every RT control; this was too strong for accuracy. The RT estimands are now separated (residualization, incremental prediction, stratification, matching), with uncorrected and Holm-corrected inference (" + L('T:rtctl') + " and " + L('T:rtinf') + "). "
    "We also found that the explanation given in R1 for the changed tercile result (a different normalization) was wrong, and we corrected it with a reproduction of the first manuscript's value (Supplementary Table S13).",
    f"Window selection. The tie-break and the complete grid with retention counts are stated; the two windows that meet the criteria with L = 600 ms were both analysed. The accuracy and confidence conclusions are the same in both, but the choice effect is not significant with B = 100 ms (AUC {f3(W100['choice']['mean'])}, {pfp(W100['choice']['perm']['p_mean'])}); this is now reported in the abstract, results, discussion, and conclusion.",
    "Normalization and deployment. The included trials of each fit are defined; training-only, calibration-run, causal running, and labeled-trials-only normalization are reported; claims are limited to retrospective batch decoding.",
    "Null results. Participant-level class counts, evaluable participants, missing-class handling, participant-bootstrap intervals, permutation inference for the four-way analysis, a justified smallest effect of interest, minimum detectable effects, small-sample-corrected GEE, and a participant bootstrap that re-fits the decoder are reported; conclusions are confined to failure to detect effects in this sample and with this proxy.",
    "Log-variance AUCs and classifier statements. The claim that below-chance AUCs are a known cross-validation artifact was removed and replaced by diagnostics (orientation, scaling, shift, permutation null, template decoder). The statement that classifier choice does not matter was replaced by a statement limited to the fixed configurations tested.",
    "Reproducibility. Release R2 of the public repository contains the executable primary pipeline, the feature matrix, fold-wise weights, predictions, seeds, trial indices, the plan with dated amendments, and a SHA-256 manifest; the primary decoding and permutation test can be regenerated without the raw EEG.",
):
    d.add_paragraph(_res(t), style="List Bullet")

# ---------------------------------------------------------------------------------------------------------------------------------- 3rd reviewer, numbered comments
para("3rd reviewer", bold=True, size=12, before=10)
Q = {m["n"]: m for m in RC["main"]}
def quote(n): return f"{n}. [{Q[n]['origin']}] {Q[n]['text']}"

item("Comment 1: temporal isolation of the features", quote(1),
     "We agree that a 150 ms buffer does not establish temporal isolation, and we no longer describe the protocol as leakage-controlled (abstract, Introduction, Section 4.1, Conclusion); it is a response-buffered, retrospective protocol. "
     f"The operation that we apply is specified in " + L('T:ops') + ": a forward–backward (zero-phase) Chebyshev type I decimation filter (order 8, 0.05 dB ripple, cut-off 100 Hz) applied to each whole run, so that edge handling affects only the run ends; "
     f"its effective kernel together with the window mean has {100 * an[0]['share_L1_after_window_end']:.2f}% of its absolute weight after the window end and {an[0]['share_L1_after_window_end_beyond_150ms']:.6f} beyond 150 ms. "
     "For the supplied band-pass we checked the dataset README and the original article (Gherman and Philiastides, 2018): both give only the pass band (0.5–40 Hz) and, in the README, a list of the operations in which the band-pass precedes the resampling to 1000 Hz; neither states the filter type, order, phase, impulse response, or edge handling, "
     "and the unfiltered recordings are not released. These properties therefore cannot be specified from public documents, and " + L('T:ops') + " says so instead of assuming them. "
     f"The sensitivity analysis now covers {who} (R1: 9). A plain mean of the 1 kHz samples (no decimation filter), causal decimation, and decimation of data truncated at the window end changed the mean AUC by at most {mx_mean:.3f} and the AUC of any participant by at most {mx_part:.3f}, so the decimation step does not carry the result. "
     + (f"For the undocumented band-pass we split a zero-phase proxy (order 4, 0.5–40 Hz) exactly into the part that depends on samples inside the window and the part that depends on later samples; the inside part gave mean AUCs of {f3(VT['choice']['P3_zerophase_inside_part']['mean'])}, {f3(VT['accuracy']['P3_zerophase_inside_part']['mean'])}, and {f3(VT['confidence']['P3_zerophase_inside_part']['mean'])} (choice, accuracy, confidence) and the later-sample part {f3(VT['choice']['P4_zerophase_future_part']['mean'])}, {f3(VT['accuracy']['P4_zerophase_future_part']['mean'])}, and {f3(VT['confidence']['P4_zerophase_future_part']['mean'])}; this bounds what such a filter could add and is not a statement about the dataset's own filter. " if HAS34 else "")
     + "Causal and truncated versions of the proxy change the features drastically (correlations with the primary features about 0.2), so they do not isolate leakage, and the manuscript says so. The effect of the dataset's own band-pass remains untested.",
     f"Section 3, {L('S:window')} with {L('T:ops')}, {L('S:temporal')} with {L('T:temporal')} and the text on the split proxy, Supplementary Tables S9, S17, S18, Limitations, Conclusion.")

item("Comment 2: the response-time conclusion", quote(2),
     "The reviewer is right: the statement that accuracy vanishes under both controls was false for stratification, and the explanation we gave in R1 for the changed value was also incorrect. We separated the estimands and report corrected and uncorrected inference for each. "
     f"Residualization (linear/spline): choice {f3(RL['choice']['mean'])}/{f3(RX['choice']['mean'])}, accuracy {f3(RL['accuracy']['mean'])}/{f3(RX['accuracy']['mean'])} ({pfp(RX['accuracy']['perm']['p_mean'])}), confidence {f3(RL['confidence']['mean'])}/{f3(RX['confidence']['mean'])}. "
     f"Incremental prediction under the same held-out-participant protocol (EEG plus flexible RT against RT only): accuracy {f3(I_['accuracy']['auc_eeg_plus_rt'])} versus {f3(I_['accuracy']['auc_rt_only'])} ({pfp(I_['accuracy']['p_perm_rt_stratified'])}), confidence {f3(I_['confidence']['auc_eeg_plus_rt'])} versus {f3(I_['confidence']['auc_rt_only'])}, choice +{I_['choice']['delta']:.3f}. "
     f"Stratification: for accuracy the AUC within participant-specific terciles with quantile cut points is {f3(TQ['accuracy']['mean'])} (one-sided t-test {pfp(TQ['accuracy']['p_t_onesided'])}, permutation {pfp(TQ['accuracy']['p_perm'])}, Holm-adjusted {pfp(H_['tq']['accuracy'])}), with rank-based terciles {f3(TR['accuracy']['mean'])} (t-test {pfp(TR['accuracy']['p_t_onesided'])}, permutation {pfp(TR['accuracy']['p_perm'])}), and with deciles (a finer RT control) {f3(TD['accuracy']['mean'])} (permutation {pfp(TD['accuracy']['p_perm'])}); "
     "the accuracy effect is therefore borderline in coarse bins and shrinks with finer bins, and the manuscript no longer claims that it vanishes under every control. "
     f"Reproduction of the first manuscript's value: with the first version's normalization and cut points we obtain {f3(RTQ['mean'])} (t-test {pfp(RTQ['p_t_onesided'])}); with the present normalization and the same cut points {f3(RTQc['mean'])} ({pfp(RTQc['p_t_onesided'])}); the change to the rank-based value is due to the tercile definition and not to the normalization (Supplementary Table S13). "
     "Matching on RT decile gave null results for accuracy and confidence and removed the choice effect when stimulus direction was matched as well. We also state that RT adjustment is a modelling choice and not a causal test of speed contamination (Section 6.2).",
     f"Abstract, {L('S:rtcontrol')} with {L('T:rtctl')} and {L('T:rtinf')}, Section 4.3, {L('S:disc2')}, Conclusion, Supplementary Table S13.")

item("Comment 3: window selection", quote(3),
     f"The criterion alone does not choose B, and the manuscript now says so. The complete grid with retention counts (percent and number of trials) is Supplementary Table S2. The rule is: among windows with B ≥ 100 ms and at least 80% retention choose the largest L, and break ties by the largest B. "
     f"For L = 600 ms the buffers 100 and 150 ms both qualify ({100 * M.r600[100][0]:.1f}%, {n(M.r600[100][1])} trials, and {100 * M.r600[150][0]:.1f}%, {n(M.r600[150][1])} trials), so the tie-break to the largest B is an additional criterion that was written in the internal analysis plan; it was missing from the first manuscript. "
     "Because the plan was edited in place and has no external time stamp, we do not claim a verifiable prospective selection or preregistration (Supplementary Table S1 gives the file times of the plan, scripts, and results, and the package contains the plan and dated amendments). "
     f"We analysed both windows in full (Supplementary Table S14). With B = 100 ms the mean AUCs were {f3(W100['choice']['mean'])} (choice, {pfp(W100['choice']['perm']['p_mean'])}), {f3(W100['accuracy']['mean'])} (accuracy), and {f3(W100['confidence']['mean'])} (confidence); after flexible RT residualization {f3(W100['choice']['resid_flex']['mean'])}, {f3(W100['accuracy']['resid_flex']['mean'])}, and {f3(W100['confidence']['resid_flex']['mean'])}. "
     "The accuracy and confidence conclusions are the same in both windows; the choice effect is not robust to the buffer and is described that way in the abstract, results, discussion, and conclusion.",
     f"{L('S:window')} (selection rule), {L('S:normsens')} (window paragraph), {L('S:provenance')}, Abstract, Discussion, Conclusion, Supplementary Tables S1, S2, S14.")

item("Comment 4: transductive normalization and deployment setting", quote(4),
     "We define precisely which trials enter each step (Section 4.2): normalization and the RT regression use all retained trials of the participant (RT ≥ 750 ms; all ratings and accuracy classes); training uses the labeled retained trials of the other 23 participants; testing uses the labeled retained trials of the held-out participant; "
     "ratings 4 to 6 are neither trained on nor tested but contribute to the normalization batch; trials with RT below 750 ms enter nothing. We describe this as transductive adaptation that needs a batch of the new participant's trials and completed response times, and we limit the claims to retrospective batch decoding (abstract, Introduction, Discussion). "
     f"Sensitivity analyses: all-trial batch (change at most {max(abs(M.d8(t, 'all_trials_batch')['mean']) for t in M.N8):.4f}), pooled training participants only (no target data), the participant's other run as an unlabeled calibration batch, causal running statistics, RT regression estimated on training participants only, "
     f"and, new in R2, a normalization batch restricted to the labeled trials of the target (confidence: {sg(N4['confidence']['diff'])}, {ci(N4['confidence']['diff_ci95'])}), which shows that the {n(N4['confidence']['n_medium_trials'])} medium-confidence trials do not affect the result. "
     "A stimulus-locked evaluation in which only information available at a fixed time after stimulus onset is used, with and without a 150 ms processing latency, did not reproduce the effects, so no claim of advance prediction is made.",
     f"{L('S:decoder')}, {L('S:normsens')}, {L('S:timeres')}, Section 6.4 (retrospective decoding), Supplementary Table S10.")

item("Comment 5: public repository and reproducibility", quote(5),
     f"We looked at the repository that the manuscript links to (renamed _Decoding_Pre-Response_EEG_Signatures). It has two commits (bb5007b, the initial commit, and fa3f697, the R1 package), and a search of the full history of both commits finds no file that contains the string spatial_integration or a statement that scripts were lost; "
     "the README describes the R1 package and its run order. We therefore cannot identify the README to which the reviewer refers; if it belongs to another repository, please let us know its address. "
     "Independently of that, the R2 release is designed so that the reported primary analysis can be regenerated and checked: "
     f"(i) release {REL['tag']}, commit {REL['commit']}, with a SHA-256 manifest of every file (verify_manifest.py); (ii) data_manifests/primary_window_features.csv.gz, the 6,090 retained trials × 53 channels, and code/analysis_v3/reproduce_primary.py, which regenerates the primary AUCs and the 1000-permutation p-values from it without the raw EEG "
     f"(run result in results/reproduce_primary_log.txt: {M.REPRO_STATUS}); (iii) the extraction scripts that create the epoch files and the 1 kHz window features from ds002739; (iv) the retained-trial indices, adjacent-pair indices, channel mask, normalization and RT-regression settings, decoder configurations with seeds and selection rules (configs/); "
     "(v) participant-level predictions of all primary analyses, comparison-decoder scores, fold-wise weights of the primary decoder (the only 'model' artifacts, since every decoder is re-fitted in each fold), and the permutation null distributions; "
     "(vi) the analysis plan, the dated amendments, and the file times of plan, scripts, and results; (vii) the environment with exact package versions; (viii) one CSV per table and the scripts that generate the manuscript, supplement, and this letter from one result file.",
     f"Section 4.5 and Data and Code Availability (repository address, release tag, commit); package README.")

item("Comment 6: calibration and sequential null results", quote(6),
     "We confine the conclusions to failure to detect effects in this sample and with this proxy (Sections 5.8–5.10 and 6.4). For every calibration contrast we report the class counts per held-out participant, the number of evaluable participants (both classes present, at least 3 trials per class), "
     "the missing-class rule (participants lacking a class contribute to the pooled AUC and are not evaluable for participant-level means), the permutation statistic (pooled AUC of the contrast; labels shuffled within participant inside the contrast; whole procedure re-fitted; 1000 permutations), and participant-bootstrap intervals ({L('T:calib')}; Supplementary Table S6). "
     f"The four-way analysis now has permutation inference (balanced accuracy {f3(M.fw['balanced_accuracy'])}, {pfp(M.fw['p_bal_acc'])}; macro AUC {f3(M.fw['macro_auc'])}, {pfp(M.fw['p_macro_auc'])}). "
     f"The smallest effect of interest is AUC 0.55 (Section 4.4): for equal-variance normal scores it corresponds to d = {M.SES['cohens_d']:.2f} and a best-case single-trial balanced accuracy of {100 * M.SES['best_case_balanced_accuracy']:.1f}%, below which individual-level detection of overconfidence, the application motivating RQ3, would not be possible, and above all three primary effects. "
     f"The upper bound of the participant-bootstrap interval was below it for incorrect/high versus incorrect/low ({f3(M.CCM['IH_vs_IL']['ci95'][1])}) and incorrect/low versus correct/low ({f3(M.CCM['IL_vs_CL']['ci95'][1])}) but not for incorrect/high versus correct/high ({ci(M.CCM['IH_vs_CH']['ci95'])}); the minimum detectable AUCs at 80% power are in Section 5.10 and Supplementary Table S11. "
     "For RQ4 we report robust and bias-reduced (Mancl and DeRouen) standard errors with t on 23 degrees of freedom and a participant bootstrap that re-fits the decoder in every resample (500 resamples, with the number of non-converged resamples); "
     f"the model equations, links, covariates, and the handling of the generated decoder score are in Section 4.4. The neural-state coefficient was {f3(G['M1']['S']['b'])} ({pfp(G['M1']['S']['p_bias_reduced_t23'])}), and the sequential null is stated to concern this weak, largely RT-related score only.",
     f"{L('S:tmethods')}, {L('S:rq3')} with {L('T:calib')}, {L('S:rq4')} with {L('T:gee')}, {L('S:sens_results')}, {L('S:disc4')}.")

item("Comment 7: below-chance log-variance AUCs and classifier equivalence", quote(7),
     "We removed the statement that below-chance values are a known cross-validation artifact. We verified the label orientation (training on swapped labels and evaluating against the original labels gives exactly one minus the AUC; the positive class is coded identically for all decoders), the score signs, the feature scaling (within-participant standardization), "
     f"and the held-out shift (pooled and participant-wise AUCs agree to {abs(N5['accuracy']['logvar']['pooled_minus_participant_auc']):.3f}). The permutation null of the same procedure (1000 permutations) has mean {f3(N5['accuracy']['logvar']['perm']['null_mean'])}, so the procedure does not by itself produce below-chance values; "
     f"the observed AUCs are in its lower tail (lower-tail {pfp(N5['accuracy']['logvar']['perm']['p_lower_tail'])} and {pfp(N5['confidence']['logvar']['perm']['p_lower_tail'])}; two-sided {pfp(N5['accuracy']['logvar']['perm']['p_two_sided'])} and {pfp(N5['confidence']['logvar']['perm']['p_two_sided'])}). "
     f"The weights learned from other participants correlate {f2(N5['accuracy']['logvar']['weight_vs_heldout_effect_corr']['mean'])} and {f2(N5['confidence']['logvar']['weight_vs_heldout_effect_corr']['mean'])} with the held-out participant's channel-wise class differences (mean amplitude: {f2(N5['accuracy']['amplitude']['weight_vs_heldout_effect_corr']['mean'])}, {f2(N5['confidence']['amplitude']['weight_vs_heldout_effect_corr']['mean'])}). "
     f"A template decoder that uses the pooled univariate class differences as weights (no estimated covariance) gives {f3(N5B['accuracy']['logvar']['mean_auc'])} and {f3(N5B['confidence']['logvar']['mean_auc'])} ({pfp(N5B['accuracy']['logvar']['p_upper'])} and {pfp(N5B['confidence']['logvar']['p_upper'])}), so no below-chance value occurs. "
     "We conclude that the below-chance AUC is a property of the multivariate logistic fit to these collinear, participant-specific power features and not a sign of inverted information, and we do not interpret it as evidence for or against information. "
     "Section 4.3 now documents the target coding, score orientation, solver, kernel scale, validation selection, seeds, and convergence counting of every comparison decoder (Supplementary Table S4). The general statement that classifier choice does not matter was replaced: "
     "equivalence within ±0.02 AUC (90% bootstrap intervals, margin stated as a convention) is claimed only for shrinkage LDA and the linear SVM; for the other decoders the comparison is inconclusive, and the manuscript states only that no tested decoder improved on the primary decoder under the fixed, untuned configurations.",
     f"{L('S:decoder')} (comparison decoders), {L('S:normsens')} (decoders and log-variance paragraphs), Limitations, Supplementary Tables S4 and S15.")

item("Comment 8: novelty and the interpretation of the choice effect", quote(8),
     "We limited the contribution to a methodological secondary analysis of weak discriminative associations (Introduction, Section 2, Discussion, Conclusion) and removed wording that could imply a choice-specific representation. "
     "Section 2 distinguishes the study from the closest work: Dou et al. regress confidence on one pre-decision component within participants with accuracy, RT, and evidence strength as covariates; Balsdon and Philiastides apply a within-participant decoder trained on post-response activity to pre-response EEG; "
     "Fernandez-Vargas et al. predict continuous confidence from EEG and RT across experiments. They differ from ours in target, features, normalization, and task, and no cross-study AUC ranking is made. "
     f"We added a CPP-like and a lateralized-readiness-like component baseline on the same retained trials and splits (Supplementary Table S16), a joint RT and stimulus-direction matching analysis (matched choice AUC {f3(MT['choice']['auc_mean_over_draws'])}, {pfp(MT['choice']['perm_draw1']['p_mean'])}), the scalp-pattern analysis, "
     f"and the window sensitivity analysis, in which the choice effect is not significant with a 100 ms buffer ({f3(W100['choice']['mean'])}, {pfp(W100['choice']['perm']['p_mean'])}). The time-resolved analysis is stated not to validate the physiological rationale of the buffer. "
     "The choice effect is therefore described as weak discriminative information in this task that depends on the window.",
     f"Introduction, Section 2, {L('S:normsens')}, {L('S:choicectl')}, {L('S:disc3')}, Conclusion.")

# ---------------------------------------------------------------------------------------------------------------------------------- additional comments
para("Additional comments of the 3rd reviewer", bold=True, size=12, before=10)
AD = {a["n"]: a for a in RC["additional"]}
def aq(n_): return f"{n_}. {AD[n_]['text']}"
item("Additional comment 1: Tables 4 and 5 and Section 5.2", aq(1),
     "These discrepancies were caused by two things in the first manuscript: one table standardized the features over all valid trials of a participant and another over the retained trials, and scikit-learn solvers stopped at different tolerances. "
     "All entries are now generated from one result file with one exact solver (validated against scikit-learn, Supplementary Table S5), and the primary decoder is the first row of the decoder comparison, so its values cannot differ between tables "
     f"({L('T:primary')}: {f3(U['choice']['mean'])}, {f3(U['accuracy']['mean'])}, {f3(U['confidence']['mean'])}; shrinkage LDA {f3(U['choice']['lda']['mean'])}, {f3(U['accuracy']['lda']['mean'])}, {f3(U['confidence']['lda']['mean'])}). The two normalization batches are both reported (Supplementary Table S10).",
     "{L('S:primary')} with {L('T:primary')}; {L('S:normsens')}; Supplementary Tables S4, S5, S10.")
item("Additional comment 2: the spatiotemporal accuracy AUC", aq(2),
     f"The value 0.539 belonged to one run with one normalization batch and 0.541 to another. The spatiotemporal decoders are now identified in Supplementary Table S4 (logistic, four bins: accuracy {f3(M.vd('accuracy', 'amp4|lr')['mean'])}; LDA, four bins: {f3(M.vd('accuracy', 'amp4|lda')['mean'])}); the text refers to that table.",
     "Section 5.5 (decoders); Supplementary Table S4.")
item("Additional comment 3: the two p-values of the incorrect-trial contrast", aq(3),
     f"They came from two permutation runs with different numbers of permutations (500 and 300) and different seeds. The contrast is now analysed once, with 1000 permutations (pooled AUC {f3(pv['pooled_auc'])}, {pfp(pv['perm']['p_pooled'])}), and appears once in " + L('T:calib') + ".",
     "{L('S:rq3')} with {L('T:calib')}.")
item("Additional comment 4: permutation counts and the p-values of Table 7", aq(4),
     "The reviewer is right that the values cannot result from 500 permutations; they were produced with 300 (denominator 301). All permutation tests are now run with 1000 permutations, with p = (1 + k)/(1 + 1000), the seeds and the null statistics stored in the package, and Section 4.3 states that every permutation test uses this procedure; "
     "analyses that are not permutation tests are labeled one-sided t-tests.",
     "{L('S:inference')}; all tables; package (permutation/ and results/).")
item("Additional comment 5: timing descriptions", aq(5),
     "The Conclusion now describes the window as about −755 to −152 ms relative to the response (nominally −750 to −150 ms; 250 Hz epochs make the realized window end 152 to 155 ms before the response). "
     "In the time-resolved analysis each window is identified by its interval relative to the response and not by its centre, and the significant accuracy windows are listed as intervals consistent with " + L('F:timeres') + ".",
     "Section 4.1, Section 5.6, Conclusion.")
item("Additional comment 6: Section 6.1 and the RT summary", aq(6),
     "The categorical summary was removed. Sections 5.3, 6.2, and the Conclusion now state that the controls give different answers for accuracy (absent under residualization, incremental prediction, and matching; borderline under coarse stratification; not significant under finer stratification), "
     "and that for confidence none shows EEG information beyond RT.",
     "Abstract, Section 5.3, Section 6.2, Conclusion.")

# ---------------------------------------------------------------------------------------------------------------------------------- editor
para("Editor", bold=True, size=12, before=10)
for title, text in (
    ("Red font.", "All modifications and additions relative to the previous revision are in red font in Revised_Manuscript_R2_marked; Revised_Manuscript_R2_clean is the same text without colour."),
    ("Conflicts of Interest and Author Contributions.", "Both statements are included, in the format of the IJIES template."),
    ("Implementation code.", f"The implementation code is publicly available at {REL['url']} (release {REL['tag']}, commit {REL['commit']}). It contains the training and evaluation scripts, the preprocessing and extraction pipeline, hyperparameters, random seeds, trial indices, and a README that explains how to reproduce the reported results; "
                              "no pretrained weights are needed because every decoder is re-fitted in each fold, and the fold-wise weights of the primary decoder are provided."),
    ("Format.", "All sentences are 11 pt and all tables and figure text 10 pt Times New Roman; the equations are 11 pt, indented 5 mm, numbered at the right margin, with one line of space above and below, and mathematical symbols are in italics without equation objects or asterisks; "
                "figures are single-column, one per image, without (a), (b) labels or borders, at 600 dpi; no figure or table is split across pages; the manuscript has more than 8 pages; figures and tables are single-column objects placed after their first reference, and their final position at the top or bottom of a column depends on the text flow, which we could not fix in Word without leaving large gaps, so we ask the editorial office to set it at typesetting; the author block uses full names and one grouped affiliation without acronyms; the references follow the IJIES style with numbers in square brackets and grouped citations such as [2–4]."),
    ("Page length.", "The revised manuscript is longer than the previous revision because the reviewers asked for additional analyses and explicit documentation; the added tables for the RT estimands and the temporal variants are in the main text, and the detailed tables are in the Supplementary Material."),
):
    labelled(title, text)
d.save(os.path.join(HERE, "Response_Letter_R2.docx")); print("saved Response_Letter_R2.docx")
