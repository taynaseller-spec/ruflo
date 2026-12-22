import cv2,numpy as np,onnxruntime as ort
S=ort.InferenceSession('../v3/img/isnet.onnx'); n=S.get_inputs()[0].name; sz=S.get_inputs()[0].shape[-1]; sz=sz if isinstance(sz,int) else 1024
P={'gel':('gel1',None),'avene':('ave2',None),'hyalu':('hya1',None),'c10':('c101',None),'olhos':('neu3',None),'locao':('loc1',None),'isdin':('isd3',(438,330,790,1050))}
for k,(f,b) in P.items():
    im=cv2.imread(f'busca/{f}.png')
    if b: im=im[b[1]:b[3],b[0]:b[2]]
    im=cv2.copyMakeBorder(im,60,60,60,60,cv2.BORDER_CONSTANT,value=(255,255,255)); h,w=im.shape[:2]; s=max(h,w); q=np.full((s,s,3),255,np.uint8); q[:h,:w]=im
    x=cv2.resize(q,(sz,sz),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255-.5
    m=S.run(None,{n:x.transpose(2,0,1)[None]})[0].squeeze(); m=(m-m.min())/(m.max()-m.min()); m=cv2.resize(m,(s,s),interpolation=cv2.INTER_CUBIC)[:h,:w]
    m=np.clip((m-.35)/.4,0,1); l=cv2.connectedComponentsWithStats(np.uint8(m>.1)); j=1+l[2][1:,4].argmax(); m*=(l[1]==j)
    ys,xs=np.where(m>.3); a,c,d,e=ys.min(),ys.max()+1,xs.min(),xs.max()+1; o=np.dstack([im,np.uint8(m*255)])[a:c,d:e]; cv2.imwrite(f'ic/{k}.png',o); print(k,o.shape)
