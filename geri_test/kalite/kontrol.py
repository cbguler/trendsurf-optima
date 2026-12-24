import pickle,re,requests,time
H={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36","Accept-Language":"tr-TR"}
def sayfa(i):
    for n in range(5):
        r=requests.get(f"https://www.kap.org.tr/tr/Bildirim/{i}",headers=H,timeout=90)
        if r.status_code==200: break
        print("HTTP",r.status_code); time.sleep(45)
    s=r.text; return re.sub(r"\s+"," ",re.sub(r"<[^>]*>"," ",s.replace("\\u003c","<").replace("\\u003e",">").replace('\\"','"').replace("\\n"," ")))
B="https://www.isyatirim.com.tr/_layouts/15/Isyatirim.Website/Common/Data.aspx/MaliTablo"
if __name__=="__main__":
    k=pickle.load(open("kap.pkl","rb"))["r"]
    for t,y,p in (("KLMSN",2023,3),("MMCAS",2023,3),("ADESE",2022,3),("EKSUN",2025,1),("VAKKO",2021,2),("KLMSN",2022,3)):
        x=min((x for x in k if t in x["stockCodes"].split(",") and x["year"]==y and x["period"]==p),key=lambda x:x["disclosureIndex"])
        m=sayfa(x["disclosureIndex"])
        for et in ("Hasılat Revenue","Dönem Karının \(Zararının\) Dağılımı.*?Ana Ortaklık Payları Owners of Parent"):
            q=re.search(et+r"\s*((?:-?[\d\.]+\s+){1,6})",m); print(t,y,p*3,et[:14],q and q.group(1))
        a=p*3; v=requests.get(B,headers=H,params={"companyCode":t,"exchange":"TRY","financialGroup":"XI_29","year1":y,"period1":a,"year2":y-1,"period2":a,"year3":y-1,"period3":12,"year4":y-1,"period4":9 if a!=9 else 6},timeout=90).json()["value"]
        print("   IsY",[(z["itemCode"],z["value1"],z["value2"]) for z in v if z["itemCode"] in("3C","3Z")]); time.sleep(3)
