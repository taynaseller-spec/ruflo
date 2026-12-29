import json,subprocess,urllib.parse,re
from concurrent.futures import ThreadPoolExecutor as T
Q={'lrp':['anthelios fps 50','anthelios fps50','lipikar baume','cicaplast baume'],'cer':['cerave creme hidratante','cerave locao hidratante','cerave gel de limpeza','cerave locao limpeza hidratante'],'cet':['cetaphil locao de limpeza','cetaphil creme hidratante','cetaphil gel de limpeza','cetaphil locao hidratante'],'neu':['neutrogena serum','neutrogena hydro boost','neutrogena ultra gentle','neutrogena hydro boost serum'],'euc':['eucerin locao','eucerin gel de limpeza','eucerin serum','eucerin labial','eucerin creme','eucerin urea','eucerin aquaphor']}
H=['www.epocacosmeticos.com.br','www.paguemenos.com.br','www.farmaciaindiana.com.br','www.drogariaspacheco.com.br']
def f(a):
    k,q,h=a;o=[];x=subprocess.run(['curl','-sL','--compressed','-m','15','-A','Mozilla/5.0',f'https://{h}/api/catalog_system/pub/products/search?ft={urllib.parse.quote(q)}&_from=0&_to=30'],capture_output=True).stdout
    try:d=json.loads(x)
    except Exception:return o
    for p in d:
        n=p['productName'];b=p.get('brand','')
        if re.search('kit|refil|2 un|pack',n.lower()):continue
        im=p['items'][0]['images']
        if im:o.append((k,n[:95],h.split('.')[1][:9],im[0]['imageUrl'].split('?')[0]))
    return o
with T(12) as t:R=[x for o in t.map(f,[(k,q,h) for k in Q for q in Q[k] for h in H]) for x in o]
s=set();D=[]
B=dict(lrp='anthelios|lipikar|cicaplast',cer='cerave',cet='cetaphil',neu='neutrogena',euc='eucerin|aquaphor')
for x in R:
    if x[1].lower() in s or not re.search(B[x[0]],x[1].lower()):continue
    s.add(x[1].lower());D.append(x)
D.sort();json.dump(D,open('pr.json','w'))
for i,x in enumerate(D):print(i,x[0],x[2],x[1])
