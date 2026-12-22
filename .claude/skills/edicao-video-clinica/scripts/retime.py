# Corrige words.json + dyn.json com ../al/*.json. Antes: copie words.json->words_old.json e dyn.json->dyn_old.json.
# A linha dos ovos (b_egg) e especifica do video da sardinha: adapte ou remova.
import json,os,numpy as np
W=json.load(open('words_old.json')); C=json.load(open('dyn_old.json')); A=[json.load(open(f'../al/{k}.json')) for k in('mms','pt') if os.path.exists(f'../al/{k}.json')]
if len(A)==2:
    d=np.array([a[0]-b[0] for a,b in zip(*A)]); print('mms-pt mediana',np.median(d).round(3),'|dif|>0.1:',[(W[i]['w'],round(A[0][i][0],2),round(A[1][i][0],2),W[i]['s']) for i in np.where(abs(d)>.1)[0]])
on=[min(max(np.mean([a[i][0] for a in A]) if len(A)<2 or abs(A[0][i][0]-A[1][i][0])<=.1 else min((a[i][0] for a in A),key=lambda v:abs(v-w['s'])),w['s']-.35),w['s']+.08) for i,w in enumerate(W)]
LEAD=.06; cuts=[s['f0']/30 for s in C['segments']]
old=np.array([w['s'] for w in W]); new=[]
for w,o in zip(W,on):
    s=max(0,o-LEAD); c=[k for k in cuts if s<k<=o+.02]; s=c[0] if c else s
    if new: s=max(s,new[-1]+.07)
    new.append(round(s,3))
for w,s,o in zip(W,new,on): w['s']=s; w['e']=round(max(w['e'],s+.1),3)
new=np.array(new)
for e in C['events']:
    if 8.3<e['t0']<9.95 and e.get('name')=='b_egg': continue        # contagem dos ovos segue a mao, nao a fala
    i=int(abs(old-e['t0']).argmin())
    if abs(old[i]-e['t0'])<.2:
        t=e['t0']+new[i]-old[i]-(.05 if e['kind']=='icon' else 0); k=max(c for c in cuts if c<=e['t0']+1e-6); e['t0']=round(max(t,k),3)
json.dump(W,open('words.json','w'),ensure_ascii=False); json.dump(C,open('dyn.json','w'),ensure_ascii=False,indent=1)
d=new-np.array(on); print('nova legenda-fala: mediana',np.median(d).round(3),'min/max',d.min().round(3),d.max().round(3)); print('antes: max atraso',(old-np.array(on)).max().round(2)); print('movidas >0.1s',int((old-new>.1).sum()),'de',len(W))
