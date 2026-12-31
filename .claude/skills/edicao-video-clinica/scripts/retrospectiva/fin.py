import cv2,numpy as np,sys,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920
# (item, slots, cx, flash preto antes)
S=[('e',2,.5,1),(34,1,.5,0),(11,1,.54,0),('m',2,.5,0),(18,1,'c',0),(5,1,'c',0),(44,1,.5,0),('k',2,.5,1),(28,1,.5,0),(2,1,.42,0),(40,1,.6,0),('i',2,.5,0),
(33,1,'c',0),(27,1,.6,0),(41,1,.5,0),(9,2,'c',1),('a',2,.5,0),(16,1,.5,0),(10,1,.72,0),(19,1,'c',0),(30,1,'c',0),(26,1,.4,0),(6,1,.56,0),('c',2,.5,1),
(3,1,.5,0),(37,1,.62,0),(31,2,.5,0),('f',2,.5,1),(8,1,.5,0),(20,1,'c',0),(35,1,.5,0),('l',2,.5,1),(23,1,'c',0),(42,1,.5,0),(1,2,'c',0),(12,1,.5,0),('g',1,.5,0),(32,1,.55,0),
('b',1,'c',0),('p',1,.5,0),(43,1,'c',0),('d',2,.5,1),(25,1,.62,0),(38,1,'c',0),(7,1,.55,0),('h',2,.5,0),(15,1,.5,0),(21,1,'c',0),(14,1,'c',0),(29,1,.38,0),('o',1,.5,0),(17,1,.5,0),
(22,2,'c',1),(39,1,.5,0),(24,1,'c',0),(4,1,'c',0),(36,2,'c',1),(13,2,.55,0),(45,1,.5,0),('n',5,.5,1)]
assert sum(s[1] for s in S)==80 and len(S)==60==len({s[0] for s in S}),(sum(s[1] for s in S),len(S))
N=600
def load(k):
    if k=='b' : return None
    im=cv2.imread(f'ft/{k:02d}.jpg')
    if k==8: im=im[494:1860,145:914]
    if k==21: im=im[:1278]
    if k==38: im=im[330:1370]
    if k==22: im=im[14:]
    if k in(19,30): im=im[130:-180,230:-230]
    return im
TY=1330
def txt():
    m=Image.new('L',(W,H));d=ImageDraw.Draw(m)
    f=ImageFont.truetype(FS,92);s='Obrigada, 2026';tr=-3
    w=sum(d.textlength(c,f)+tr for c in s)-tr;x=(W-w)/2
    for c in s:d.text((x,TY),c,255,f,anchor='ls');x+=d.textlength(c,f)+tr
    g=ImageFont.truetype('Mont.ttf',38)
    try:g.set_variation_by_axes([500])
    except Exception:pass
    d.text((W/2,TY+62),'Até o ano que vem!',255,g,anchor='ms')
    a=np.asarray(m,np.float32)/255;b=np.asarray(m.filter(ImageFilter.GaussianBlur(20)),np.float32)/255
    c=np.asarray(m.filter(ImageFilter.GaussianBlur(5)),np.float32)/255
    return a[...,None],np.clip(b*.75+c*.35,0,.6)[...,None]
FS='/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
A,B=txt()
def comp(im,cx,z):
    h,w=im.shape[:2]
    if cx=='c':
        s=W/w; hh=min(h*s,H); cy=max(960-60,hh/2) if hh<1300 else 960
        if hh<1000: cy=800
        s*=z; M=np.float32([[s,0,W/2-w/2*s],[0,s,cy-h/2*s]])
        o=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
        t=int(cy-hh/2);o[:max(t,0)]=0;o[int(cy+hh/2):]=0
        return o
    s=max(W/w,H/h)*z
    x=np.clip(cx*w*s-W/2,0,w*s-W);y=(h*s-H)/2
    r=im
    if s<.7: r=cv2.resize(im,None,fx=.999*s/1,fy=.999*s/1,interpolation=cv2.INTER_AREA);q=1/.999
    else:q=s
    return cv2.warpAffine(r,np.float32([[q,0,-x],[0,q,-y]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
T=[];p=0
for i,(k,n,cx,bl) in enumerate(S):
    a,b=round(p*7.5),round((p+n)*7.5);T.append((a,b));p+=n
def frame(f,c={}):
    i=next(j for j,(a,b) in enumerate(T) if a<=f<b);k,n,cx,bl=S[i];a,b=T[i];j=f-a
    if bl and j<3: o=np.zeros((H,W,3),np.float32)
    else:
        if isinstance(k,str): im=cv2.imread(f'cl/{k}_{min(j,44 if k in 'nop' else 23)+1:02d}.jpg');z=1.0
        else:
            if c.get('k')!=k:c['k']=k;c['im']=load(k)
            im=c['im'];u=j/max(b-a-1,1);z=1+.045*(u if i%2 else 1-u)
        o=comp(im,cx,z).astype(np.float32)
    o=o*(1-B);o=o*(1-A)+255*A
    return np.clip(o,0,255).astype(np.uint8)
if sys.argv[1]=='t':
    R=[cv2.resize(frame((a+b)//2+(1 if b-a<9 else 0)),(216,384),interpolation=cv2.INTER_AREA) for a,b in T]
    while len(R)%12:R.append(R[0]*0)
    cv2.imwrite('t.jpg',np.vstack([np.hstack(R[q:q+12]) for q in range(0,len(R),12)]))
elif sys.argv[1]=='f': cv2.imwrite('f.jpg',np.hstack([frame(int(q)) for q in sys.argv[2:]]))
else:
    q=int(sys.argv[2]);P=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 p{q}.mp4'.split(),stdin=subprocess.PIPE)
    for f in range(q*120,q*120+120):P.stdin.write(frame(f).tobytes())
    P.stdin.close();P.wait()
