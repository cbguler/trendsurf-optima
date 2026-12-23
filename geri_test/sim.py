"""Gunluk simulasyon: SAT = onceki kapanis < 0,98 x MA20; satis parasi valor sonunda kullanilir; tam adet; maliyet taraf basina."""
import pickle,sys
import numpy as np,pandas as pd
V=pickle.load(open("/tmp/bt/veri.pkl","rb")); G,tak,kat,tic,tur=(V[k] for k in ("G","tak","kat","tic","tur"))
import os
HA={x:pickle.load(open(f"/tmp/bt/hedef_{x}.pkl","rb")) for x in "ABC" if os.path.exists(f"/tmp/bt/hedef_{x}.pkl")}
C=pd.DataFrame(G["C"]).ffill().values; HAREKET=G["C"]==G["C"]
GUNLUK=np.vstack([np.full((1,C.shape[1]),0.0),C[1:]/C[:-1]-1]); BI=(kat=='BIST')[None,:]; TAVANDA=BI&(GUNLUK>=.095); TABANDA=BI&(GUNLUK<=-.095)   # tavanda kapanan hisse alinamaz, tabanda kapanan satilamaz
FON=kat=='TEFAS'
OBS,M20=(G["obs"]==1)&~V["kilit"],G["m20"]
vl=pd.read_csv("/home/claude/trendsurf-optima/fon_satis_valor.csv").set_index("kod").satis_valor_gun
VAL=np.array([2 if k=="BIST" else int(vl.get(t,2)) if k=="TEFAS" else 0 for k,t in zip(kat,tic)])
MAL=np.array([{"BIST":.002,"KRIPTO":.002,"DOVIZ":.005,"MADEN":.01,"TEFAS":0.0}[k] for k in kat])
def sim(y,bas,bit,kume="B",ser=30000.0,mv=10,valor=True,maliyet=True,park=True,haric=(),sat=.98,tavan=.40,iz=False,limit=True,fongec=False,kota=True,filtre=None,sattir=False):
    F=lambda i,k: C[min(i+1,len(C)-1),k] if (fongec and FON[k]) else C[i,k]
    H=HA[kume]
    g=[i for i in range(1,len(tak)) if pd.Timestamp(bas)<=tak[i]<=pd.Timestamp(bit) and i-1 in H]
    n=ser; bek=[]; poz={}; egri=[]; isl=[]; par=None
    def deg(i): return n+sum(b for _,b in bek)+sum(a*C[i,k] for k,(a,_) in poz.items())+(par[1]*C[i,par[0]] if par else 0)
    for i in g:
        n+=sum(b for t,b in bek if t<=i); bek=[x for x in bek if x[0]>i]; sg=set()
        for k in list(poz):
            kapa=sattir and filtre is not None and kat[k] in filtre and filtre[kat[k]][i-1]
            if OBS[i,k] and not (limit and TABANDA[i,k]) and (kapa or (M20[i-1,k]==M20[i-1,k] and M20[i-1,k]<sat)):
                a,m=poz.pop(k); b=a*F(i,k)*(1-(MAL[k] if maliyet else 0)); sg.add(k); isl.append((i,"SAT",k,a,C[i,k],b-a*m))
                if valor and VAL[k]: bek.append((i+VAL[k],b))
                else: n+=b
        T=deg(i); bos=mv-len(poz)
        if bos>0:
            h=[(k,w) for k,w in H[i-1][y] if k not in poz and k not in sg and k not in haric and OBS[i,k] and not (limit and TAVANDA[i,k]) and not (filtre is not None and kat[k] in filtre and filtre[kat[k]][i-1])]
            if kota and (y[0] in ("trend_risk","kuresel","kategori_guvenceli") or y[1].startswith("kat_")):      # kategori yeri dolu ise ayni kategoriden yeni varlik alinmaz (uygulamadaki yer dagilimi)
                q={}; el={}
                for k,w in H[i-1][y]: q[kat[k]]=q.get(kat[k],0)+1
                for k in poz: el[kat[k]]=el.get(kat[k],0)+1
                h2=[]
                for k,w in h:
                    if el.get(kat[k],0)<q[kat[k]]: h2.append((k,w)); el[kat[k]]=el.get(kat[k],0)+1
                h=h2
            if h and par:                                    # park edilen para (ayni gun nakde doner: T+0 para piyasasi fonu varsayimi)
                n+=par[1]*C[i,par[0]]; par=None
            while bos>0 and h and n>=ser*.01:
                gr,h=h[:bos],h[bos:]; nk=n; tw=sum(w for _,w in gr)
                for k,w in gr:
                    m=F(i,k)*(1+(MAL[k] if maliyet else 0)); pay=min(nk*w/tw,n,tavan*T,1.25*w*T); a=int(pay/m)
                    if a>0 and a*m>=ser*.01: n-=a*m; poz[k]=(a,m); bos-=1; isl.append((i,"AL",k,a,C[i,k],0))
        if park and not par and n>=ser*.01 and H[i-1]["ppf"] is not None:
            k=H[i-1]["ppf"]; a=int(n/C[i,k]); n-=a*C[i,k]; par=(k,a)
        egri.append(deg(i))
    e=pd.Series(egri,index=tak[g]); z=e.cummax()
    kat_kz={}
    for x in isl:
        if x[1]=="SAT": kat_kz[x[2]]=kat_kz.get(x[2],0)+x[5]
    for k,(a,m) in poz.items(): kat_kz[k]=kat_kz.get(k,0)+a*(C[g[-1],k]-m)
    kl=sum(a*C[g[-1],k] for k,(a,m) in poz.items() if V["kilit"][g[-1],k] or not HAREKET[g[-1],k])/e.iloc[-1]*100
    r={"kilitli":kl,"getiri":(e.iloc[-1]/ser-1)*100,"dusus":((e/z)-1).min()*100,"alim":sum(x[1]=="AL" for x in isl),"kz":kat_kz}
    if iz: r.update(egri=e,isl=isl,poz=poz,n=n,bek=bek)
    return r
