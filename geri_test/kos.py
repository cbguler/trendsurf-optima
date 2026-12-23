import warnings; warnings.filterwarnings("ignore")
from sim import *
D={"25H1":("2025-01-01","2025-06-30"),"25H2":("2025-07-01","2025-12-31"),"26H1":("2026-01-01","2026-06-30"),"26Yaz":("2026-06-01","2026-08-31"),"Kriz":("2026-09-01","2026-12-22"),"24ay":("2025-01-01","2026-12-22")}
Y=[k for k in HA["B"][max(HA["B"])] if isinstance(k,tuple)]
g=lambda m,a:(pd.Timestamp(2025,1,1)+pd.DateOffset(months=m),pd.Timestamp(2025,1,1)+pd.DateOffset(months=m+a,days=-1))
W6=[g(m,6) for m in range(15)]                 # Eylul 2026 oncesi biten 6 aylik pencereler
W6K=[g(m,6) for m in range(18)]
def ilksiz(y,d,**o):
    r=sim(y,*d,**o); k=max(r["kz"],key=r["kz"].get) if r["kz"] else None
    return sim(y,*d,haric=[k],**o)["getiri"]
def tablo(kume,**o):
    r=[]
    for y in Y:
        z={"yontem":"/".join(y)}
        for a,d in D.items():
            x=sim(y,*d,kume=kume,**o); z[a]=x["getiri"]
            if a=="24ay": z["dusus"]=x["dusus"]; z["alim"]=x["alim"]; z["kilitli%"]=x["kilitli"]
        b=[sim(y,*d,kume=kume,**o)["getiri"] for d in W6]; z.update({"6ort":np.mean(b),"6med":np.median(b),"6min":min(b),"6ilksiz":np.median([ilksiz(y,d,kume=kume,**o) for d in W6]),"iyi_ilksiz_ort":np.mean([ilksiz(y,d,kume=kume,**o) for d in W6])})
        r.append(z)
    return pd.DataFrame(r).set_index("yontem").sort_values("6med",ascending=False).round(1)
if __name__=="__main__":
    pd.set_option("display.width",250)
    for k in "BA": t=tablo(k); print("KUME",k); print(t.to_string()); t.to_pickle(f"t{k}.pkl")
    i=lambda s:np.searchsorted(tak,pd.Timestamp(s)); pp=np.array(["Para Piyasas" in x for x in tur])
    for a,(b,c) in D.items():
        i0,i1=i(b)-1,np.searchsorted(tak,pd.Timestamp(c),side="right")-1; q=(C[i1]/C[i0]-1)*100
        print(a,"PPF ortanca",round(np.nanmedian(q[pp]),1),"altin",round(q[list(tic).index("ALTIN_TRY")],1),"USD",round(q[list(tic).index("USDTRY")],1),"BIST ortanca",round(np.nanmedian(q[kat=="BIST"]),1))
    try:
        import borsapy as bp; x=bp.Index("XU100").history(start="2024-12-01",end="2026-12-23").Close; x.index=x.index.tz_localize(None).normalize()
        for a,(b,c) in D.items(): print(a,"XU100",round((x[:c].iloc[-1]/x[:pd.Timestamp(b)-pd.Timedelta(days=1)].iloc[-1]-1)*100,1))
    except Exception as e: print("XU100",e)
