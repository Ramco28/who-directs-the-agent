import sys, sqlite3, pandas as pd
sys.path.insert(0, sys.argv[3]); from common import label
gs=sqlite3.connect(sys.argv[1]); sm=sys.argv[2]
a=pd.read_sql("select file_sha, first_commit_message, last_commit_message, first_commit_author, last_commit_author, first_commit_author_type, last_commit_author_type, commit_count from artifacts where dedup_primary=1 and history_fetched=1", gs)
f=pd.DataFrame({"message":a.first_commit_message,"author":a.first_commit_author,"author_type":a.first_commit_author_type})
l=a[a.commit_count>1]; l=pd.DataFrame({"message":l.last_commit_message,"author":l.last_commit_author,"author_type":l.last_commit_author_type})
g=pd.concat([f,l]).dropna(subset=["message"]); g["dataset"]="GitSkills"
c=pd.read_parquet(sm+"/data/spec_file_commits.parquet",columns=["commit_sha","message","author_login","author_type"]).drop_duplicates("commit_sha")
s=pd.DataFrame({"message":c.message,"author":c.author_login,"author_type":c.author_type,"dataset":"SpecMine"}).dropna(subset=["message"])
allc=pd.concat([g,s],ignore_index=True)
allc["auto"]=[label(m,x,t) for m,x,t in zip(allc.message,allc.author,allc.author_type)]
allc["auto2"]=allc.auto.replace({"bot":"human"})
parts=[]
for ds in ["GitSkills","SpecMine"]:
    for lab in ["agent","human"]:
        parts.append(allc[(allc.dataset==ds)&(allc.auto2==lab)].sample(50,random_state=399))
smp=pd.concat(parts).sample(frac=1,random_state=399).reset_index(drop=True)
smp.insert(0,"id",range(1,len(smp)+1))
sheet=smp[["id","dataset","author","author_type","message"]].copy()
sheet["your_label (agent/human)"]=""; sheet["notes"]=""
sheet.to_csv(sys.argv[4]+"/labeling_sheet_200_commits.csv",index=False)
smp[["id","dataset","auto2"]].rename(columns={"auto2":"script_label"}).to_csv(sys.argv[4]+"/script_labels_KEY_do_not_open_before_labeling.csv",index=False)
print(smp.groupby(["dataset","auto2"]).size(), len(allc))
