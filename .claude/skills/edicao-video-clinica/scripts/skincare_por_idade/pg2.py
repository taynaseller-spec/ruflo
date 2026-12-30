import subprocess,re,html,cv2,numpy as np,hashlib,concurrent.futures as c
from urllib.parse import urljoin
P={'cf':'''https://www.drogal.com.br/creme-facial-cetaphil-optimal-hydration-48g/p
https://www.araujo.com.br/cetaphil-optimal-hydration-creme-facial-48g/12242.html
https://www.paguemenos.com.br/cetaphil-optimal-hydration-creme-facial-48g/p?idsku=64890
https://consultaremedios.com.br/creme-hidratante-facial-cetaphil-optimal-hydration/p''','no':'''https://www.paguemenos.com.br/cetaphil-creme-hidratante-facial-noturno-48g/p
https://www.drogariasaopaulo.com.br/creme-facial-noturno-cetaphil-48g/p'''}
get=lambda u,o='-':subprocess.run(['curl','-sL','--compressed','-m','12','--max-filesize','9000000','-A','Mozilla/5.0','-o',o,u],capture_output=True).stdout
def pg(a):
    h=get(a[1]).decode('utf8','ignore');L=re.findall(r'og:image"[^>]+content="([^"]+)',h)+re.findall(r'content="([^"]+)"[^>]+og:image"',h)+re.findall(r'"image"\s*:\s*\[?\s*"([^"]+)',h)+[x for x in re.findall(r'https?:[^"\'\s\\)<>]+?\.(?:jpg|png|webp)[^"\'\s\\)<>]*',h) if re.search('optimal|hydrat|retinol|cetaphil|tiox|15386550|15456548',x,re.I)]
    o=[]
    for x in L:
        x=urljoin(a[1],html.unescape(x).replace('\\/','/'))
        if x not in o and not re.search('logo|svg',x):o.append(x)
    print(a[1][12:50],len(h),len(o));return [(a[0],x) for x in o[:6]]
J=[(k,u) for k in P for u in P[k].split('\n')]
with c.ThreadPoolExecutor(12) as e:R=[y for o in e.map(pg,J) for y in o]
with c.ThreadPoolExecutor(12) as e:list(e.map(lambda i:get(R[i][1],f'pr2/{i}'),range(len(R))))
o=[];s=set()
for i,(k,u) in enumerate(R):
    try:b=open(f'pr2/{i}','rb').read()
    except OSError:continue
    d=hashlib.md5(b).hexdigest();m=cv2.imread(f'pr2/{i}')
    if d in s or m is None or min(m.shape[:2])<200:continue
    s.add(d);t=np.zeros((270,250,3),np.uint8);q=min(250/m.shape[1],250/m.shape[0]);z=m.shape;m=cv2.resize(m,None,fx=q,fy=q,interpolation=3);t[20:20+m.shape[0],:m.shape[1]]=m[:250,:250];cv2.putText(t,f'{k} {i} {z[1]}x{z[0]}',(2,14),0,.45,(0,255,255),1);o.append(t)
while len(o)%9:o.append(o[0]*0)
cv2.imwrite('pr2.jpg',np.vstack([np.hstack(o[k:k+9]) for k in range(0,len(o),9)]))
