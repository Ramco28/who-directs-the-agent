import sys, sqlite3, json, pandas as pd
sys.path.insert(0, sys.argv[3])
from common import label
gs = sqlite3.connect(sys.argv[1]); sm = sys.argv[2]
out = {}
h = pd.read_sql("select file_sha, first_commit_at, last_commit_at, commit_count, first_commit_message, last_commit_message, first_commit_author, last_commit_author, first_commit_author_type, last_commit_author_type, location_class from artifacts where dedup_primary=1 and history_fetched=1", gs)
h["first_lab"] = [label(m,l,t) for m,l,t in zip(h.first_commit_message,h.first_commit_author,h.first_commit_author_type)]
h["last_lab"]  = [label(m,l,t) for m,l,t in zip(h.last_commit_message,h.last_commit_author,h.last_commit_author_type)]
out["gs_n_hist"] = len(h)
out["gs_first_lab"] = h.first_lab.value_counts().to_dict()
out["gs_last_lab"] = h.last_lab.value_counts().to_dict()
multi = h[h.commit_count > 1]
out["gs_multi_n"] = len(multi)
grp = lambda a,b: ("H" if a in ("human","bot") else "A")+("H" if b in ("human","bot") else "A")
multi = multi.assign(g=[grp(a,b) for a,b in zip(multi.first_lab,multi.last_lab)])
out["gs_groups_multi"] = multi.g.value_counts().to_dict()
h["month"] = h.first_commit_at.str[:7]
gm = h[h.month >= "2025-10"].groupby("month").first_lab.apply(lambda s: (s=="agent").mean()).round(3)
out["gs_agent_share_by_month"] = gm.to_dict()
out["gs_n_by_month"] = h[h.month >= "2025-10"].month.value_counts().sort_index().to_dict()
h[["file_sha","first_lab","last_lab","month"]].to_csv("gs_labels.csv", index=False)

c = pd.read_parquet(sm+"/data/spec_file_commits.parquet", columns=["file_url_sha16","repo_name","seq_from_oldest","message","authored_at","author_login","author_type","commit_sha"])
c["lab"] = [label(m,l,t) for m,l,t in zip(c.message,c.author_login,c.author_type)]
out["sm_n_commits"] = len(c); out["sm_n_specs"] = c.file_url_sha16.nunique(); out["sm_n_repos"]=c.repo_name.nunique()
out["sm_commit_lab"] = c.lab.value_counts().to_dict()
first = c.sort_values("seq_from_oldest").groupby("file_url_sha16").first()
out["sm_first_lab"] = first.lab.value_counts().to_dict()
per = c.groupby("file_url_sha16").agg(n=("lab","size"), agent=("lab", lambda s:(s=="agent").mean()))
out["sm_specs_any_agent"] = round(float((per.agent>0).mean()),3)
pm = per[per.n>1]
out["sm_multi_n"] = len(pm)
last = c.sort_values("seq_from_oldest").groupby("file_url_sha16").last()
fl = pd.DataFrame({"f":first.lab,"l":last.lab}).loc[pm.index]
fl["g"]=[grp(a,b) for a,b in zip(fl.f,fl.l)]
out["sm_groups_multi"] = fl.g.value_counts().to_dict()
first["month"] = first.authored_at.str[:7]
sm_m = first[first.month>="2025-10"].groupby("month").lab.apply(lambda s:(s=="agent").mean()).round(3)
out["sm_agent_share_by_month"] = sm_m.to_dict()
out["sm_n_by_month"] = first[first.month>="2025-10"].month.value_counts().sort_index().to_dict()
# repositories: share of repos where at least one spec commit is agent
dc = c.drop_duplicates("commit_sha")
out["sm_distinct_commits"] = len(dc); out["sm_distinct_commit_lab"] = dc.lab.value_counts().to_dict()
rr = c.groupby("repo_name").lab.apply(lambda s:(s=="agent").any())
out["sm_repos_any_agent"] = round(float(rr.mean()),3)
c[["file_url_sha16","repo_name","seq_from_oldest","commit_sha","authored_at","lab"]].to_csv("sm_commit_labels.csv", index=False)
json.dump(out, open("rq1.json","w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
