import pickle,zlib,time,os
from kontrol import sayfa
k=pickle.load(open("kap.pkl","rb"))["r"]; F="yil22.pkl"; R=pickle.load(open(F,"rb")) if os.path.exists(F) else {}
import pandas as pd; u=pd.read_csv("/home/claude/trendsurf-optima/optimized_universe.csv"); E=set(u[u.Kategori=="BIST"].Ticker)
fy=pickle.load(open("fiyat.pkl","rb")) if os.path.exists("fiyat.pkl") else {}
ilk={}
for x in sorted((x for x in k if x["year"]==2022 and x["period"]==4),key=lambda x:x["disclosureIndex"]):
    for t in x["stockCodes"].split(","):
        t=t.strip()
        if t in E or len(fy.get(t) or [])>0: ilk.setdefault(x["disclosureIndex"],[]).append(t)
gor=set(); L=[]
for i,ts in sorted(ilk.items()):
    if not set(ts)&gor: L.append((i,ts)); gor|=set(ts)
print(len(L),flush=True)
for n,(i,ts) in enumerate(L):
    if i in R: continue
    try: m=sayfa(i)
    except Exception as e: print("HATA",i,str(e)[:60],flush=True); time.sleep(10); continue
    R[i]=(ts,zlib.compress(m[:600000].encode())); time.sleep(1.5)
    if n%20==0: pickle.dump(R,open(F,"wb")); print(n,len(R),len(m),flush=True)
pickle.dump(R,open(F,"wb")); print("BITTI",len(R),flush=True)
