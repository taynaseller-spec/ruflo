import sys,json,subprocess,functools,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);I0,N=1216,2115
W=[dict(w=w['w'],s=w['s']+38,e=w['e']+38) for w in json.load(open('words.json'))]
W[0]['s'],W[1]['s'],W[2]['s']=json.load(open('ini.json'))
k=next(i for i,w in enumerate(W) if w['w']=='Me');W[k]['s']=69.5;W.insert(k,dict(w='e',s=W[k]['s']-.1,e=W[k]['s']))
next(w for w in W if w['w']=='lá' and abs(w['s']-56.64)<.05)['w']='lar'
CX,CYL=540,1270
# (quadro ini, zoom ini, zoom fim, modo[, t do gesto]) in=aproxima devagar, out=afasta devagar, punch/back=gesto rapido na palavra
Z=[(1216,1.06,1.26,'s'),(1345,1.26,1.50,'q',45.78),(1406,1.46,1.16,'s'),(1482,1.44,1.52,'s'),(1514,1.12,1.42,'s'),(1622,1.18,1.42,'s'),(1696,1.42,1.03,'q',56.60),
(1733,1.10,1.30,'s'),(1834,1.46,1.24,'s'),(1885,1.16,1.46,'q',63.23),(1950,1.48,1.20,'s'),(2007,1.12,1.28,'s'),(2081,1.28,1.48,'q',69.45)]
def zoom(i):
    j=max(k for k,z in enumerate(Z) if z[0]<=i);z=Z[j];f=Z[j+1][0] if j+1<len(Z) else N;u=(i-z[0])/(f-z[0])
    if z[3]=='s':u=.5*u+.5*(u*u*(3-2*u));return z[1]+(z[2]-z[1])*u
    v=min(max((i/30-z[4]+.05)/.36,0),1);v=1-(1-v)**3;d=.025*(1 if z[2]>z[1] else -1);return z[1]+(z[2]-d-z[1])*v+d*u
FT=np.load('face.npy')
FO=ImageFont.truetype('fonts/Mont.ttf',50);FO.set_variation_by_axes([800])
@functools.lru_cache(60)
def leg(t):
    w=int(FO.getlength(t))+140;im=Image.new('L',(w,200));ImageDraw.Draw(im).text((w/2,100),t,255,font=FO,anchor='mm');a=np.float32(im)/255
    return a,np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((13,13))),(0,0),13)*.7,0,1)
def quadro(i,f):
    if i<I0:return cv2.resize(f,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    z=zoom(i);s=1.5*z;fx,fy=FT[i-I0];alvo=1.5*fy+(790-1.5*fy)*min(1,(z-1)/.3)
    x=np.clip(fx*s-540,0,720*s-1080);y=np.clip(fy*s-alvo,0,1280*s-1920)
    im=cv2.warpAffine(f,np.float32([[s,0,-x+.5*s-.5],[0,s,-y+.5*s-.5]]),(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    im+=(im-cv2.GaussianBlur(im,(0,0),1.6))*.28*min(1,(z-1)/.25);im=np.clip(im,0,255);t=i/30+.001
    for q,w in enumerate(W):
        e=W[q+1]['s'] if q+1<len(W) else w['e']+.4
        if e-w['e']>.5:e=w['e']+.25
        if w['s']<=t<e:
            a,b=leg(w['w'].lower().strip('.,;:!')) ;l=a.shape[1];R=im[CYL-100:CYL+100,CX-l//2:CX-l//2+l];R[:]=R*(1-b[...,None])+12*b[...,None];R[:]=R*(1-a[...,None])+255*a[...,None]
    return np.uint8(im)
def fonte(i):return i      # flash branco da passagem e dela: manter
def run(a,b,snk):
    c=cv2.VideoCapture('in.mp4');a0=min(fonte(a),a);c.set(1,a0);C={};n=a0
    for i in range(a,b):
        k=fonte(i)
        while k not in C:
            ok,m=c.read();C[n]=m;C.pop(n-12,None);n+=1
        snk(quadro(i,C[k]))
if __name__=='__main__':
    if sys.argv[1]=='t':
        o=[]
        for i in map(int,sys.argv[3:]):run(i,i+1,lambda m:o.append(cv2.resize(m,None,fx=.3,fy=.3,interpolation=3)))
        cv2.imwrite(sys.argv[2],np.hstack(o))
    else:
        c,a,b=map(int,sys.argv[2:5]);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 17 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 p{c:02d}.mp4",shell=True,stdin=-1)
        run(a,b,lambda m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
