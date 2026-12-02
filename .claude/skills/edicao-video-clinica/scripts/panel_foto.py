import sys,subprocess
ph,mode,D,i,out=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
FOC={'A01':(.5,.5),'A14':(.5,.42),'D02':(.55,.5),'D18':(.5,.42),'D10':(.55,.45),'A12':(.5,.40),'D24':(.5,.42),'D37':(.5,.42),
     'D34':(.5,.5),'D16':(.5,.42),'D23':(.5,.42),'D27':(.5,.5),'D29':(.5,.5)}
fx,fy=FOC[ph]; BH=960;CLEAN=660;FPS=30;n=round(D*FPS);src=f'br/{ph}.jpg'
w,h=map(int,subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height','-of','csv=p=0',src],capture_output=True,text=True).stdout.split(','))
TW,TH=(1080,BH) if mode=='split' else (1080,1920)
s=max(TW/w,TH/h); Ws,Hs=round(w*s),round(h*s)
cy=CLEAN*0.5 if mode=='split' else TH/2
x0=min(max(fx*Ws-TW/2,0),Ws-TW); y0=min(max(fy*Hs-cy,0),Hs-TH)
K=2; dirn=1 if i%2 else -1
ax,ay=((fx*Ws-x0)/TW,(fy*Hs-y0)/TH) if mode=='split' else (0.5,0.42)
ez=f"(1-pow(1-on/{n},2))"
z=f"1.02+0.12*{ez}" if (mode=='split' or i%4==1) else f"1.14-0.12*{ez}"
pan=f"+{dirn}*0.035*iw*({ez}-0.5)/zoom"
vf=(f"scale={Ws*K}:{Hs*K}:flags=lanczos,crop={TW*K}:{TH*K}:{int(x0*K)}:{int(y0*K)},"
    f"zoompan=z='{z}':x='{ax:.4f}*iw-{ax:.4f}*iw/zoom{pan}':y='{ay:.4f}*ih-{ay:.4f}*ih/zoom':d={n}:s={TW}x{TH}:fps=30,setsar=1")
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vf',vf,'-frames:v',str(n),'-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-an',out],check=True)
