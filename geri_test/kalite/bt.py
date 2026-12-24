import pickle,numpy as np,pandas as pd,itertools,sys
from collections import Counter,defaultdict
from panel import *
DIS={"ISATR","ISBTR","ISKUR"}
def bilanco():
    M=pickle.load(open("mali.pkl","rb")); K22=kap22(); C=dict(TUFE); 
    E={(y,p):C[(y+1,p)]/C[(y,p)] for y in(2023,) for p in(3,6,9,12)}
    def oran(z): 
        a=z.get("2OCF") or z.get("2OV"); b=z.get("3Z"); return b/a if a and b else None
    # 2024 ve 2025 icin katsayiyi sirketlerin kendi verisinden (en sik deger) bul
    for y in(2024,2025):
        for p in(3,6,9):
            o=[oran(d[(y,p)]) for g,d in M.values() if g=="XI_29" and (y,p) in d]; o=[round(x,3) for x in o if x and 1.2<x<1.6]
            m=Counter(o).most_common(1); E[(y,p)]=m[0][0] if m else np.nan
            if (y+1,p) not in C: C[(y+1,p)]=C[(y,p)]*E[(y,p)]
    E[(2024,12)]=1.30892; C[(2025,12)]=C[(2024,12)]*E[(2024,12)]
    F={}; ist=Counter()
    for t,(g,d) in M.items():
        if g is None: continue
        ks={}
        for q,z in d.items():
            if q[1]<12 and q[0]>=2023:
                k=oran(z); ks[q]=k if k and q in E and abs(k/E[q]-1)<.03 else 1.
        ends=g=="XI_29" and any(k>1.2 for k in ks.values()); ist["endeksli" if ends else "degil"]+=1
        for q,z in d.items():
            v={k:z.get(k) for k in("3C","3D","3DF","4C","1BL","2O","1AA","3Z")}; v["B"]=(z.get("2AA") or 0)+(z.get("2BA") or 0) if g=="XI_29" else None
            if g!="XI_29": v["1BL"]=z.get("1Z"); v["3C"]=v["3D"]=v["3DF"]=v["4C"]=None
            if q==(2022,12):
                if t not in K22: continue
                w=K22[t]; v={k:w.get(k) for k in v}
                if g!="XI_29": v["3D"]=v["3DF"]=v["4C"]=v["B"]=v["3C"]=None
            elif q[1]==12 and q in E and ends: v={k:(x/E[q] if x is not None else None) for k,x in v.items()}
            elif q==(2025,12) and ends and (2026,9) in d: v={k:(x/1.24317 if x is not None else None) for k,x in v.items()}   # Is Yatirim yil icinde gecen yil sonunu bugunku satin alma gucune ceviriyor (BIMAS/MGROS/EKSUN KAP ile dogrulandi)
            elif q[1]<12:
                k=ks.get(q,1.); a=z.get("2OCF") or z.get("2OV")
                for c in("3C","3D","3DF","4C"): v[c]=v[c]/k if v[c] is not None else None
                if a: v["3Z"]=a
            v={k:(np.nan if x is None else x) for k,x in v.items()}; v["ends"]=ends; F[(t,)+q]=v
    print("katsayilar",{k:round(v,4) for k,v in E.items()},ist,flush=True)
    T={}
    for (t,y,p),v in F.items():
        w=dict(v)
        for c in("3C","3D","3DF","4C","3Z"):
            if p==12: x=v[c]
            else:
                a=F.get((t,y-1,12)); b=F.get((t,y-1,p))
                if not a or not b: x=np.nan
                else:
                    i1=(1.24317 if (y,p)==(2026,9) else C[(y,p)]/C[(y-1,12)]) if v["ends"] and y>=2024 else 1; i2=C[(y,p)]/C[(y-1,p)] if v["ends"] and y>=2024 else 1
                    x=v[c]+a[c]*i1-b[c]*i2
            w["T"+c]=x
        b=F.get((t,y-1,p)); mj=lambda q:q["3DF"]/q["3C"] if q and q["3C"]>0 else np.nan
        w["dm"]=np.clip(mj(v)-mj(b),-1,1) if b else np.nan
        T[(t,y,p)]=w
    return T
def hazirla():
    K,P,V,end,usd,duz=panel(); print("panel",K.shape,"duzeltme",len(duz),flush=True); ix=K.index; T=bilanco(); Y=yayin()
    KF=K.ffill(); r=KF.pct_change().fillna(0); piy=r.where(K.notna()).mean(axis=1).fillna(0); PK=(1+piy).cumprod()
    # rapor tablosu
    L=[]
    for (t,y,p),w in T.items():
        if t not in K.columns: continue
        ds=pd.Timestamp(y,p,1)+pd.offsets.MonthEnd(0); z=Y.get((t,y,p)); tah=z is None
        if tah: z=ds+pd.Timedelta(days=100 if p==12 else 70)
        g=z.normalize()+pd.Timedelta(days=1 if z.hour>=18 else 0); i=ix.searchsorted(g); e=np.nan; ei=None
        if not tah and 1<=i<len(ix)-2: e=KF[t].iloc[i+2]/KF[t].iloc[i-1]-PK.iloc[i+2]/PK.iloc[i-1]; ei=i+2
        L.append(dict(t=t,y=y,p=p,yay=z.normalize(),tah=tah,gec=(z.normalize()-ds).days if not tah else np.nan,tepki=e,tepki_i=ei,**w))
    B=pd.DataFrame(L); B["gec"]=B.gec-B.groupby(["y","p"]).gec.transform("median")
    B=B.sort_values(["t","p","y"]); B["alis"]=B.groupby(["t","p"]).gec.transform(lambda s:s.shift(1).expanding(2).median()); B["erken"]=B.alis-B.gec
    print("rapor",len(B),"tarihi tahmini",round(B.tah.mean(),3),flush=True); B=B.sort_values(["yay","y","p"])
    # ay sonu sinyalleri
    ay=pd.Series(ix,index=ix).groupby([ix.year,ix.month]).last(); ay=[d for d in ay if d>=pd.Timestamp("2018-12-01") and ix.get_loc(d)<len(ix)-2]
    liq=(V.div(usd,axis=0)).rolling(60,min_periods=40).median(); say=K.notna().cumsum(); vol=r.where(K.notna()).rolling(120,min_periods=80).std(); son5=K.notna().rolling(5).sum()
    S={}
    for d in ay:
        i=ix.get_loc(d); A=[t for t in K.columns if t not in DIS and say[t].iloc[i]>=250 and liq[t].iloc[i]>=50000 and son5[t].iloc[i]>=3]
        b=B[B.yay<=d].groupby("t").tail(1).set_index("t"); b=b[(d-b.yay).dt.days<=200]; A=[t for t in A if t in b.index]; b=b.loc[A]; pd_=P.loc[d,A].where(lambda s:s>0); pd_=pd_.fillna(P[A].ffill().loc[d])
        oz=b["2O"]; ev=pd_+b.B.fillna(0)-b["1AA"].fillna(0); ev=ev.where(ev>pd_*.1,pd_*.1)
        X=pd.DataFrame({"d1":b.T3Z/pd_,"d2":oz/pd_,"d3":b.T3DF/ev,"d4":b.T4C/pd_,"k1":(b.T3Z/oz).where(oz>0,-1),"k2":b.T3D/b["1BL"],"k3":-(b.B/oz).where(oz>0,99),"k4":(b.T4C-b.T3Z)/b["1BL"],
            "m1":KF.iloc[i-21][A]/KF.iloc[i-min(i,250)][A]-1,"o1":-vol.iloc[i][A],"y1":b.erken,"y2":b.tepki.where(b.tepki_i<=i),"y3":b.dm})
        s=X.rank(pct=True); G=pd.DataFrame({"D":s[["d1","d2","d3","d4"]].mean(axis=1).where(s[["d1","d2","d3","d4"]].notna().sum(axis=1)>=2),"K":s[["k1","k2","k3","k4"]].mean(axis=1).where(s[["k1","k2","k3","k4"]].notna().sum(axis=1)>=1),"M":s.m1,"O":s.o1,"Y":s[["y1","y2","y3"]].mean(axis=1).where(s[["y1","y2","y3"]].notna().sum(axis=1)>=2)}).rank(pct=True)
        S[i]=(G,s)
    pickle.dump(dict(r=r,KF=KF,S=S,end=end,usd=usd,B=B,V=V),open("hazir.pkl","wb")); print("evren buyuklugu",[(str(ix[i].date()),len(S[i][0])) for i in list(S)[::12]],flush=True)
def sim(r,sec,i0,i1,N=10,mas=.002,haric=()):
    """sec: {sinyal_gunu_i: sirali hisse listesi}; islem i+1 gunun kapanisinda. Deger egrisi ve hisse katkilari doner."""
    R=r.values; kol={t:k for k,t in enumerate(r.columns)}; nak=1.; poz={}; kalan=set(); eg=np.empty(i1-i0+1); kat=defaultdict(float); dev=0; isl=[k for k in sec if i0<=k+1<=i1]; isl={k+1:k for k in isl}
    onceki=[k for k in sec if k+1<i0]; ilk=max(onceki) if onceki else None
    if i0 not in isl and ilk is not None: isl[i0]=ilk
    for i in range(i0,i1+1):
        for k in poz: g=poz[k]*R[i,k]; poz[k]+=g; kat[k]+=g
        for k in list(kalan):
            if k in poz and R[i,k]>-.095: nak+=poz.pop(k)*(1-mas); kalan.discard(k)
        if i in isl:
            top=nak+sum(poz.values()); H=[]
            for t in sec[isl[i]]:
                if t in haric: continue
                k=kol[t]
                if k in poz or R[i,k]<.095: H.append(k)
                if len(H)==N: break
            kalan=set(); hedef=top/max(N,1)
            for k in list(poz):
                if k not in H:
                    if R[i,k]<=-.095: kalan.add(k); continue
                    x=poz.pop(k); nak+=x*(1-mas); dev+=x/top
            for k in H:
                if k in poz and poz[k]>hedef: x=poz[k]-hedef; poz[k]=hedef; nak+=x*(1-mas); dev+=x/top
            ist={k:hedef-poz.get(k,0) for k in H}; ist={k:x for k,x in ist.items() if x>0}; tt=sum(ist.values()); f=min(1,nak/(tt*(1+mas))) if tt>0 else 0
            for k,x in ist.items(): poz[k]=poz.get(k,0)+x*f; nak-=x*f*(1+mas)
        eg[i-i0]=nak+sum(poz.values())
    return eg,{r.columns[k]:v for k,v in kat.items()},dev
def secim(S,gr,adim,kay):
    o={}
    for n,i in enumerate(sorted(S)):
        if n%adim!=kay: continue
        G=S[i][0][list(gr)]; p=G.mean(axis=1).where(G.notna().all(axis=1)).dropna(); o[i]=list(p.sort_values(ascending=False,kind="stable").index)
    return o
if __name__=="__main__": hazirla()
