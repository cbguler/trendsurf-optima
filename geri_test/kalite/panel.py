"""Ham veriden panel: getiri, piyasa degeri, hacim, olay (rapor) tablosu."""
import pickle,zlib,re,numpy as np,pandas as pd
TUFE={(2022,3):843.64,(2022,6):977.90,(2022,9):1046.89,(2022,12):1128.45,(2023,3):1269.75,(2023,6):1351.59,(2023,9):1691.04,(2023,12):1859.38,(2024,3):2139.47,(2024,6):2319.29,(2024,9):2526.16,(2024,12):2684.55}
def panel():
    R=pickle.load(open("fiyat.pkl","rb")); K={};PD_={};V={};S={};end=None;usd=None; duz=[]
    for t,v in R.items():
        if len(v)<250: continue
        d=pd.DataFrame(v,columns=["T","K","H","S","PD","HG","END","USD","MN","MX"]); d["T"]=pd.to_datetime(d["T"],format="%d-%m-%Y"); d=d.set_index("T").astype(float).sort_index(); d=d[~d.index.duplicated()]
        d=d[d.K>0]; r=d.K.pct_change()
        for i in np.where((r.abs()>.215).values)[0]:
            ds=d.S.iloc[i]-d.S.iloc[i-1]; y=(d.PD.iloc[i]-max(ds,0))/d.PD.iloc[i-1]-1 if ds>0 else 0.
            if not abs(y)<=.215: y=0.
            duz.append((t,str(d.index[i].date()),round(r.iloc[i],3),round(y,3))); r.iloc[i]=y
        K[t]=(1+r.fillna(0)).cumprod(); PD_[t]=d.PD; V[t]=d.H; 
        e=d.END[d.END>0]; end=e if end is None else end.combine_first(e); q=d.USD[d.USD>0]; usd=q if usd is None else usd.combine_first(q)
    K=pd.DataFrame(K).sort_index(); K=K[K.notna().sum(axis=1)>50]; ix=K.index
    return K,pd.DataFrame(PD_).reindex(ix),pd.DataFrame(V).reindex(ix),end.reindex(ix).ffill(),usd.reindex(ix).ffill(),duz
def sayi(s): return float(s.replace(".","").replace(",",".")) if s else None
KAPET={"3C":"ifrs-full_Revenue|","3D":"ifrs-full_GrossProfit|","3DF":"ifrs-full_ProfitLossFromOperatingActivities|","4C":"ifrs-full_CashFlowsFromUsedInOperatingActivities|","1BL":"ifrs-full_Assets|","2O":"ifrs-full_EquityAttributableToOwnersOfParent|","1AA":"ifrs-full_CashAndCashEquivalents|","3Z":"ifrs-full_ProfitLossAttributableToOwnersOfParent|"}
def kap22():
    y=pickle.load(open("yil22.pkl","rb")); o={}
    for i,(ts,z) in y.items():
        s=zlib.decompress(z).decode().replace("\\r"," "); s=re.sub(r"\s+"," ",s); b=re.search(r"Sunum Para Birimi ([\d\.]*) ?([A-Z]{2,3})",s); c=sayi(b.group(1)) if b and b.group(1) else 1.
        def al(rgx):
            m=re.search(rgx,s); return sayi(m.group(1))*c if m else None
        N=r"\s*(?:\d{1,2}(?:[,\-\.]\d{1,2})* )?(-?\d{1,3}(?:\.\d{3})+|0)(?= )"
        r={"3C":al(r"Hasılat Revenue"+N),"3D":al(r"BRÜT KAR \(ZARAR\) GROSS PROFIT \(LOSS\)"+N),"3DF":al(r"ESAS FAALİYET KARI \(ZARARI\) PROFIT \(LOSS\) FROM OPERATING ACTIVITIES"+N),
           "4C":al(r"İŞLETME FAALİYETLERİNDEN NAKİT AKIŞLARI CASH FLOWS FROM \(USED IN\) OPERATING ACTIVITIES"+N),"1BL":al(r"TOPLAM VARLIKLAR Total assets"+N),
           "2O":al(r"Ana Ortaklığa Ait Özkaynaklar Equity attributable to owners of parent"+N) or al(r"TOPLAM ÖZKAYNAKLAR Total equity"+N) or al(r"ÖZKAYNAKLAR EQUITY"+N),"1AA":al(r"Nakit ve Nakit Benzerleri Cash and cash equivalents"+N),
           "3Z":al(r"Ana Ortaklık Payları Owners of Parent"+N) or al(r"DÖNEM KARI \(ZARARI\) PROFIT \(LOSS\)"+N)}
        kb=al(r"Kısa Vadeli Borçlanmalar Current Borrowings"+N); ko=al(r"Uzun Vadeli Borçlanmaların Kısa Vadeli Kısımları Current Portion of Non-current Borrowings"+N); ub=al(r"Uzun Vadeli Borçlanmalar (?:Long Term|Non-current|Long-term) Borrowings"+N)
        r["B"]=sum(x or 0 for x in (kb,ko,ub)); r["birim"]=b and b.group(0)[-12:]
        for t in ts: o[t]=r
    return o
def yayin():
    k=pickle.load(open("kap.pkl","rb"))["r"]; o={}
    for x in k:
        z=pd.to_datetime(x["publishDate"],format="%d.%m.%Y %H:%M:%S")
        for t in x["stockCodes"].split(","):
            q=(t.strip(),x["year"],{1:3,2:6,3:9,4:12}.get(x["period"])); 
            if q[2] and (q not in o or z<o[q]): o[q]=z
    return o
if __name__=="__main__":
    a=kap22(); print(len(a)); 
    for t in list(a)[:12]: print(t,a[t])
    print({k:sum(v[k] is not None for v in a.values()) for k in ("3C","3D","3DF","4C","1BL","2O","1AA","3Z")})
    y=yayin(); print(len(y)); K,P,V,e,u,d=panel(); print(K.shape,d[:20])
