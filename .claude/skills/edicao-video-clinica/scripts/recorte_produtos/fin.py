import cv2,numpy as np,json,subprocess,sys,os,functools
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);W,H,N=1080,1920,2452
ez=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)));out=lambda t:1-(1-min(1,max(0,t)))**3
# trechos: ini,fim,zoom ini,zoom fim,desce(px),ancora y
SEG=[(0,183,1.0,1.16,0,820),(183,642,1,1.04,470,1300),(642,694,1.0,1.13,0,900),(694,791,1.16,1.02,0,820),(791,1002,1,1,0,900),(1002,1124,1.02,1.17,0,850),
(1124,1250,1.0,1.1,70,560),(1250,1404,1.12,1.0,130,560),(1404,1594,1.0,1.12,190,560),(1594,1627,1.12,1.09,70,560),(1627,1781,1.0,1.12,70,560),(1781,1936,1.12,1.0,60,560),(1936,2212,1.0,1.12,90,560),(2212,2323,1.17,1.0,0,820),(2323,2452,1.0,1.17,0,820)]
CLIP=[(791,888),(888,932),(932,962),(962,1003)]
F=lambda s,w:(lambda f:(f.set_variation_by_axes([w]),f)[1])(ImageFont.truetype('fonts/Mont.ttf',s))
@functools.lru_cache(200)
def txt(lines,al='c',sig=16,dk=.62):
    f=[(t,F(s,w)) for t,s,w in lines];ws=[g.getlength(t) for t,g in f];w=int(max(ws))+160;h=int(sum(s*1.16 for _,s,_ in lines))+160
    im=Image.new('L',(w,h));d=ImageDraw.Draw(im);y=80
    for (t,g),l,(_,s,_) in zip(f,ws,lines): d.text(((w-l)/2 if al=='c' else 80,y),t,255,font=g);y+=s*1.16
    a=np.float32(im)/255;b=cv2.GaussianBlur(cv2.dilate(a,np.ones((13,13))),(0,0),sig);return a,np.clip(b*dk,0,1)
def put(im,rgb,al,x,y):   # alpha blend com recorte
    h,w=al.shape;x,y=int(round(x)),int(round(y));a,b=max(0,-x),max(0,-y);c,d=min(w,W-x),min(h,H-y)
    if c<=a or d<=b:return
    R=im[y+b:y+d,x+a:x+c];A=al[b:d,a:c,None];R[:]=R*(1-A)+(rgb[b:d,a:c] if hasattr(rgb,'shape') else rgb)*A
def text(im,lines,cx,cy,al='c',k=1,**kw):
    a,b=txt(lines,al,**kw);h,w=a.shape;x=cx-w/2 if al=='c' else cx-80;y=cy-h/2;put(im,np.float32([18,14,16]),b*k,np.floor(x),np.floor(y)) if 0 else put(im,np.zeros((h,w,3),np.float32)+(16,14,18),b*k,x,y);put(im,np.zeros((h,w,3),np.float32)+255,a*k,x,y)
PR={k:cv2.imread(f'pr2/{k}.png',-1).astype(np.float32) for k in('cobre','vichy','ptiox','ag10','isdin','cerave')}
def prod(im,k,cx,by,hh,i,i0,i1):
    sc=hh/PR[k].shape[0]
    t=out((i-i0)/14)*(1-ez((i-i1)/8))
    if i<i0 or t<=0:return
    p=PR[k];s=sc*(.86+.14*t);h,w=p.shape[:2];M=np.float32([[s,0,60],[0,s,60]]);sz=(int(w*sc)+120,int(h*sc)+120)
    dy=26*(1-t)+4*np.sin((i-i0)/22);M[0,2]+=w*(sc-s)/2;M[1,2]+=h*(sc-s)+dy%1
    q=p.copy();q[...,:3]*=q[...,3:]/255;r=cv2.warpAffine(cv2.GaussianBlur(q,(0,0),.35/sc),M,sz,flags=1);al=r[...,3]/255;c=r[...,:3]/np.maximum(al,1e-3)[...,None]
    sh=cv2.GaussianBlur(al,(0,0),15)*.42*t;X,Y=cx-w*sc/2-60,by-h*sc-60+np.floor(dy);put(im,np.zeros(c.shape,np.float32)+(24,20,24),sh,X,Y+12);put(im,np.clip(c,0,255),al*t,X,Y)
yy=np.arange(H,dtype=np.float32);xx=np.arange(W,dtype=np.float32)
def warp(f,z,D,ay,ax=560):   # desce o quadro esticando so o teto, depois zoom
    Y=ay+(yy-ay)/z;X=ax+(xx-ax)/z;T=D+240.
    S=np.where(Y>T,Y-D,Y*(T-D)/T) if D>0 else Y
    if D>0:  # suaviza a emenda
        S=np.interp(Y,yy,cv2.GaussianBlur(np.where(yy>T,yy-D,yy*(T-D)/T)[:,None].astype(np.float32),(1,0+121),22)[:,0]);S=np.where(Y>T+70,Y-D,S)
    k=f.shape[1]/W;return cv2.remap(f,np.float32(np.repeat(((X+.5)*k-.5)[None],H,0)),np.float32(np.repeat(((S+.5)*k-.5)[:,None],W,1)),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def anat(i):
    j=i-183;p=f'nv/a{j+1:04d}.jpg' if j<174 else f'nv/b{min(272,j-173):04d}.jpg';a=cv2.imread(p).astype(np.float32);z=1.0+.09*ez(j/460);s=W*.86/860*z
    fill=np.median(a[40:260,815:850].reshape(-1,3),0);a=a*(250/fill)
    v=cv2.warpAffine(a,np.float32([[s,0,-(z-1)*300],[0,s,-(z-1)*300]]),(W,H),flags=1,borderValue=(250,250,250))
    fy=np.clip((1290-yy)/190,0,1);fy=(fy*fy*(3-2*fy))[:,None,None];rx=860*s-(z-1)*300;fx=np.clip((rx-4-xx)/46,0,1)[None,:,None];m=fy*fx
    v=v*m+250*(1-m);g=1-.10*(yy/H)[:,None,None];return np.clip(v*np.float32([.885,.925,.965])*g,0,255)
words=json.load(open('words.json'));HIDE=[(13.36,14.18),(38.55,41.62),(43.35,45.05),(49.10,49.85),(54.08,55.05),(61.60,64.50)]
def cap(im,i,y):
    t=i/30+.001
    if any(a<=t<b for a,b in HIDE):return
    for q,w in enumerate(words):
        e=words[q+1]['s'] if q+1<len(words) else w['e']+.5
        if e-w['e']>.55:e=w['e']+.25
        if w['s']<=t<e: text(im,((w['w'].lower().strip('.,;:!?'),48,800),),540,y,sig=13,dk=.6);return
yv=np.clip(1-yy/760,0,1)[:,None,None]
def lab(im,i,i0,i1,k,n,nm,sub,sc,x):
    prod(im,k,x,500,sc,i,i0,i1);t=out((i-i0-5)/12)*(1-ez((i-i1)/8))
    if t>0 and i>i0+5:text(im,((n,40,500),)+tuple((l,66,800) for l in nm)+((sub,38,500),),x+130+18*(1-t),335,'l',t,dk=.5)
def frame(i,f,a=None,fg=None):
    s=next(s for s in SEG if s[0]<=i<s[1]);u=(i-s[0])/(s[1]-s[0]) if s[0]!=642 else max(0,(i-656)/38);z=s[2]+(s[3]-s[2])*(.5*u+.5*ez(u));cy=1400
    if 183<=i<656:
        q=1-ez((i-642)/14);D=470*q;zz=1.04*q+(1-q) if i>=642 else 1+.04*(i-183)/459;ay=900+400*q-D
        A=warp(a,zz,0,ay);F2=warp(fg,zz,0,ay)
        M=np.float32([[1,0,0],[0,1,D]]);A=cv2.warpAffine(A,M,(W,H),flags=1);F2=cv2.warpAffine(F2,M,(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE);A=np.clip((A-14)/232,0,1)[...,None]
        bg=anat(i)
        if q<1: bg=bg*q+cv2.warpAffine(warp(f,zz,0,ay),M,(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE)*(1-q)
        im=bg*(1-A)+F2*A;im=np.clip(im,0,255).astype(np.float32);cy=1400+240*q
        t=out((i-388)/12)*(1-ez((i-458)/9))
        if i>388 and t>0:text(im,(('queda do rosto',84,800),),540,250+20*(1-t),k=t,sig=22,dk=.66)
        cap(im,i,cy);return im
    if 791<=i<1002:
        q=ez((i-791)/11)*(1-ez((i-990)/12));z=1.02;im=warp(f,z,400*q,820).astype(np.float32)
        c=next(j for j,(b,e) in enumerate(CLIP) if b<=i<e);n=i-CLIP[c][0];L=len(os.listdir(f'br/{c}'));p=cv2.imread(f'br/{c}/{min(L,n+1):03d}.jpg').astype(np.float32);h,w=p.shape[:2];v=n/(CLIP[c][1]-CLIP[c][0]);zz=(1+.10*v if c%2==0 else 1.10-.10*v)*W/w
        p=cv2.warpAffine(p,np.float32([[zz,0,540-w/2*zz],[0,zz,480-h/2*zz]]),(W,960),flags=1,borderMode=cv2.BORDER_REPLICATE);m=np.clip((900-np.arange(960))/170,0,1);m=(m*m*(3-2*m)*q)[:,None,None].astype(np.float32);im[:960]=im[:960]*(1-m)+p*m
        cap(im,i,1400+(818-1400)*(q>.5));return im
    im=warp(f,z,s[4],s[5]).astype(np.float32)
    if 1124<=i<2212:
        g=ez((i-1150)/12)*(1-ez((i-2200)/12));im*=1-.38*g*yv;cy=1440
    for i0,i1,big,sm in((1156,1244,'3 cuidados','essenciais para a pele'),(1848,1930,'rotina completa','em 5 passos')):
        t=out((i-i0)/13)*(1-ez((i-i1)/7))
        if i>i0 and t>0:text(im,((big,100,800),(sm,50,500)),540,330+22*(1-t),k=t,sig=22,dk=.5)
    lab(im,i,1290,1396,'cobre','nº 1',('peptídeos','de cobre'),'toda manhã',345,300)
    lab(im,i,1466,1586,'vichy','nº 2',('retinol',),'à noite, 3 a 4x na semana',345,235)
    lab(im,i,1618,1773,'isdin','nº 3',('protetor','solar'),'todos os dias',330,300)
    for k,x,i0,h in(('cobre',185,1938,280),('vichy',327,1982,300),('ptiox',442,2006,272),('ag10',580,2055,272),('isdin',717,2092,262),('cerave',890,2148,190)):prod(im,k,x,500,h,i,i0,2202)
    cap(im,i,cy);return im
def run(a0,b0,snk):
    p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,a0/30-.001):.4f} -i in.mp4 -frames:v {b0-a0} -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
    for i in range(a0,b0):
        f=np.frombuffer(p.stdout.read(1280*720*3),np.uint8).reshape(1280,720,3);a=fg=None
        if 183<=i<656:a=cv2.imread(f'mt/a{i:04d}.png',0).astype(np.float32);fg=cv2.imread(f'mt/f{i:04d}.jpg').astype(np.float32)
        snk(i,np.clip(frame(i,f,a,fg),0,255).astype(np.uint8))
if sys.argv[1]=='t':
    o=[]
    for i in map(int,sys.argv[3:]):run(i,i+1,lambda i,m:o.append(cv2.resize(m,None,fx=.35,fy=.35,interpolation=3)))
    cv2.imwrite(sys.argv[2],np.hstack(o))
else:
    c,a0,b0=map(int,sys.argv[2:5]);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 16 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 pt{c}.mp4",shell=True,stdin=-1)
    run(a0,b0,lambda i,m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
