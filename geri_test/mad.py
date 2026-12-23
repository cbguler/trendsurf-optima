import borsapy as bp,pickle,concurrent.futures as cf
r={}
for k in ("gram-altin","gram-gumus","gram-gumus"):
    try: h=bp.FX(k).history(start="2021-10-01",end="2026-12-23"); r[k]=h; print(k,len(h),str(h.index[0])[:10] if len(h) else "",float(h.Close.iloc[-1]) if len(h) else "",flush=True)
    except Exception as e: r[k]=str(e)[:80]; print(k,type(e).__name__,str(e)[:80],flush=True)
pickle.dump(r,open("/tmp/bt/MADEN.pkl","wb"))
