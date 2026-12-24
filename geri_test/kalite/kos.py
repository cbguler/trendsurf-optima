import pickle,numpy as np,pandas as pd,itertools
from multiprocessing import Pool
from bt import sim,secim
h=pickle.load(open("hazir.pkl","rb")); r=h["r"]; S=h["S"]; ix=r.index
def d(x): return ix.searchsorted(pd.Timestamp(x))
A=(d("2019-04-01"),d("2022-12-31")-1); Bn=(d("2023-01-01"),len(ix)-1)
def port(gr,adim,donem,N=10,mas=.002,haric=()):
    e=[];kk=[];dv=0
    for kay in range(adim):
        s=secim(S,gr,adim,kay); s={k:v for k,v in s.items() if k>=donem[0]-1}; s[donem[0]-1]=secim(S,gr,1,0)[donem[0]-1]
        a,k,x=sim(r,s,donem[0],donem[1],N,mas,haric); e.append(a); kk.append(k); dv+=x/adim
    return np.mean(e,axis=0),kk,dv
def dd(e): return (e/np.maximum.accumulate(e)-1).min()
def is_(a): 
    gr,ad=a; x,_,_=port(gr,ad,A); y,_,v=port(gr,ad,Bn); x3,_,_=port(gr,ad,A,30); y3,_,_=port(gr,ad,Bn,30); return ("".join(gr),ad,x[-1]-1,dd(x),y[-1]-1,dd(y),v,x3[-1]-1,y3[-1]-1)
if __name__=="__main__":
    G=[c for n in range(1,6) for c in itertools.combinations("DKMOY",n)]
    with Pool(2) as p: R=p.map(is_,[(g,a) for g in G for a in(1,3,6)],chunksize=4)
    T=pd.DataFrame(R,columns=["grup","ay","secim","s_dd","sinama","t_dd","devir","secim30","sinama30"]); T.to_pickle("sonuc.pkl"); pd.set_option("display.width",200)
    T=T.sort_values("secim",ascending=False); print((T.set_index(["grup","ay"])*100).round(0).head(15)); print("sira korelasyonu 10h",round(T.secim.corr(T.sinama,method="spearman"),2),"30h",round(T.secim30.corr(T.sinama30,method="spearman"),2))
    print("sinama medyan",T.sinama.median(),"min/maks",T.sinama.min(),T.sinama.max()); print((T.sort_values("sinama",ascending=False).set_index(["grup","ay"])*100).round(0).head(8))
    from collections import OrderedDict
    for ad,(a,b) in (("secim",A),("sinama",Bn)):
        ew=[]; 
        x,_,_=None,None,None
        s={k:list(S[k][0].index) for k in S if k>=a-1}; 
        e,_,_=sim(r,s,a,b,10**6 if 0 else 700,.0); 
        # esit agirlik: tum evren, aylik
        m=1.; 
        for i in range(a,b+1):
            k=max(q for q in S if q<i); m*=1+r.iloc[i][list(S[k][0].index)].mean()
        print(ad,"tum evren esit agirlik (gunluk)",round((m-1)*100),"BIST100",round((h["end"].iloc[b]/h["end"].iloc[a-1]-1)*100),"dolar",round((h["usd"].iloc[b]/h["usd"].iloc[a-1]-1)*100), ix[a].date(),ix[b].date())
