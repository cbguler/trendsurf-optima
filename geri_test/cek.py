import sys,time,datetime as dt,pickle,os
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
import borsapy as bp
B,S="2023-10-01","2026-12-23"
u=pd.read_csv("/home/claude/trendsurf-optima/optimized_universe.csv")
sys.path.insert(0,"/home/claude/trendsurf-optima"); os.chdir("/home/claude/trendsurf-optima")
import live_data as LD
ne=sys.argv[1]
def kay(ad,x): pickle.dump(x,open(f"/tmp/bt/{ad}.pkl","wb")); print(ad,"kaydedildi",len(x),flush=True)
if ne=="piyasa":
    def tek(a):
        kat,t=a
        for n in range(3):
            try:
                if kat=="BIST": h=bp.Ticker(t).history(start=B,end=S)
                elif kat=="KRIPTO": h=bp.Crypto(LD._kripto_bp_code(t)).history(start=B,end=S)
                elif kat=="DOVIZ": h=bp.FX(t.replace("TRY","")).history(start=B,end=S)
                else: h=bp.FX(t).history(start=B,end=S)
                if h is not None and len(h): return a,h
            except Exception as e: son=f"{type(e).__name__}: {str(e)[:80]}"; time.sleep(1.5*(n+1)); continue
            son="bos"; time.sleep(1)
        return a,son
    for kat in ("DOVIZ","KRIPTO","BIST"):
        r={}; t0=time.time()
        with ThreadPoolExecutor(6) as ex:
            for a,h in ex.map(tek,[(kat,t) for t in u[u.Kategori==kat].Ticker]): r[a[1]]=h
        kay(kat,r); print(kat,"hatali",sum(isinstance(v,str) for v in r.values()),round(time.time()-t0),"sn",list({v for v in r.values() if isinstance(v,str)})[:4],flush=True)
    r={}
    for k in ("gram-altin","gram-gumus","gram-platin","gram-has-altin","ceyrek-altin","yarim-altin","tam-altin","cumhuriyet-altini","ata-altin","14-ayar-altin","18-ayar-altin","22-ayar-bilezik","ikibucuk-altin","besli-altin","gremse-altin","resat-altin","hamit-altin"):
        r[k]=tek(("MADEN",k))[1]; print(k, r[k] if isinstance(r[k],str) else (len(r[k]),str(r[k].index[0])[:10],float(r[k].Close.iloc[-1])),flush=True)
    kay("MADEN",r)
else:
    from pytefas import Crawler, TefasRateLimitError
    c=Crawler(); g=dt.date(2023,12,1); parca=pickle.load(open("/tmp/bt/TEFAS_p.pkl","rb")) if os.path.exists("/tmp/bt/TEFAS_p.pkl") else {}
    kod=set(u[u.Kategori=="TEFAS"].Ticker)
    while g<dt.date(2026,12,23):
        b=min(g+dt.timedelta(days=27),dt.date(2026,12,22))
        for k in ("YAT","EMK","BYF"):
            if (k,g) in parca: continue
            for n in range(8):
                try:
                    x=c.fetch(start=str(g),end=str(b),kind=k); x=x[x.fund_code.isin(kod)][["date","fund_code","price","shares_outstanding","investor_count"]]; parca[(k,g)]=x; print(k,g,len(x),flush=True); break
                except Exception as e: print(k,g,type(e).__name__,str(e)[:60],flush=True); time.sleep(10)
        pickle.dump(parca,open("/tmp/bt/TEFAS_p.pkl","wb")); g=b+dt.timedelta(days=1)
    print("TEFAS BITTI",flush=True)
