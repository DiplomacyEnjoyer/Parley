"""Where the names, the stars, the pieces and the harbours lie on the floor board (calm_floor, made by floor_map.py): lettered like an atlas.

    python3 floor_names.py            (after floor_map.py; a few seconds; needs numpy, scipy, pillow, fonttools, brotli)

The order matters. First every name is laid on the empty map: level, in the middle of its space, in one of a few sizes with a fixed letter-spacing for
each. Only a space too narrow for that carries its name along its own shape. Then the fleets' harbours, along each land's own
shore and off the names; then, for every space, the star (right below the name where it can) and the piece (right above it). Whatever comes and goes makes way for what stays.

Reads ../calm_floor.json and _data.png. Writes the spots of stars (s) and pieces (u) and the harbours (docks) into ../calm_floor.json, and ../calm_floor_names.json:
{fixed: 1, words: [[text, land?, province], ...], at: [[u, v, size, turned, letter-spacing], ...], stars: radius}, sizes in parts of the board's width, spacing in parts of the size."""
import io, json, sys, numpy as np
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
HERE=Path(__file__).resolve().parent; P=str(HERE.parent)+'/'; SRC=sys.argv[1] if len(sys.argv)>1 else P+'calm_floor'
m=json.load(open(SRC+'.json')); I=np.array(Image.open(SRC+'_data.png'))[...,0].astype(int)[::2,::2]; H,W=I.shape; pr=m['prov']; D=H/W
sea=np.array([1]+[p['sea'] for p in pr]+[0]*(255-len(pr)),bool); word=[p['n'] for p in pr]
def font(f):                               # the page's own map lettering (woff2 needs brotli)
    t=TTFont(HERE.parents[2]/f'web/Parley.Web/wwwroot/villa/fonts/libre-caslon-condensed-latin-600-{f}.woff2'); t.flavor=None; b=io.BytesIO(); t.save(b); b.seek(0); return ImageFont.truetype(b,200)
F={'land':font('normal'),'sea':font('italic')}; CAP=.70
# a few fixed sizes by rank: (em, letter-spacing)
LAND=[(.0160,.42),(.0116,.22),(.0092,.12),(.0078,.05),(.0069,.03)]; SEA=[(.0190,.34),(.0142,.22),(.0106,.12),(.0086,.05),(.0074,.03)]
def width(f,t,e,sp): return sum(F[f].getlength(c) for c in t)/200*e+sp*e*(len(t)-1)
def arc(w,b,n=11):  # points along the middle line of a name: along, across (down positive), slope
    u=np.linspace(-1,1,n); return u*w/2, b*w*(u*u-1/3), np.arctan(4*b*u)
AN=np.radians([0,-8,8,-16,16,-24,24,-33,33,-42,42,-52,52,-62,62,-74,74,-86,86]); BE=[0,-.05,.05,-.1,.1]
def place(i,far,f,L,e,sp,bend,over=False):
    own=I==i+1
    if pr[i]['c']=='nap': own[round(.87*H):]=False   # on the mainland, not on Sicily
    ys,xs=np.nonzero(own); k=(ys%3==0)&(xs%3==0); ys,xs=ys[k],xs[k]; ws=[width(f,q,e,sp) for q in L]; lead=e*1.12
    d=np.maximum(0,far)[own]; Y,X=np.nonzero(own); wt=d**1.2; mx,my=np.average(X,weights=wt),np.average(Y,weights=wt); best=None
    for a in (AN if len(L)==1 and bend else AN[:1]):
        for b in (BE if len(L)==1 and bend else BE[:1]):
            pts=[]
            for n,w in enumerate(ws):
                s,t,_=arc(w,b); t=t+(n-(len(L)-1)/2)*lead
                for o in (-.5,.5): pts.append(np.stack([s,t+o*e*CAP]))
            q=np.concatenate(pts,1); c,s=np.cos(a),np.sin(a); qx=(q[0]*c-q[1]*s)*W; qy=(q[0]*s+q[1]*c)*W
            yy=np.round(ys[:,None]+qy).astype(int); xx=np.round(xs[:,None]+qx).astype(int); out=(yy<9)|(yy>=H-9)|(xx<9)|(xx>=W-9); v=far[np.clip(yy,0,H-1),np.clip(xx,0,W-1)]; v=np.where(out,-30,v)/W
            mn=v.min(1); av=np.minimum(v,.012).mean(1); g=np.minimum(mn,.0085)*3.2+np.minimum(mn,.002)*6+av*.8-np.hypot(xs-mx,ys-my)/W*.42-.012*(abs(a)/1.57)**.6*(a!=0)-abs(b)*.05
            if over: g=g+.10*own[np.clip(yy,0,H-1),np.clip(xx,0,W-1)].mean(1)
            j=g.argmax()
            if best is None or g[j]>best[0]: best=(float(g[j]),float(xs[j]),float(ys[j]),float(a),b,float(mn[j]))
    return best
out={}
BRITAIN='cly edi lvp yor wal lon'.split(); ALONG=[]   # the six of Britain in one size; a gulf's name lies along it
NUDGE={'rom':(.0035,.0085)}   # makes room for the tank of Tuscany
LEVEL,TIGHT=.0030,.0016
for i,p in enumerate(pr):
    s=bool(p['sea']); own=I==i+1; far=nd.distance_transform_edt(np.pad(own,1))[1:-1,1:-1]; far=far-nd.distance_transform_edt(~own); area=own.sum()/W/W; free=own|sea[I]; shore=nd.distance_transform_edt(np.pad(free,1))[1:-1,1:-1]-nd.distance_transform_edt(~free); t=word[i]; ww=t.split(' '); f='sea' if s else 'land'; S=SEA if s else LAND; cap=lambda L:[q if s else q.upper() for q in L]
    splits=[[t]]+[[' '.join(ww[:k]),' '.join(ww[k:])] for k in range(1,len(ww))]+([ww] if len(ww)==3 else []); rank=3 if p['c'] in BRITAIN+['hel'] else (0 if area>.020 else 1 if area>.0085 else 2) if not s else (1 if area>.016 else 2); found=None
    # level where the space allows it, if need be smaller; the name of a land too narrow for that reaches out over the water (2), that of a gulf follows its shape (1)
    tries=[(r,0) for r in range(rank,len(S)) if p['c'] not in ALONG]+([(r,1) for r in range(max(rank,2),len(S))] if s else [(r,2) for r in range(max(rank,2),len(S))])
    for r,bend in tries:
        c=[(place(i,shore if bend==2 else far,f,cap(L),*S[r],bend==1,bend==2),L) for L in splits]; b,L=max(c,key=lambda z:min(z[0][5],LEVEL)*8+z[0][0]-(0 if s else .03*(len(z[1])-1)))
        if found is None or b[5]>found[0][5]+.001: found=(b,cap(L),r); over=bend==2
        if b[5]>(LEVEL if not bend and r<2 else TIGHT if r<3 else .0009): break
    b,L,r=found; du,dv=NUDGE.get(p['c'],(0,0)); b=(b[0],b[1]+du*W,b[2]+dv*W,*b[3:]); out[i]=dict(c=p['c'],L=L,r=r,x=b[1],y=b[2],a=b[3],b=b[4],mn=b[5],f=f,sea=s,area=area,over=over)
print('tight:',[(o['c'],o['r'],round(o['mn']*1000,1)) for o in out.values() if o['mn']<.0015])
print('over the water:',[o['c'] for o in out.values() if o['over']]); print('slant:',[(o['c'],round(np.degrees(o['a'])),o['b']) for o in out.values() if o['a'] or o['b']])
from collections import Counter; print(Counter((o['sea'],o['r']) for o in out.values()))

# ---- then the stars and the pieces, round the finished names
K=.80; PIECE=(.0356*K,.0300*K); FLEET=(.0428*K,.0300*K); STAR=.0110; LONG,BROAD=.0265*.8*K,.0120*.8*K
yy,xx=np.mgrid[0:H,0:W]; ink=np.zeros(I.shape,bool)
def strip(o,pad=0.):
    e,sp=(SEA if o['sea'] else LAND)[o['r']]; z=np.zeros(I.shape,bool)
    for k,t in enumerate(o['L']):
        w=width(o['f'],t,e,sp)+2*pad; X=(xx-o['x'])/W; Y=(yy-o['y'])/W; c,s=np.cos(o['a']),np.sin(o['a']); al=X*c+Y*s; ac=-X*s+Y*c-(k-(len(o['L'])-1)/2)*e*1.12-o['b']*w*((al/(w/2))**2-1/3); z|=(abs(al)<w/2)&(abs(ac)<e*CAP/2+pad)
    return z
for o in out.values(): ink|=strip(o,.0030)
def ship(x,y,t,g=0): X,Y=(xx/W-x),(yy/H-y)*D; a,b=-np.sin(t)*X+np.cos(t)*Y,np.cos(t)*X+np.sin(t)*Y; return (abs(a)<LONG+g)&(abs(b)<BROAD+g)
sums=lambda a:np.pad(np.cumsum(np.cumsum(a.astype(np.int64),0),1),((1,0),(1,0)))
def share(T,y,x,w,h):
    k=lambda v,n:np.clip(np.round(v).astype(int),0,n); a,b,l,r=k(y-h*W/2,H),k(y+h*W/2,H),k(x-w*W/2,W),k(x+w*W/2,W); return (T[b,r]-T[a,r]-T[b,l]+T[a,l])/(w*h*W*W)
# ---- harbours: a straight piece of the land's own shore, in the right water, clear of names and of each other
wet=sea[I]; ix={p['c']:i+1 for i,p in enumerate(pr)}
WATER = {'lon': ['nth'], 'tus': ['tys', 'lyo'], 'apu': ['ion'], 'bre': ['mao'], 'spa': ['mao'], 'spa/sc': ['lyo', 'wes'], 'bul': ['bla'], 'bul/sc': ['aeg'], 'stp': ['bot'], 'stp/nc': ['bar'], 'kie': ['hel', 'nth'], 'den': ['ska', 'nth', 'hel'], 'mar': ['lyo'], 'tun': ['wes', 'tys', 'ion']}   # which water, where there is a choice; the lands with two coasts have a harbour on each
def harbours(c):                                               # along a straight piece of the land's own shore, in that water: a list of (how bad, x, y, turned, what)
    land = I == ix[c.split('/')[0]]; edge = nd.distance_transform_edt(~((I != ix[c.split('/')[0]]) & ~wet)); my, mx = np.argwhere(land).mean(0) / W; box = nd.find_objects(land.astype(int))[0]; w = tuple(slice(max(0, b.start - 40), b.stop + 40) for b in box); oy, ox = w[0].start, w[1].start; d, (ny, nx) = nd.distance_transform_edt(~land[w], return_indices=True); J = I[w]
    touch = np.unique(J[nd.binary_dilation(land[w], iterations=2) & wet[w]]); near = lambda far, more: np.argwhere(np.isin(J, [ix[a] for a in WATER[c]] if c in WATER else touch[touch > 0]) & (d > BROAD * W * 1.02) & (d < BROAD * W * far) & (d < edge[w] - more)); C = next((q for q in (near(1.9, 1), near(3, 0)) if len(q) > 3), np.argwhere(np.isin(J, [ix[a] for a in WATER.get(c, [])]) & (d < .06 * W))); narrow = not len(near(3, 0)); a, b = np.meshgrid(np.linspace(-LONG, LONG, 21), np.linspace(-BROAD, BROAD, 7)); out = []
    if c == 'spa': C = C[(oy + C[:, 0]) / H < .76]             # its north coast, not the strait
    if c == 'yor': C = C[(oy + C[:, 0]) / W < .345]            # its north, so that its name and its tank have room beside the harbour of London
    # `narrow`: at the end of a gulf that has no room along the shore (St Petersburg) a ship points at the shore
    for y, x in C[::max(1, len(C) // 700)]:
        for da in np.radians([60, 75, 90, 105, 120] if narrow else [-30, -15, 0, 15, 30]):
            q = np.arctan2(ny[y, x] - y, nx[y, x] - x) + da; at = lambda a, b: (np.round(oy + y + (a * np.cos(q) + b * np.sin(q)) * W).astype(int), np.round(ox + x + (-a * np.sin(q) + b * np.cos(q)) * W).astype(int)); Y, X = at(a, b)
            if Y.min() < 4 or X.min() < 4 or Y.max() > H - 5 or X.max() > W - 5: continue
            Q = at(a[0], np.full(21, BROAD + .009)); g = I[Q[0].clip(0, H - 1), Q[1].clip(0, W - 1)]; own = (g == ix[c.split('/')[0]]).mean(); other = (~sea[g]).mean() - own; out.append(((5 * (1 - wet[Y, X].mean()) - 2 * own + 1.5 * other + 120 * ink[Y, X].mean() if not narrow else 12 * (1 - wet[Y, X].mean()) + 90 * d[y, x] / W + 120 * ink[Y, X].mean()) + 4 * np.hypot((ox + x) / W - mx, (oy + y) / W - my), (ox + x) / W, (oy + y) / W, float(q), own))
    return sorted(out)
docks = sorted(json.load(open(P+'calm_gentle.json'))['docks']);   # the same lands, and coasts, as on the table
opts = {c: harbours(c) for c in docks}; assert all(opts.values()), [c for c in docks if not opts[c]]
hull = lambda o: np.array([[o[1] - t * LONG * np.sin(o[3]), o[2] + t * LONG * np.cos(o[3])] for t in (-.8, -.4, 0, .4, .8)])   # five points along a ship
hulls = {c: np.array([hull(o) for o in opts[c]]) for c in docks}; cost = {c: np.array([o[0] for o in opts[c]]) for c in docks}; pick = {c: 0 for c in docks}
def cramped(c, V): d = np.hypot(*np.moveaxis(hulls[c][:, None, :, None] - V[None, :, None], -1, 0)).min((2, 3)); return 600 * np.maximum(0, BROAD * 2 + .003 - d) + 40 * np.maximum(0, .045 - np.hypot(*np.moveaxis(hulls[c][:, None, 2] - V[None, :, 2], -1, 0)))
strait = cramped('lon', hulls['bel'])                          # London's options by Belgium's
for turn in range(12):                                         # and all of them away from each other; the two at the narrow strait are chosen together, or each would wait for the other to make room
    bad = lambda c, but: cost[c] + cramped(c, np.array([hulls[o][pick[o]] for o in docks if o not in but])).sum(1)
    for c in sorted(docks, key=lambda c: len(opts[c])):
        if c not in ('bel', 'lon'): pick[c] = int(bad(c, (c,)).argmin())
    both = bad('lon', ('lon', 'bel'))[:, None] + bad('bel', ('lon', 'bel'))[None] + strait; pick['lon'], pick['bel'] = map(int, np.unravel_index(both.argmin(), both.shape))
lie = {c: opts[c][pick[c]] for c in docks}
m['docks'] = {c: [round(float(v[1]), 4), round(float(v[2] / D), 4), round(v[3], 3), *([0] if v[4] < .2 else [])] for c, v in lie.items()}
docks=m['docks']; ports=np.zeros(I.shape,bool)
for v in docks.values(): ports|=ship(*v[:3])
print('names under a ship:',[(k,round(float((ship(*v[:3])&ink).sum()/ship(*v[:3]).sum()),2)) for k,v in docks.items() if (ship(*v[:3])&ink).any()])
ink[:]=False
for o in out.values(): ink|=strip(o,.0012)
bad=[]; busy=ink|ports
for i in sorted(range(len(pr)),key=lambda i:(I==i+1).sum()):
    p=pr[i]; o=out[i]; own=I==i+1; s=bool(p['sea']); pw,ph=FLEET if s else PIECE; lab,n=nd.label(own); own=lab==1+np.argmax(nd.sum(own,lab,range(1,n+1))); own=own&(xx>12)&(xx<W-12)&(yy>12)&(yy<H-12); ys,xs=np.nonzero(own); k=(ys%2==0)&(xs%2==0); ys,xs=ys[k].astype(float),xs[k].astype(float); O=sums(own&~busy); B=sums(busy); Z=sums(~sea[I]&(I!=i+1)); e=(SEA if s else LAND)[o['r']][0]
    gap=e*CAP/2+(len(o['L'])-1)*e*.56; flat=abs(o['a'])<.1; mid=(o['x'],o['y'])
    def cost(w,h,up):   # full marks right above the name (a piece) or right below it (a star), then as near to that as there is room
        v=np.maximum(0,.992-share(O,ys,xs,w,h))*(1.6 if up else 12)+share(B,ys,xs,w,h)*30+share(Z,ys,xs,w,h)*(4 if up else 0); ty=mid[1]+(-1 if up else 1)*(gap+h/2+.0028)*W; return v+np.hypot((xs-mid[0])*1.15,ys-(ty if flat else mid[1]))/W*2.0+(0 if not flat else .02*((ys>mid[1]) if up else (ys<mid[1])))
    A=cost(pw,ph,True)
    if 's' in p:
        Q=cost(STAR,STAR,False); a=np.argsort(A)[:500]; b=np.argsort(Q)[:500]; hit=(abs(xs[a][:,None]-xs[b][None])<(pw+STAR)/2*W+1)&(abs(ys[a][:,None]-ys[b][None])<(ph+STAR)/2*W+1); T=A[a][:,None]+Q[b][None]+hit*3; u,v=np.unravel_index(T.argmin(),T.shape); u,v=a[u],b[v]; o['s']=[xs[v],ys[v]]; p['s']=[round((xs[v]+.5)/W,4),round((ys[v]+.5)/H,4)]; busy[int(ys[v]-STAR*W/2):int(ys[v]+STAR*W/2)+1,int(xs[v]-STAR*W/2):int(xs[v]+STAR*W/2)+1]=True
        if A[u]>.25 or Q[v]>.2: bad.append((p['c'],round(float(A[u]),2),round(float(Q[v]),2)))
    else:
        u=A.argmin()
        if A[u]>.25: bad.append((p['c'],round(float(A[u]),2)))
    o['u']=[xs[u],ys[u]]; p['u']=[round((xs[u]+.5)/W,4),round((ys[u]+.5)/H,4)]; busy[max(0,int(ys[u]-ph*W/2)):int(ys[u]+ph*W/2)+1,max(0,int(xs[u]-pw*W/2)):int(xs[u]+pw*W/2)+1]=True
print('look at:',bad); m|=dict(piece=.928,mark=.7); m['docks']={k:[round(float(x),4) for x in v[:3]]+list(v[3:]) for k,v in docks.items()}; m|=dict(piece=.928)
for p in pr:
    if p['c']=='vie': p['u']=[.5400,.6455] # by hand: seen from a table's southern side, the piece reached into the V of VIENNA
json.dump(m,open(SRC+'.json','w'),separators=(',',':'),ensure_ascii=False)
O=[out[i] for i in range(len(pr))]; json.dump(dict(fixed=1,words=[['\n'.join(o['L']),0 if o['sea'] else 1,i] for i,o in enumerate(O)],at=[[round((o['x']+.5)/W,4),round((o['y']+.5)/H,4),(SEA if o['sea'] else LAND)[o['r']][0],round(o['a'],3),(SEA if o['sea'] else LAND)[o['r']][1]] for o in O],stars=.0048),open(SRC+'_names.json','w'),separators=(',',':'),ensure_ascii=False)
