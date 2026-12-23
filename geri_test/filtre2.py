from filtre import *
t=pd.read_pickle("filtre.pkl"); print("SINAMA (2025-26, kriz dahil)"); print(t.sort_values("E_med",ascending=False)[["E_med","S_med","S_min","S_dus","S>ppf"]].to_string())
print("egitim-sinama sira uyumu (Spearman)",round(t.E_med.rank().corr(t.S_med.rank()),2)); print("sinamada filtresizden iyi olan kural",int((t.S_med>t.S_med["filtresiz"]).sum()),"/ 30")
Q={"2023":("2023-01-01","2023-12-31"),"2024":("2024-01-01","2024-12-31"),"2025":("2025-01-01","2025-12-31"),"26 Oca-Agu":("2026-01-01","2026-08-31"),"kriz":("2026-09-01","2026-12-22"),"4yil":("2023-01-01","2026-12-22")}
S=[("filtresiz",{}),("20/sat/btc",kural(20,"sat","btc")),("100/alma/xu",kural(100,"alma","xu")),("100/sat/xu",kural(100,"sat","xu")),("50/sat/yok",kural(50,"sat","yok")),("faiz/alma/yok",kural("faiz","alma","yok"))]
r=[]
for ad,o in S:
    z={"kural":ad}
    for a,d in Q.items(): q=sim(Yo,*d,**o); z[a]=q["getiri"]; z["d_"+a]=q["dusus"] if a in("kriz","4yil") else None
    # baslangic gunune duyarlilik: krize farkli gunlerde girilen 12 baslangic
    k=[sim(Yo,b,"2026-12-22",**o)["getiri"] for b in pd.bdate_range("2026-05-01","2026-09-01")[::7]]; z["krizegiris_med"]=np.median(k); z["alim4"]=sim(Yo,*Q["4yil"],**o)["alim"]
    for ad2,P in (("E_ilksiz",EG),("S_ilksiz",SI)): z[ad2]=np.median([ilksiz(Yo,d,**o) for d in P])
    r.append(z)
print(pd.DataFrame(r).set_index("kural").dropna(axis=1,how="all").round(1).T.to_string())
b0=ol(SI,{})[3]
for ad,o in S[1:]: b=ol(SI,o)[3]; b1=ol(EG,o)[3]-ol(EG,{})[3]; print(ad,"sinamada filtresizi gectigi pencere %",round((b>b0).mean()*100),"ort fark",round((b-b0).mean(),1),"| egitim ort fark",round(b1.mean(),1))
