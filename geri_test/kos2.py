import warnings; warnings.filterwarnings("ignore")
import sys
from kos import *
bi=[i for i in range(len(tak)) if pd.Timestamp("2025-01-01")<=tak[i]<=pd.Timestamp("2026-03-02")][::5]
WH=[(tak[i],tak[i]+pd.DateOffset(months=6,days=-1)) for i in bi]
def tablo2(kume,**o):
    r=[]
    for y in Y:
        b=np.array([sim(y,*d,kume=kume,**o)["getiri"] for d in WH]); s=np.array([ilksiz(y,d,kume=kume,**o) for d in WH]); du=np.array([sim(y,*d,kume=kume,**o)["dusus"] for d in WH])
        z={"yontem":"/".join(y),"med":np.median(b),"ort":b.mean(),"enkotu":b.min(),"eniyi":b.max(),"ilksiz_med":np.median(s),"ilksiz_enkotu":s.min(),"dusus_med":np.median(du)}
        for a in ("25H1","25H2","26H1","26Yaz","Kriz"): z[a]=sim(y,*D[a],kume=kume,**o)["getiri"]
        r.append(z)
    return pd.DataFrame(r).set_index("yontem").sort_values("ilksiz_med",ascending=False).round(1)
if __name__=="__main__":
    pd.set_option("display.width",250); print("pencere",len(WH))
    for k in sys.argv[1]:
        t=tablo2(k); print("KUME",k); print(t.to_string()); t.to_pickle(f"u{k}.pkl")

