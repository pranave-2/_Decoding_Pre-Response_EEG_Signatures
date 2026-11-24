# Revised manuscript content, R2 (response to the 2nd review of IJIES paper 20266918). Self-contained: every number is read from results_final_r2.json (merged output of analysis/v2 and analysis/v3).
# Text conventions: {Key} = citation key; {T:label} {F:label} {E:label} {S:label} = cross-references resolved by the builder; <i> <b> <sup> <sub> inline markup.
import json, os, re
from statistics import NormalDist
HERE = os.path.dirname(os.path.abspath(__file__))
RF = json.load(open(os.path.join(HERE, "..", "analysis", "v3", "results", "results_final_r2.json")))
A1, A2, A3, A4, A5, A6 = (RF[k] for k in ("a1_design", "a2_primary", "a3_compare", "a4_calibration", "a5_rq4", "a6_components"))
A7, A8, A9, A10, A11, A12, A13 = (RF[k] for k in ("a7_stimlocked", "a8_normalization", "a9_temporal", "a10_sensitivity", "a11_choice_controls", "a12_timeres", "a13_grid"))
A2b = RF["a2b_tercile_t"]; N2 = RF["n2_tercile_reconcile"]; N2B = RF["n2b_strat_perm"]; N3 = RF["n3_alt_windows"]; N4 = RF["n4_norm_labeled_only"]; N5 = RF["n5_logvar_diag"]; SES = RF["sesoi"]
_rel = os.path.join(HERE, "release.json")      # written after the package is committed (the commit hash cannot be part of a committed file); absent in the package copy of this script
REL = json.load(open(_rel)) if os.path.exists(_rel) else dict(url="https://github.com/pranave-2/_Decoding_Pre-Response_EEG_Signatures", tag="R2", commit="(see git tag R2)", reproduction_status="see results/reproduce_primary_log.txt")


def f3(x): return f"{x:.3f}".replace("-", "−")
def f2(x): return f"{x:.2f}".replace("-", "−")
def f1(x): return f"{x:.1f}".replace("-", "−")
def f4(x): return f"{x:.4f}".replace("-", "−")
def sg(x, d=3): return (f"{x:+.{d}f}").replace("-", "−")
def ci(c, d=3): return f"[{f3(c[0]) if d == 3 else f2(c[0])}, {f3(c[1]) if d == 3 else f2(c[1])}]"
def pf(p): return "<i>p</i> &lt; 0.001" if p < 0.001 else f"<i>p</i> = {p:.3f}"
def pp(p): return "&lt; 0.001" if p < 0.001 else f"{p:.3f}"
def n(x): return f"{x:,}"


def holm(ps):
    o = sorted(range(len(ps)), key=lambda i: ps[i]); m = len(ps); adj = [0.0] * m; run = 0.0
    for r, i in enumerate(o): run = max(run, min(1.0, ps[i] * (m - r))); adj[i] = run
    return adj


def T(title, rows, widths, label, left=False): return ("tbl", title, rows, widths, "left" if left else None, label)
def F(fn, caption, label): return ("fig", fn, caption, label)
def EQ(markup, label): return ("eq", markup, label)
def H1(t, label=None): return ("h1", t, label)
def H2(t, label=None): return ("h2", t, label)
def PP(t): return ("p", t)


TG = ("choice", "accuracy", "confidence")
nall, nret = A1["n_trials_total"], A1["window"]["n_retained"]
W, B_ = A1["window"]["L"], A1["window"]["B"]
beh = A1["beh"]; rp = A1["retention_per_participant"]; P_ = {t: A2[t] for t in TG}
U = {t: P_[t]["uncorrected"] for t in TG}
hol = {t: U[t]["perm"]["p_holm_3targets"] for t in TG}
RL = {t: P_[t]["resid_linear"] for t in TG}; RX = {t: P_[t]["resid_flex"] for t in TG}; I_ = {t: P_[t]["increment_eeg_over_rt"] for t in TG}; MT = {t: P_[t]["matched"] for t in TG}
ca = {k: A4["cells"][k] for k in ("CL", "CH", "IL", "IH")}
cc_all = A1["retained_vs_excluded"]
nT = A9["n_participants_temporal"]; VT = A9["variants"]; an = A9["analytic"]
ALLT = nT == 24
REPRO_STATUS = REL.get("reproduction_status", "to be inserted after the run")
SD_AUC = {t: N5 for t in ()}  # placeholder to keep the namespace explicit

# ============================================================================================== title block and declarations
TITLE = "Decoding Pre-Response EEG Signatures of Choice, Accuracy, and Confidence in Perceptual Decision-Making"
AUTHORS_RUNS = [("Amith Pradhaan", {"b": True}), ("1*", {"b": True, "sup": True}), ("    ", {}), ("Pranav Easwar", {"b": True}), ("2", {"b": True, "sup": True}), ("    ", {}), ("Manoj Kulkarni", {"b": True}), ("3", {"b": True, "sup": True}),
                ("    ", {}), ("Padma Deepak", {"b": True}), ("4", {"b": True, "sup": True}), ("    ", {}), ("Siddhant Sawhney", {"b": True}), ("5", {"b": True, "sup": True})]
AFF1_RUNS = [("1,2,3,4,5", {"sup": True, "i": True}), ("Department of Computer Science and Engineering, Bhusanayana Mukundadas Sreenivasaiah College of Engineering, Bengaluru, India", {"i": True})]
AFF2_RUNS = []
EMAIL = "* Corresponding author’s Email: amithpradhaan.cse@bmsce.ac.in"
KEYWORDS = "Perceptual decision-making, Electroencephalography, Decision confidence, Single-trial decoding, Response time control, Cross-validation"

ABSTRACT = (
    "How much decision information in scalp EEG is independent of response time is unclear. "
    f"In a public EEG-fMRI dataset ({A1['n_subjects']} participants, {n(nall)} trials), we decoded choice, accuracy, and confidence from a {W} ms window ending about {B_} ms before the response, "
    f"with out-of-participant validation and permutation tests. Mean AUC was {f3(U['choice']['mean'])}, {f3(U['accuracy']['mean'])}, and {f3(U['confidence']['mean'])}. "
    "After response-time residualization, accuracy and confidence decoding was not detectable and EEG did not improve on response time alone for these two targets, though accuracy decoding within coarse response-time bins was borderline. "
    f"For choice, EEG added {sg(I_['choice']['delta'])} AUC to response time (Holm-adjusted @@HOLM_INC@@) and the effect survived residualization, but not matching on response time and stimulus direction or a 100 ms buffer. No tested classifier improved on the primary decoder. "
    "High-confidence errors were not separable from low-confidence errors, and decoded confidence did not predict next-trial behaviour. The findings are weak, retrospective associations."
)

DECL = [
    ("Conflicts of Interest", "The authors declare no conflict of interest."),
    ("Author Contributions", "Conceptualization, A.P. and S.S.; methodology, A.P. and P.E.; software, P.E. and M.K.; validation, M.K. and P.D.; formal analysis, P.D. and S.S.; investigation, A.P. and M.K.; resources, P.E. and S.S.; data curation, P.E. and P.D.; "
                             "writing—original draft preparation, A.P., P.E., M.K., P.D. and S.S.; writing—review and editing, A.P., P.E., M.K., P.D. and S.S.; visualization, M.K. and P.D.; supervision, S.S.; project administration, A.P. All authors have read and agreed to the published version of the manuscript."),
    ("Data and Code Availability", "The EEG-fMRI data are publicly available at OpenNeuro (ds002739, DOI 10.18112/openneuro.ds002739.v1.0.0). This study analyzed these de-identified data and collected no new data. "
                                   f"The implementation code is publicly available at: {REL['url']} (release {REL['tag']}, commit {REL['commit']}). It contains the executable pipeline from the epoch files to every table, "
                                   "the extraction scripts for the epochs, the analysis plan and amendments with file times, the environment, the channel mask, retained-trial and adjacent-pair indices, the primary feature matrix, normalization and RT-regression settings, decoder configurations, seeds, selection rules, "
                                   "fold-wise decoder weights and participant-level predictions, machine-readable permutation statistics, and a SHA-256 manifest; two scripts in the release (verify_manifest.py and verify_manuscript_tables.py) check that the files are unchanged and that the tables of this manuscript agree with the stored results, participant-level predictions, and permutation distributions. No pretrained models are needed because every decoder is re-fitted in each fold. "
                                   "The institute does not require an ethics statement for secondary analysis of public, de-identified data."),
    ("Acknowledgments", "The EEG-fMRI data were collected and shared by S. Gherman and M. G. Philiastides (OpenNeuro ds002739, CC0). "
                        "Generative AI (Claude, Anthropic) was used to write and run the analysis code, to draft the text, and to prepare the revision analyses and response letters; the authors reviewed the analyses and the text and are responsible for all content. "
                        "There is no funding that is available for this research work."),
]

BLOCKS = []
A = BLOCKS.append

# ============================================================================================== 1 Introduction
A(H1("Introduction", "intro"))
A(PP("Three claims about EEG and decisions are often conflated: that EEG activity is related to a person's choice or confidence, that it allows these to be predicted on a single trial, and that it causes them. "
     "Observational EEG supports at most the first two, and the third is outside the scope of this study. "
     "The dataset analysed here {Dataset,Gherman} already supports the first claim: a stimulus-independent EEG component that discriminates confidence appears before the explicit report {Gherman}. "
     "We therefore pursue prediction, in four research questions. <b>RQ1:</b> can pre-response EEG predict the upcoming left or right judgment? <b>RQ2:</b> can it predict whether the judgment will be correct? "
     "<b>RQ3:</b> can it distinguish the joint states of accuracy and confidence, in particular high-confidence errors from low-confidence errors? <b>RQ4:</b> does the neural confidence state on trial N predict behavior on trial N+1?"))
A(PP("Evidence linking EEG to error detection and confidence comes largely from components that follow the response, such as the error positivity {Boldt,Desender21}, which cannot predict a decision before it is made. "
     "Activity before the response has received less attention. A second distinction concerns the kind of prediction. Here the window is defined from each trial's own response time, so its endpoint cannot be located before the response; "
     "this is <i>retrospective decoding</i> of response-buffered activity and not <i>online prediction</i>. We keep the two apart, and {S:timeres} adds a stimulus-locked evaluation that uses only information available at a fixed time after stimulus onset."))
A(PP("This is a secondary, methodological analysis of weak discriminative associations in one public dataset, and its claims are limited accordingly. Its contributions are a response-buffered window with an explicit account of the preprocessing that precedes it; "
     "leave-one-subject-out decoding with permutation inference; response-time controls that answer different questions and are reported with uncorrected and corrected inference; comparisons with alternative decoders and component baselines under fixed configurations; "
     "calibration and sequential analyses with small-sample-corrected inference and a sensitivity analysis for every null claim; and an account of the analysis plan, which was internal, amended, and not preregistered ({S:provenance}). The results are modest, and we report them as such."))

# ============================================================================================== 2 Related Work
A(H1("Related Work", "related"))
A(PP("A centro-parietal positivity (CPP) has been characterized as a domain-general decision variable that builds up to a threshold before a perceptual report {OConnell}. In a random-dot motion task its build-up rate scaled with evidence strength and predicted reaction time within coherence levels {Kelly}. "
     "Because the CPP indexes the unsigned strength of accumulated evidence {Herding}, decoding the side of a choice must also draw on signals that differ between alternatives, including motor preparation {Gluth}. "
     "Single-trial linear classifiers over EEG components were established by Philiastides et al. {Philiastides} and extended by Ratcliff et al. {Ratcliff}, and the same framework separates correct from incorrect trials {Philiastides}. "
     "Free-choice paradigms decoded choices from fMRI seconds before awareness {Soon,Bode}, but they differ from evidence-driven discrimination."))
A(PP("Post-response components relate to confidence: the error positivity varies with confidence independent of accuracy {Boldt}, may reflect post-decisional evidence accumulation {Desender21}, and is partly distinct from other markers of confidence {Rausch}. "
     "Confidence on one trial shifts decision bounds on the next {Desender19a}, and choice history biases follow confidence-modulated accumulation {Braun,Urai}. We use \"overconfidence\" operationally, as a high-confidence error, which is coarser than measures of metacognitive sensitivity {Fleming}."))
A(PP("Three studies are closest to ours. Dou et al. {Dou24} regressed confidence on the slope of a pre-decision centro-parietal positivity within participants, with accuracy, response time, and evidence strength as covariates; they test whether one component carries confidence beyond these variables, not whether pooled features transfer to new participants. "
     "Balsdon and Philiastides {Balsdon24} applied a decoder trained on post-response activity to pre-response EEG to obtain an online confidence signal within participants. "
     "Fernandez-Vargas et al. {Fernandez21} predicted continuous confidence from EEG and response time across eight experiments, and response time helped within participants but hurt transfer. "
     "Our setting differs in the target (binary choice, accuracy, and high versus low confidence), the features (window means of 53 channels in a response-buffered window), the normalization (within-participant batch statistics, {S:normsens}), and the task and recording (one motion task, scanner EEG). "
     "AUC values from different protocols cannot be ranked, and we claim no predictive advantage over these studies; we evaluate a CPP-like and lateralized-readiness-like component baseline on the same trials and splits ({S:normsens}). "
     "Small decoding effects in small samples can also exceed analytic chance levels {Combrisson}, which is why we use permutation inference."))

# ============================================================================================== 3 Dataset and Task
A(H1("Dataset and Task", "dataset"))
A(PP("We used the open dataset of Gherman and Philiastides {Dataset,Gherman} (OpenNeuro ds002739, CC0 license): 24 participants, two runs each, recorded with simultaneous EEG-fMRI during a speeded left or right random-dot motion discrimination at an individually calibrated coherence (targeting about 75% accuracy). "
     "After the response, participants rated confidence on a 9-point scale whose on-screen orientation was randomized across trials to decorrelate motor preparation from the report. We used the pre-processed EEG supplied with the dataset. "
     "Its README lists the operations (scanner-gradient artifacts removed by template subtraction, a 12 ms median filter, 0.5 to 40 Hz band-pass filtering, resampling to 1000 Hz, principal-component removal of ocular and ballistocardiogram components, and baseline correction over the 100 ms before stimulus onset), "
     "but neither the README nor the original article {Gherman} states the type, order, phase, or edge handling of the filters; their temporal support is discussed in {S:window}. "
     "Low confidence was defined as ratings 1 to 3 and high confidence as ratings 7 to 9, following the dataset authors' split into the lowest and highest three ratings; ratings 4 to 6 were labeled medium and are excluded from the confidence analyses only. "
     "The 53 channels present in every participant were used, and consecutive trials were identified through the original trial index so that trial pairs in the sequential analysis are truly adjacent. "
     "Motion direction and choice were coded so that the recorded accuracy agrees with the mapping of direction to response on all 7,377 valid trials."))

# ============================================================================================== 4 Methods
A(H1("Methods", "methods"))
A(H2("Window definition and temporal support", "window"))
A(PP("Pre-processed EEG was decimated from 1000 Hz to 250 Hz with a forward–backward (zero-phase) Chebyshev type I filter (order 8, 0.05 dB ripple, cut-off 100 Hz) applied to each whole run recording, so edge handling affects only the first and last seconds of a run. "
     "For every trial a window of length <i>L</i> ends a buffer <i>B</i> before that trial's own response time <i>t</i><sub>resp</sub>. The mean amplitude of channel <i>c</i> is"))
A(EQ("<i>x</i><sub><i>c</i></sub> = (1 / <i>n</i><sub><i>w</i></sub>) ∑<sub><i>t</i> = <i>t</i><sub>0</sub></sub><sup><i>t</i><sub>1</sub> − 1</sup> <i>e</i><sub><i>c</i></sub>(<i>t</i>)", "eq_window"))
A(PP("where <i>t</i><sub>0</sub> = <i>t</i><sub>resp</sub> − <i>B</i> − <i>L</i>, <i>t</i><sub>1</sub> = <i>t</i><sub>resp</sub> − <i>B</i>, and <i>n</i><sub><i>w</i></sub> is the number of samples. A trial is retained if RT ≥ <i>L</i> + <i>B</i>. "
     "For <i>L</i> = 600 ms and <i>B</i> = 150 ms the nominal window is −750 to −150 ms relative to the response; because epochs were cut at 250 Hz, the realized window spans about −755 to −152 ms ({F:window})."))
Ls_, Bs_ = A1["grid_L"], A1["grid_B"]
r600 = {b: (A1["retention_grid"][Ls_.index(600)][Bs_.index(b)], A1["retention_trials_grid"][Ls_.index(600)][Bs_.index(b)]) for b in (100, 150)}
A(PP("<b>Selection rule.</b> The grid was <i>L</i> from 200 to 800 ms and <i>B</i> from 0 to 350 ms (56 windows; retention counts in Supplementary Table S2). The criterion was: among windows with <i>B</i> ≥ 100 ms and at least 80% retention, choose the largest <i>L</i>, and break ties by the largest <i>B</i>. "
     f"The first part alone does not determine <i>B</i>: for <i>L</i> = 600 ms the buffers 100 and 150 ms both qualify ({100 * r600[100][0]:.1f}%, {n(r600[100][1])} trials, and {100 * r600[150][0]:.1f}%, {n(r600[150][1])} trials), so the tie-break is an additional criterion. "
     "Both parts are written in the internal analysis plan, which was edited in place and has no external time stamp (Supplementary Table S1), so we do not claim a verifiable prospective selection. The rule used retention only, never decoding performance, and {S:normsens} repeats the analysis with <i>B</i> = 100 ms."))
A(F("fig_window.png", "Schematic of the response-buffered window: a window of length L ends a buffer B before the response, so its endpoint depends on the trial's own response time (retrospective decoding).", "window"))
_k = an[0]
A(PP("<b>Temporal support.</b> A 150 ms buffer alone does not show that the window is free of response-related activity; that depends on every operation that precedes the window average ({T:ops}). "
     "The dataset's own operations are only partly documented and the unfiltered recordings are not released, so we cannot show that none of them uses samples after the window end, and we describe the protocol as response-buffered and retrospective, not as leakage-controlled. "
     f"For the operations that we apply, the effective kernel of the zero-phase decimation filter and the window mean has {100 * _k['share_L1_after_window_end']:.2f}% of its absolute weight after the window end and {_k['share_L1_after_window_end_beyond_150ms']:.6f} beyond 150 ms. "
     f"We re-extracted the primary features from the 1 kHz data of {'all 24' if ALLT else str(nT) + ' of the 24'} participants with a plain mean (no decimation filter), a causal decimation filter, and decimation of data truncated at the window end. "
     "As a proxy for the undocumented band-pass we applied a 0.5–40 Hz Butterworth filter (order 4) in zero-phase, causal, and truncated form, and split the zero-phase proxy into the part that depends on samples inside the window and the part that depends on later samples ({S:temporal})."))
A(T("Operations preceding the window average and their temporal support", [["Operation", "Specification", "After window end?"],
    ["Band-pass 0.5–40 Hz (supplied)", "Listed before the resampling to 1000 Hz; type, order, phase, edge handling not stated", "Not determinable"],
    ["Resampling to 1000 Hz (supplied)", "Method and anti-alias filter not stated", "Not determinable"],
    ["Template subtraction, 12 ms median filter, component removal (supplied)", "Partly documented; temporal support not stated", "Not determinable"],
    ["Baseline, 100 ms before stimulus (supplied)", "Earlier samples only", "No"],
    ["Decimation to 250 Hz (this study)", f"Zero phase, Chebyshev I, order 8; kernel below 0.001 of its peak beyond {_k['support_ms_abs_h_above_1e3']:.0f} ms; odd extension at run ends only", f"{100 * _k['share_L1_after_window_end']:.2f}% of kernel weight"],
    ["Window mean (this study)", "Boxcar over the window samples", "No"],
    ["Normalization, RT regression (this study)", "Statistics of the participant's retained trials", "Batch ({S:decoder})"]], [2.5, 3.5, 2.1], "ops", left=True))

A(H2("Decoder, target coding, and normalization", "decoder"))
A(PP("The window-averaged channel vector <b>x</b> is projected onto a weight vector <b>w</b> to give one score per trial,"))
A(EQ("<i>s</i> = <b>w</b><sup>T</sup><b>x</b> + <i>b</i>", "eq_score"))
A(PP("with weights from class-weighted L2 logistic regression (inverse class-frequency weights, unpenalized intercept, <i>C</i> = 0.1 fixed in advance; <i>C</i> = 0.01 and 1 as checks), solved exactly by Newton iterations to a gradient tolerance of 10<sup>−9</sup> and validated against scikit-learn (Supplementary Table S5). "
     "The positive class is a right-hand choice, a correct response, or a high rating (7 to 9; ratings 1 to 3 form the negative class and 4 to 6 are excluded from the confidence target only); larger scores indicate the positive class. All fitting used training participants only."))
A(PP("<b>Normalization.</b> Each feature was standardized within participant over that participant's retained trials (both runs, no labels). This is transductive adaptation to an unlabeled batch of the held-out participant and not label leakage, but it needs a batch of the new participant's trials and, for the RT control, completed response times. "
     "Normalization and the RT regression use all retained trials of the participant (RT ≥ 750 ms; all ratings and both accuracy classes). Training uses the labeled retained trials of the other 23 participants and testing the labeled retained trials of the held-out participant; "
     "ratings 4 to 6 are neither trained on nor tested but contribute to the normalization batch, and trials with RT below 750 ms enter nothing. "
     "Sensitivity analyses standardized with all valid trials, with the labeled trials only, with training participants only, with a separate calibration run, and with causal running statistics, and estimated the RT regression on training participants only ({S:normsens})."))
A(PP("<b>Comparison decoders.</b> We compared the primary decoder with shrinkage LDA (Ledoit–Wolf), a linear SVM (primal, <i>C</i> = 0.01), an RBF SVM (<i>C</i> = 1, kernel scale 1/(53 × feature variance), about 0.019), a random forest (300 trees, minimum leaf 20, seed 0), and a perceptron (32 hidden units, L2 penalty 0.1, Adam, early stopping on a random 10% validation split, seed 0), "
     "and with sub-bin means and log variance as features, on the same trials and splits with hyperparameters fixed in advance and class-balanced weights where the implementation supports them (not LDA and the perceptron). All use the same target coding, and the score is the decision value or the predicted probability of the positive class (a monotone transform for the linear models), so larger scores indicate the positive class; "
     "non-convergence warnings were counted in every fold (Supplementary Table S4). Equivalence was tested against a margin of ±0.02 AUC with 90% bootstrap intervals, and a non-significant difference was never taken as equivalence."))

A(H2("Validation, inference, and response-time control", "inference"))
A(PP("Cross-validation is leave-one-subject-out (LOSO). We report the area under the ROC curve,"))
A(EQ("AUC = P(<i>s</i><sup>+</sup> &gt; <i>s</i><sup>−</sup>) + 0.5 P(<i>s</i><sup>+</sup> = <i>s</i><sup>−</sup>)", "eq_auc"))
A(PP("computed per held-out participant (participants with at least 10 trials and 3 per class) and for the pooled scores. Chance was estimated by permutation: labels were shuffled within participant and the whole LOSO procedure repeated 1000 times, with <i>p</i> = (1 + <i>k</i>) / (1 + 1000). "
     "Every permutation test in this paper uses 1000 permutations and this formula, so the smallest attainable value is 0.001; analyses that are not permutation tests (time-resolved and stimulus-locked windows, tercile <i>t</i>-tests) are labeled one-sided <i>t</i>-tests. "
     "The primary statistic is the mean participant AUC, the three primary tests were Holm-corrected, and intervals are percentile bootstrap intervals over participants."))
A(PP("<b>Response-time control.</b> Removing an RT association from the EEG is not a causal demonstration of speed contamination, because RT shares the decision process with the neural features and adjustment can remove genuine information. "
     "We therefore report analyses that ask different questions: RT only (linear and a 5-degree-of-freedom natural spline); residualization of the EEG features,"))
A(EQ("<b>x</b>&#771; = <b>x</b> − <b>β</b> <i>g</i>(RT)", "eq_resid"))
A(PP("with <i>g</i>(RT) the linear or spline basis and <b>β</b> the least-squares coefficients, which asks whether the features contain information that is not a function of RT; incremental prediction (EEG plus flexible RT against RT only, tested by permuting labels within participant and RT decile), which asks whether EEG adds to RT; "
     "stratification, which asks whether the scores discriminate within RT bins (participant-specific terciles with quantile cut points, terciles of the within-participant rank of ln RT, and deciles with only same-decile trials compared); "
     "and matching trials within participant, RT decile, and stimulus direction. The permutation tests of the stratified analyses shuffle labels within participant and bin and re-fit the whole procedure. "
     "The estimates are reported with uncorrected and Holm-corrected inference over the three targets."))


for _part in ("r2_part2.py", "r2_part2b.py", "r2_part3.py"):
    exec(compile(open(os.path.join(HERE, _part), encoding="utf-8").read(), _part, "exec"))
