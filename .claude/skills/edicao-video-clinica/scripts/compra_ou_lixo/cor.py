import subprocess,sys,numpy as np,cv2
# manchas de cor: energia do canal de cor (Cr/Cb) em faixas médias, na parede vazia (y 700-900, x laterais)
f,fl=sys.argv[1:3];p=subprocess.Popen(f"ffmpeg -v error -i {f} -vf {fl}crop=300:300:20:560 -f rawvideo -pix_fmt yuv444p -",shell=True,stdout=-1);v=[]
while len(b:=p.stdout.read(270000))==270000:
    a=np.frombuffer(b,np.uint8).reshape(3,300,300).astype(np.float32)[1:];v.append(sum(float((cv2.GaussianBlur(c,(0,0),2)-cv2.GaussianBlur(c,(0,0),25)).std()) for c in a))
v=np.array(v[:846]);m=np.median(v);print(f,len(v),round(m,2),[(i,round(float(x),2)) for i,x in enumerate(v) if x>m*1.8][:60])
