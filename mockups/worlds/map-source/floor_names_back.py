"""The names of calm_floor once more, for a table on which they turn towards whoever reads them (airship, ship_table.js; its pieces are 15% larger): one place for each of its four sides. From the south they lie as on the floor board.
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
K=.80*1.15; stars=np.zeros(I.shape,bool); body=stars.copy(); ships=stars.copy(); low=stars.copy(); low[round(.87*H):]=True
for p in pr:
    w,h=(.0215*K,.0125*K) if p['sea'] else (.0178*K,.0150*K); u,v=p['u'][:2]; body|=box(u,v,w,h)
    if 's' in p: stars|=box(*p['s'],.0062,.0062)
for c,d in m['docks'].items():
    t=d[2]; X,Y=(xx/W-d[0]),(yy/H-d[1])*H/W; a,b=-np.sin(t)*X+np.cos(t)*Y,np.cos(t)*X+np.sin(t)*Y; ships|=(abs(a)<.0120)&(abs(b)<.0058)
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
        far=(h_-y0)/W*4.6+.57; y3=.20*(1-(1-min(1,abs(2*y0/h_-1))**2)*(1-min(1,abs(2*x0/w_-1))**2)); drop=1.11-y3; sin=drop/np.hypot(drop,far)+.10*(y0<h_*.35); most=min(2.0,max(1.,.80/sin)); best=(1.,x0,y0,e0,1.)
        for g in (1,1.12,1.25,1.4):
            if not land and g*e0>.0200 or land and g*e0>.0165: continue
            for t in (1,1.15,1.3,1.45,1.6,1.8,2.0):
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
N['from']={'s':side('south',0),'n':side('north',2),'e':side('east',-1),'w':side('west',1)}; N.pop('back',None); json.dump(N,open(P+'calm_floor_names.json','w'),ensure_ascii=False,separators=(',',':'))
