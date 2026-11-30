"""Compute Cohen's kappa between Mouhamed and Paris, then compare with the script.

Usage:
  python compute_kappa.py mouhamed.csv paris.csv script_labels_KEY_do_not_open_before_labeling.csv

mouhamed.csv and paris.csv are your two filled copies of labeling_sheet_200_commits.csv.
"""
import sys, pandas as pd
from sklearn.metrics import cohen_kappa_score, precision_score, recall_score

col = "your_label (agent/human)"
m = pd.read_csv(sys.argv[1]).set_index("id")[col].str.strip().str.lower()
p = pd.read_csv(sys.argv[2]).set_index("id")[col].str.strip().str.lower()
key = pd.read_csv(sys.argv[3]).set_index("id")["script_label"]

both = pd.concat([m.rename("m"), p.rename("p"), key.rename("s")], axis=1).dropna()
print("Commits labeled by both:", len(both))
print("Raw agreement:", round((both.m == both.p).mean(), 3))
print("Cohen's kappa (Mouhamed vs Paris):", round(cohen_kappa_score(both.m, both.p), 3))

agreed = both[both.m == both.p]
print("\nCommits where you agree:", len(agreed))
print("Script precision for 'agent':", round(precision_score(agreed.m, agreed.s, pos_label="agent"), 3))
print("Script recall for 'agent':   ", round(recall_score(agreed.m, agreed.s, pos_label="agent"), 3))
print("\nDisagreements to discuss (ids):", list(both[both.m != both.p].index))
