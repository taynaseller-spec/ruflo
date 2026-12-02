"""Dry-cut edit: layers enter/exit only after the word ends (boundaries checked on the waveform).
split = photo panel on top (soft-faded bottom edge) + presenter below with a gentle push-in anchored on her face (no slide)."""
import json,subprocess,os,statistics as st
FPS=30;BH=960;END=128.2;TOPHEAD=840
fr=lambda t: round(t*FPS)
L=[[10.80,12.60,'full','A01'],[16.98,21.60,'split','A14'],[25.83,28.40,'split','D02'],[31.10,33.33,'split','D18'],
   [37.50,41.43,'split','D10'],[63.97,67.10,'split','A12'],[84.67,88.37,'split','D24'],[88.37,89.53,'split','D37'],
   [89.53,90.95,'full','D34'],[100.33,102.23,'split','D16'],[102.23,105.17,'split','D23'],[114.80,116.67,'full','D27'],
   [125.12,END,'full','D29']]
plan=[];t=0
for s,e,m,p in L:
    if s>t+1e-6: plan.append([t,s,'talk',None])
    plan.append([s,e,m,p]); t=e
if t<END: plan.append([t,END,'talk',None])
mf=list(json.load(open('mainfaces.json')).values())[0]; K=1080/mf['W']
def face(a,b):
    f=[x for x in mf['faces'] if a<=x[0]<=b and x[1] is not None and x[3]>100]
    return (st.median(x[1] for x in f)*K, st.median(x[2] for x in f)*K, st.median(x[3] for x in f)*K)
enc=['-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-r','30','-an']
os.makedirs('seg3',exist_ok=True); os.makedirs('pan3',exist_ok=True)
# reuse prep.py motion settings for panels: render each layer's photo to exact duration (+0.2)
import importlib.util
lst=[]
for i,(s,e,m,p) in enumerate(plan):
    n=fr(e)-fr(s); ss=fr(s)/FPS; D=n/FPS; out=f'seg3/{i:02d}.mp4'; lst.append(out)
    if m=='talk':
        cmd=['ffmpeg','-v','error','-y','-ss',f'{ss:.3f}','-i','main.mov','-frames:v',str(n),'-vf','scale=1080:1920,setsar=1,fps=30']+enc+[out]
    else:
        pan=f'pan3/{i:02d}_{p}.mp4'
        subprocess.run(['python3','-I','panel.py',p,m,f'{D+0.2:.3f}',str(i),pan],check=True)
        if m=='full':
            cmd=['ffmpeg','-v','error','-y','-i',pan,'-frames:v',str(n)]+enc+[out]
        else:
            fx,fy,fh=face(s,e); z0,z1=1.08,1.14
            top=fy-0.95*fh; shift=round(TOPHEAD-(fy-(fy-top)*z0))
            ax,ay=fx/1080,fy/1920
            z=f"{z0}+{z1-z0}*on/{n}"
            fc=(f"[0:v]scale=1080:1920,setsar=1,fps=30,setpts=PTS-STARTPTS,split[p][pb];"
                f"[pb]scale=270:480,gblur=sigma=10,scale=1080:1920,eq=brightness=-0.06[bg];"
                f"[p]scale=2160:3840,zoompan=z='{z}':x='{ax:.4f}*iw-{ax:.4f}*iw/zoom':y='{ay:.4f}*ih-{ay:.4f}*ih/zoom':d=1:s=1080x1920:fps=30,setsar=1[pz];"
                f"[bg][pz]overlay=0:{shift}[base];[1:v]setpts=PTS-STARTPTS,format=rgba[pk];[2:v]format=gray[mk];[pk][mk]alphamerge[top];"
                f"[base][top]overlay=0:0,format=yuv420p[v]")
            cmd=['ffmpeg','-v','error','-y','-ss',f'{ss:.3f}','-i','main.mov','-i',pan,'-loop','1','-i','mask2.png','-filter_complex',fc,'-map','[v]','-frames:v',str(n)]+enc+[out]
            print('  face',round(fx),round(fy),round(fh),'shift',shift)
    subprocess.run(cmd,check=True); print(out,m,p,s,e,flush=True)
open('list3.txt','w').write(''.join(f"file '{x}'\n" for x in lst))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list3.txt','-c','copy','video3.mp4'],check=True)
P=json.load(open('project.json')); P['plan']=[[s,e,m,p,0] for s,e,m,p in plan]; json.dump(P,open('project.json','w'),indent=1)
