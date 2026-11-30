import sys, re, sqlite3, json, numpy as np, pandas as pd
from scipy import stats
gs=sqlite3.connect(sys.argv[1])
a=pd.read_sql("select file_sha, content, body_chars, frontmatter_valid, has_scripts, location_class, history_fetched, first_commit_at from artifacts where dedup_primary=1 and content is not null", gs)
FM=re.compile(r"\A---\s*\n.*?\n---\s*\n", re.S)
FENCE=re.compile(r"```([^\n`]*)\n(.*?)```", re.S)
PATH=re.compile(r"(?<![\w/.:-])(?:\.{0,2}/)?(?:[\w.-]+/)+[\w.-]+\.[A-Za-z][A-Za-z0-9]{0,5}\b")
STEP=re.compile(r"(?m)^\s*\d+[.)]\s+\S")
CONS=re.compile(r"(?i)\b(must not|must|never|always|do not|only)\b")
TOOLS=r"(?:git|npm|npx|pnpm|yarn|bun|node|python3?|pip3?|uv|poetry|pytest|cargo|go|make|docker|kubectl|curl|gh|terraform|bash|sh|ruby|bundle|rails|dotnet|mvn|gradle|java|deno)"
CMDLINE=re.compile(r"(?m)^\s*(?:\$\s*)?"+TOOLS+r"\s+\S")
SHELL={"bash","sh","shell","zsh","console","terminal","powershell","ps1","cmd","fish"}
rows=[]
for sha, txt in zip(a.file_sha, a.content):
    body=FM.sub("", txt, count=1)
    cmds=0; prose=body
    for lang, code in FENCE.findall(body):
        if lang.strip().lower() in SHELL:
            cmds += sum(1 for ln in code.splitlines() if ln.strip() and not ln.strip().startswith("#"))
    prose=FENCE.sub(" ", body)
    cmds += len(CMDLINE.findall(prose))
    words=len(re.findall(r"\b\w+\b", prose))
    rows.append((sha, words, len(PATH.findall(body)), cmds, len(STEP.findall(prose)), len(CONS.findall(prose))))
f=pd.DataFrame(rows, columns=["file_sha","words","paths","cmds","steps","cons"])
d=a.merge(f,on="file_sha")
n0=len(d)
d=d[(d.words>=50)]
out={"rq2_n_distinct":n0,"rq2_n_analyzed":len(d)}
for k in ["paths","cmds","steps","cons"]:
    d[k+"_r"]=100*d[k]/d.words
    out[k+"_any"]=round(float((d[k]>0).mean()),3)
    out[k+"_median_rate"]=round(float(d[k+"_r"].median()),2)
    out[k+"_mean_rate"]=round(float(d[k+"_r"].mean()),2)
z=[(np.log1p(d[k+"_r"])-np.log1p(d[k+"_r"]).mean())/np.log1p(d[k+"_r"]).std() for k in ["paths","cmds","steps","cons"]]
d["score"]=sum(z)/4
out["words_median"]=int(d.words.median())
out["score_q"]=[round(float(x),2) for x in d.score.quantile([.1,.25,.5,.75,.9])]
out["share_low_all_zero"]=round(float(((d.paths==0)&(d.cmds==0)&(d.steps==0)&(d.cons==0)).mean()),3)
# scripts
s1=d[d.has_scripts==1].score; s0=d[d.has_scripts==0].score
u=stats.mannwhitneyu(s1,s0); out["scripts"]={"n1":len(s1),"med1":round(float(s1.median()),2),"med0":round(float(s0.median()),2),"p":float(u.pvalue),"rbc":round(float(2*u.statistic/(len(s1)*len(s0))-1),3)}
out["by_location"]=d.groupby("location_class").score.median().round(2).to_dict()
# time
h=d[(d.history_fetched==1)&(d.first_commit_at>="2025-10")].copy()
h["month"]=h.first_commit_at.str[:7]
months=sorted(h.month.unique()); idx={m:i for i,m in enumerate(months)}
r=stats.spearmanr(h.month.map(idx), h.score)
out["time"]={"n":len(h),"rho":round(float(r.statistic),3),"p":float(r.pvalue),"median_by_month":h.groupby("month").score.median().round(2).to_dict()}
for k in ["paths","cmds","steps","cons"]:
    rr=stats.spearmanr(h.month.map(idx), h[k+"_r"]); out["time"][k+"_rho"]=round(float(rr.statistic),3); out["time"][k+"_p"]=float(rr.pvalue)
lab=pd.read_csv("gs_labels.csv")
hh=h.merge(lab[["file_sha","first_lab"]],on="file_sha")
ag=hh[hh.first_lab=="agent"].score; hu=hh[hh.first_lab=="human"].score
u=stats.mannwhitneyu(ag,hu)
out["agent_vs_human"]={"n_agent":len(ag),"n_human":len(hu),"med_agent":round(float(ag.median()),2),"med_human":round(float(hu.median()),2),"p":float(u.pvalue),"rbc":round(float(2*u.statistic/(len(ag)*len(hu))-1),3)}
for k in ["paths","cmds","steps","cons","words"]:
    col = k if k=="words" else k+"_r"
    out["agent_vs_human"][k]=[round(float(hh[hh.first_lab=="agent"][col].median()),2), round(float(hh[hh.first_lab=="human"][col].median()),2), float(stats.mannwhitneyu(hh[hh.first_lab=="agent"][col],hh[hh.first_lab=="human"][col]).pvalue)]
d[["file_sha","words","paths","cmds","steps","cons","score","has_scripts","location_class"]].to_csv("gs_specificity.csv",index=False)
h[["month","score"]].to_csv("gs_score_month.csv",index=False)
json.dump(out,open("rq2.json","w"),indent=1); print(json.dumps(out,indent=1))
