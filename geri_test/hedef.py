"""Her gun, her yontem icin alinacaklar listesi. Karar gunu t: yalniz t-1 kapanisina kadarki veri. TV'nin kendi fonksiyonlari (portfoy_optimizasyon, scoring) kullanilir."""
import pickle,sys,warnings,os; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
sys.path[:0]=["/home/claude/trendsurf-optima"]
import portfoy_optimizasyon as P, scoring as S
sys.path.append("/home/claude/trendsurf-optima-de")
import de_optimizasyon as D
V=pickle.load(open("/tmp/bt/veri.pkl","rb")); G,tak,kat,tic,tur=(V[k] for k in ("G","tak","kat","tic","tur"))
KM=os.environ.get("KUME","B"); B=KM!="A"; KAPANAN=(V["kilit"].sum(0)>=5)|((kat=="TEFAS")&np.isfinite(G["C"][list(tak).index(pd.Timestamp("2026-09-10"))])&~np.isfinite(G["C"][list(tak).index(pd.Timestamp("2026-10-20"))]))
YASAK=np.isin(tic,["TSPOR","MRGYO"])|(KAPANAN if B else False)|(np.array(["Serbest" in x for x in tur]) if KM=="C" else False)
if B: print("krizde kapanan/kaybolan fon",int(KAPANAN.sum()))
RW={"Orta":{"TEFAS":.30,"DOVIZ":.10,"MADEN":.15,"BIST":.35,"KRIPTO":.10},"Yuksek":{"TEFAS":.15,"DOVIZ":.08,"MADEN":.12,"BIST":.45,"KRIPTO":.20}}
MV=10; BUT=30000.0; LOGC=np.log(G["C"]); KL=("maks_sharpe","risk_paritesi","min_varyans","esit_agirlik")
HARIC_K=np.array([k=="KRIPTO" and t in S.TR_HARIC_KRIPTO for k,t in zip(kat,tic)])
def evren(i):
    ok=np.isfinite(G["C"][i])&np.isfinite(G["r1"][i])&~YASAK&~V["kilit"][i]; x=np.nonzero(ok)[0]
    d=pd.DataFrame({"Ticker":tic[x],"Ad":tic[x],"Kategori":kat[x],"Tur":tur[x],"Son_Fiyat":G["C"][i,x],"RSI":G["rsi"][i,x],"Ret1M":G["r1"][i,x],"Ret3M":G["r3"][i,x],"Vol":G["vol"][i,x],"MA20_Oran":G["m20"][i,x],"_k":x})
    d["RSI"]=d.RSI.fillna(50.0); d["Vol"]=d.Vol.fillna(30.0)
    d["SMA60_Alti"]=[None if v!=v else bool(v) for v in G["s60"][i,x]]
    es=np.select([kat[x]=="BIST",kat[x]=="KRIPTO",kat[x]=="TEFAS"],[260,365,355],0); gun=G["gun"][i,x]; d["Veri_Sinirli"]=(es>0)&(gun<es)
    d["Getiri_Tarihi"]=pd.Timestamp.now().normalize()
    ak=G["akis"][i,x]; d["Fon_Akis"]=[S.fon_akis_durumu(a) if a==a else None for a in ak]
    S.vol_esiklerini_ayarla(S.vol_esiklerini_hesapla(d))
    kd=np.where(kat[x]=="BIST",np.select([gun<260,gun<520,gun<780],[.7,.8,.9],1.0),np.where(np.isin(kat[x],["KRIPTO","TEFAS"]),np.select([gun<365,gun<730,gun<1095],[.7,.8,.9],1.0),1.0))
    d["Optima_Skor"]=[round(S.optima_score(a,b,vol=v,kategori=k,tur=t,akis=(f if k=="TEFAS" else None))*c,1) for a,b,v,k,t,f,c in zip(d.RSI,d.Ret1M,d.Vol,d.Kategori,d.Tur,d.Fon_Akis,kd)]
    return d
def klasik(h,i,mu,payla=1.0,n=MV):
    """h: aday satirlari; donen {yontem: [(kolon, agirlik)]}"""
    r={}
    if not len(h): return {y:[] for y in KL}
    kol=h._k.values; g=np.diff(LOGC[max(0,i-60):i+1][:,kol],axis=0); iyi=np.isfinite(g).all(axis=0)
    kol,g,mu=kol[iyi],g[:,iyi],mu[iyi]; g=g*(.0126/max(np.median(g.std(axis=0)),1e-9)) if len(kol) else g   # agirliklar olcekten bagimsiz; kucuk varyansta en iyileyici takilmasin
    for y in KL:
        if not len(kol): r[y]=[]; continue
        w=D.agirliklar(y,g,mu); s=np.argsort(-w,kind="mergesort")[:n]; w=D._sinirla(w[s],max(.4,1/len(s)+1e-9)) if y!="esit_agirlik" else np.full(len(s),1/len(s))
        r[y]=[(int(kol[a]),float(b)*payla) for a,b in zip(s,w) if b>=.01]
    return r
def gun(i):
    """i: karar verisinin satiri (islem i+1'de)."""
    d=evren(i); kk=dict(zip(zip(d.Kategori,d.Ticker),d._k)); c={}; per=BUT/MV
    for rad,rw in RW.items():
        for y in ("trend_risk","kuresel","kategori_guvenceli"):
            s=P.optimize_portfolio(d,BUT,rw,MV,y)["secilenler"]; top=sum(r["gercek"] for r in s) or 1
            c[(y,rad)]=[(int(kk[(r["cat"],r["ticker"])]),(1/MV if y=="trend_risk" else r["gercek"]/top)) for r in s]
    e=d[(d.Ret1M>0)&(d.Optima_Skor>=60)&~d.Veri_Sinirli&~(d.MA20_Oran<.98)&(d.Son_Fiyat<=per)]
    ort=P.trend_grup_ortancalari(d); e=e[[not P._dusus_trendinde_mi(a,r,P._trend_ortancasi(ort,k,t)) for a,r,k,t in zip(e.SMA60_Alti,e.Ret3M,e.Kategori,e.Tur)]]
    c[("optima_skor","-")]=[(int(k),1/MV) for k in e.sort_values(["Optima_Skor","Ticker"],ascending=[False,True])._k[:MV]]
    q={"sat_elenen":{},"uyarilar":[]}
    hv={k:P._trend_risk_havuzu(d,k,q) for k in RW["Orta"]}; hv={k:h[h.Son_Fiyat<=per] for k,h in hv.items() if len(h)}
    tum=pd.concat(hv.values()).sort_values(["_m","Ticker"],ascending=[False,True],kind="mergesort")
    h=tum.head(20)
    for y,l in klasik(h,i,h.Ret3M.values/100*4).items(): c[(y,"-")]=l
    pp=d[d.Tur.str.contains("Para Piyasas")&d.Ret3M.notna()]; rf=float(pp.Ret3M.median()) if len(pp) else 0.0
    f=tum[tum.Ret3M>rf].copy(); f["_m"]=(f.Ret3M-rf)/f.Vol.clip(lower=1); f=f.sort_values(["_m","Ticker"],ascending=[False,True]).head(20)
    for y,l in klasik(f,i,(f.Ret3M.values-rf)/100*4).items(): c[(y,"faiz")]=l
    for rad,rw in RW.items():
        yr=P.yer_sayilari(rw,MV); par={y:[] for y in KL}; dolu=sum(n for k,n in yr.items() if k in hv and len(hv[k])) or 1
        for k,n in yr.items():
            if n and k in hv and len(hv[k]):
                hh=hv[k].head(max(10,2*n))
                for y,l in klasik(hh,i,hh.Ret3M.values/100*4,n/MV,n).items(): par[y]+=l
        for y in KL: c[(y,"kat_"+rad)]=sorted(par[y],key=lambda z:-z[1])
    ppx=pp[(pp.Son_Fiyat<=per)].assign(m=lambda z:z.Ret3M/z.Vol.clip(lower=.5)).sort_values("m",ascending=False)
    c["ppf"]=int(ppx._k.iloc[0]) if len(ppx) else None; c["rf"]=rf; c["havuz"]={k:len(h) for k,h in hv.items()}
    return i,c
if __name__=="__main__":
    import multiprocessing as mp
    bas=int(np.searchsorted(tak,pd.Timestamp("2023-12-28"))); idx=list(range(bas,len(tak)-1))
    if len(sys.argv)>1: idx=idx[::int(sys.argv[1])]
    with mp.get_context("fork").Pool(2) as p: H=dict(p.imap_unordered(gun,idx,chunksize=4))
    pickle.dump(H,open("/tmp/bt/hedef_"+KM+".pkl","wb")); print("gun",len(H)); k=max(H); print({a:[(tic[z],round(w,2)) for z,w in b][:10] for a,b in H[k].items() if isinstance(a,tuple)}); print(H[k]["havuz"],H[k]["rf"])
