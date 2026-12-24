# onbellekteki ham veriyle: yeni kod, geri testin 30 Kasim 2026 listesini uretiyor mu
import sys,pickle; sys.path[:0]=["/home/claude/trendsurf-optima","/tmp/kal"]
import pandas as pd,deneme_sinyal as ds
sg=pd.Timestamp("2026-11-30"); R=pickle.load(open("/tmp/kal/fiyat.pkl","rb")); M=pickle.load(open("/tmp/kal/mali.pkl","rb"))
F={}
for t,v in R.items():
    if len(v)<250: continue
    d=pd.DataFrame(v,columns=["T","K","H","S","PD","HG","END","USD","MN","MX"]); d["T"]=pd.to_datetime(d["T"],format="%d-%m-%Y"); d=d.set_index("T").astype(float).sort_index(); d=d[~d.index.duplicated()]; F[t]=d[(d.K>0)&(d.index>=sg-pd.Timedelta(days=420))]
rap=ds.kap_raporlari(__import__("datetime").date(2026,10,15),__import__("datetime").date(2026,11,30))
D=ds.ceyrekler(sg.date()); print(D)
son={(x["t"],x["y"],x["a"]) for x in rap if x["yay"].normalize()>sg}
T={};don={}
for t,(g,d) in M.items():
    q=next((q for q in D if q in d and (t,)+q not in son),None)
    if g and q and t in F: T[t]=ds.oniki_aylik(g,d,q); don[t]=q
X=ds.sirala({t:d for t,d in F.items() if len(d)},T,sg)
h=pickle.load(open("/tmp/kal/hazir.pkl","rb")); from bt import secim
j=max(h["S"]); E=secim({j:h["S"][j]},"DMO",1,0)[j]
print("evren",len(X),len(E)); print("yeni",list(X.index[:12])); print("test",E[:12]); a=pd.Series(range(len(E)),index=E); b=pd.Series(range(len(X)),index=X.index); print("sira kor",a.corr(b,method="spearman"),"ilk 20 ortak",len(set(E[:20])&set(X.index[:20])))
