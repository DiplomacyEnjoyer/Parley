# The flat board on the war table, plain and calm, seen from above. Writes /tmp/bld/board.png
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
from war3 import HOME,TURNS,ix,P
S='/tmp/w/site/';D=np.array(Image.open(S+'calm_data.png'))[...,0];W,H=2048,1872;I=nd.median_filter(np.array(Image.fromarray(D).resize((W,H),0)),9);t=TURNS[1]
COL=dict(austria='#c5574a',england='#5a66b8',france='#6fb0d8',germany='#6d7078',italy='#6fa968',russia='#a893c4',turkey='#dca24a');hx=lambda h:[int(h[i:i+2],16) for i in(1,3,5)]
C=np.full((256,3),(214,206,188),np.uint8)
for p in P:
    if p.get('sea'):C[ix[p['c']]]=(58,96,112)
for p,l in HOME.items():
    for c in l.split()+t['gain'].get(p,[]):C[ix[c]]=np.array(hx(COL[p]))*.72+np.array((235,228,212))*.28
C[0]=(186,178,160);C[255]=(186,178,160);a=C[I].astype(np.float32);e=np.zeros(I.shape,bool);e[1:]|=I[1:]!=I[:-1];e[:,1:]|=I[:,1:]!=I[:,:-1];k=np.clip(nd.gaussian_filter(e.astype(np.float32),1.3)*3,0,1)[...,None]*.75;a=a*(1-k)+np.array([244,238,224])*k
im=Image.fromarray(a.astype(np.uint8));d=ImageDraw.Draw(im)
for p in P:
    x,y,s=p['l'];sm=not p.get('sea') and s<.0115;q=p['c'].title() if sm else p['t'];d.multiline_text((x*W,y*H),q,font=ImageFont.truetype('/tmp/bld/sign.ttf',26 if sm else 34),fill=(250,246,236) if p.get('sea') else (40,38,40),anchor='mm',align='center',spacing=0)
    if p.get('s'):x,y=p['s'];d.ellipse((x*W-8,y*H-8,x*W+8,y*H+8),fill=(250,246,236),outline=(40,38,40),width=3)
im.save('/tmp/bld/board.png')
