# refaz o fundo (LaMa) nos quadros-chave: lam.py parte total
import sys,cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1
S=ort.InferenceSession('../v13/lama/lama.onnx',o,providers=['CPUExecutionProvider']);n=[i.name for i in S.get_inputs()]
F=np.load('F/v.npy',mmap_mode='r');M=np.load('F/m.npy',mmap_mode='r');CT=[0,152,230,316,387,445,528,593,739]
K=sorted({k for a,b in zip(CT,CT[1:]) for k in [*range(a,b-6,14),b-1]});p,q=map(int,sys.argv[1:3]);np.save('F/k.npy',K)
for k in K[p::q]:
    f=F[k,800:1200];z=M[k]
    if z.any():
        c=cv2.resize(f,(512,512),interpolation=cv2.INTER_AREA)[...,::-1];m=cv2.resize(z*255,(512,512))>20
        r=S.run(None,{n[0]:(c.astype(np.float32)/255).transpose(2,0,1)[None],n[1]:m.astype(np.float32)[None,None]})[0][0].transpose(1,2,0)
        if r.max()<=1.5:r=r*255
        r=cv2.resize(np.clip(r,0,255)[...,::-1].astype(np.float32),(720,400),interpolation=cv2.INTER_CUBIC);a=cv2.GaussianBlur(z.astype(np.float32),(0,0),1.5)[...,None];a=np.maximum(a,z[...,None]);f=np.uint8(np.clip(f*(1-a)+r*a,0,255))
    cv2.imwrite(f'K/{k:04d}.png',f)
