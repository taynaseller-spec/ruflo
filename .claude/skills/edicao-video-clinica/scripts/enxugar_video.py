import json,os,subprocess,wave,numpy as np
V='../v7/';R=[(0,249),(336,512),(578,1298),(1670,1760),(2454,2783)];D=[.010,0,-.017,0]  # quadros mantidos; ajuste fino do ponto de audio por emenda
for p in('fonts','panel'):
    if not os.path.exists(p):os.symlink(V+p,p)
C=json.load(open(V+'dyn.json'));S=C['segments']
S=[s for s in S if s['f0'] not in(314,358)]+[dict(f0=314,f1=421,z0=1.0,z1=1.09,ease='lin',face=[530,645])]
S.sort(key=lambda s:s['f0'])
for s in S:
    if s['f0']==1671:s['f0']=1670;s['f1']=1760
    if s['f0']==1593:s['f1']=1670
W=json.load(open(V+'words.json'));ns=[];nw=[];o=0
for a,b in R:
    for s in S:
        x,y=max(s['f0'],a),min(s['f1'],b)
        if x<y:
            q=dict(s);u=lambda f:s['z0']+(s['z1']-s['z0'])*(f-s['f0'])/(s['f1']-s['f0'])
            if s['ease']=='lin':q['z0'],q['z1']=u(x),u(y)
            assert not(s.get('split') and x!=s['f0']);q['f0']=x-a+o;q['f1']=y-a+o;ns.append(q)
    for w in W:
        m=(w['s']+w['e'])/2
        if a/30<=m<b/30 and w['w'].strip():
            q=dict(w);q['s']=max(w['s'],a/30)-a/30+o/30;q['e']=min(w['e'],b/30)-a/30+o/30;nw.append(q)
    o+=b-a
C['segments']=ns;C['frames']=o;json.dump(C,open('dyn.json','w'));json.dump(nw,open('words.json','w'),ensure_ascii=False)
print(o,o/30);print(' '.join(w['w'] for w in nw));print([(s['f0'],s['f1'],round(s['z0'],2),round(s['z1'],2),s.get('split','')) for s in ns])
subprocess.run(['ffmpeg','-v','error','-y','-i',V+'au.m4a','-ar','48000','-ac','2','st.wav'],check=True)
f=wave.open('st.wav');A=np.frombuffer(f.readframes(-1),np.int16).reshape(-1,2).astype(float);sr=48000;h=int(.006*sr)
out=np.zeros((round(o/30*sr)+sr,2));p=0
for i,(a,b) in enumerate(R):
    s=a/30+(D[i-1] if i else 0);e=b/30+(D[i] if i<len(D) else 0);s0=round(s*sr);e0=round(e*sr);p=round(((sum(y-x for x,y in R[:i]))/30+(D[i-1] if i else 0))*sr)
    l=h if i else 0;r=h if i<len(D) else 0;c=A[s0-l:e0+r].copy();n=2*h;t=np.sin(np.linspace(0,np.pi/2,n))[:,None]
    if l:c[:n]*=t
    if r:c[-n:]*=t[::-1]
    out[p-l:p-l+len(c)]+=c
out=out[:round(o/30*sr)];g=wave.open('au.wav','wb');g.setnchannels(2);g.setsampwidth(2);g.setframerate(sr);g.writeframes(np.clip(out,-32768,32767).astype(np.int16).tobytes());g.close()
sel='+'.join(f'between(n,{a},{b-1})' for a,b in R)
subprocess.run(['ffmpeg','-v','error','-y','-i',V+'main.mp4','-i','au.wav','-vf',f"select='{sel}',setpts=N/30/TB",'-map','0:v','-map','1:a','-r','30','-c:v','libx264','-preset','fast','-crf','10','-c:a','aac','-b:a','192k','main.mp4'],check=True)
