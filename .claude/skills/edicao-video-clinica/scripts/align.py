# Alinhamento forcado (CTC) da legenda. Rode dentro do workdir: python3 -I align.py pt|mms
# precisa de ../al/<pt|mms>/{model.onnx,vocab.json} (links na SKILL 4h), words.json e main.wav (16 kHz mono); grava ../al/<nome>.json
# NUM = numeros da legenda por extenso: ajuste a cada video.
import sys,json,re,unicodedata,numpy as np,onnxruntime as ort
from scipy.io import wavfile
d=sys.argv[1]; V=json.load(open(f'../al/{d}/vocab.json')); V=V if '<pad>' in V or '<blank>' in V or '[PAD]' in V else next(iter(V.values()))
bl=next(V[k] for k in('<blank>','<pad>','[PAD]') if k in V)
NUM={'150g':'cento e cinquenta gramas','34g':'trinta e quatro gramas','1':'um','2':'duas','3':'três','427mg':'quatrocentos e vinte e sete miligramas','240':'duzentos e quarenta','76%':'setenta e seis por cento','D':'dê'}
W=json.load(open('words.json')); a=wavfile.read('main.wav')[1].astype(np.float32)/32768
o=ort.SessionOptions(); o.intra_op_num_threads=4; S=ort.InferenceSession(f'../al/{d}/model.onnx',o); inp=S.get_inputs()
L=[]; 
# janelas de 14s com 2s de contexto de cada lado
T=len(a)/16000; hop=320; tot=int(len(a)//hop); P=None; s=0
while s<T:
    b0=max(0,s-2); b1=min(T,s+12); x=a[int(b0*16000):int(b1*16000)]; x=(x-x.mean())/(x.std()+1e-7)
    f={inp[0].name:x[None]}
    if len(inp)>1: f[inp[1].name]=np.ones((1,len(x)),np.int64)
    y=S.run(None,f)[0][0].astype(np.float64); y-=y.max(1,keepdims=True); y-=np.log(np.exp(y).sum(1,keepdims=True))
    if P is None: P=np.full((tot+5,y.shape[1]),-20.)
    i0=round(b0*50); k0=round((s-b0)*50); k1=min(len(y),round((min(s+10,T)-b0)*50)); P[i0+k0:i0+k1]=y[k0:k1]; s+=10
P=P[:tot-1]
tok=[];own=[]
for i,w in enumerate(W):
    t=NUM.get(w['w'],w['w']).lower()
    if d=='mms': t=''.join(c for c in unicodedata.normalize('NFD',t) if not unicodedata.combining(c))
    for c in t:
        if c==' ': c='|'
        if c in V: tok.append(V[c]); own.append(i)
    if '|' in V: tok.append(V['|']); own.append(-1)
st=[bl]
for t in tok: st+=[t,bl]
st=np.array(st); n=len(st); F=len(P); D=np.full(n,-1e18); D[0]=P[0,st[0]]; D[1]=P[0,st[1]]; B=np.zeros((F,n),np.int8)
skip=np.zeros(n,bool); skip[2:]=(st[2:]!=bl)&(st[2:]!=st[:-2])
for f in range(1,F):
    c=np.stack([D,np.r_[-1e18,D[:-1]],np.where(skip,np.r_[-1e18,-1e18,D[:-2]],-1e18)]); k=c.argmax(0); D=c[k,np.arange(n)]+P[f,st]; B[f]=k
j=n-1 if D[-1]>D[-2] else n-2; path=[j]
for f in range(F-1,0,-1): j-=int(B[f,j]); path.append(j)
path=path[::-1]; r={}
for f,j in enumerate(path):
    if j%2 and own[j//2]>=0: r.setdefault(own[j//2],[f*.02,0]); r[own[j//2]][1]=f*.02+.02
json.dump([r[i] for i in range(len(W))],open(f'../al/{d}.json','w')); print(d,'logp medio',D.max()/F)
