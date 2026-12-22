import sys,time,cv2,numpy as np,onnxruntime as ort
a,b,p=map(int,sys.argv[1:4]); th=int(sys.argv[4])
o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1
S=ort.InferenceSession('lama/lama.onnx',o,providers=['CPUExecutionProvider']);n=[i.name for i in S.get_inputs()]
Z=cv2.imread('mask.png',0);Y=800
w=np.clip((np.arange(400)-20)/40,0,1); 
t=time.time();k=0
for i in range(a,b,p):
    f=cv2.imread(f'src/{i:04d}.png');acc=np.zeros((400,720,3),np.float32);ws=np.zeros((400,720,1),np.float32)
    c=cv2.resize(f[Y:Y+400],(512,512),interpolation=cv2.INTER_AREA)[...,::-1];m=(cv2.resize(Z[Y:Y+400],(512,512))>40)
    r=S.run(None,{n[0]:(c.astype(np.float32)/255).transpose(2,0,1)[None],n[1]:m.astype(np.float32)[None,None]})[0][0].transpose(1,2,0)
    if r.max()<=1.5:r=r*255
    acc[:]=cv2.resize(np.clip(r,0,255)[...,::-1].astype(np.float32),(720,400),interpolation=cv2.INTER_CUBIC);ws[:]=1
    r=acc/ws;al=(cv2.GaussianBlur(Z[Y:Y+400],(0,0),.8).astype(np.float32)/255)[...,None]
    al=np.maximum(al,(Z[Y:Y+400]>0)[...,None]);f[Y:Y+400]=np.clip(f[Y:Y+400]*(1-al)+r*al,0,255).astype(np.uint8);cv2.imwrite(f'cl/{i:04d}.png',f);k+=1
print((time.time()-t)/k)
