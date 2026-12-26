import json,math,random
from shapely.geometry import Polygon,LineString,Point,box,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
random.seed(7)
G=json.loads(open('real-map.js').read()[len('window.GEO='):-1])
pts=lambda q:[(q[i]/100,q[i+1]/100) for i in range(0,len(q),2)]
polys=lambda g:[] if g.is_empty else [g] if g.geom_type=='Polygon' else [p for h in getattr(g,'geoms',[]) for p in polys(h)]
q=lambda cs:[v for x,z in cs for v in (round(x*100),round(z*100))]
ring=lambda p:q(list(p.exterior.coords)[:-1])
ZM=[(-230,-122),(-179,-93),(-164,-83),(-146,-71),(-70,-37),(-28,-7),(0,12),(20,25),(45,41),(55,50),(66,67),(76,81),(91,97),(150,150)]
XM=[(-230,.74),(-70,.76),(-28,.8),(0,.86),(45,1.0),(55,1.3),(66,1.5),(150,1.5)]
def lerp(T,v):
    for (a,b),(c,d) in zip(T,T[1:]):
        if v<=c:return b+(d-b)*(v-a)/(c-a)
    return T[-1][1]+(v-T[-1][0])*.8 if T is ZM else T[-1][1]
KZ,KX=.88,.87
W=lambda x,z:(x*lerp(XM,z)*KX,lerp(ZM,z)*KZ)
dens=lambda c,s=1.2:[p for a,b in zip(c,c[1:]) for n in [max(1,int(math.dist(a,b)/s))] for k in range(n) for p in [(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n)]]
wp=lambda ps:Polygon([W(*p) for p in dens(ps+[ps[0]])]).buffer(0)
# hero places: anchor in true coordinates, scale, footprint, angle
I={'columbia':(-35.2,-163.6,1.25,5.4,6.6,0),'guggenheim':(3.6,-117.3,1.9,3.4,2.8,0),'amnh':(-24.4,-101.6,1.12,5.4,5,0),'lincoln':(-29.9,-77.5,1.12,5.6,5,0),'fordham':(-29.6,-74.5,1.15,4.6,2.3,0),'waterline':(-41.2,-71.2,1.35,3.7,3.7,0),'columbus':(-20.6,-71.6,1.35,5.8,3.7,0),'rockefeller':(-7.6,-54,1.15,6.6,5.2,0),'timessq':(-13.5,-49,1.5,1.7,2.2,0),'bryant':(-8.2,-40.5,1.2,6.3,3.5,0),'grandcentral':(3.4,-52,1.3,3.5,5.2,0),'chrysler':(5.6,-43,1.75,2.7,2.7,0),'newyorker':(-22.6,-30.3,1.75,2.7,2.7,0),'empire':(-7.6,-25,1.45,4.5,2.2,0),'flatiron':(-4.3,-10.8,1.8,2.2,3.4,0),'union':(0,0,1.6,4.4,5,0),'whitney':(-31,7.6,1.6,3.2,2.2,-25),'washington':(-3,14.5,1.5,5.4,4.8,0),'nyu':(-2.8,18.4,1.6,2.5,2.3,4),'tompkins':(15.6,17,1.5,4.8,4.6,0),'les':(12,38,1.8,2.5,2.2,8),'cityhall':(2.1,57.6,1.7,5.6,5.4,5),'pace':(5.9,60,1.25,4.7,2,23),'spruce':(4.75,61.4,1.5,2,2,22),'beekman':(2.2,62,1.7,2,1.6,19),'fulton':(3.5,67.5,1.7,2.3,2.3,5),'oculus':(-5.6,66,1.5,4.4,3,9),'wtc':(-8.8,62.2,1.75,2.9,2.9,0),'memorial':(-9.2,65.9,1.35,2.5,5,0),'nyse':(.8,73.6,1.9,2.2,2.1,0),'battery':(-3,84.5,1.9,8,5.4,0)}
L={k:[*W(v[0],v[1])] for k,v in I.items()};A={k:tuple(v) for k,v in L.items()}
sz={k:(abs(v[3]*math.cos(math.radians(v[5])))+abs(v[4]*math.sin(math.radians(v[5]))),abs(v[4]*math.cos(math.radians(v[5])))+abs(v[3]*math.sin(math.radians(v[5])))) for k,v in I.items()}
R={r[0]:pts(r[3]) for r in G['roads']}
road=lambda n,z0=-999,z1=999:[W(*p) for p in dens(R[n]+[R[n][-1]],4) if z0<=p[1]<=z1]
def smooth(p,t=.5):return list(LineString(p).simplify(t).coords)
zs=lambda n:lerp(ZM,sum(p[1] for p in R[n])/len(R[n]))
BW=[(x-4.6*math.exp(-((z+11)/7)**2),z) for x,z in road('Broadway',-179,82)]
RD={'Broadway':(smooth(BW,.5),1),'Amsterdam Av':(smooth(road('Amsterdam Av',-176,-73)+road('10 Av',-70,-6),.6),-1),'5 Av':(smooth([(x+1.3,z) for x,z in road('5 Av',-176,3)]+[(-1.2,10.5),(-1.2,14)],.5),1),'3 Av':(smooth(road('3 Av',-176,14)+road('Bowery',18,42)+[(11,37.500),(11,42)],.6),-1)}
park=box(-16,-62,-3.8,-34);OFF={'57 St':2.6,'42 St':1.6}
for n,xs in (('57 St',(-26,23)),('42 St',(-27,22)),('14 St',(-16,31))):
    RD[n]=([(xs[0],zs(n)+OFF.get(n,0)),(xs[1],zs(n)+OFF.get(n,0))],0)
RD['Houston St']=([W(-26,20.5),W(8,20),W(40,22)],0);RD['Canal St']=([W(-20,37),W(2,45),W(16,48)],0);RD['Fulton St']=([(-3.6,54.500),(5,55.400),(20,58)],0)
RH,SW=.6,.8;NEED=RH+SW
def resample(p,st=1.4):
    l=LineString(p);n=max(2,round(l.length/st));return [[*l.interpolate(l.length*k/n).coords[0]] for k in range(n+1)]
RP={n:resample(p) for n,(p,_) in RD.items()};R0={n:[tuple(p) for p in v] for n,v in RP.items()}
parkbox=[-16,-62,-3.800,-34]
def bb(k):return (L[k][0]-sz[k][0]/2,L[k][1]-sz[k][1]/2,L[k][0]+sz[k][0]/2,L[k][1]+sz[k][1]/2)
def push(px,pz,b,need):   # vector that takes a point out of a box grown by need
    cx,cz=(b[0]+b[2])/2,(b[1]+b[3])/2;hx,hz=(b[2]-b[0])/2+need,(b[3]-b[1])/2+need;dx,dz=px-cx,pz-cz;ox,oz=hx-abs(dx),hz-abs(dz)
    if ox<=0 or oz<=0:return 0,0
    return (math.copysign(ox,dx or 1),0) if ox<oz else (0,math.copysign(oz,dz or 1))
for it in range(1600):
    mv=0;ks=list(L)
    for i,a in enumerate(ks):
        for b in ks[i+1:]:
            dx=L[b][0]-L[a][0];dz=L[b][1]-L[a][1];ox=(sz[a][0]+sz[b][0])/2+.55-abs(dx);oz=(sz[a][1]+sz[b][1])/2+.55-abs(dz)
            if ox>0 and oz>0:
                if ox<oz:t=math.copysign(ox*.3,dx or 1);L[a][0]-=t;L[b][0]+=t
                else:t=math.copysign(oz*.3,dz or 1);L[a][1]-=t;L[b][1]+=t
                mv+=min(ox,oz)
    for k in ks:
        x,z=push(L[k][0],L[k][1],parkbox,0);b=bb(k);ox=min(b[2],parkbox[2]+.9)-max(b[0],parkbox[0]-.9);oz=min(b[3],parkbox[3]+.9)-max(b[1],parkbox[1]-.9)
        if ox>0 and oz>0:
            if ox<oz:L[k][0]+=math.copysign(ox*.4,L[k][0]+9.9)
            else:L[k][1]+=math.copysign(oz*.4,L[k][1]+48)
            mv+=min(ox,oz)
    boxes=[(k,bb(k)) for k in ks]+[(None,parkbox)]
    for n,p in RP.items():
        for q_ in p:
            for k,b in boxes:
                x,z=push(q_[0],q_[1],b,NEED+.12)
                if x or z:
                    mv+=abs(x)+abs(z);q_[0]+=x*.3;q_[1]+=z*.3
                    if k:L[k][0]-=x*.12;L[k][1]-=z*.12
        ew=RD[n][1]==0
        for t in range(1,len(p)-1):
            for c in(0,1):p[t][c]+=((p[t-1][c]+p[t+1][c])/2-p[t][c])*.42+(R0[n][t][c]-p[t][c])*.004*(it<1100)
        for e,o in((0,1),(-1,-2)):
            c=1 if ew else 0;p[e][c]+=(p[o][c]-p[e][c])*.2
    if it<1100:
        for k in ks:L[k][0]+=(A[k][0]-L[k][0])*.006;L[k][1]+=(A[k][1]-L[k][1])*.006
lines={n:LineString(p) for n,p in RP.items()};park=box(*parkbox)
rects={k:affinity.rotate(box(L[k][0]-I[k][3]/2,L[k][1]-I[k][4]/2,L[k][0]+I[k][3]/2,L[k][1]+I[k][4]/2),I[k][5],origin=tuple(L[k])) for k in L}
print('residual',round(mv,2),'moved',{k:round(math.dist(L[k],A[k]),1) for k in L if math.dist(L[k],A[k])>2.5})
bad=[(k,n) for k in L for n,l in lines.items() if rects[k].distance(l)<NEED-.06];ov=[(a,b) for i,a in enumerate(L) for b in list(L)[i+1:] if rects[a].intersects(rects[b])];print('road clash',bad,'overlap',ov)
# soft island and flat neighbours
main=wp(pts(G['main'])).intersection(box(-99,-82.300,99,118));isl=unary_union([main.buffer(-1)]+[r.buffer(1.9) for r in rects.values()]);isl=isl.buffer(8).buffer(-13).buffer(6.4)
isl=max(polys(unary_union([isl]+[r.buffer(1.7) for r in rects.values()]).buffer(5).buffer(-8.5).buffer(3.5)),key=lambda p:p.area).simplify(.12)
print('island',[round(v) for v in isl.bounds],round(isl.area))
land=unary_union([wp(pts(p)) for p in G['land'] if Polygon(pts(p)).area>300]).difference(isl.buffer(9));land=land.buffer(6).buffer(-12).buffer(6)
land=[p.simplify(.2) for p in polys(land) if p.area>60]
# superblocks
for n in list(lines):
    l=lines[n].intersection(isl.buffer(-1.05));lines[n]=max([l] if l.geom_type=='LineString' else l.geoms,key=lambda g:g.length).simplify(.06)
rb=unary_union([l.buffer(RH,cap_style=2) for l in lines.values()]);sup=[p for p in polys(isl.buffer(-.9).difference(rb).buffer(-.6).buffer(.6)) if p.area>5]
walk=[Polygon(max(polys(p.buffer(-.32)),key=lambda g:g.area).exterior).simplify(.05) for p in sup]
names=list(lines);X=[]
for i,a in enumerate(names):
    for b in names[i+1:]:
        g=lines[a].intersection(lines[b])
        for pt in ([g] if g.geom_type=='Point' else [h for h in getattr(g,'geoms',[]) if h.geom_type=='Point']):
            it_=[]
            for m,o in((a,b),(b,a)):
                c=lines[m].project(pt);s0=c
                while s0>0 and lines[m].interpolate(s0).distance(lines[o])<1.65:s0-=.1
                s1=c
                while s1<lines[m].length and lines[m].interpolate(s1).distance(lines[o])<1.65:s1+=.1
                it_.append([names.index(m),s0,s1])
            X.append({k:[u,v] for k,u,v in it_})
ch=True
while ch:
    ch=False
    for i,a in enumerate(X):
        for b in X[i+1:]:
            if any(k in b and a[k][0]-2.3<b[k][1] and b[k][0]-2.3<a[k][1] for k in a):
                for k,(u,v) in b.items():a[k]=[min(u,a[k][0]),max(v,a[k][1])] if k in a else [u,v]
                X.remove(b);ch=True;break
        if ch:break
CW=[]
for c,x in enumerate(X):
    for r,(u,v) in x.items():
        l=lines[names[r]]
        for t in(u+.36,v-.36):
            if t<1 or t>l.length-1:continue
            p=l.interpolate(t);a=l.interpolate(t-.1);b=l.interpolate(t+.1);m=math.hypot(b.x-a.x,b.y-a.y);nx,nz=-(b.y-a.y)/m,(b.x-a.x)/m;e=[]
            for sg in(1,-1):
                w=Point(p.x+nx*sg*(RH+.32),p.y+nz*sg*(RH+.32));k=min(range(len(walk)),key=lambda k:walk[k].exterior.distance(w))
                if walk[k].exterior.distance(w)<.75:g=walk[k].exterior.interpolate(walk[k].exterior.project(w));e.append((g.x,g.y,k))
            if len(e)==2 and e[0][2]!=e[1][2]:CW.append([c,r,round(t,2),*[round(q,2) if i<2 else q for g in e for i,q in enumerate(g)]])
clear=lambda r:min((w.exterior.distance(r) if not w.exterior.intersects(r) else 0) for w in walk)
for k in list(rects):
    n_=0
    while clear(rects[k])<.3 and n_<14:
        a,b,kf,w,d,an=I[k];I[k]=(a,b,kf*.96,w*.96,d*.96,an);rects[k]=affinity.scale(rects[k],.96,.96);n_+=1
        near=min(walk,key=lambda w:w.exterior.distance(rects[k])).exterior;c=rects[k].centroid;p=near.interpolate(near.project(c));m=math.dist((c.x,c.y),(p.x,p.y)) or 1
        rects[k]=affinity.translate(rects[k],(c.x-p.x)/m*.08,(c.y-p.y)/m*.08);L[k]=[rects[k].centroid.x,rects[k].centroid.y]
    if n_:print('shrunk',k,n_,round(clear(rects[k]),2))
print('junctions',len(X),'crosswalks',len(CW),'worst landmark-to-pavement',round(min(min(w.exterior.distance(r) for w in walk) for r in rects.values()),2),[(k,round(min(w.exterior.distance(r) for w in walk),2)) for k,r in rects.items() if min(w.exterior.distance(r) for w in walk)<.35])
# bridges: shore to shore
def span(p,r):
    l=LineString([p,r]);a=l.intersection(isl);c=max([a] if a.geom_type=='LineString' else a.geoms,key=lambda g:g.length).coords[-1] if not a.is_empty else p;w=[g for g in (lambda v:[v] if v.geom_type=='LineString' else list(v.geoms))(l.intersection(unary_union(land)))];e=w[0].coords[0];return q([c,e])
def ext(a,b,f):return(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
bw=lambda a,b:(W(*a),W(*b))
br={'bridge':bw((11.4,59.8),(27.1,64.4)),'man':bw((24,50.2),(37.1,60.4)),'will':bw((43,29.4),(58.5,27.4))};BR={k:span(ext(a,b,-.5),ext(a,b,4)) for k,(a,b) in br.items()};print('bridges',{k:[v/100 for v in b] for k,b in BR.items()})
RMP=[LineString([ext((b[0]/100,b[1]/100),(b[2]/100,b[3]/100),-4.4/math.dist(b[:2],b[2:])*100),(b[0]/100,b[1]/100)]).buffer(1.5) for b in BR.values()]
print('ramps hit',[(k) for k in rects for m in RMP if m.intersects(rects[k])])
RU=unary_union(RMP+[r.buffer(.32) for r in rects.values()]+[park.buffer(.45)]);RB=[]
B=[]
def hfield(x,z):
    m=math.exp(-((z+22)/11)**2)*math.exp(-((x+3)/15)**2);f=math.exp(-((z-74)/13)**2);return 1.5+m*4.6+f*3.9
def low(x,z,h):
    for n in rects:
        dx,dz=x-L[n][0],z-L[n][1];al=(dx+dz)*.707;la=abs(dx-dz)*.707
        if al>0 and la<max(sz[n])*.55+1.4 and al<(17 if n in('pace','fulton','cityhall','grandcentral','bryant','rockefeller','les','oculus') else 11):h=min(h,.95+al*.25)
    return h
from shapely.strtree import STRtree
def ok(r,ins):return ins.contains(r) and not RU.intersects(r) and not any(r.buffer(.1).intersects(o) for o in RB if abs(o.centroid.x-r.centroid.x)<6 and abs(o.centroid.y-r.centroid.y)<6)
def lot(cx,cz,w,d,an):return affinity.rotate(box(cx-w/2,cz-d/2,cx+w/2,cz+d/2),math.degrees(an),origin=(cx,cz))
for s in sup:
    ins=s.buffer(-.88)
    for pl in polys(ins):
        e=pl.exterior;t=random.uniform(0,1)
        while t<e.length:
            done=False
            for w in sorted([random.uniform(1.5,3.6) for _ in range(3)],reverse=True)+[1.4]:
                d=random.choice([1.7,2.1,2.5,3]);a=e.interpolate(t);b=e.interpolate(min(e.length,t+w));m=math.dist((a.x,a.y),(b.x,b.y))
                if m<w*.9:continue
                ux,uz=(b.x-a.x)/m,(b.y-a.y)/m;an=math.atan2(uz,ux);nx,nz=-uz,ux
                mid=Point((a.x+b.x)/2+nx*.4,(a.y+b.y)/2+nz*.4)
                if not pl.contains(mid):nx,nz=-nx,-nz
                cx,cz=(a.x+b.x)/2+nx*(d/2+.05),(a.y+b.y)/2+nz*(d/2+.05);r=lot(cx,cz,w*.97,d,an)
                if ok(r,ins.buffer(.06)):
                    RB.append(r);B.append([cx,cz,w*.97,d,an if (nx*-math.sin(an)+nz*math.cos(an))<0 else an+math.pi,low(cx,cz,hfield(cx/KX,cz/KZ)*random.uniform(.55,1.35)),0]);t+=w+random.choice([.04,.04,.04,.5]);done=True;break
            if not done:t+=.45
        x0,z0,x1,z1=pl.bounds
        for size in (3.6,3,2.5,2,1.6,1.35):
            for _ in range(int((x1-x0)*(z1-z0)*1.1)):
                cx,cz=random.uniform(x0,x1),random.uniform(z0,z1);p=Point(cx,cz)
                if not pl.contains(p):continue
                u=e.project(p);a=e.interpolate(u);b=e.interpolate((u+.6)%e.length);an=math.atan2(b.y-a.y,b.x-a.x);w=size*random.uniform(.85,1.1);d=size*random.uniform(.7,1);r=lot(cx,cz,w,d,an)
                if ok(r,ins):RB.append(r);B.append([cx,cz,w,d,an,low(cx,cz,hfield(cx/KX,cz/KZ)*random.uniform(.6,1.4)),1])
print('superblocks',len(sup),'clump buildings',len(B))
P=lambda x,z:[round(v,2) for v in W(x,z)]
li=affinity.scale(Polygon(pts(G['little'])),1.75,1.75);wx,wz=L['whitney'];sh=[c for c in isl.exterior.coords if abs(c[1]-(wz-6))<2 and c[0]<0];lx=min(c[0] for c in sh)-2.5;li=affinity.translate(li,lx-li.centroid.x,wz-6-li.centroid.y)
sea=[(-40,-52),(-40,-26),(-40,0),(-41,26),(-38,53),(-29,78),(-12,96),(12,94),(26,81),(29,66)]
sea=[p for p in sea];U=unary_union(land+[isl]).buffer(1.6);sea2=[]
for x,z in sea:
    k=0
    while U.contains(Point(x,z)) and k<60:
        n=min(((x+dx*.7,z+dz*.7) for dx in(-1,0,1) for dz in(-1,0,1)),key=lambda c:-Point(c).distance(isl)-Point(c).distance(unary_union(land)));x,z=n;k+=1
    sea2.append([round(x,1),round(z,1)])
# the whole southern tip is the Battery: lawn from street to seawall, no buildings
rr=lambda x0,z0,x1,z1,c:box(x0+c,z0+c,x1-c,z1-c).buffer(c,quad_segs=10)
TZ=74.2;tip=[p for s_ in sup for p in polys(s_.buffer(-.62).intersection(box(-60,TZ,60,130)).buffer(-.5).buffer(.5)) if p.area>3]
tz=unary_union(tip).buffer(.25);n0=len(B);B=[b for b in B if not lot(b[0],b[1],b[2],b[3],b[4]).intersects(tz)];print('tip',[round(p.area) for p in tip],[round(v) for v in tz.bounds],'lots removed',n0-len(B))
# the water is a slab with an edge; neighbours are cut to it
tray=rr(-54,-92,54,109,13);land=[p for q_ in land for p in polys(q_.intersection(tray)) if p.area>8];print('land',[[round(v) for v in p.bounds] for p in land])
out={'tip':[ring(p.simplify(.05)) for p in tip],'tray':ring(tray),'main':ring(isl),'shallow':[ring(isl.buffer(2.4).simplify(.2))],'land':[ring(p) for p in land],'blocks':[ring(p.simplify(.05)) for p in sup],'park':ring(park.buffer(-1).buffer(1)),'b':[v for t in B for v in(round(t[0]*100),round(t[1]*100),round(t[2]*100),round(t[3]*100),round((t[4]%(2*math.pi))*1000),round(t[5]*100),t[6])],'lm':{k:[round(L[k][0],2),round(L[k][1],2),I[k][3],I[k][4],round(math.radians(I[k][5]),3),I[k][2]] for k in L},'roads':[[n,0,q(l.coords)] for n,l in lines.items()],'walk':[ring(p) for p in walk],'junctions':[[[k,round(u,2),round(v,2)] for k,(u,v) in x.items()] for x in X],'cross':CW,'bridges':BR,'little':ring(li.simplify(.05)),'sea':sea2,'routes':G['routes'],
'areas':{'Financial District':P(7,76),'Lower East Side':P(24,35),'East Village':P(17,11),'Greenwich Village':P(-20,14),'Chelsea':P(-22,-12),'Midtown':P(9,-50),'Upper West Side':P(-34,-110),'Upper East Side':P(14,-104)}}
js='window.GEO='+json.dumps(out,separators=(',',':'))+';';open('../assets/geo.js','w').write(js);print('KB',len(js)//1024,'sea',sea2)
