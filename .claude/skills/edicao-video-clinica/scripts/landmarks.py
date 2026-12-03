"""Face Mesh landmarks per frame (MediaPipe). usage: landmarks.py face_landmarker.task seg.mp4 out.json
Model: https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
Needs: pip install mediapipe; apt-get install -y libegl1 libgles2 (the exit-time TypeError is harmless)."""
import sys, json, cv2, mediapipe as mp, numpy as np
from mediapipe.tasks.python import vision, BaseOptions
opt=vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=sys.argv[1]),running_mode=vision.RunningMode.VIDEO,num_faces=1,min_face_detection_confidence=0.3,min_tracking_confidence=0.3)
lm=vision.FaceLandmarker.create_from_options(opt)
cap=cv2.VideoCapture(sys.argv[2]); out=[]; i=0
while True:
    ok,f=cap.read()
    if not ok: break
    r=lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,cv2.COLOR_BGR2RGB)),int(i*1000/30))
    out.append([[p.x*f.shape[1],p.y*f.shape[0]] for p in r.face_landmarks[0]] if r.face_landmarks else None); i+=1
json.dump(out,open(sys.argv[3],'w')); print(sys.argv[2],len(out),sum(x is not None for x in out))
