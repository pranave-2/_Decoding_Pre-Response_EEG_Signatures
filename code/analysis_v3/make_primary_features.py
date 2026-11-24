"""Write the primary feature matrix: window-mean amplitude (600 ms window ending ~150 ms before the response; Eq. 1) of the 53 channels present in every participant, for the 6,090 retained trials (RT >= 750 ms),
with the labels and trial indices needed to regenerate the primary decoding (v3/reproduce_primary.py) without the raw EEG. Values are in the units of the released data (microvolts); NOT yet standardized."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "v2"); from common2 import *
D = load(); keep = D["RT"] >= L0 + B0; X = window_mean(D, rows=keep)
df = pd.DataFrame(dict(participant=D["sub"][keep], run=D["run"][keep], original_trial_index=D["orig"][keep], RT_ms=D["RT"][keep], choice=D["choice"][keep], accuracy=D["accuracy"][keep], confidence=D["confidence"][keep], dotdirection=D["dotdirection"][keep]))
for j, nm in enumerate(D["channel_names"]): df[f"ch_{nm}"] = X[:, j]
df.to_csv("v3/results/primary_window_features.csv.gz", index=False, float_format="%.12g", compression="gzip")
print(df.shape, df.iloc[:2, :10].to_string())
