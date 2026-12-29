import cv2,numpy as np,sys
f=cv2.imread('sign/fA.png')
src=np.float32([[48,278],[442,306],[438,572],[58,582]])
dst=np.float32([[0,0],[400,0],[400,290],[0,290]])
H=cv2.getPerspectiveTransform(src,dst)
r=cv2.warpPerspective(f,H,(400,290))
cv2.imwrite('sign/ref_rect.png',r)
big=cv2.resize(r,(800,580),interpolation=cv2.INTER_NEAREST)
cv2.imwrite('sign/ref_rect_big.png',big)
