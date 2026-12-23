"""Kaynak dosyalarindan gunluk matrisler: fiyat ve uygulamanin gostergeleri (her varligin KENDI serisinden, yalniz o gune kadar)."""
import pickle,sys,warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
R="/home/claude/trendsurf-optima"; sys.path.insert(0,R)
import scoring as S
u=pd.read_csv(R+"/optimized_universe.csv"); yk=lambda a:pickle.load(open(f"/tmp/bt/{a}.pkl","rb"))
HM={"ALTIN_TRY":"gram-altin","GUMUS_TRY":"gram-gumus","PLATIN_TRY":"gram-platin","GRAM_HAS_ALTIN":"gram-has-altin","CEYREK_ALTIN":"ceyrek-altin","YARIM_ALTIN":"yarim-altin","TAM_ALTIN":"tam-altin","CUMHURIYET_ALTIN":"cumhuriyet-altini","ATA_ALTIN":"ata-altin","AYAR14_ALTIN":"14-ayar-altin","AYAR18_ALTIN":"18-ayar-altin","BILEZIK22_ALTIN":"22-ayar-bilezik","IKIBUCUK_ALTIN":"ikibucuk-altin","BESLI_ALTIN":"besli-altin","GREMSE_ALTIN":"gremse-altin","RESAT_ALTIN":"resat-altin","HAMIT_ALTIN":"hamit-altin"}
def nor(h):
    if isinstance(h,str) or h is None: return None
    ix=pd.DatetimeIndex(h.index); ix=ix.tz_localize(None) if ix.tz is not None else ix
    d=pd.DataFrame({"c":pd.to_numeric(h["Close"],errors="coerce").values,"v":pd.to_numeric(h["Volume"],errors="coerce").values if "Volume" in h else np.nan},index=ix.normalize())
    d=d[d.c>0]; return d[~d.index.duplicated(keep="last")].sort_index()
seri,rapor={}, {}
for kat in ("BIST","KRIPTO","DOVIZ"):
    for t,h in yk(kat).items():
        d=nor(h)
        if d is not None and len(d)>70:
            if t=="JPYTRY": d["c"]=d.c.where(d.c>1,d.c*100)        # kaynak bazi gunler 1 yen, bazi gunler 100 yen kotasyonu veriyor
            seri[(kat,t)]=d
md=yk("MADEN")
for t,k in list(HM.items())[:2]:
    d=nor(md.get(k))
    if d is not None and len(d)>70: seri[("MADEN",t)]=d
tp=pd.concat(yk("TEFAS_p").values()); tp["date"]=pd.to_datetime(tp["date"]); tp=tp[tp.price>0].drop_duplicates(["fund_code","date"],keep="last").sort_values("date")
bozuk=[]
for t,g in tp.groupby("fund_code"):
    d=pd.DataFrame({"c":g.price.values,"v":np.nan,"pay":g.shares_outstanding.values},index=pd.DatetimeIndex(g.date))
    if len(d)<=70: continue
    if d.c.pct_change().abs().max()>0.5: bozuk.append(t); continue
    seri[("TEFAS",t)]=d
print("bozuk fon",len(bozuk),bozuk[:10])
b=pd.concat([d.c.notna().rename(k) for k,d in seri.items() if k[0]=="BIST"],axis=1).sum(axis=1)
tak=b.index[(b.index.weekday<5)&(b>0.5*b.rolling(60,min_periods=1).max())&(b.index>="2024-10-01")&(b.index<="2026-12-22")]
anah=list(seri); N,T=len(anah),len(tak); print("varlik",N,"gun",T,tak[0],tak[-1])
G={k:np.full((T,N),np.nan) for k in ("C","obs","r1","r3","vol","m20","s60","rsi","gun","akis","r6")}
def rsi(c):
    d=c.diff(); g=d.clip(lower=0).rolling(14).mean(); l=(-d.clip(upper=0)).rolling(14).mean(); r=100-100/(1+g/l); r[l==0]=100.0; return r.where(l.notna())
turm=dict(zip(zip(u.Kategori,u.Ticker),u.Tur))
for j,k in enumerate(anah):
    d=seri[k]; c=d.c; kat=k[0]; ix=c.index
    def bak(gun):
        p=np.searchsorted(ix.values,(ix-pd.Timedelta(days=gun)).values,side="right")-1; o=np.where(p>=0,c.values[np.clip(p,0,None)],np.nan); return pd.Series((c.values/o-1)*100,index=ix)
    r1=bak(30) if kat=="TEFAS" else (c/c.shift(21)-1)*100
    w=90 if kat=="KRIPTO" else 63
    x=pd.DataFrame({"C":c,"r1":r1,"r3":bak(90),"vol":c.pct_change().rolling(w,min_periods=30).std()*252**.5*100,"m20":c/c.rolling(20).mean(),"s60":(c<c.rolling(60).mean()).astype(float).where(c.rolling(60).mean().notna()),"rsi":rsi(c)})
    if kat=="KRIPTO": gun=pd.Series((ix-ix[0]).days+(9999 if ix[0]<=pd.Timestamp("2023-10-05") else 0),index=ix)
    elif kat=="TEFAS": gun=pd.Series((ix-ix[0]).days+(9999 if ix[0]<=pd.Timestamp("2023-12-10") else 0),index=ix)
    else: gun=pd.Series(np.arange(1,len(ix)+1)+(9999 if ix[0]<=pd.Timestamp("2022-08-01") else 0),index=ix)
    x["gun"]=gun
    if "pay" in d: x["akis"]=(d.pay/d.pay.shift(20)-1)*100
    x["poz"]=np.arange(len(ix))
    y=x.reindex(tak,method="ffill",tolerance=pd.Timedelta(days=9))
    for a in ("C","r1","r3","vol","m20","s60","rsi","gun"): G[a][:,j]=y[a].values
    if "akis" in y: G["akis"][:,j]=y["akis"].values
    G["obs"][:,j]=tak.isin(ix)
kat=np.array([k[0] for k in anah]); tic=np.array([k[1] for k in anah]); tur=np.array([str(turm.get(k,"")) if turm.get(k)==turm.get(k) else "" for k in anah],dtype=object)
# veri denetimi: BIST gunluk +-%11'i asan degisim
s=0; liste=[]
for k,d in seri.items():
    if k[0]!="BIST": continue
    r=d.c[d.index>="2024-10-01"].pct_change(); q=r[(r.abs()>0.115)]
    for g,v in q.items(): liste.append((k[1],str(g)[:10],round(v*100,1)))
print("BIST limit disi hareket",len(liste),sorted(liste,key=lambda z:-abs(z[2]))[:25])
print(pd.Series(kat).value_counts().to_dict())
kilit=np.zeros((T,N),bool)                                       # Eylul 2026 fon krizi: islem gormeyi birakan fon (pay sayisi donmus)
for j,k in enumerate(anah):
    if k[0]!="TEFAS": continue
    p=seri[k].pay; dg=(p.diff()!=0); once=dg[(dg.index>="2026-06-01")&(dg.index<"2026-09-01")]
    if len(once)<40 or once.mean()<.8: continue
    don=(~dg).rolling(3).sum()==3; q=don.reindex(tak,method="ffill").fillna(False).values.astype(bool)
    for a in range(T-3):                                         # donma 3 gunde anlasilir; ilk donuk gunden itibaren islem yok
        if q[a+2] and tak[a]>=pd.Timestamp("2026-09-10") and all(~dg.reindex(tak[a:a+3]).fillna(True)): kilit[a,j]=True
        elif a and kilit[a-1,j] and q[a]: kilit[a,j]=True
print("en az 5 gun kapali kalan fon",int((kilit.sum(0)>=5).sum()),[(k[1],int(kilit[:,j].sum()),str(tak[kilit[:,j].argmax()])[:10]) for j,k in enumerate(anah) if kilit[:,j].sum()>=20][:60])
pickle.dump({"kilit":kilit,"G":G,"tak":tak,"kat":kat,"tic":tic,"tur":tur,"limitdisi":liste},open("/tmp/bt/veri.pkl","wb"))
