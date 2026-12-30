"""Patlatma taşları, şev döküntüleri ve kurak saha bitkileri."""
import os, sys, random
from math import sin, cos, tau, radians, tan
from functools import partial
import bpy, bmesh
from mathutils import Vector as V, Euler
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(KOK, '..'), os.path.join(KOK, '..', '..', '..', 'film', 'blender')]
import ortak
ortak.CIKTI = os.path.join(KOK, '..', '..', '..', 'data', 'ocak', 'model')
RENK = dict(tas=(.38,.34,.30), dal=(.19,.115,.073), yaprak=(.155,.21,.078))
Z = V((0,0,1))

def yon(a, z=0):
    return V((cos(a),sin(a),z))

def nesne(ad, v, f):
    d = bpy.data.meshes.new(ad)
    d.from_pydata(v, [], f)
    d.update()
    o = bpy.data.objects.new(ad,d)
    bpy.context.collection.objects.link(o)
    return ortak.ata(o, ortak.malzeme(ad, RENK[ad], .94))

# Boyut, tabaka eğimi ve kırık doğrultusu
BLOK = [(1.02,.89,.86,.22,.5),(1.24,.64,.48,-.31,2.2),
        (.87,.8,1.07,.42,4.4),(1.16,.93,.36,-.15,5.7),
        (1.29,.55,.68,.35,3.6),(.98,1.02,.72,-.25,1.3),
        (1.08,.76,.95,-.47,5.1),(1.2,.86,.55,.12,2.9)]

def kaya(i):
    x,y,z,eg,a = BLOK[i]
    u = random.Random(802+i).uniform
    bm = bmesh.new()
    for h,r,n in [(0,.84,6),(.41,1,8),(1,.79,7)]:
        for k in range(n):
            p = yon(tau*(k+u(-.28,.28))/n)*r*u(.39,.62)
            p.z = h + (u(-.15,.15) if h==.41 else 0)
            p.x += eg*h*.56
            bm.verts.new(p)
    bmesh.ops.convex_hull(bm,input=list(bm.verts))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    o = nesne('tas',[],[])
    bm.to_mesh(o.data)
    bm.free()
    bpy.context.view_layer.objects.active = o
    # Üst ve yan kesimler kırık basamakları açar.
    for j in range(3):
        t = a + j*u(1.6,3.7)
        bpy.ops.mesh.primitive_cube_add(size=2,location=yon(t)*(1.1+j*.09)+Z*(1.79+j*.1))
        kes = bpy.context.object
        if j==2:
            kes.location = yon(t)*1.36+Z*.27
            kes.rotation_euler = (.23,.17,t)
        else:
            kes.rotation_euler = (u(-.09,.09),u(-.19,.08),t)
        b = o.modifiers.new('Kırık','BOOLEAN')
        b.object = kes
        b.operation = 'DIFFERENCE'
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=b.name)
        bpy.data.objects.remove(kes,do_unlink=True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm,angle_limit=.093,verts=list(bm.verts),edges=list(bm.edges))
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.038)
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=11,offset_type='PERCENT',segments=1,clamp_overlap=True)
    for v in bm.verts:
        v.co.z += eg*v.co.x*.47 + .11*sin(a)*v.co.y
    for k,s in enumerate((x,y,z)):
        vals = [v.co[k] for v in bm.verts]
        for v in bm.verts:
            v.co[k] = s*(v.co[k]-min(vals))/(max(vals)-min(vals)) - (s/2 if k<2 else .085)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.002)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    for f in bm.faces:
        f.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()

def moloz(i):
    r = random.Random(251+i)
    u = r.uniform
    v,f = [],[]
    # İnce malzeme ve gömülü etek
    for j in range(11):
        for k in range(25):
            x,y = (k-12)/3, j*.34-1.7
            h = min((y+1.03+.13*sin(3*x+i))*tan(radians(36)),
                    (4-abs(x))*.78,1.82+.1*cos(x*4+i)) + u(-.095,.095)
            v.append((x,y,max(-.18,h)))
            if j and k:
                b = len(v)-1
                f.extend([(b-26,b-25,b),(b-26,b,b-1)])
    ag = BVHTree.FromPolygons(v,f)
    for k in range(25):
        v.append(((k-12)/3,1.7,-.25))
        if k:
            b = len(v)-1
            f.append((b-26,b-25,b,b-1))
    for k in range(380):
        s = .064+.365*(1-k/380)**2.55
        x,y = u(-4+s,4-s),u(-1.72+s,1.72-s)
        p,n,_,_ = ag.ray_cast(V((x,y,4)),-Z)
        p.z = max(-.018,p.z)+s*.09
        rot = Euler((u(-.4,.9),u(-.65,.65),u(0,tau))).to_matrix()
        b = len(v)
        m = 5 if k<144 else 4
        w,h = u(.54,1),u(.38,.95)
        for l in range(m):
            q = yon(tau*(l+u(-.23,.23))/m)*s*u(.74,1.12)
            q.y *= w
            for t in [-1,1]:
                v.append(p+rot@(q*u(.32,1.12)+Z*(s*h*t*u(.55,1.1))))
            a,c = b+2*l,b+2*((l+1)%m)
            f.append((a,c,c+1,a+1))
        f.extend([tuple(range(b+2*m-2,b-1,-2)),tuple(range(b+1,b+2*m,2))])
    o = nesne('tas',v,f)
    for face in list(o.data.polygons)[:480]:
        face.use_smooth = True

def bitki(i):
    r = random.Random(564+i)
    u = r.uniform
    agac = i>=3
    h = [1.65,1.28,2.05,4.55,5.7][i]
    v,f,L,F = [],[],[],[]
    def dal(p,q,s,t,m=3):
        d = (q-p).normalized()
        p = p-d*s*.65
        e = d.orthogonal().normalized()
        g = d.cross(e)
        b = len(v)
        if not agac and m==3 and i!=1:
            for j in range(3):
                a = tau*j/3
                v.append(p+s*(e*cos(a)+g*sin(a)))
                f.append((b+j,b+(j+1)%3,b+3))
            v.append(q)
            return
        for j in range(m):
            a = tau*j/m
            w = e*cos(a)+g*sin(a)
            v.extend((p+s*w,q+t*w))
            k,l = b+j*2,b+2*((j+1)%m)
            f.append((k,l,l+1,k+1))
        f.append(tuple(range(b+1,b+2*m,2)))
    def demet(base,p,a):
        for j in range(24 if agac else 14):
            t = a+u(-2.6,2.6)
            d = (yon(t,u(-1.1,1.5))+yon(a)*.45).normalized()
            root = p.lerp(base,u(0,.68))
            q = root+d*h*u(.068,.16)
            w = (yon(t+1.57,u(-.65,.65))).normalized()*h*u(.011,.032)
            b = len(L)
            L.extend((root,root.lerp(q,u(.26,.65))+w,q))
            F.append((b,b+1,b+2))
    # Spinifex şeritleri kök çevresinden yayılır.
    if i==1:
        for j in range(12):
            a = j*2.4
            p = yon(a)*u(.025,.31)-Z*.045
            q = p+yon(a)*.082+Z*u(.12,.24)
            dal(p,q,.029,.012)
            for k in range(22):
                t = a+u(-1.55,1.55)
                d = u(.08,.8)
                end = q+yon(t)*d+Z*(u(.76,1.19)-d*1.04)
                bend = q.lerp(end,.55)+Z*d*.51
                w = yon(t+1.57,u(-.65,.65))*u(.009,.026)
                b = len(L)
                L.extend((q,bend+w,bend-w,end))
                F.extend(((b,b+1,b+2),(b+1,b+3,b+2)))
    for j in range(0 if i==1 else 5 if agac else 6):
        a = j*2.4+u(-.38,.38)
        p = yon(a)*h*.014-Z*.09
        q = (yon(a)*u(.045,.14)+Z*(u(.23,.41) if agac else u(.07,.17)))*h
        s = h*(.021 if agac else .011)
        mid = p.lerp(q,.46)+yon(a+1.4)*h*u(-.047,.048)
        dal(p,mid,s*1.22,s*.84,5)
        dal(mid,q,s*.87,s*.66,5)
        for l in range(3 if agac else 2):
            t = a+u(-1.2,1.2)
            b = q+h*(yon(t)*u(.06,.21)+Z*u(.07 if i==0 else .14,.35))
            dal(q,b,s*.68,s*.28,4)
            for k in range(4 if agac else 3):
                c = t+k*2.4
                e = b+h*(yon(c)*u(.07,.19)+Z*u(.04,.24))
                dal(b,e,s*.31,s*.07)
                demet(b,e,c)
    # Her türün boyu ve taç genişliği ayrı ayarlanır.
    scale = h/max(p.z for p in L)
    for p in {id(q):q for q in v+L}.values():
        if p.z>0:
            p.z *= scale
        p.x *= [1.12,1,.83,1.21,.94][i]
        p.y *= [1.08,1,.87,1.14,.97][i]
    nesne('dal',v,f)
    merkez = Z*h*.62
    for j,(a,b,c) in enumerate(F):
        if (L[b]-L[a]).cross(L[c]-L[a]).dot(L[a]-merkez)<0:
            F[j]=(a,c,b)
    o = nesne('yaprak',L,F)
    for face in o.data.polygons:
        face.use_smooth=True
    normals = []
    for face in o.data.polygons:
        for k in face.vertices:
            radial = (L[k]-merkez).normalized()
            normals.append((radial+face.normal*.045).normalized())
    o.data.normals_split_custom_set(normals)

HEPSI = {ad+'_'+chr(97+j):partial(fn,j+k) for ad,fn,n,k in
         [('kaya',kaya,8,0),('moloz',moloz,3,0),('cali',bitki,3,0),('agac',bitki,2,3)] for j in range(n)}

if __name__=='__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for ad in [a for a in args if not a.startswith('--')] or HEPSI:
        ortak.temizle()
        HEPSI[ad]()
        bpy.context.view_layer.update()
        bit = ad.startswith(('cali','agac'))
        ortak.disa_aktar(ad,ao=True,ao_boy=1.0 if bit else .5)
        if '--resim' in args:
            pts = [v.co for o in bpy.context.scene.objects for v in o.data.vertices]

            aci = (-56,33) if '--yan' in args else (24,14 if bit else 24)

            t,g = map(radians,aci)
            d = yon(t-tau/4)*cos(g)+Z*sin(g)
            right = yon(t)
            up = d.cross(right)
            def center(axis):
                a = [p.dot(axis) for p in pts]
                return (max(a)+min(a))/2
            target = sum((axis*center(axis) for axis in (right,up,d)),V())
            boy = max(q.dot(d)+max(abs(q.dot(right))*3.85,abs(q.dot(up))*5.8)
                      for q in (p-target for p in pts))
            # Zemin yalnızca önizlemede bulunur.
            bpy.ops.mesh.primitive_plane_add(size=400)
            ortak.ata(bpy.context.object,ortak.malzeme('tas',RENK['tas'],.94))
            bpy.context.scene.view_settings.look = 'AgX - Medium High Contrast'
            ortak.onizle(os.path.join(ortak.CIKTI,ad+'.png'),target,boy,aci,w=720,h=480,ornek=12)
