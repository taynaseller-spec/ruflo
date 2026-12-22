# Folha com as capas de videos do Pexels: python3 -I pexels_sheet.py saida.png <id> <id>:<raio de ids vizinhos>
import sys,io,urllib.request as U,concurrent.futures as cf
from PIL import Image,ImageDraw
ids=[]
for a in sys.argv[2:]:
    if ':' in a: c,r=map(int,a.split(':')); ids+=range(c-r,c+r+1)
    else: ids.append(int(a))
def g(i):
    try: return i,Image.open(io.BytesIO(U.urlopen(U.Request(f'https://images.pexels.com/videos/{i}/pexels-photo-{i}.jpeg?auto=compress&cs=tinysrgb&w=300',headers={'User-Agent':'Mozilla/5.0'}),timeout=10).read())).convert('RGB')
    except Exception: return i,None
with cf.ThreadPoolExecutor(8) as ex: L=[x for x in ex.map(g,ids) if x[1]]
n=12; S=Image.new('RGB',(n*190,-(-len(L)//n)*180))
for k,(i,m) in enumerate(L): m.thumbnail((186,164)); S.paste(m,(k%n*190,k//n*180+14)); ImageDraw.Draw(S).text((k%n*190,k//n*180),str(i),fill='yellow')
S.save(sys.argv[1]); print(len(ids),len(L))
