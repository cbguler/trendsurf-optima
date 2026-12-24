import time,datetime,pandas as pd,requests,deneme_sinyal as ds
for t in ("THYAO","BIMAS","AKSGY"):
    for ad,f in (("fiyat",lambda:requests.get(ds.ISY+"HisseTekil",headers={"User-Agent":ds.H["User-Agent"]},params={"hisse":t,"startdate":"01-10-2025","enddate":"30-11-2026"},timeout=60)),("mali",lambda:requests.get(ds.ISY+"MaliTablo",headers={"User-Agent":ds.H["User-Agent"]},params={"companyCode":t,"exchange":"TRY","financialGroup":"XI_29","year1":2026,"period1":9,"year2":2025,"period2":12,"year3":2025,"period3":9,"year4":2026,"period4":6},timeout=60))):
        s=time.time()
        try: r=f(); print(t,ad,r.status_code,len(r.content),round(time.time()-s,1),flush=True)
        except Exception as e: print(t,ad,type(e).__name__,str(e)[:150],round(time.time()-s,1),flush=True)
try: s=time.time(); print("KAP",len(ds.kap_raporlari(datetime.date(2026,12,1),datetime.date(2026,12,2))),round(time.time()-s,1))
except Exception as e: print("KAP",e)
import borsapy as bp
h=bp.Ticker("THYAO").history(period="1mo"); print("borsapy",h.index[-1],h.Close.iloc[-1])
