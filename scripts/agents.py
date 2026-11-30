import sys, sqlite3, re, collections, pandas as pd
sys.path.insert(0, sys.argv[3]); from common import *
def which(m,l,t):
    l=l if isinstance(l,str) else ""
    if AGENT_RE.search(l): return AGENT_RE.search(l).group(0).lower(), "account"
    for n in TRAILER_RE.findall(m or ""):
        if AGENT_RE.search(n): return AGENT_RE.search(n).group(0).lower(),"trailer"
    for g in GEN_RE.findall(m or ""):
        if AGENT_RE.search(g): return AGENT_RE.search(g).group(0).lower(),"generated"
    return None,None
gs=sqlite3.connect(sys.argv[1])
a=pd.read_sql("select first_commit_message m1,last_commit_message m2,first_commit_author a1,last_commit_author a2,first_commit_author_type t1,last_commit_author_type t2,commit_count from artifacts where dedup_primary=1 and history_fetched=1",gs)
rows=[(r.m1,r.a1,r.t1) for r in a.itertuples()]+[(r.m2,r.a2,r.t2) for r in a.itertuples() if r.commit_count>1]
c=pd.read_parquet(sys.argv[2]+"/data/spec_file_commits.parquet",columns=["commit_sha","message","author_login","author_type"]).drop_duplicates("commit_sha")
for name,rs in [("GS",rows),("SM",list(zip(c.message,c.author_login,c.author_type)))]:
    ag=[which(m,l,t) for m,l,t in rs if isinstance(m,str) and label(m,l,t)=="agent"]
    n=len(ag); tool=collections.Counter(x[0] for x in ag); sig=collections.Counter(x[1] for x in ag)
    print(name,n,{k:round(100*v/n,1) for k,v in tool.most_common(6)},{k:round(100*v/n,1) for k,v in sig.items()})
