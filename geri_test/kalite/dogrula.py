import sys,pickle; sys.path[:0]=["/home/claude/trendsurf-optima","/tmp/kal"]
import numpy as np,pandas as pd,deneme_portfoy as dp
# A) ucuz_yukselen: geri testin sinyalleriyle, 2023-2026
from bt import secim,sim
h=pickle.load(open("/tmp/kal/hazir.pkl","rb")); r=h["r"]; S=h["S"]; ix=r.index; a=ix.searchsorted(pd.Timestamp("2023-01-01")); b=len(ix)-1
sec=secim(S,"DMO",1,0); sec={k:v for k,v in sec.items() if k==a-1 or (k>=a and ix[k].month in(3,6,9,12))}
e,_,_=sim(r,sec,a,b,10); KF=h["KF"]; g=[str(x.date()) for x in ix]; d=dp.yeni_durum("u"); d["nakit"]=3e7
L={k:{"donem":g[k],"gun":g[k],"liste":[{"ticker":t} for t in v]} for k,v in sec.items()}; s=None; eg=[]
kv={t:KF[t].values for t in KF}; rv={t:r[t].values for t in r}
for i in range(a,b+1):
    ks=[k for k in L if k<i]; s=L[max(ks)]; ist=set(d["poz"])|({"BIST|"+x["ticker"] for x in s["liste"][:30]} if s["donem"]!=d["son_donem"] else set())
    f={k:{"f":kv[k[5:]][i],"tavan":rv[k[5:]][i]>=.095,"taban":rv[k[5:]][i]<=-.095} for k in ist}
    dp.degerle(d,g[i],f); dp.ucuz_yukselen_isle(d,g[i],f,s); eg.append(dp.toplam(d))
print("A  geri test",round((e[-1]-1)*100,1),"yeni motor",round((eg[-1]/3e7-1)*100,1),"en buyuk gunluk sapma %",round(np.abs(np.array(eg)/3e7/e-1).max()*100,2))
# B) trend_risk: geri testin gunluk kararlariyla
sys.path.insert(0,"/tmp/bt"); import os; os.chdir("/tmp/bt")
import importlib.util; sp=importlib.util.spec_from_file_location("tvsim","/tmp/bt/sim.py"); T=importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
y=("trend_risk","Yuksek"); q=T.sim(y,"2023-01-01","2026-12-22",kume="B",iz=True); H=T.HA["B"]
gg=[i for i in range(1,len(T.tak)) if pd.Timestamp("2023-01-01")<=T.tak[i]<=pd.Timestamp("2026-12-22") and i-1 in H]; d=dp.yeni_durum("t"); ad=[f"{k}|{t}" for k,t in zip(T.kat,T.tic)]; no={x:i for i,x in enumerate(ad)}; eg=[]; ni=0
val=lambda k:int(T.VAL[no[k]]); tg=[str(x.date()) for x in T.tak]
for i in gg:
    d["emir"]={"karar":tg[i-1],"sat":[k for k in d["poz"] if T.M20[i-1,no[k]]<.98],"hedef":[{"k":ad[k],"ad":""} for k,w in H[i-1][y]]}
    f={k:({"f":T.C[i,no[k]],"tavan":bool(T.TAVANDA[i,no[k]]),"taban":bool(T.TABANDA[i,no[k]])} if T.OBS[i,no[k]] else {}) for k in set(d["poz"])|{x["k"] for x in d["emir"]["hedef"]}}
    p=H[i-1]["ppf"]; c=T.C[i,p]/T.C[i-1,p] if p is not None else 1; dp.degerle(d,tg[i],f,c if .9<c<1.1 else 1); ni+=len(dp.trend_risk_isle(d,tg[i],f,val)); eg.append(dp.toplam(d))
print("B  geri test",round(q["getiri"],1),"yeni motor",round((eg[-1]/30000-1)*100,1),"islem",len(q["isl"]),ni)
