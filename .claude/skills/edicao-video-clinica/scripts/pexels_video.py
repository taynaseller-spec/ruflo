# Acha o arquivo HD de videos do Pexels pelo id: python3 -I pexels_video.py <id> ... (grava urls.txt)
import sys,urllib.request as U,concurrent.futures as cf,os
H={'User-Agent':'Mozilla/5.0'}
def ok(u):
    try:
        with U.urlopen(U.Request(u,headers=H,method='HEAD'),timeout=10) as r: return r.status==200 and u
    except Exception as e: return None
def find(i):
    for R in (('hd_1080_1920','hd_1920_1080'),('uhd_2160_4096','uhd_4096_2160','hd_2048_1080','hd_1080_2048','hd_1920_1012','hd_1280_720','hd_720_1280','uhd_2160_3840','uhd_3840_2160','uhd_1440_2560','uhd_2560_1440','uhd_1440_2732','uhd_2732_1440')):
        for f in (25,30,24,60,50):
            for r in R:
                u=f'https://videos.pexels.com/video-files/{i}/{i}-{r}_{f}fps.mp4'
                if ok(u): return i,u
    return i,None
if __name__=='__main__':
    with cf.ThreadPoolExecutor(10) as ex:
        for i,u in ex.map(find,sys.argv[1:]):
            print(i,u and u.split('/')[-1],flush=True)
            if u: open('urls.txt','a').write(f'{i} {u}\n')
