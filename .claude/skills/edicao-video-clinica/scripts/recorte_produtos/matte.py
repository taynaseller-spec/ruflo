import numpy as np,onnxruntime as ort,cv2,subprocess,sys
a0,b0,th=map(int,sys.argv[1:4]);o=ort.SessionOptions();o.intra_op_num_threads=th
s=ort.InferenceSession('../rvm/rvm.onnx',o);r=[np.zeros((1,1,1,1),np.float32)]*4
pre=max(0,a0-10);n=b0-pre
p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {pre/30+.001:.4f} -i in.mp4 -frames:v {n} -f rawvideo -pix_fmt rgb24 -",shell=True,stdout=-1)
import os;os.makedirs('mt',exist_ok=True)
for k in range(n):
    f=np.frombuffer(p.stdout.read(1280*720*3),np.uint8).reshape(1280,720,3)
    fg,a,*r=s.run(None,{'src':f.transpose(2,0,1)[None].astype(np.float32)/255,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.4],np.float32)})
    i=pre+k
    if i>=a0: cv2.imwrite(f'mt/a{i:04d}.png',(a[0,0]*255).astype(np.uint8));cv2.imwrite(f'mt/f{i:04d}.jpg',(np.clip(fg[0].transpose(1,2,0),0,1)*255).astype(np.uint8)[...,::-1],[1,96])
