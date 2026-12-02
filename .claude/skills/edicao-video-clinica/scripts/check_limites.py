import numpy as np,json
db=np.load('db.npy'); cuts=[float(x) for x in open('cuts.txt').read().split()]
W=json.load(open('words.json'))
# layer boundaries (enter/exit). Rule: only after the word has finished.
L=[[10.80,12.60,'full','A01'],
   [16.98,21.60,'split','A14'],
   [25.83,28.40,'split','D02'],
   [31.04,33.33,'split','D18'],
   [37.50,41.43,'split','D10'],
   [63.97,67.12,'split','A12'],
   [84.67,88.37,'split','D24'],[88.37,89.53,'split','D37'],
   [89.53,90.95,'full','D34'],
   [100.33,102.23,'split','D16'],[102.23,105.10,'split','D23'],
   [114.80,116.70,'full','D27'],
   [125.10,128.20,'full','D29']]
def quiet(t,a=-0.10,b=0.03): i,j=int(round((t+a)*100)),int(round((t+b)*100)); return db[i:j+1].min()
def refine(t):
    if any(abs(t-c)<0.005 for c in cuts) or t>=128: return t
    i0,i1=int((t-0.15)*100),int((t+0.25)*100); k=i0+int(np.argmin(db[i0:i1])); return round(k/100+0.03,2)
out=[]
for s,e,m,p in L:
    s2,e2=refine(s),refine(e); out.append([s2,e2,m,p])
    for t,lab in [(s2,'IN '),(e2,'OUT')]:
        if t>=128: continue
        q=quiet(t); nc=min(cuts,key=lambda c:abs(c-t)); gap=abs(nc-t)
        bef=[x['w'] for x in W if x['s']<t][-2:]; aft=[x['w'] for x in W if x['s']>=t][:2]
        flag='OK ' if q<50 else 'MIDWORD?'
        if 0.005<gap<0.2: flag+=' LASCA'
        print(f"{lab} {t:7.2f} min={q:5.1f} {flag:12} cut±{gap:.2f}  {' '.join(bef)} | {' '.join(aft)}")
json.dump(out,open('layers.json','w'))
