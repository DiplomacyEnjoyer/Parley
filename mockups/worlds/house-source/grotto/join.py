h=open('villa_head.py').read();r=open('villa_room.py').read();k=open('villa_shack.py').read();g=open('villa_grounds.py').read();s=open('villa_spur.py').read();t=open('villa_tail.py').read()
i=h.index('# ---- planters, plants, rocks');
bi=k.index('def box(');be=k.index('def ushape(');box=k[bi:be];k=k[:bi]+k[be:]
MOVE="def shift(n0,x,y):  # move everything made since n0\n    for o in OBJ[n0:]:o.matrix_world=Matrix.Translation((x,y,0))@o.matrix_world\n"
k+="\nshift(_n0,3.05,-3.0);CX+=3.05;DX+=3.05;WX+=3.05;MX+=3.05;YF-=3.0;YB-=3.0;TXY=(TXY[0]+3.05,TXY[1]-3.0)  # built where the first villa had it, then moved out to the bigger room\n"
hd,gr=g.split("# ================= the garden terrace",1)
gr="_n1=len(OBJ)\n# ================= the garden terrace"+gr+"\nshift(_n1,3.70,-1.50);GX+=3.7;GY-=1.5;FX+=3.7;FY-=1.5;QX+=3.7;QY-=1.5;NX+=3.7;NY-=1.5;OX+=3.7;OY-=1.5;MY-=1.5;JX+=3.7;JY-=1.5  # as above\n"
open('near.py','w').write("# The refined villa: main room, planning shack, garden, grotto and sky jacuzzi. Builds the shapes, paints the light, writes one model.\n# python near.py view 0,1,2 | view count | bake 2048 192 [ABTXG]\n"+h+'\n'+box+MOVE+r+k+'\n'+hd+gr+s+t)
