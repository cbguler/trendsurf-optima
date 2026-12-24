import pickle,numpy as np,pandas as pd
from kos import *
from bt import DIS
import pickle as pk
TUM=(A[0],len(ix)-1)
# 1) sinyallerin kendi basina gucu: aylik en iyi %20 - evren ortalamasi
def yay(kaynak,ad):
    L=sorted(S); o=[]
    for a,b in zip(L,L[1:]):
        x=S[a][kaynak][ad].dropna()
        if len(x)<100: continue
        R=(1+r.iloc[a+2:b+2]).prod()-1; u=x.sort_values(ascending=False).index[:len(x)//5]; al=x.sort_values().index[:len(x)//5]; o.append((ix[a],R[u].mean()-R[x.index].mean(),R[al].mean()-R[x.index].mean()))
    d=pd.DataFrame(o,columns=["t","u","al"]).set_index("t"); z=[]
    for m in (d.index<"2022-12-01",d.index>="2022-12-01"):
        q=d[m]; z+=[round(q.u.mean()*100,2),round(q.u.mean()/q.u.std()*len(q)**.5,1),round(q.al.mean()*100,2)]
    return z
print("grup: aylik fark% , t, alt %20 | 2019-22 , 2023-26")
for k,ads in ((0,"DKMOY"),(1,["d1","d2","d3","d4","k1","k2","k3","k4","y1","y2","y3"])):
    for ad in ads: print(ad,yay(k,ad))
# 2) secilenin saglamlik denetimi
for gr,ad in (("DK",1),("DMO",3)):
    e,k,v=port(gr,ad,Bn); kt=pd.DataFrame(k).fillna(0).mean().sort_values(ascending=False); en=kt.index[0]
    e2,_,_=port(gr,ad,Bn,haric=(en,)); e3,_,_=port(gr,ad,Bn,mas=.01); et=port(gr,ad,TUM)[0]
    print(gr,ad,"sinama",round((e[-1]-1)*100),"en iyi",en,round(kt.iloc[0]*100),"onsuz",round((e2[-1]-1)*100),"masraf%1",round((e3[-1]-1)*100),"tum donem kat",round(et[-1],1))
    s=pd.Series(et,index=ix[TUM[0]:TUM[1]+1]); y=s.groupby(s.index.year).last(); print("   yil",(y/y.shift(1).fillna(1)-1).mul(100).round(0).to_dict())
    j=max(S); print("   bugunku liste",secim({j:S[j]},gr,1,0)[j][:10])
ew=[1.]
for i in range(TUM[0],TUM[1]+1): k=max(q for q in S if q<i); ew.append(ew[-1]*(1+r.iloc[i][list(S[k][0].index)].mean()))
s=pd.Series(ew[1:],index=ix[TUM[0]:]); y=s.groupby(s.index.year).last(); print("esit agirlik",(y/y.shift(1).fillna(1)-1).mul(100).round(0).to_dict(),round(s.iloc[-1],1))
for ad in("end","usd"): q=h[ad].iloc[TUM[0]-1:]; y=q.groupby(q.index.year).last(); b=y.shift(1); b.iloc[0]=q.iloc[0]; print(ad,(y/b-1).mul(100).round(0).to_dict(),round(q.iloc[-1]/q.iloc[0],1))
m=pk.load(open("/tmp/bt/MADEN.pkl","rb"))["gram-altin"]; print(m.tail(2)); 
