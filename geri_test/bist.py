import borsapy as bp,pandas as pd,pickle,time,sys
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
def tek(t):
    son="bos"
    for n in range(2):
        try:
            h=bp.Ticker(t).history(start="2023-10-01",end="2026-12-23")
            if h is not None and len(h): return t,h
        except Exception as e: son=f"{type(e).__name__}: {str(e)[:80]}"
        time.sleep(1)
    return t,son
if __name__=="__main__":
    u=pd.read_csv("/home/claude/trendsurf-optima/optimized_universe.csv"); L=list(u[u.Kategori=="BIST"].Ticker); r={}; t0=time.time()
    p=Pool(8,maxtasksperchild=60); q=[(t,p.apply_async(tek,(t,))) for t in L]
    for k,(t,a) in enumerate(q):
        try: r[t]=a.get(timeout=25)[1]
        except Exception as e: r[t]="zaman asimi"
        if k%100==0: print(k,round(time.time()-t0),flush=True); pickle.dump(r,open("/tmp/bt/BIST.pkl","wb"))
    pickle.dump(r,open("/tmp/bt/BIST.pkl","wb")); h=[(t,v) for t,v in r.items() if isinstance(v,str)]; print("BITTI",len(r),"hatali",len(h),h[:12],flush=True); p.terminate()
