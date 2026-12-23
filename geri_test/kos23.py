import warnings; warnings.filterwarnings("ignore")
import sys; sys.argv=["x"]
from kos24 import *
P23=pen("2023-01-01","2023-07-03"); PH=pen("2023-01-01","2026-03-02")
YK=[(a,b) for a in ("trend_risk","kuresel","kategori_guvenceli") for b in ("Yuksek","Orta")]+[(a,"-") for a in ("maks_sharpe","risk_paritesi","esit_agirlik","min_varyans","optima_skor")]
Q={"23H1":("2023-01-01","2023-06-30"),"23H2":("2023-07-01","2023-12-31"),"2023":("2023-01-01","2023-12-31"),"2024":("2024-01-01","2024-12-31"),"2025":("2025-01-01","2025-12-31"),"2026":("2026-01-01","2026-12-22"),"4yil":("2023-01-01","2026-12-22")}
r=[]; rt=np.array([ref(d) for d in PH]); r3=np.array([ref(d) for d in P23])
for y in YK:
    z={"yontem":"/".join(y)}
    for a,d in Q.items():
        x=sim(y,*d); z[a]=x["getiri"]
        if a in("2023","4yil"): z["d"+a]=x["dusus"]
    z["23ilksiz"]=ilksiz(y,Q["2023"]); b=np.array([sim(y,*d)["getiri"] for d in P23]); z["23med"]=np.median(b); z["23min"]=b.min(); z["23>ppf"]=(b>r3).mean()*100
    b=np.array([sim(y,*d)["getiri"] for d in PH]); z["hepmed"]=np.median(b); z["hepmin"]=b.min(); z["hep>ppf"]=(b>rt).mean()*100; r.append(z)
pd.set_option("display.width",260); print("pencere",len(P23),len(PH)); print(pd.DataFrame(r).set_index("yontem").round(1).to_string())
import borsapy as bp; x=bp.Index("XU100").history(start="2022-11-01",end="2026-12-23").Close; x.index=x.index.tz_localize(None).normalize()
for a,d in Q.items():
    i0,i1=np.searchsorted(tak,pd.Timestamp(d[0]))-1,np.searchsorted(tak,pd.Timestamp(d[1]),side="right")-1; q=(C[i1]/C[i0]-1)*100; g=lambda t:round(q[list(tic).index(t)],1)
    print(a,str(tak[i0].date()),"PPF",round(ref(d),1),"altin",g("ALTIN_TRY"),"USD",g("USDTRY"),"XU100",round((x[:d[1]].iloc[-1]/x[:pd.Timestamp(d[0])-pd.Timedelta(days=1)].iloc[-1]-1)*100,1))
print("PPF 6ay med",round(np.median(r3),1),round(np.median(rt),1))
for y in YK[:1]+YK[2:3]+YK[4:5]+YK[6:7]:
    s=sim(y,*Q["2023"],iz=True); k=sorted(s["kz"].items(),key=lambda z:-z[1]); print(y,s["alim"],[(str(tic[a]),str(kat[a]),round(float(b)/300,1)) for a,b in k[:7]],[(str(tic[a]),round(float(b)/300,1)) for a,b in k[-3:]])
print("evren 2023 basi",{str(k):int(np.isfinite(G["C"][np.searchsorted(tak,pd.Timestamp("2023-01-02")),kat==k]).sum()) for k in set(kat)})
