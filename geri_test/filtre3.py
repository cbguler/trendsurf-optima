from filtre import *
b0,b1=ol(EG,{})[3],ol(SI,{})[3]
for k in (60,70,80,90,100,110,120,140,160):
    o=kural(k,"alma","xu"); a,b=ol(EG,o),ol(SI,o); print(k,"egitim",round(a[0],1),round(a[1],1),"| sinama",round(b[0],1),round(b[1],1),"| ort fark",round((a[3]-b0).mean(),1),round((b[3]-b1).mean(),1),"| 2024",round(sim(Yo,"2024-01-01","2024-12-31",**o)["getiri"],1),"kriz",round(sim(Yo,"2026-09-01","2026-12-22",**o)["getiri"],1),"4yil",round(sim(Yo,"2023-01-01","2026-12-22",**o)["getiri"],0))
z=zayif(x,100); i=np.searchsorted(tak,pd.Timestamp("2026-08-15")); print("ilk zayif gun (Agustos 2026 sonrasi)",[str(tak[j].date()) for j in range(i,len(tak)) if z[j]][:1],"bugun zayif mi",bool(z[-1]))
