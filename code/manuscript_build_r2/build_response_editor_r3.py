"""Response to the editorial comments of 24 Nov 2026 (paper 20266918). Numbers come from the same result file as the manuscript."""
import json, os, sys, re
import docx
from docx.shared import Pt, Cm
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import manuscript_r2 as M
NUM = json.load(open(f"{HERE}/numbers.json"))
def L(k): return NUM.get(k) or "the Supplementary Material"
f3, sg, ci = M.f3, M.sg, M.ci
def plain(t): return re.sub(r"<[^>]+>", "", t).replace("&lt;", "<").replace("&gt;", ">")
pf = lambda p: plain(M.pf(p))
I_, H_, REL = M.I_, M.H_, M.REL
d = docx.Document(); d.styles["Normal"].font.name = "Times New Roman"; d.styles["Normal"].font.size = Pt(11)
s = d.sections[0]; s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2.0)
def para(t, bold=False, italic=False, size=11, before=0, after=4, indent=0):
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(before); p.paragraph_format.space_after = Pt(after); p.paragraph_format.left_indent = Cm(indent)
    r = p.add_run(t); r.bold = bold; r.italic = italic; r.font.size = Pt(size); return p
def lab(l, t):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(4); r = p.add_run(l + " "); r.bold = True; p.add_run(t)
c = I_["choice"]
para("Response to the Editorial Office (comments of 24 November 2026)", bold=True, size=14, after=2)
para("Paper ID 20266918: Decoding Pre-Response EEG Signatures of Choice, Accuracy, and Confidence in Perceptual Decision-Making", bold=True)
para("International Journal of Intelligent Engineering and Systems", italic=True)
para("We thank the editorial office. Both points were correct. All changes relative to the previous version are in red font in Revised_Manuscript_R3_marked; Revised_Manuscript_R3_clean is the same text without colour.", after=6)

para("Comment 1 (reproducibility package: commit identifier, matching release, correspondence with the final manuscript)", bold=True, before=6)
para("Sections 4.5 and Data and Code Availability refer to reproducibility package release R2 but leave the commit identifier as '(to be inserted)'. The linked public repository identifies its package as R1. Provide the exact immutable commit and matching release, and verify that the available scripts, predictions, permutation results, and tables correspond to the submitted final manuscript.", italic=True, indent=0.6)
lab("Response.", f"The manuscript (Section 4.5 and Data and Code Availability) now gives the exact commit and release: {REL['url']}, release (git tag) {REL['tag']}, commit {REL['commit']}. "
    "The repository's README now identifies the package as release R2 (R1 remains in the history, commit fa3f697). The final manuscript files are not inside the tagged commit, because a file cannot contain the hash of the commit that contains it; they are submitted to the journal separately and can be added to the repository after acceptance.")
lab("Verification of correspondence.", "Three checks are part of the release and were run on the tagged commit. (i) verify_manifest.py compares every file of the release with the SHA-256 manifest (no differences). "
    "(ii) reproduce_primary.py regenerates the primary decoding and the 1000-permutation tests from the released feature matrix without raw EEG (mean AUC 0.5267, 0.5349, 0.5404; permutation p 0.005, 0.003, 0.006, identical to the manuscript). "
    "(iii) verify_manuscript_tables.py compares the table files of the manuscript (tables/*.csv, written by the manuscript build) with results_final_r2.json, recomputes the participant-level AUCs from predictions/participant_level_predictions_primary.csv, the permutation p-values and 95th percentiles from permutation/primary_null_distributions.csv, and the Holm adjustment from the raw p-values; all comparisons agree "
    f"(Tables 2 and 4, and the increment of the EEG over flexible response time: {f3(c['auc_rt_only'])} to {f3(c['auc_eeg_plus_rt'])}, {sg(c['delta'])}). The manuscript, supplement, and letters are generated from results_final_r2.json by the scripts in code/manuscript_build_r2.")
lab("Limit that remains.", "The temporal-isolation check of the filter chain (Section 5.4) is based on the 1 kHz re-extraction of nine of the 24 participants, as the manuscript states; the extraction script for the remaining participants is in the release, and a further extension would change only that section.")
lab("Changes in the manuscript.", "Section 4.5 (provenance paragraph) and Data and Code Availability: tag, full commit hash, and the verification scripts.")

para("Comment 2 (statement that EEG did not improve on response time alone versus the significant choice increment)", bold=True, before=8)
para("The Abstract and Conclusion state that EEG did not improve on response time alone. However, Section 5.3 and Tables 3-4 report that, for choice, EEG plus flexible RT increased AUC from 0.505 to 0.524 (difference +0.019; permutation p = 0.010; Holm-adjusted p = 0.030). Qualify the negative statement as applying to accuracy and confidence, or explain how it is reconciled with the significant choice increment.", italic=True, indent=0.6)
lab("Response.", f"The negative statement applies to accuracy and confidence only. For accuracy the increment was {sg(I_['accuracy']['delta'])} ({pf(I_['accuracy']['p_perm_rt_stratified'])}) and for confidence {sg(I_['confidence']['delta'])} ({pf(I_['confidence']['p_perm_rt_stratified'])}). "
    f"For choice the increment is real in the permutation test ({f3(c['auc_rt_only'])} to {f3(c['auc_eeg_plus_rt'])}, {sg(c['delta'])}; {pf(c['p_perm_rt_stratified'])}, Holm-adjusted {pf(H_['inc']['choice'])}) but small: the participant-bootstrap interval of the difference is {ci(c['delta_ci95_boot'])}, which includes zero, "
    f"only {c['n_participants_improved']} of {c['n']} participants improved, and the choice effect does not survive matching on response time and stimulus direction or a 100 ms buffer. We therefore describe it as a small increment and do not claim that it shows a response-time-independent choice signal.")
lab("Changes in the manuscript.", "Abstract: the negative statement is restricted to accuracy and confidence and the choice increment with its Holm-adjusted p-value is reported. "
    f"Section 5.3 ({L('S:rtcontrol')}): the reconciling paragraph and the Holm-adjusted p-value were added, and the summary sentence now says that for choice the EEG adds a small increment to flexible RT. "
    "Section 6.1 (Discussion) and the Conclusion: the statements are restricted to accuracy and confidence, and the choice increment is stated with its p-values. Section 6.2 already restricted the corresponding sentence to accuracy and confidence.")
d.save(os.path.join(HERE, "Response_to_Editor_R3.docx")); print("saved")
