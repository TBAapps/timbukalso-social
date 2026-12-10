"""get_sketches.py <index>=<url> ... : download drawings by their index in sketch/names.json, flat-field them (removes the grey scan rectangle), save as sketch/<name>.png"""
import json,sys,urllib.request,io,numpy as np,cv2
from PIL import Image
names=json.load(open('sketch/names.json'))
for a in sys.argv[1:]:
    i,u=a.split('=',1); n=names[int(i)]
    g=np.array(Image.open(io.BytesIO(urllib.request.urlopen(u).read())).convert('L')).astype(np.float32)
    bg=cv2.GaussianBlur(cv2.dilate(g,np.ones((91,91),np.uint8)),(0,0),40)
    g=np.clip(g/np.maximum(bg,1)*255,0,255).astype(np.uint8)
    Image.fromarray(g).save(f'sketch/{n}.png'); print(i,n,g.shape)
