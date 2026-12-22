import cv2,numpy as np
a=cv2.imread('txt.png',-1)[...,3]; m=np.uint8(a>200)*255; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((31,61),np.uint8)); m=cv2.dilate(m,np.ones((25,45),np.uint8)); m=cv2.GaussianBlur(m,(0,0),26); cv2.imwrite('mask.png',m)
