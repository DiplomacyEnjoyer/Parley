"""The names of calm_floor once more, for a table on which they turn towards whoever reads them (airship, ship_table.js; its pieces are 30% larger): one place for each of its four sides. From the south they lie as on the floor board.
Where there is room they are larger than there, and taller the farther away they lie.

    python3 floor_names_back.py       (after floor_names.py; a minute; needs numpy, scipy, pillow, fonttools, brotli)

Stars, pieces and harbours lie where they are for everybody. From the south a piece stands behind its name; seen from the north it would stand in front of it and hide it. So for each of these sides every name
looks for a place of its own, clear of stars and ships, and not in the lee of a piece. Writes `from` into ../calm_floor_names.json: {s, n, e, w: [[u, v, size, how much taller], ...]}, in the order of `words`, and at the end of `words` and `at` the names that have two lines for some sides."""
import io, json, numpy as np
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageFont
from scipy import ndimage as nd
HERE=Path(__file__).resolve().parent; P=str(HERE.parent)+'/'
m=json.load(open(P+'calm_floor.json')); N=json.load(open(P+'calm_floor_names.json')); I=np.array(Image.open(P+'calm_floor_data.png'))[...,0].astype(int)[::2,::2]; H,W=I.shape; pr=m['prov']; ix={p['c']:i+1 for i,p in enumerate(pr)}
n0=next((i for i,a in enumerate(N['at']) if len(a)>5),len(N['at'])); N['words'],N['at']=N['words'][:n0],N['at'][:n0]
# two names too long for the short way across their space: in two lines there. The last figure, 0: not there from the south
ALT={'naf':'NORTH\nAFRICA','wes':'Western\nMediterranean'}; twin={}
for i in range(n0):
    w=N['words'][i]; c=pr[w[2]]['c']
    if c in ALT: twin[i]=len(N['words']); N['words'].append([ALT[c],*w[1:]]); N['at'].append([*N['at'][i],0])
sea=np.array([1]+[p['sea'] for p in pr]+[0]*(255-len(pr)),bool)
def font(f): t=TTFont(HERE.parents[2]/f'web/Parley.Web/wwwroot/villa/fonts/libre-caslon-condensed-latin-600-{f}.woff2'); t.flavor=None; b=io.BytesIO(); t.save(b); b.seek(0); return ImageFont.truetype(b,200)
F=[font('italic'),font('normal')]; CAP=.70; STEPS=[[.0190,.0142,.0106,.0086,.0074],[.0160,.0116,.0092,.0078,.0069]]
yy,xx=np.mgrid[0:H,0:W]; box=lambda x,y,w,h:(abs(xx-x*W)<w*W)&(abs(yy-y*H)<h*W)
K=.80*1.3; stars=np.zeros(I.shape,bool); body=stars.copy(); ships=stars.copy(); low=stars.copy(); low[round(.87*H):]=True
for p in pr:
    w,h=(.0215*K,.0125*K) if p['sea'] else (.0178*K,.0150*K); u,v=p['u'][:2]; body|=box(u,v,w,h)
    if 's' in p: stars|=box(*p['s'],.0062,.0062)
for c,d in m['docks'].items():
    t=d[2]; X,Y=(xx/W-d[0]),(yy/H-d[1])*H/W; a,b=-np.sin(t)*X+np.cos(t)*Y,np.cos(t)*X+np.sin(t)*Y; ships|=(abs(a)<.0120)&(abs(b)<.0058)
WIDE,RIM,DROP=3.4,.72,1.66-.885 # the table: how wide its board is, from its edge to the reader's eye, how far the eye is above it
CODES=[pr[w[2]]['c'] for w in N['words']]; sums=lambda a:np.pad(np.cumsum(np.cumsum(a.astype(float),0),1),((1,0),(1,0)))
def side(name,turn):                                           # the board is turned until the reader stands below it
    J,ST,BO,LOW=(np.rot90(q,turn) for q in (I,stars|ships,body|ships,low)); h_,w_=J.shape; taken=np.zeros(J.shape,bool); out={}; bad=[]; lee=np.zeros(J.shape,bool)
    for k in range(2,int(.022*W),2): lee|=np.roll(BO,-k,0)     # what a piece hides: the ground behind it
    lee&=~BO
    for i in sorted([i for i in range(n0) if i not in twin or turn in(0,2)]+[twin[i] for i in twin if turn not in(0,2)],key=lambda i:(I==ix[CODES[i]]).sum()):
        t,land=N['words'][i][:2]; e0,sp=N['at'][i][2],N['at'][i][4]; own=J==ix[CODES[i]]
        if CODES[i]=='nap': own=own&~LOW
        if turn==0: out[i]=[*N['at'][i][:2],e0]; continue
        L=t.split('\n'); ok=own|(sea[J]&bool(land)); T=[sums(z) for z in (~ok,~own,ST,BO,lee,taken)]; best=None; ys,xs=np.nonzero(nd.binary_dilation(own,iterations=12)); k=(ys%3==0)&(xs%3==0); ys,xs=ys[k],xs[k]; my,mx=np.argwhere(own).mean(0)
        for e in [e0]+[s for s in STEPS[land] if s<e0-1e-5]:
            w=max(sum(F[land].getlength(c) for c in l)/200*e+sp*e*(len(l)-1) for l in L); h=e*(CAP+1.12*(len(L)-1)); w2,h2=(w/2+.0016)*W,(h/2+.0016)*W
            a,b,l,r=(np.round(q).astype(int) for q in (ys-h2,ys+h2,xs-w2,xs+w2)); g=(a>8)&(b<h_-9)&(l>8)&(r<w_-9); a,b,l,r=(np.clip(q,0,n) for q,n in ((a,h_),(b,h_),(l,w_),(r,w_))); f=[(z[b,r]-z[a,r]-z[b,l]+z[a,l])/(4*w2*h2) for z in T]
            cost=f[0]*40+f[1]*2.4+f[2]*14+f[3]*18+f[4]*7+f[5]*40+np.hypot(xs-mx,ys-my)/W*6+(1-e/e0)*1.6+(~g)*99
            j=cost.argmin()
            if best is None or cost[j]<best[0]: best=(float(cost[j]),int(xs[j]),int(ys[j]),e,w2,h2,[round(float(q[j]),2) for q in f])
        c,x,y,e,w2,h2,f=best; taken[max(0,int(y-h2)):int(y+h2)+1,max(0,int(x-w2)):int(x+w2)+1]=True; X,Y={2:(W-1-x,H-1-y),-1:(y,H-1-x),1:(W-1-y,x)}[turn]; out[i]=[round((X+.5)/W,4),round((Y+.5)/H,4),e]
        if f[0]>.01 or f[2]>.01 or f[3]>.02 or f[5]>.01 or f[1]>.5: bad.append((CODES[i],round(c,2),f))
    # then they grow where there is room, and the farther away they lie the taller they get, like letters on a road
    boxes={}; free=lambda q,r:float(q[r].mean()) if q[r].size else 1.
    for i,(X,Y,e) in out.items():
        x,y={0:(X*W,Y*H),2:(W-1-X*W,H-1-Y*H),-1:(H-1-Y*H,X*W),1:(Y*H,W-1-X*W)}[turn]; boxes[i]=[x,y,e,1.]
    def area(i,x,y,e,t): L=N['words'][i][0].split('\n'); land,sp=N['words'][i][1],N['at'][i][4]; w=max(sum(F[land].getlength(c) for c in l)/200*e+sp*e*(len(l)-1) for l in L)/2+.0012; h=e*t*(CAP+1.12*(len(L)-1))/2+.0012; return slice(max(0,int(y-h*W)),int(y+h*W)+1),slice(max(0,int(x-w*W)),int(x+w*W)+1)
    mark=np.zeros(J.shape,np.int16)
    for i,b in boxes.items(): mark[area(i,*b)]=i+1
    for i in sorted(boxes,key=lambda i:boxes[i][1]):             # the farthest first
        x0,y0,e0,_=boxes[i]; land=N['words'][i][1]; own=J==ix[CODES[i]]; alien=~(own|(sea[J]&bool(land))); r0=area(i,x0,y0,e0,1); was=[free(q,r0) for q in (alien,~own,ST,BO,lee)]
        # a flat board 3.4 m wide, 88 cm high, eyes 1.66 m high
        far=(h_-y0)/W*WIDE+RIM; drop=DROP; sin=drop/np.hypot(drop,far); most=min(2.9,max(1.,.95/sin)); best=(1.,x0,y0,e0,1.)
        for g in (1,1.12,1.25,1.4,1.6):
            if not land and g*e0>.0250 or land and g*e0>.0205: continue
            for t in (1,1.15,1.3,1.45,1.6,1.8,2.0,2.3,2.6,2.9):
                if t>most: break
                if g*g*t<=best[0]*1.02: continue
                for dx,dy in [(0,0)]+[(a,b) for b in (-3,3,-6,6,-9,9) for a in (0,-4,4)]+[(a,0) for a in (-5,5)]:
                    r=area(i,x0+dx,y0+dy,e0*g,t); L=[free(q,r) for q in (alien,~own,ST,BO,lee)]; a,b=r
                    if a.start<9 or b.start<9 or a.stop>h_-9 or b.stop>w_-9 or L[0]>was[0]+.004 or L[1]>was[1]+.06 or L[2]>was[2]+.008 or L[3]>was[3]+.008 or L[4]>was[4]+.10: continue
                    if np.any((mark[r]>0)&(mark[r]!=i+1)): continue
                    best=(g*g*t,x0+dx,y0+dy,e0*g,t); break
        _,x,y,e,t=best; mark[mark==i+1]=0; mark[area(i,x,y,e,t)]=i+1; X,Y={0:(x,y),2:(W-1-x,H-1-y),-1:(y,H-1-x),1:(W-1-y,x)}[turn]; out[i]=[round(X/W,4),round(Y/H,4),round(e,5),t]
    print('  grown',sum(v[2]>boxes[i][2]*1.01 for i,v in out.items()),'taller',sum(v[3]>1 for v in out.values()),'of',len(out))
    print(name,'smaller:',[CODES[i] for i in out if out[i][2]<N['at'][i][2]-1e-5]); print('  tight [other land, off its own, star, piece, hidden behind a piece, name]:',*bad,sep='\n  '); return [out.get(i,[*N['at'][i][:2],0,1]) for i in range(len(CODES))]
N['from']={'s':side('south',0),'n':side('north',2),'e':side('east',-1),'w':side('west',1)}; N.pop('back',None)
# `short`: the same once more for whoever wants large letters: a name that would be too small from that side is its three-letter code there, as large as its country allows.
# Large enough is TELL, in minutes of arc: about seven dots of a headset with 25 dots to a degree.
TELL=18.5; GOAL=25.; n1=len(N['words']); N['words']+=[[p['c'].upper(),0 if p['sea'] else 1,i] for i,p in enumerate(pr)]; N['at']+=[[*p['u'][:2],.02,0,.03,0] for p in pr]
for l in N['from'].values(): l+=[[*a[:2],0,1] for a in N['at'][n1:]]
def half(i,e,t):
    L=N['words'][i][0].split('\n'); land,sp=N['words'][i][1],N['at'][i][4]; return (max(sum(F[land].getlength(c) for c in l)/200*e+sp*e*(len(l)-1) for l in L)/2+.0016)*W,(e*t*(CAP+1.12*(len(L)-1))/2+.0018)*W
def short(name,turn,full):
    J,ST,BO=(np.rot90(q,turn) for q in (I,stars|ships,body|ships)); h_,w_=J.shape; lee=np.zeros(J.shape,bool)
    for k in range(2,int(.022*W),2): lee|=np.roll(BO,-k,0)
    lee&=~BO; to=lambda X,Y:{0:(X*W,Y*H),2:(W-1-X*W,H-1-Y*H),-1:(H-1-Y*H,X*W),1:(Y*H,W-1-X*W)}[turn]; back=lambda x,y:{0:(x,y),2:(W-1-x,H-1-y),-1:(y,H-1-x),1:(W-1-y,x)}[turn]
    def sees(x,y,e,t): z=(h_-y)/W*WIDE+RIM; d=[z*z+((x-w_/2)/W*WIDE-o*w_/W*WIDE/2)**2+DROP**2 for o in (-.6,0,.6)]; return CAP*e*t*WIDE*DROP/np.median(d,axis=0)*3437.7
    taken=np.zeros(J.shape,np.int16); out=[list(l) for l in full]; todo=[]
    def box_(i,x,y,e,t): w2,h2=half(i,e,t); return slice(max(0,int(y-h2)),int(y+h2)+1),slice(max(0,int(x-w2)),int(x+w2)+1)
    for i,(X,Y,e,t) in enumerate(full):
        if not e: continue
        x,y=to(X,Y)
        if sees(x,y,e,t)<TELL: todo.append(i); out[i][2]=0
        else: taken[box_(i,x,y,e,t)]=i+1
    todo.sort(key=lambda i:(J==ix[CODES[i]]).sum()); bad=[]
    for i in todo:                                             # the smallest country first: it has the least choice
        c=N['words'][i][2]; j=n1+c; land=N['words'][j][1]; own=J==c+1; S_=[sums(z) for z in (~(own|(sea[J]&bool(land))),~own,ST,BO,lee,taken>0)]; ys,xs=np.nonzero(nd.binary_dilation(own,iterations=14)); k=(ys%2==0)&(xs%2==0); ys,xs=ys[k],xs[k]; my,mx=np.argwhere(own).mean(0); best=None
        for e in (.036,.032,.028,.0245,.0215,.019,.0165,.0145,.0125):
            for t in (1,1.2,1.45,1.7,2.0,2.4):
                w2,h2=half(j,e,t); a,b,l,r=(np.round(q).astype(int) for q in (ys-h2,ys+h2,xs-w2,xs+w2)); g=(a>8)&(b<h_-9)&(l>8)&(r<w_-9); a,b,l,r=(np.clip(q,0,n) for q,n in ((a,h_),(b,h_),(l,w_),(r,w_))); f=[(z[b,r]-z[a,r]-z[b,l]+z[a,l])/(4*w2*h2) for z in S_]
                big=sees(xs,ys,e,t); cost=np.maximum(0,f[0]-.02)*60+np.maximum(0,f[1]-(.55 if land else .12))*14+f[1]*1.2+f[2]*24+f[3]*45+f[4]*9+(f[5]>0)*12+f[5]*40+np.hypot(xs-mx,ys-my)/W*8+np.maximum(0,GOAL-big)/GOAL*9+np.maximum(0,big-GOAL*1.3)*.05+(t-1)*.35+(~g)*99
                q=cost.argmin()
                if best is None or cost[q]<best[0]: best=(float(cost[q]),int(xs[q]),int(ys[q]),e,t,[round(float(v[q]),2) for v in f],float(big[q]))
        c_,x,y,e,t,f,big=best; taken[box_(j,x,y,e,t)]=j+1; X,Y=back(x,y); out[j]=[round(X/W,4),round(Y/H,4),e,t]
        if f[5]>0 or f[0]>.04 or f[2]>.02 or f[3]>.03 or big<TELL: bad.append((N['words'][j][0],round(c_,1),f,round(big)))
    print(name,'short:',len(todo),'  tight [other land, off its own, star, piece, behind a piece, name], size:',*bad,sep='\n  '); return out
N['short']={k:short(k,t,N['from'][k]) for k,t in (('s',0),('n',2),('e',-1),('w',1))}
used=[i for i in range(len(N['words'])) if i<n1 or any(l[i][2] for l in N['short'].values())]; N['words'],N['at']=[N['words'][i] for i in used],[N['at'][i] for i in used]
for q in ('from','short'): N[q]={k:[l[i] for i in used] for k,l in N[q].items()}
json.dump(N,open(P+'calm_floor_names.json','w'),ensure_ascii=False,separators=(',',':'))
