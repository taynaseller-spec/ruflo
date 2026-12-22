"""Video de ranking 1 a N (SKILL 4j): titulo + coluna de numeros que "pulam" no inicio; cada imagem entra pela direita e voa para o numero.
Uso: python3 -I build_rank.py <workdir> [final | still t1,t2,...]   (mesmo workdir do build_dyn.py; config em dyn.json -> "rank")
rank: title[2 linhas], n, x_num, x_img, y0, dy, cap[x,y], item[x,y,w,h], items[{name,slot,t_in,t_go}], miss{slot,t}"""
import sys,os,json,hashlib,importlib.util
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ME=os.path.abspath(__file__); sp=importlib.util.spec_from_file_location('build_dyn',os.path.join(os.path.dirname(ME),'build_dyn.py')); b=importlib.util.module_from_spec(sp); sys.modules['build_dyn']=b; sp.loader.exec_module(b)
R=b.C['rank']; ORANGE=(255,122,0); _c={}
POP=[0,.88,1.37,1.11,.88,.95]      # escala quadro a quadro, medida na referencia
def glow(lines,size,colors):       # texto com brilho preto desfocado atras, como na referencia
    k=(tuple(lines),size)
    if k not in _c:
        f=ImageFont.truetype(b.FONT,size); lh=int(size*1.28); w=int(max(f.getlength(x) for x in lines))+120; h=lh*len(lines)+120
        s=Image.new('L',(w,h),0); im=Image.new('RGBA',(w,h),(0,0,0,0))
        for i,(x,c) in enumerate(zip(lines,colors)):
            p=(w//2,60+lh*i+lh//2); ImageDraw.Draw(s).text(p,x,font=f,fill=255,anchor='mm',stroke_width=9,stroke_fill=255); ImageDraw.Draw(im).text(p,x,font=f,fill=c+(255,),anchor='mm',stroke_width=2,stroke_fill=(0,0,0,255))
        s=s.filter(ImageFilter.GaussianBlur(11)).point(lambda v:min(255,int(v*1.25))); bg=Image.new('RGBA',(w,h),(0,0,0,255)); bg.putalpha(s); _c[k]=np.array(Image.alpha_composite(bg,im))
    return _c[k]
def pic(name,w,h):                 # imagem recortada com sombra; tamanho base = grande
    if name not in _c:
        q=Image.open(f'ic/{name}.png').convert('RGBA'); s=min(w/q.width,h/q.height); q=q.resize((round(q.width*s),round(q.height*s)),Image.LANCZOS)
        im=Image.new('RGBA',(q.width+80,q.height+80),(0,0,0,0)); sh=im.copy(); sh.paste((0,0,0,150),(40,50),q.getchannel('A').point(lambda v:v*150//255)); sh=sh.filter(ImageFilter.GaussianBlur(12)); im.paste(q,(40,40),q)
        _c[name]=(np.array(Image.alpha_composite(sh,im)),q.width,q.height)
    return _c[name]
def yslot(s): return R['y0']+(s-1)*R['dy']
def overlays(fr,t,bw):
    i=round(t*b.FPS); sc=POP[i] if i<len(POP) else 1
    if sc:
        b.blit(fr,glow(R['title'],R['title_size'],[b.WHITE,ORANGE,b.WHITE]),540,R['title_y'],min(sc,1.16))
        for k in range(1,R['n']+1):
            z=sc
            m=R.get('miss')
            if m and k==m['slot'] and 0<=t-m['t']<.9: z*=1+.35*abs(np.sin((t-m['t'])/.3*np.pi))*(1-(t-m['t'])/.9)     # o numero que faltou pulsa
            b.blit(fr,glow([str(k)],R['num_size'],[b.WHITE]),R['x_num'],yslot(k),z)
            if m and k==m['slot'] and t>=m['t']: b.blit(fr,glow(['?'],R['num_size']+22,[b.YEL]),R['x_img'],yslot(k),max(.05,b.back((t-m['t'])/.28)))
    ix,iy,iw,ih=R['item']
    for e in sorted(R['items'],key=lambda e:e['t_in']):
        if t<e['t_in']: continue
        sp,w,h=pic(e['name'],iw,ih); s1=min(R['slot_w']/w,R['slot_h']/h); x,y,s=ix,iy,1
        if t<e['t_go']: x+=(1-b.out3((t-e['t_in'])/.27))*(b.W-ix+iw)                          # entra pela direita
        u=(t-e['t_go'])/.36
        if u>0: u=min(u,1); u=u*u*(3-2*u); x+=(R['x_img']-ix)*u; y+=(yslot(e['slot'])-iy)*u; s=1+(s1-1)*u      # voa para o numero
        b.blit(fr,sp,x,y,s)
    z=b.C.get('cap_size',56)
    p0=R.get('cap0'); cp=p0[1:] if p0 and i<p0[0] else R['cap']       # cap0 [ate_quadro,x,y]: outra posicao no gancho
    for a,c,s,hl in b.CAPS:
        if a<=t<c and s: b.blit(fr,b.text(s,z,b.WHITE,max(3,round(z/10))),*cp)
b.overlays=overlays
def nome(a):       # refaz so os takes que mudaram
    k,f0,f1=a; o=[(e['name'],e['slot'],max(e['t_in'],f0/b.FPS-1),max(e['t_go'],f0/b.FPS-1)) for e in R['items'] if e['t_in']<f1/b.FPS]; g={x:y for x,y in R.items() if x not in('items','miss')}
    m=R.get('miss'); m=m if m and m['t']<f1/b.FPS else None
    dep=[b.SEG[k],o,m,g,[c for c in b.CAPS if c[0]<f1/b.FPS and c[1]>f0/b.FPS],b.C.get('cap_size'),[hashlib.md5(open(f"ic/{e[0]}.png",'rb').read()).hexdigest() for e in o],open(ME).read(),open(b.ME).read()]
    return f"takes/{k:02d}_{hashlib.md5(json.dumps(dep).encode()).hexdigest()[:10]}.mp4"
b.nome=nome
if __name__=='__main__': b.main()
