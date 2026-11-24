"""Fold-wise weight vectors of the primary decoder (editor's request for 'pretrained model weights'): for every target and every held-out participant, the 53 channel weights and the intercept of the model trained on the other 23 participants
(exact Newton solver, C = 0.1, balanced class weights; features standardized within participant). The decoder is re-fitted in every fold, so these weights are the only 'model' artifacts."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "v2"); from common2 import *
df = pd.read_csv("v3/results/primary_window_features.csv.gz"); chs = [c for c in df.columns if c.startswith("ch_")]; sub = df.participant.values; X = zscore_within(df[chs].values.astype(float), sub)
conf = df.confidence.values; T = dict(choice=((df.choice.values == 2).astype(int), np.ones(len(df), bool)), accuracy=(df.accuracy.values.astype(int), np.ones(len(df), bool)), confidence=((conf >= 7).astype(int), (conf <= 3) | (conf >= 7)))
rows = []
for tn, (y, valid) in T.items():
    for s in np.unique(sub[valid]):
        tr = valid & (sub != s); b = FastLR().fit(X[tr], y[tr]).beta
        rows.append(dict(target=tn, held_out_participant=int(s), n_train=int(tr.sum()), intercept=b[-1], **{c: b[i] for i, c in enumerate(chs)}))
pd.DataFrame(rows).to_csv("v3/results/primary_fold_weights.csv", index=False, float_format="%.10g"); print(len(rows), "weight vectors")
