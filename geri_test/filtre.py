"""Piyasa filtresi: BIST 100 zayifken yeni hisse/kripto alinmaz (alma) ya da eldekiler de satilir (sat). Olcut ONCEDEN sabit: 2023-2024 pencerelerinde 6 aylik ortanca getiri; esitlikte en kotu pencere."""
import warnings; warnings.filterwarnings("ignore")
import sys; ARG=sys.argv[1:]; sys.argv=["x"]
from kos24 import *
import borsapy as bp
x=bp.Index("XU100").history(start="2021-10-01",end="2026-12-23").Close; x.index=x.index.tz_localize(None).normalize(); x=x[~x.index.duplicated()]
def zayif(seri,k):
    if k=="faiz":                                   # endeksin 3 aylik getirisi para piyasasi fonunun 3 aylik getirisinin altinda
        s=seri.reindex(tak,method="ffill"); o=pd.Series(seri.reindex(tak-pd.Timedelta(days=90),method="ffill").values,index=tak); r=(s/o-1)*100
        rf=pd.Series([HA["B"].get(i,{}).get("rf",np.nan) for i in range(len(tak))],index=tak); return (r<rf).values
    return (seri<seri.rolling(k).mean()).reindex(tak,method="ffill").fillna(False).values.astype(bool)
btc=pd.Series(C[:,[j for j in range(len(tic)) if tic[j]=="BTC" and kat[j]=="KRIPTO"][0]],index=tak)
KUR=[20,50,100,200,"faiz"]; Yo=("trend_risk","Yuksek")
EG=pen("2023-01-01","2024-07-03"); SI=pen("2025-01-01","2026-06-23")
def kural(k,e,kr):
    z=zayif(x,k); f={"BIST":z}
    if kr=="xu": f["KRIPTO"]=z
    if kr=="btc": f["KRIPTO"]=zayif(btc,k)
    return dict(filtre=f,sattir=e=="sat")
def ol(P,o):
    b=np.array([sim(Yo,*d,**o)["getiri"] for d in P]); u=np.array([sim(Yo,*d,**o)["dusus"] for d in P]); return np.median(b),b.min(),np.median(u),b
if __name__=="__main__":
    rE,rS=(np.array([ref(d) for d in P]) for P in (EG,SI)); print("pencere",len(EG),len(SI),"PPF",round(np.median(rE),1),round(np.median(rS),1))
    r=[]
    for ad,o in [("filtresiz",{})]+[(f"{k}/{e}/{kr}",kural(k,e,kr)) for k in KUR for e in ("alma","sat") for kr in ("xu","btc","yok")]:
        m,n,u,b=ol(EG,o); m2,n2,u2,b2=ol(SI,o); r.append((ad,m,n,u,(b>rE).mean()*100,m2,n2,u2,(b2>rS).mean()*100))
    t=pd.DataFrame(r,columns=["kural","E_med","E_min","E_dus","E>ppf","S_med","S_min","S_dus","S>ppf"]).set_index("kural").round(1); t.to_pickle("filtre.pkl")
    print("EGITIM (2023-24) sirasi"); print(t.sort_values(["E_med","E_min"],ascending=False)[["E_med","E_min","E_dus","E>ppf"]].to_string())
    print("zayif gun orani",{k:(round(zayif(x,k)[(tak>='2023-01-01')&(tak<'2025-01-01')].mean(),2),round(zayif(x,k)[tak>='2025-01-01'].mean(),2)) for k in KUR})
