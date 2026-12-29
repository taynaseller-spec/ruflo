import json,subprocess,urllib.parse,cv2,numpy as np,re
from concurrent.futures import ThreadPoolExecutor as T
Q={'lipikar':('lipikar baume ap+m',r'lipikar.*(ap|baume)'),'cerave':('cerave locao hidratante intensiva',r'cerave.*intensiv'),'vichy':('vichy liftactiv retinol specialist',r'liftactiv.*retinol|retinol.*liftactiv'),'creamy':('creamy retinal',r'retinal'),'skinc':('skinceuticals c e ferulic',r'c ?e ferulic'),'princ':('principia vc-10',r'(vc-?10|vitamina c 10|principia.*(vitamina c|vc))'),'cica':('cicaplast baume b5',r'cicaplast.*b5'),'derm':('dermovance calm',r'dermovance.*calm')}
H=['www.epocacosmeticos.com.br','www.paguemenos.com.br','www.drogariasp.com.br','www.drogariaspacheco.com.br','www.farmaciaindiana.com.br','www.belezanaweb.com.br','www.sephora.com.br','www.creamy.com.br','www.principiaskin.com','www.dermaclub.com.br','www.drogaraia.com.br','www.araujo.com.br']
def f(a):
    k,h=a;q,r=Q[k];o=[]
    x=subprocess.run(['curl','-sL','--compressed','-m','15','-A','Mozilla/5.0',f'https://{h}/api/catalog_system/pub/products/search?ft={urllib.parse.quote(q)}&_from=0&_to=14'],capture_output=True).stdout
    try:d=json.loads(x)
    except Exception:return o
    for p in d:
        try:
            if re.search(r,p['productName'].lower()) and not re.search('kit',p['productName'].lower()):
                for im in p['items'][0]['images'][:3]:o.append((k,h.split('.')[1],p['productName'],p['items'][0]['sellers'][0]['commertialOffer']['Price'],re.sub(r'(/ids/\d+)[^/]*',r'\1',im['imageUrl'].split('?')[0])))
        except Exception:pass
    return o
with T(12) as t:R=[x for o in t.map(f,[(k,h) for k in Q for h in H]) for x in o]
S=[];c={}
for x in R:
    if x[4] in {y[4] for y in S} or c.get(x[0],0)>=16:continue
    c[x[0]]=c.get(x[0],0)+1;S.append(x)
def g(a):
    i,x=a;subprocess.run(['curl','-sL','-m','25','-A','Mozilla/5.0','-o',f'dl/{i}',x[4].replace(' ','%20')])
with T(12) as t:list(t.map(g,enumerate(S)))
json.dump(S,open('pr.json','w'),ensure_ascii=False);rows=[]
for k in Q:
    l=[]
    for i,x in enumerate(S):
        if x[0]!=k:continue
        b=np.full((210,160,3),200,np.uint8);m=cv2.imread(f'dl/{i}')
        if m is not None:
            H0=m.shape[:2];s=158/max(H0);m=cv2.resize(m,None,fx=s,fy=s,interpolation=3);b[:m.shape[0],:m.shape[1]]=m;cv2.putText(b,f'{i} {H0[1]}x{H0[0]}',(2,185),0,.45,(0,0,200),1);cv2.putText(b,x[1][:14],(2,203),0,.4,(90,0,0),1)
        l.append(b)
    l+=[np.full((210,160,3),255,np.uint8)]*(16-len(l));rows.append(np.hstack(l));print(k,[(i,x[2][:60],x[3]) for i,x in enumerate(S) if x[0]==k][:8])
cv2.imwrite('pr.png',np.vstack(rows))
