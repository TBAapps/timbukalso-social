"""Thumbnails for 008: Nick's own concept (Dec 10): a shy undersized elf-man under an enormous pile of papers, a Scrooge-like man with his back turned
counting so much money it falls to the floor, and the words HO NO NO. python3 make6.py"""
import os
src=open(os.path.dirname(os.path.abspath(__file__))+'/make4.py').read(); exec(src[:src.index("im=bg(RED)")])
MINF=0.0004   # keep the falling coins and notes
ART.update({'elf1':B+'0ab5f431/0ZW_2Hm4vrK4QtOL6Vi-0_On7iMFCY.png','elf2':B+'0ab5f433/ZreoMGcwHwMyxjbx-ntlu_9OxlejuE.png'})
for n,name,col in (('O','elf1',GREEN),('P','elf2',RED)):
    im=bg(col); st=sticker(name,730); put(im,st,1280-st.size[0]+14,-16)
    words(im,[('HO',WHITE,190),('NO',YEL,190),('NO',YEL,190)],maxw=300,gap=1.0,x=34,y=-8)
    im.save(H+f'thumb-{n}-ho-no-no.png'); print(n,st.size)
