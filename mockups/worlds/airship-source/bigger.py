# A rough look at a larger ship (BIG=1.25): the building is stretched in plan, the upper ceiling lifted; people, chairs, plants, lamps and the war table keep their size and only move along. Loaded by ship.py before the pictures.
bpy.context.view_layer.update();BG=float(os.environ['BIG']);UPZ=float(os.environ.get('UPZ','.7'));n9=[0,0,0]
fz9=lambda z:z+UPZ*min(1,max(0,(z-5.75)/.25))
def mv9(p):return Vector((p.x*BG,p.y*BG,fz9(p.z)))
for o in list(bpy.data.objects):
    if o.type=='LIGHT':
        if o.data.type!='SUN' and max(abs(c) for c in o.location)<60:o.location=mv9(o.location);o.data.energy*=BG**1.6;n9[2]+=1
        continue
    if o.type!='MESH' or not o.data.vertices:continue
    M9=o.matrix_world.copy();B9=[M9@Vector(c) for c in o.bound_box];lo=Vector([min(p[i] for p in B9) for i in range(3)]);hi=Vector([max(p[i] for p in B9) for i in range(3)])
    if max(hi-lo)>150 or max(abs(c) for c in (lo+hi)/2)>90 or lo.z<-12:continue
    c=(lo+hi)/2;w=max(hi.x-lo.x,hi.y-lo.y)
    if max(abs(lo.x),abs(hi.x),abs(lo.y),abs(hi.y))<2.75 and hi.z<2.2 and hi.z>.05:continue   # the war table in the middle of the map room
    if w<1.6:o.matrix_world=Matrix.Translation(mv9(c)-c)@M9;n9[0]+=1
    else:
        if o.data.users>1:o.data=o.data.copy()
        I9=M9.inverted()
        for v in o.data.vertices:v.co=I9@mv9(M9@v.co)
        n9[1]+=1
print('BIGGER',n9)
for k in list(CAMS):
    e,t,f,x=CAMS[k];CAMS[k]=((e[0]*BG,e[1]*BG,e[2]),(t[0]*BG,t[1]*BG,t[2]),f,x)
