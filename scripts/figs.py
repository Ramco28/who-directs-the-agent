import json, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Serif","font.size":8,"axes.spines.top":False,"axes.spines.right":False})
r=json.load(open("rq1.json"))
months=[m for m in sorted(r["gs_n_by_month"]) if r["gs_n_by_month"][m]>=100 and r["sm_n_by_month"].get(m,0)>=100]
lab=[pd.Timestamp(m+"-01").strftime("%b") for m in months]
fig,ax=plt.subplots(figsize=(3.4,1.9))
ax.plot(lab,[100*r["gs_agent_share_by_month"][m] for m in months],marker="o",color="#1f4e79",label="Skills (GitSkills)")
ax.plot(lab,[100*r["sm_agent_share_by_month"][m] for m in months],marker="s",color="#c55a11",label="Specs (SpecMine)")
ax.set_ylabel("Created with agent (%)"); ax.set_xlabel("Month of first commit (2026)"); ax.set_ylim(0,55); ax.legend(frameon=False,loc="upper right")
fig.tight_layout(); fig.savefig("fig_authorship.pdf")
s=pd.read_csv("gs_specificity.csv"); sm=pd.read_csv("gs_score_month.csv")
import sqlite3
# rates by month
d=pd.read_csv("gs_specificity.csv")
lab2=pd.read_csv("gs_labels.csv")[["file_sha","month"]]
d=d.merge(lab2,on="file_sha"); d=d[d.month.isin(months)]
for k in ["steps","cons","cmds","paths"]: d[k+"_r"]=100*d[k]/d.words
g=d.groupby("month")[[k+"_r" for k in ["steps","cons","cmds","paths"]]].mean()
fig,ax=plt.subplots(figsize=(3.4,2.2))
names={"steps_r":"Numbered steps","cons_r":"Constraint words","cmds_r":"Commands","paths_r":"File paths"}
sty={"steps_r":("#1f4e79","o"),"cons_r":("#c55a11","s"),"cmds_r":("#548235","^"),"paths_r":("#7f7f7f","d")}
for k in names: ax.plot(lab,g.loc[months,k],marker=sty[k][1],color=sty[k][0],label=names[k])
ax.set_ylabel("Mean per 100 words"); ax.set_xlabel("Month of first commit (2026)"); ax.set_ylim(0,2.6); ax.legend(frameon=False,ncol=2,loc="lower center",bbox_to_anchor=(0.5,1.0),columnspacing=1.0,handlelength=1.6)
fig.tight_layout(); fig.savefig("fig_specificity.pdf")
print(months); print(g.round(2)); print(d.groupby("month").size())
