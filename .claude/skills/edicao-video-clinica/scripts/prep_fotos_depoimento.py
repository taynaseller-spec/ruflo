import json,subprocess,os
FPS=30;BH=960;CLEAN=660
# start,end,mode,photo,fx,fy
PLAN=[[0,10.8,'talk'],
[10.8,12.6,'full','A01',.5,.5],
[12.6,14.83,'talk'],
[14.83,18.0,'split','A05',.5,.40],
[18.0,21.6,'split','A14',.5,.42],
[21.6,23.83,'talk'],
[23.83,25.83,'split','D02',.55,.5],
[25.83,28.4,'split','D10',.55,.45],
[28.4,37.5,'talk'],
[37.5,41.43,'split','D18',.5,.42],
[41.43,56.03,'talk'],
[56.03,57.73,'full','D22',.5,.5],
[57.73,63.97,'talk'],
[63.97,68.53,'split','A12',.5,.40],
[68.53,75.93,'talk'],
[75.93,80.93,'split','A13',.5,.42],
[80.93,84.67,'talk'],
[84.67,88.37,'split','D24',.5,.42],
[88.37,89.53,'split','D37',.5,.42],
[89.53,91.6,'full','D34',.5,.5],
[91.6,100.33,'talk'],
[100.33,102.23,'split','D16',.5,.42],
[102.23,105.17,'split','D23',.5,.42],
[105.17,114.8,'talk'],
[114.8,116.9,'full','D27',.5,.5],
[116.9,122.13,'talk'],
[122.13,124.4,'full','D29',.5,.5],
[124.4,128.2,'talk']]
os.makedirs('pan',exist_ok=True); faces={}; plan=[]
enc=['-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-r','30','-an']
for i,it in enumerate(PLAN):
    if it[2]=='talk': plan.append([it[0],it[1],'talk',None,0]); continue
    s0,e0,mode,ph,fx,fy=it; D=e0-s0+1.0; n=round(D*FPS); src=f'br/{ph}.jpg'; out=f'pan/{i:02d}_{ph}.mp4'
    w,h=map(int,subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height','-of','csv=p=0',src],capture_output=True,text=True).stdout.split(','))
    TW,TH=(1080,BH) if mode=='split' else (1080,1920)
    s=max(TW/w,TH/h); Ws,Hs=round(w*s),round(h*s)
    cy_t=CLEAN*0.5 if mode=='split' else TH/2
    x0=min(max(fx*Ws-TW/2,0),Ws-TW); y0=min(max(fy*Hs-cy_t,0),Hs-TH)
    K=2; dirn=1 if i%2 else -1
    if mode=='split':
        ax=(fx*Ws-x0)/TW; ay=(fy*Hs-y0)/TH
    else:
        ax=0.5; ay=0.42
    u=f"(on/{n})"; ez=f"(1-pow(1-{u},2))"
    z=f"1.02+0.12*{ez}" if (mode=='split' or i%4==1) else f"1.14-0.12*{ez}"
    pan=f"+{dirn}*0.035*iw*({ez}-0.5)/zoom"
    vf=(f"scale={Ws*K}:{Hs*K}:flags=lanczos,crop={TW*K}:{TH*K}:{int(x0*K)}:{int(y0*K)},"
        f"zoompan=z='{z}':x='{ax:.4f}*iw-{ax:.4f}*iw/zoom{pan}':y='{ay:.4f}*ih-{ay:.4f}*ih/zoom':d={n}:s={TW}x{TH}:fps=30,setsar=1")
    cmd=['ffmpeg','-v','error','-y','-i',src,'-vf',vf,'-frames:v',str(n)]+enc+[out]
    subprocess.run(cmd,check=True); print(out,mode,round(e0-s0,2),flush=True)
    faces[out]={'W':TW,'H':TH,'fps':30,'faces':[]}
    plan.append([s0,e0,mode,out,0])
json.dump(faces,open('faces.json','w'))
json.dump({'end':128.2,'presenter_shift':350,'captions':False,'sfx':False,'plan':plan},open('project.json','w'),indent=1)
