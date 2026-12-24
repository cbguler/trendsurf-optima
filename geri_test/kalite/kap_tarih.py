import requests,time,pickle,datetime as D,os
H={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept-Language":"tr-TR,tr;q=0.9","Origin":"https://www.kap.org.tr","Referer":"https://www.kap.org.tr/tr/bildirim-sorgu"}
U="https://www.kap.org.tr/tr/api/disclosure/members/byCriteria"
F="/tmp/kal/kap.pkl"; S=pickle.load(open(F,"rb")) if os.path.exists(F) else {"son":"2018-02-01","r":[]}
d=D.date.fromisoformat(S["son"]); son=D.date(2026,12,23); n=0; adim=7
while d<=son:
    e=min(d+D.timedelta(days=adim-1),son)
    try: r=requests.post(U,headers=H,json={"fromDate":str(d),"toDate":str(e),"memberTypes":["IGS"],"disclosureClass":"FR"},timeout=90)
    except Exception as x: print(d,type(x).__name__,flush=True); time.sleep(15); continue
    if r.status_code!=200: print(d,"HTTP",r.status_code,flush=True); time.sleep(40); continue
    j=r.json()
    if len(j)>=2000 and adim>1: adim=max(1,adim//2); continue
    if len(j)>=2000: print("KESIK",d,flush=True)
    S["r"]+=[{k:x.get(k) for k in("publishDate","year","period","disclosureIndex","isLate","stockCodes","kapTitle")} for x in j if x["subject"]=="Finansal Rapor" and x.get("stockCodes")]
    d=e+D.timedelta(days=1); S["son"]=str(d); n+=1; adim=7
    if n%25==0: pickle.dump(S,open(F,"wb")); print(d,len(S["r"]),flush=True)
    time.sleep(.8)
pickle.dump(S,open(F,"wb")); print("BITTI",len(S["r"]),flush=True)
