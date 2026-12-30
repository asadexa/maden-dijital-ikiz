"""Markasiz maden guvenlik cihazlari. Metre, Z yukari, on -Y.

Calistirma: blender -b --factory-startup -P blender/cihazlar.py --
  --model kurtarici --view front --round 1
  --model kurtarici --export
Model secilmezse uc ayri sahne kurularak uc JS disa aktarilir.
Onizlemeler ayri cagrilardir; ortak.py degistirilmez.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import math, argparse, time
import bpy
from mathutils import Vector, Matrix
from ortak import malzeme, ata, pah, onizle, disa_aktar, temizle

ROOT = os.path.dirname(os.path.abspath(__file__))
PI = math.pi
REV = 5

def depth_fit(objects, center_y, factor):
    bpy.context.view_layer.update()
    transform=Matrix.Translation((0,center_y,0)) @ Matrix.Diagonal((1,factor,1,1)) @ Matrix.Translation((0,-center_y,0))
    for ob in objects:ob.matrix_world=transform @ ob.matrix_world

def mesh(name, verts, faces, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ata(ob, mat)
    for p in me.polygons: p.use_smooth = smooth
    return ob

def cube(name, loc, scale, mat, bevel=.001, seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob=bpy.context.object; ob.name=name
    ob.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ata(ob,mat)
    if bevel: pah(ob,bevel,seg)
    return ob

def cylinder(name, loc, radius, depth, mat, axis=(0,0,1), n=64, bevel=.0004):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=radius, depth=depth, location=loc)
    ob=bpy.context.object; ob.name=name
    ob.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
    ata(ob,mat)
    if bevel: pah(ob,bevel,3)
    return ob

def curve(name, pts, radius, mat, cyclic=False, resolution=12):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'
    cu.resolution_u=resolution; cu.bevel_depth=radius; cu.bevel_resolution=3
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for p,co in zip(sp.bezier_points,pts):
        p.co=co; p.handle_left_type='AUTO'; p.handle_right_type='AUTO'
    sp.use_cyclic_u=cyclic
    ob=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(ob); ata(ob,mat)
    return ob

def torus(name, loc, major, minor, mat, axis=(0,0,1), n=64):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=n, minor_segments=10, location=loc)
    ob=bpy.context.object; ob.name=name
    ob.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler(); ata(ob,mat)
    for p in ob.data.polygons:p.use_smooth=True
    return ob

def outline(a,b,n=128,power=3.5):
    return [(a*math.copysign(abs(math.cos(t))**(2/power),math.cos(t)),b*math.copysign(abs(math.sin(t))**(2/power),math.sin(t))) for t in [2*PI*i/n for i in range(n)]]

def loft(name, rings, mat, center=(0,0,0), axis='z', n=128, power=3.5, cap=True):
    # rings: axial position, half width, half depth; quads with analytic round perimeter.
    vs=[]
    for h,a,b in rings:
        for x,y in outline(a,b,n,power):
            q=(x,y,h) if axis=='z' else (x,h,-y)
            vs.append(tuple(q[i]+center[i] for i in range(3)))
    fs=[]
    for j in range(len(rings)-1):
        for i in range(n):
            k=j*n+i; l=j*n+(i+1)%n
            fs.append((k,l,l+n,k+n))
    if cap: fs += [tuple(reversed(range(n))),tuple((len(rings)-1)*n+i for i in range(n))]
    return mesh(name,vs,fs,mat)

def shell(name, a,b,z0,z1,r,mat,center=(0,0,0),axis='z',n=128,power=3.5,steps=10):
    rings=[]
    for i in range(steps+1):
        t=PI/2*i/steps
        rings.append((z0+r-r*math.cos(t),a-r+r*math.sin(t),b-r+r*math.sin(t)))
    for i in range(steps+1):
        t=PI/2*i/steps
        rings.append((z1-r+r*math.sin(t),a-r+r*math.cos(t),b-r+r*math.cos(t)))
    return loft(name,rings,mat,center,axis,n,power)

def text(name, body, loc, size, mat, extrude=.00012):
    cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.size=size
    cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=extrude;cu.bevel_depth=.00003;cu.bevel_resolution=1;cu.resolution_u=3
    ob=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(ob)
    ob.location=loc;ob.rotation_euler=(PI/2,0,0);ata(ob,mat)
    return ob

def screw(name, x,y,z, radius=.002, axis=(0,-1,0), mat='celik'):
    cylinder(name,(x,y,z),radius,.0011,mat,axis,n=32,bevel=.0002)
    if axis==(0,-1,0):
        cube(name+' slot',(x,y-.00063,z),(radius*1.35,.00022,.00045),'kaucuk',.0001,2)
        cube(name+' cross',(x,y-.00066,z),(.00045,.00022,radius*1.35),'kaucuk',.0001,2)

def materials(kind):
    if kind.startswith('kurtarici'):
        malzeme('kap',(.30,.36,.34),.31,.38)
        malzeme('celik',(.52,.57,.59),.24,.86)
        malzeme('kaucuk',(.018,.023,.023),.72)
        malzeme('turuncu',(.93,.19,.025),.34)
        malzeme('etiket',(.78,.81,.70),.53,.10)
        if kind=='kurtarici': malzeme('cam',(.12,.32,.23),.13,.35)
        else:
            malzeme('torba',(.64,.64,.48),.66)
            malzeme('klips',(.90,.47,.09),.4)
    else:
        for name,col,rough,metal in [('kaucuk',(.016,.024,.028),.7,0),('govde',(.72,.26,.025),.38,0),('ekran',(.19,.32,.29),.22,.1),('alarm',(.78,.015,.025),.2,.1),('celik',(.56,.61,.63),.23,.88),('dugme',(.07,.09,.10),.52,0),('izgara',(.10,.13,.14),.43,.55)]:
            malzeme(name,col,rough,metal)

def belt_clip(center=(0,0,0), small=False):
    x,y,z=center;s=.58 if small else 1
    def c(name,p,d,m,b):return cube(name,tuple(center[i]+s*p[i] for i in range(3)),tuple(s*q for q in d),m,b*s)
    c('clip mount',(0,.048,0),(.047,.008,.075),'kaucuk',.006)
    c('spring steel belt clip',(0,.061,-.004),(.036,.004,.066),'celik',.003)
    c('clip pressure pad',(0,.064,-.030),(.031,.008,.010),'kaucuk',.002)
    cylinder('clip hinge', (x,y+s*.057,z+s*.030),.005*s,.048*s,'celik',(1,0,0),n=48)
    for i in range(7):
        torus('spring coil',(x+(i-3)*.0022*s,y+.057*s,z+.030*s),.0055*s,.0008*s,'celik',(1,0,0),n=32)
    for i in [-1,1]:
        c('clip stiffener',(i*.013,.064,-.002),(.0025,.002,.045),'celik',.001)
    for j in range(5):c('clip jaw tooth',(0,.058,-.022-j*.002),(.027,.004,.0009),'celik',.0003)
    for dx in [-.018,.018]:
        cylinder('clip mounting rivet',(x+dx*s,y+.0525*s,z-.021*s),.002*s,.001*s,'celik',(0,1,0),24)

def rescue_case(opened=False, center=(0,0,0)):
    existing=set(bpy.context.scene.objects)
    cx,cy,cz=center
    def pos(x,y,z):return (cx+x,cy+y,cz+z)
    shell('deep drawn oval canister',.088,.046,-.092,.048,.008,'kap',center,n=64 if opened else 128,steps=5 if opened else 10)
    shell('bottom impact boot',.091,.049,-.099,-.078,.006,'kaucuk',center,n=64 if opened else 128,steps=4 if opened else 5)
    shell('lid seal',.089,.047,.043,.050,.0015,'kaucuk',center,n=64 if opened else 128,steps=2 if opened else 3)
    for x in [-.068,.068]:
        # Protective ribs follow the case curvature, leaving broad clean front panels.
        curve('rubber vertical guard',[pos(x,-.037,-.083),pos(x*1.06,-.039,-.05),pos(x*1.07,-.039,.025),pos(x,-.037,.045)],.003,'kaucuk')
    for z in [-.069,-.061]:
        curve('formed lower bead',[pos(-.059,-.043,z),pos(0,-.0468,z),pos(.059,-.043,z)],.0012,'kap')
    cube('label dark gasket',pos(0,-.0478,-.014),(.104,.0028,.056),'kaucuk',.004)
    cube('embossed instruction plate',pos(0,-.0495,-.014),(.099,.0014,.051),'etiket',.003)
    text('device title','OXY / 30',pos(0,-.0505,-.003),.010,'kap')
    text('closed circuit identifier','CLOSED CIRCUIT',pos(0,-.0506,-.016),.0044,'kap')
    text('serial number','S/N 26  0481',pos(0,-.0506,-.030),.0038,'kap')
    for x in [-.043,.043]:
        for z in [-.033,.005]:screw('plate rivet',cx+x,cy-.0508,cz+z,.0013)
    for i in range(13):
        cube('engraved serial bar',pos(-.020+i*.0032,-.0505,-.036),(.0005+(i%3)*.0002,.0003,.003),'kap',0)
    for x in [-.087,.087]:
        cube('belt bracket',pos(x,.009,.012),(.005,.024,.045),'celik',.002)
        for z in [0,.025]:cylinder('bracket pivot',pos(x*1.02,.009,z),.003,.002,'celik',(1,0,0),32)
    if not opened:
        shell('sealed upper cover',.089,.047,.0495,.096,.005,'kap',center,n=128,steps=9)
        shell('top rubber perimeter',.090,.048,.080,.093,.004,'kaucuk',center,n=128,steps=4)
        cube('latch mounting saddle',pos(0,-.047,.053),(.039,.006,.047),'celik',.004)
        cube('recess under lever',pos(0,-.051,.060),(.028,.003,.031),'kaucuk',.002)
        cube('orange pull lever',pos(0,-.056,.061),(.024,.008,.033),'turuncu',.003)
        cylinder('latch hinge axle',pos(0,-.053,.043),.0035,.043,'celik',(1,0,0),48)
        for i in range(3):cube('lever grip',pos(0,-.0604,.055+i*.005),(.018,.0015,.0015),'turuncu',.0006)
        curve('tamper seal wire',[pos(.018,-.053,.065),pos(.034,-.056,.050),pos(.033,-.057,.035),pos(.019,-.053,.042)],.0007,'celik')
        cube('tamper witness',pos(.035,-.058,.041),(.010,.003,.012),'turuncu',.001)
        text('seal emboss','26',pos(.035,-.060,.041),.004,'etiket')
        cylinder('indicator socket',pos(-.053,-.043,.067),.010,.004,'kaucuk',(0,-1,0),64)
        cylinder('indicator bezel',pos(-.053,-.0455,.067),.008,.002,'celik',(0,-1,0),64)
        cylinder('status window',pos(-.053,-.047,.067),.0065,.001,'cam',(0,-1,0),64)
        cube('indicator witness line',pos(-.053,-.0478,.067),(.001,.0003,.008),'etiket',.0001)
        for x in [-.044,-.022,0,.022,.044]:
            cube('lid raised grip land',pos(x,0,.096),(.012,.049,.0018),'kap',.0008)
        for x in [-.073,.073]:
            screw('latch panel captive fastener',cx+x,cy-.035,cz+.064,.002)
        text('opening direction','PULL',pos(0,-.0608,.070),.004,'etiket')
        belt_clip(center)
        for x in [-.060,.060]:
            curve('rear pressed stiffening bead',[pos(x,.040,-.061),pos(x,.042,-.025),pos(x,.042,.021)],.0015,'kap')
        for x in [-.054,.054]:
            cube('rear lid retaining foot',pos(x,.043,.048),(.018,.006,.025),'celik',.002)
            cylinder('rear cover pin',pos(x,.047,.048),.002,.0015,'celik',(0,1,0),32)
    else:
        # Dark inner well and visible rolled rim, rather than a second closed lid.
        shell('inner opening shadow',.080,.039,.048,.051,.001,'kaucuk',center,n=96,steps=2)
        pts=[pos(x,y,.053) for x,y in outline(.084,.042,16)]
        curve('rolled open lip',pts,.002,'celik',True,6)
        cube('internal cartridge bridge',pos(0,0,.056),(.113,.045,.008),'celik',.004)
        for x in [-.046,.046]:cylinder('cartridge screws',pos(x,0,.061),.003,.002,'celik',n=32)
        belt_clip(center)
    # Overall envelope includes belt hardware and latch; both states share this fit.
    depth_fit([ob for ob in bpy.context.scene.objects if ob not in existing],cy,.80)

def bag(center):
    # Latitudinal pressure-volume form with gathered neck and sewn creases.
    cx,cy,cz=center;vs=[];fs=[];N=56;M=28
    for j in range(M+1):
        v=PI*(.008+.984*j/M);sv=math.sin(v)
        for i in range(N):
            u=2*PI*i/N
            fold=(.0027*math.cos(11*u+2*v)+.0015*math.sin(19*u-3*v))*(sv**.6)
            a=.080*sv**.68*(1+.14*math.cos(v));b=.035*sv
            vs.append((cx+(a+fold)*math.cos(u)+.007*math.cos(v),cy+(b+fold*.7)*math.sin(u),cz+.065*math.cos(v)+.004*math.sin(5*u+.5)*sv**3))
    for j in range(M):
        for i in range(N):
            k=j*N+i;l=j*N+(i+1)%N;fs.append((k,l,l+N,k+N))
    fs += [tuple(reversed(range(N))),tuple(M*N+i for i in range(N))]
    # Latitude is top-to-bottom, reverse winding for outward normals.
    mesh('inflated breathing reservoir',vs,[tuple(reversed(f)) for f in fs],'torba')
    pts=[vs[j*N] for j in range(M+1)]+[vs[j*N+N//2] for j in range(M,-1,-1)]
    curve('welded perimeter seam',pts,.0014,'torba',True,2)

def tube_corrugated(points):
    # Catmull-Rom centreline, seamless single mesh corrugation, no stacked rings.
    ps=[Vector(p) for p in points];vs=[];fs=[];N=24;M=225
    for j in range(M+1):
        t=j/M*(len(ps)-3);k=min(int(t),len(ps)-4);u=t-k
        p0,p1,p2,p3=ps[k:k+4]
        p=.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u*u*u)
        d=.5*((-p0+p2)+2*(2*p0-5*p1+4*p2-p3)*u+3*(-p0+3*p1-3*p2+p3)*u*u);d.normalize()
        a=d.cross(Vector((1,0,0))).normalized();b=d.cross(a).normalized()
        r=.0130+.0022*(.5+.5*math.cos(2*PI*45*j/M))
        for i in range(N):
            q=p+r*(a*math.cos(2*PI*i/N)+b*math.sin(2*PI*i/N));vs.append(tuple(q))
    for j in range(M):
        for i in range(N):
            k=j*N+i;l=j*N+(i+1)%N;fs.append((k,l,l+N,k+N))
    return mesh('continuous corrugated breathing hose',vs,fs,'kaucuk')

def ribbon(name, pts, width, mat):
    vs=[];fs=[]
    for p in pts:vs.extend([(p[0]-width/2,p[1],p[2]),(p[0]+width/2,p[1],p[2])])
    for i in range(len(pts)-1):fs.append((2*i,2*i+1,2*i+3,2*i+2))
    ob=mesh(name,vs,fs,mat)
    sub=ob.modifiers.new('woven strap relaxed bends','SUBSURF');sub.levels=2
    sol=ob.modifiers.new('webbing thickness','SOLIDIFY');sol.thickness=.0011
    bevel=ob.modifiers.new('strap edge','BEVEL');bevel.width=.0006;bevel.segments=2
    return ob

def opened():
    c=(0,-.14,-.30);rescue_case(True,c)
    bag((-.019,-.188,-.198))
    cylinder('reservoir gathered neck',(-.019,-.173,-.256),.018,.027,'torba',n=48)
    torus('reservoir neck band',(-.019,-.173,-.262),.018,.0016,'celik',n=48)
    cylinder('bag inlet ferrule',(.042,-.152,-.239),.019,.024,'turuncu',n=64)
    torus('hose lower clamp',(.042,-.152,-.226),.015,.0018,'celik')
    tube_corrugated([(0,.025,.012),(0,-.027,-.012),(.027,-.091,-.046),(.069,-.124,-.108),(.069,-.155,-.177),(.042,-.152,-.230),(.038,-.152,-.27)])
    loft('hollow mouthpiece connector',[(-.042,.016,.016),(-.039,.017,.017),(-.007,.017,.017),(-.006,.016,.016),(-.006,.010,.010),(-.041,.010,.010),(-.042,.016,.016)],'turuncu',center=(0,0,-.006),axis='y',n=48,power=2,cap=False)
    # Open oval lip; tip plane exactly Y=0 at origin, mouth beyond +Y.
    loft('mouthpiece bite lip',[(-.014,.024,.010),(-.004,.025,.011),(0,.024,.010),(0,.018,.0055),(-.014,.018,.0055)],'kaucuk',axis='y',n=64,power=3,cap=False)
    for x in [-.020,.020]:cube('bite tab',(x,-.008,.005),(.008,.014,.006),'kaucuk',.002)
    for x in [-.066,.066]:
        ribbon('neck webbing',[(x,-.12,-.25),(x*1.2,-.103,-.18),(x*1.5,-.060,-.08),(x*1.3,.007,.025),(x*.65,.038,.062),(0,.040,.067)],.016,'kaucuk')
        cube('webbing adjuster',(x*1.2,-.105,-.172),(.023,.006,.024),'turuncu',.003)
        cube('adjuster slot',(x*1.2,-.109,-.172),(.015,.002,.009),'kaucuk',.002)
    curve('nose clip tether',[(.019,-.027,-.009),(.046,-.045,-.022),(.060,-.035,.018),(.046,-.019,.039)],.001,'kaucuk')
    curve('nose clip spring',[(.031,-.015,.023),(.029,-.015,.045),(.043,-.015,.052),(.056,-.015,.045),(.054,-.015,.023)],.0023,'klips')
    for x in [.031,.054]:
        ob=cube('soft nose pad',(x,-.015,.024),(.010,.014,.013),'kaucuk',.004)
        ob.rotation_euler[1]=-.2 if x<.04 else .2

def gas():
    # x width 60 mm, z height 115 mm, nominal body depth 32 mm.
    shell('impact rubber housing',.030,.0575,-.016,.016,.005,'kaucuk',axis='y',n=128,power=5,steps=12)
    shell('front polymer insert',.0265,.052,-.018,-.012,.0025,'govde',axis='y',n=128,power=5,steps=7)
    shell('display recessed gasket',.0214,.0184,-.0202,-.0175,.001,'kaucuk',center=(0,0,.003),axis='y',n=64,power=7,steps=3)
    loft('raised screen protective bezel',[(-.018,.022,.019),(-.0224,.022,.019),(-.0230,.0213,.0183),(-.0230,.0196,.0156),(-.0207,.0196,.0156)],'kaucuk',center=(0,0,.003),axis='y',n=64,power=16,cap=False)
    cube('ekran',(0,-.02045,.003),(.038,.0006,.030),'ekran',0)
    # Screen intentionally plain independent rectangular mesh for dynamic content.
    for x in [-.019,0,.019]:
        cylinder('button recessed seat',(x,-.0188,-.034),.007,.003,'kaucuk',(0,-1,0),48)
        cylinder('operator key',(x,-.0210,-.034),.0055,.0028,'dugme',(0,-1,0),48)
    text('key left','<',(-.019,-.0227,-.034),.005,'celik')
    text('key accept','O',(0,-.0227,-.034),.0045,'celik')
    text('key right','>',(.019,-.0227,-.034),.005,'celik')
    for x,z in [(-.016,.040),(.016,.040),(-.016,.026),(.016,.026)]:
        cylinder('sensor black socket',(x,-.0185,z),.0064,.003,'kaucuk',(0,-1,0),48)
        cylinder('sintered sensor backing',(x,-.0202,z),.005,.0008,'izgara',(0,-1,0),48)
        torus('sensor stainless rim',(x,-.021,z),.0054,.00065,'celik',(0,-1,0),48)
        for j in range(-3,4):
            dz=j*.00125;half=math.sqrt(max(.0046**2-dz*dz,0))
            cube('grille bridge',(x,-.0213,z+dz),(half*2,.0007,.00048),'izgara',.0002,2)
        for dx in [-.002,0,.002]:cube('grille vertical tie',(x+dx,-.0210,z),(.00035,.0004,.008),'celik',.0001,2)
    # Molded corner guards and inset perimeter screws.
    for x in [-.024,.024]:
        for z in [-.046,.047]:
            cube('corner impact island',(x,-.017,z),(.009,.005,.013),'kaucuk',.003)
            screw('front captive screw',x,-.0201,z,.0017)
        for z in [-.022,-.014,.002,.014]:
            cube('side grip rib',(math.copysign(.030,x),.001,z),(.0025,.023,.003),'kaucuk',.001)
    cube('upper alarm lens',(0,-.004,.057),(.025,.020,.004),'alarm',.002)
    for x in [-.030,.030]:cube('side alarm lens',(x,-.004,.035),(.003,.019,.014),'alarm',.0015)
    # Rear clip scaled from rescue hardware and mounted against housing.
    belt_clip((0,-.012,-.002),True)
    # Fine joint around the rear removable cover.
    curve('rear housing parting line',[(x,.0135,-z) for x,z in outline(.026,.052,24,5)],.00045,'izgara',True,4)
    cube('charging recess',(0,.017,-.041),(.025,.002,.012),'kaucuk',.002)
    for x in [-.008,0,.008]:cylinder('charge contact',(x,.019,-.041),.0024,.0013,'celik',(0,1,0),32)
    for x in [-.021,.021]:
        for z in [-.042,.043]:cylinder('rear screws',(x,.0165,z),.0017,.001,'celik',(0,1,0),32)
    text('gas legend','MULTI  /  4',(0,-.0188,-.049),.0033,'kaucuk')
    for x,word in [(-.013,'O2 / CO'),(.013,'H2S / LEL')]:text('sensor channel legend',word,(x,-.0188,-.021),.0026,'kaucuk')
    depth_fit(list(bpy.context.scene.objects),0,.66)

def stats(kind):
    dg=bpy.context.evaluated_depsgraph_get();num=0;lo=Vector((1e6,)*3);hi=Vector((-1e6,)*3)
    allowed={'kurtarici':{'kap','celik','kaucuk','turuncu','cam','etiket'},'kurtarici_acik':{'kap','celik','kaucuk','turuncu','torba','etiket','klips'},'gazolcer':{'kaucuk','govde','ekran','alarm','celik','dugme','izgara'}}[kind]
    for ob in bpy.context.scene.objects:
        if ob.type not in {'MESH','CURVE','FONT'}:continue
        assert len(ob.data.materials)==1,(ob.name,'material slots')
        assert ob.data.materials[0].name in allowed,ob.data.materials[0].name
        ev=ob.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();num+=len(me.loop_triangles)
        for v in me.vertices:
            p=ob.matrix_world@v.co
            for i in range(3):lo[i]=min(lo[i],p[i]);hi[i]=max(hi[i],p[i])
        ev.to_mesh_clear()
    print('CHECK',kind,'triangles',num,'bounds',tuple(round(x,5) for x in lo),tuple(round(x,5) for x in hi),'dimensions',tuple(round(x,5) for x in hi-lo),flush=True)
    if kind=='gazolcer':
        screen=bpy.data.objects['ekran']
        assert abs(screen.dimensions.x-.038)<1e-6 and abs(screen.dimensions.z-.030)<1e-6
        assert abs(screen.location.y-(-.02045*.66))<1e-7
    if kind=='kurtarici_acik':
        me=bpy.data.objects['inflated breathing reservoir'].data;me.calc_loop_triangles()
        volume=sum(me.vertices[t.vertices[0]].co.dot(me.vertices[t.vertices[1]].co.cross(me.vertices[t.vertices[2]].co)) for t in me.loop_triangles)/6
        assert volume>0,'reservoir normals must face outward'
    return num

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--model',choices=['kurtarici','kurtarici_acik','gazolcer','all'],default='all')
    ap.add_argument('--view',choices=['front','rear','side']);ap.add_argument('--round',type=int,default=1);ap.add_argument('--export',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    for kind in (['kurtarici','kurtarici_acik','gazolcer'] if args.model=='all' else [args.model]):
        start=time.monotonic();temizle();materials(kind)
        bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
        if kind=='kurtarici':rescue_case()
        elif kind=='kurtarici_acik':opened()
        else:gas()
        count=stats(kind)
        assert 25000<=count<=60000,(kind,count)
        if args.view:
            angles={'front':(25,17),'rear':(150,15),'side':(-52,28)}
            target=(0,-.09,-.155) if kind=='kurtarici_acik' else (0,0,0)
            distance={'kurtarici':.59,'kurtarici_acik':1.28,'gazolcer':.34}[kind]
            out=os.path.join(ROOT,'onizleme',f'{kind}_r{args.round}_{args.view}.png')
            onizle(out,hedef=target,uzak=distance,aci=angles[args.view],w=960,h=960,ornek=16)
        if args.export or not args.view:
            anchor={'ekran':tuple(bpy.data.objects['ekran'].matrix_world.translation)} if kind=='gazolcer' else ({'agizlik':(0,0,0),'govde':(0,-.14,-.30)} if kind=='kurtarici_acik' else {'govde':(0,0,0)})
            disa_aktar(kind,ao=True,ao_boy=.045 if kind=='gazolcer' else .10,ao_isin=5,ankraj=anchor)
        print('ELAPSED',kind,round(time.monotonic()-start,2),flush=True)

if __name__=='__main__':main()
