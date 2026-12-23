import warnings; warnings.filterwarnings("ignore")
import sys
from kos import *
def pen(b,s): return [(tak[i],tak[i]+pd.DateOffset(months=6,days=-1)) for i in range(len(tak)) if pd.Timestamp(b)<=tak[i]<=pd.Timestamp(s)][::5]
P24=pen("2024-01-01","2024-07-03"); P25=pen("2025-01-01","2026-03-02"); PT=pen("2024-01-01","2026-03-02")
YY=[y for y in Y if y[1] in ("-","Orta","Yuksek","faiz")]
pp=np.array(["Para Piyasas" in x for x in tur])
def ref(d):
    i0,i1=np.searchsorted(tak,pd.Timestamp(d[0]))-1,np.searchsorted(tak,pd.Timestamp(d[1]),side="right")-1; return np.nanmedian((C[i1]/C[i0]-1)[pp])*100
DD={"24H1":("2024-01-01","2024-06-30"),"24H2":("2024-07-01","2024-12-31"),"2024":("2024-01-01","2024-12-31")}
def cal(k):
    pd.set_option("display.width",250); r=[]; rt=np.array([ref(d) for d in PT])
    for y in YY:
        z={"yontem":"/".join(y)}
        for a,d in DD.items():
            x=sim(y,*d,kume=k); z[a]=x["getiri"]
            if a=="2024": z["dusus"]=x["dusus"]
        z["2024ilksiz"]=ilksiz(y,DD["2024"],kume=k)
        for ad,P in (("24",P24),("25",P25),("tum",PT)):
            b=np.array([sim(y,*d,kume=k)["getiri"] for d in P]); z[ad+"med"]=np.median(b); z[ad+"min"]=b.min()
        z["tum>ppf%"]=(b>rt).mean()*100; z["tum_ilksiz"]=np.median([ilksiz(y,d,kume=k) for d in PT]); z["kriz"]=sim(y,*D["Kriz"],kume=k)["getiri"]; z["3yil"]=sim(y,"2024-01-01","2026-12-22",kume=k)["getiri"]
        r.append(z)
    t=pd.DataFrame(r).set_index("yontem").sort_values("tummed",ascending=False).round(1); print("KUME",k,"pencere",len(P24),len(P25),len(PT)); print(t.to_string(),flush=True)
if __name__=="__main__":
    for k in sys.argv[1]: cal(k)
    i=lambda s:np.searchsorted(tak,pd.Timestamp(s))
    for a,(b,c) in DD.items():
        i0,i1=i(b)-1,np.searchsorted(tak,pd.Timestamp(c),side="right")-1; q=(C[i1]/C[i0]-1)*100
        print(a,str(tak[i0].date()),"PPF",round(np.nanmedian(q[pp]),1),"altin",round(q[list(tic).index("ALTIN_TRY")],1),"USD",round(q[list(tic).index("USDTRY")],1),"BIST ortanca",round(np.nanmedian(q[kat=="BIST"]),1))
    DD["3yil"]=("2024-01-01","2026-12-22"); DD["20ay"]=("2025-01-01","2026-08-31"); DD["32ay"]=("2024-01-01","2026-08-31")
    print({a:round(ref(d),1) for a,d in DD.items()}, {"/".join(y):round(sim(y,*DD["32ay"])["getiri"],1) for y in YY if y[1] in ("-","Orta")})
    print("PPF 6ay med 24/25/tum",[round(np.median([ref(d) for d in P]),1) for P in (P24,P25,PT)])
    import borsapy as bp; x=bp.Index("XU100").history(start="2023-11-01",end="2026-12-23").Close; x.index=x.index.tz_localize(None).normalize()
    for a,(b,c) in DD.items(): print(a,"XU100",round((x[:c].iloc[-1]/x[:pd.Timestamp(b)-pd.Timedelta(days=1)].iloc[-1]-1)*100,1))
    for y in (("trend_risk","Orta"),("trend_risk","Yuksek"),("maks_sharpe","-"),("esit_agirlik","-")):
        r=sim(y,*DD["2024"]); q=sorted(r["kz"].items(),key=lambda z:-z[1]); print(y,r["alim"],[(str(tic[a]),round(float(b)/300,1)) for a,b in q[:6]],[(str(tic[a]),round(float(b)/300,1)) for a,b in q[-3:]])
