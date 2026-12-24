import requests,time,pickle,sys,os,threading
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
H={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}
B="https://www.isyatirim.com.tr/_layouts/15/Isyatirim.Website/Common/Data.aspx/"
tur=sys.argv[1]; K=int(sys.argv[2]); F=f"/tmp/kal/{tur}.pkl"; R=pickle.load(open(F,"rb")) if os.path.exists(F) else {}
kap=pickle.load(open("/tmp/kal/kap.pkl","rb"))["r"]; u=pd.read_csv("/home/claude/trendsurf-optima/optimized_universe.csv")
E=set(u[u.Kategori=="BIST"].Ticker); L=set(E)
for x in kap:
    for t in x["stockCodes"].split(","): L.add(t.strip())
L=sorted(t for t in L if t and len(t)<=6); L.sort(key=lambda t:t not in E); L=[t for t in L if t not in R]
ALAN=("HGDG_TARIH","HGDG_KAPANIS","HGDG_HACIM","SERMAYE","PD","HG_KAPANIS","END_DEGER","DD_DEGER","HGDG_MIN","HGDG_MAX")
def g(yol,p):
    for n in range(4):
        try:
            r=requests.get(B+yol,headers=H,params=p,timeout=120)
            if r.status_code==200: return r.json().get("value") or []
        except Exception: pass
        time.sleep(4*(n+1))
    return None
def fiyat(t):
    v=g("HisseTekil",{"hisse":t,"startdate":"01-01-2018","enddate":"23-12-2026"})
    return None if v is None else [tuple(x.get(a) for a in ALAN) for x in v]
D=[(y,a) for y in range(2017,2027) for a in (3,6,9,12)]; D=[d for d in D if d<=(2026,9)]; D=D[-(len(D)//4*4):] if len(D)%4 else D
def mali(t):
    o={}; grup=None
    P=[D[i:i+4] for i in range(0,len(D),4)][::-1]
    for d in P:
        for gr in ([grup] if grup else ["XI_29","UFRS","UFRS_K"]):
            p={"companyCode":t,"exchange":"TRY","financialGroup":gr}
            for i,(y,a) in enumerate(d,1): p[f"year{i}"]=y; p[f"period{i}"]=a
            v=g("MaliTablo",p)
            if v is None: return None
            if v: grup=gr; break
        else: continue
        for i,dd in enumerate(d,1):
            z={x["itemCode"]:float(x[f"value{i}"]) for x in v if x.get(f"value{i}") not in (None,"")}
            if len(z)>10: o[dd]=z
    return (grup,o)
f=fiyat if tur=="fiyat" else mali; kil=threading.Lock(); t0=time.time(); n=0
def is_(t):
    global n
    r=f(t)
    with kil:
        n+=1
        if r is not None: R[t]=r
        else: print("HATA",t,flush=True)
        if n%25==0: pickle.dump(dict(R),open(F+".t","wb")); os.replace(F+".t",F); print(n,"/",len(L),round(time.time()-t0),"dolu",sum(bool(x) and bool(x[1] if tur=="mali" else x) for x in R.values()),flush=True)
if tur=="mali":
    while True:
        fy=pickle.load(open("/tmp/kal/fiyat.pkl","rb")); M=[t for t in L if len(fy.get(t) or [])>250 and t not in R]
        bitti="BITTI" in open("/tmp/kal/fiyat.log").read()
        with ThreadPoolExecutor(K) as ex: list(ex.map(is_,M))
        if bitti: break
        time.sleep(20)
else:
    with ThreadPoolExecutor(K) as ex: list(ex.map(is_,L))
pickle.dump(R,open(F,"wb")); print("BITTI",len(R),flush=True)
