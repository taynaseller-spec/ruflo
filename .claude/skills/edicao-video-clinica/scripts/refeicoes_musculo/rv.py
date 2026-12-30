import cv2,numpy as np,onnxruntime as ort,subprocess,time
op=ort.SessionOptions();op.intra_op_num_threads=4;E=ort.InferenceSession('../rvm/rvm.onnx',op);print([(i.name,i.shape,i.type) for i in E.get_inputs()])
p=subprocess.Popen("ffmpeg -v error -i src/v.mov -frames:v 360 -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1);C={0,64,126,183,245,303};t0=time.time()
M=np.zeros((360,1920,1080),np.uint8)
for i in range(360):
    q=np.frombuffer(p.stdout.read(1920*1080*3),np.uint8).reshape(1920,1080,3);x=cv2.resize(q[...,::-1],(720,1280),interpolation=3).astype(np.float32).transpose(2,0,1)[None]/255
    if i in C:
        r=[np.zeros((1,1,1,1),np.float32)]*4
        for _ in range(3):f,a,*r=E.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.float32([.4])))
    f,a,*r=E.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.float32([.4])))
    M[i]=cv2.resize(a[0,0],(1080,1920)).clip(0,1)*255
np.save('mt/rvm.npy',M);print(time.time()-t0)
o=[]
for i in(4,8,14,22,30,70,130,188,249,308):
    d=subprocess.run(f"ffmpeg -v error -ss {max(0,i/30-.001):.4f} -i src/v.mov -frames:v 1 -f rawvideo -pix_fmt bgr24 -",shell=True,capture_output=True).stdout;q=np.frombuffer(d,np.uint8).reshape(1920,1080,3);f=M[i][...,None]/255.
    o.append(cv2.resize((q*f+np.array([0,200,0])*(1-f))[300:1400,:760].astype(np.uint8),None,fx=.5,fy=.5,interpolation=3))
cv2.imwrite('m.jpg',np.vstack([np.hstack(o[:5]),np.hstack(o[5:])]))
