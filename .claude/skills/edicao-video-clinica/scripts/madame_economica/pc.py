import json,subprocess,urllib.parse,re
from concurrent.futures import ThreadPoolExecutor as T
Q={'Lipikar AP+M 400':(['lipikar baume','lipikar 400ml','lipikar ap'],r'lipikar.*ap ?\+ ?m',r'400'),'CeraVe Int 200':(['cerave intensiva','cerave locao hidratante'],r'intensiv',r'200'),'Vichy Ret 30':(['liftactiv retinol','vichy retinol specialist'],r'retinol',r'30 ?ml'),'Creamy Retinal 30':(['creamy retinal'],r'retinal(?!.*(eye|olhos))',r'30 ?g'),'SkinC CEF 30':(['skinceuticals ferulic'],r'c ?e ferulic',r'30 ?ml'),'Principia VC10 30':(['principia vc-10','principia vc10','principia vitamina c'],r'principia.*vc.?10',r'30 ?ml|vc'),'Cicaplast B5+ 40':(['cicaplast baume','cicaplast 40ml','cicaplast b5'],r'cicaplast.*b5(?!.*(fps|spf))',r'40 ?ml'),'Dermovance Calm 40':(['dermovance calm'],r'dermovance.*calm|calm.*dermovance',r'.')}
H=['www.epocacosmeticos.com.br','www.paguemenos.com.br','www.drogariasp.com.br','www.drogariaspacheco.com.br','www.farmaciaindiana.com.br','www.araujo.com.br','www.dermaclub.com.br','www.extrafarma.com.br']
def f(a):
    k,q,h=a;_,r,z=Q[k];o=[];x=subprocess.run(['curl','-sL','--compressed','-m','15','-A','Mozilla/5.0',f'https://{h}/api/catalog_system/pub/products/search?ft={urllib.parse.quote(q)}&_from=0&_to=30'],capture_output=True).stdout
    try:d=json.loads(x)
    except Exception:return o
    for p in d:
        for it in p.get('items',[]):
            n=p['productName']+' | '+it.get('name','')
            if not re.search(r,n.lower()) or not re.search(z,n.lower()) or re.search('kit|refil|2 un',n.lower()):continue
            for s in it['sellers']:
                c=s['commertialOffer']
                if c.get('AvailableQuantity',0)>0 and c['Price']>0:o.append((k,round(c['Price'],2),round(c['ListPrice'],2),h.split('.')[1][:16],s['sellerName'][:20],n[:95]))
    return o
with T(12) as t:R=sorted({x for o in t.map(f,[(k,q,h) for k in Q for q in Q[k][0] for h in H]) for x in o})
for k in Q:print('##',k);[print('  ',*x[1:]) for x in R if x[0]==k][:0]
