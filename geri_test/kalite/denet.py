import pickle,pandas as pd,numpy as np
h=pickle.load(open("hazir.pkl","rb")); B=h["B"]; r=h["r"]
print("yayindan once kullanilan rapor:",(B.gec.isna()).sum(),"| gecikme medyan alt uc",(B.yay-pd.to_datetime(dict(year=B.y,month=B.p,day=1))-pd.offsets.Day(30)).dt.days.describe()[["min","50%","max"]].tolist())
for t,y,p in (("KLMSN",2023,9),("EKSUN",2025,3),("MMCAS",2023,9),("GOKNR",2023,12),("VERTU",2022,12),("IZINV",2024,12),("GARAN",2023,9)):
    q=B[(B.t==t)&(B.y==y)&(B.p==p)]; 
    if len(q): q=q.iloc[0]; print(t,y,p,"ozk",q["2O"],"net",q["3Z"],"satis",q["3C"],"TTMnet",round(q.T3Z) if q.T3Z==q.T3Z else None,q.yay.date(),"gec",q.gec)
i=max(h["S"]); G,s=h["S"][i]; print(r.index[i],len(G),G.notna().mean().round(2).to_dict()); print(s.notna().mean().round(2).to_dict())
for k in list(h["S"])[::16]: print(r.index[k].date(),h["S"][k][1].notna().mean().round(2).to_dict())
print("BIST100 yil", h["end"].groupby(h["end"].index.year).last().to_dict())
K=h["KF"]; e=r.where(K.notna()); a=e.mean(axis=1); print("tum hisse gunluk ort. bilesik yil", {y:round(((1+a[a.index.year==y]).prod()-1)*100) for y in range(2018,2027)})
