"""Cut charles-pose-sheet-B-clean.png (Nick's pick, Dec 11) into one PNG per pose, on the sheet's own cream paper.
Finds each figure by its ink, so the raised fist of pose 8 is kept even though it reaches into the row above. python3 cut_poses.py"""
import cv2, numpy as np
from PIL import Image
NAMES=['1-wave','2-thumb-at-self','3-tiny-pinch','4-arms-wide','5-air-banjo','6-point-down','7-hand-on-heart','8-fist-pump']
im=cv2.cvtColor(cv2.imread('charles-pose-sheet-B-clean.png'),cv2.COLOR_BGR2RGB); H,W=im.shape[:2]
paper=np.median(im[::7,::7].reshape(-1,3),axis=0)                       # most of the sheet is bare paper
ink=(np.abs(im.astype(int)-paper).sum(2)>70).astype(np.uint8); ink[:, :110]=0; ink[:, W-40:]=0      # ignore the sketchbook gutter and edge
blob=cv2.dilate(ink,np.ones((45,45),np.uint8)); n,lab,st,cen=cv2.connectedComponentsWithStats(blob)
big=sorted(range(1,n),key=lambda i:-st[i,cv2.CC_STAT_AREA])[:8]
big.sort(key=lambda i:(cen[i][1]>H/2+60, cen[i][0]))                                                 # top row left to right, then bottom row
for name,i in zip(NAMES,big):
    x,y,w,h=st[i,:4]; pad=30; x0,y0,x1,y1=max(0,x-pad),max(0,y-pad),min(W,x+w+pad),min(H,y+h+pad)
    crop=im[y0:y1,x0:x1].copy(); keep=(lab[y0:y1,x0:x1]==i)
    other=(lab[y0:y1,x0:x1]!=i)&(cv2.dilate(ink[y0:y1,x0:x1],np.ones((9,9),np.uint8))>0)
    crop[other&~cv2.dilate(keep.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)]=paper.astype(np.uint8)   # paint out neighbours and specks only
    Image.fromarray(crop).save(f'poses/charles-{name}.png'); print(name,crop.shape[1],crop.shape[0])
