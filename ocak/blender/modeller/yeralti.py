"""Yeraltı makineleri ve kuyu tesisleri. Blender -b -P model.py -- [ad ...] [--resim]"""
import sys, os, random
from math import sin, cos, pi, sqrt
sys.dont_write_bytecode=True
ROOT=os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(ROOT, '..'), os.path.join(ROOT, '..', '..', '..', 'film', 'blender')]
import bpy, bmesh, ortak
from mathutils import Vector as V
from araclar import MAL
ortak.CIKTI=os.path.join(ROOT, '..', '..', '..', 'data', 'yeralti', 'model')
MAL.update(beton=((.42,.41,.39),.9,0),turuncu=((.85,.18,.025),.5,0),yesil=((.025,.28,.13),.5,0))
Y,D,S,T,W,R,O,G,L,H,F,B,C='boya koyu celik lastik beyaz kirmizi turuncu yesil oluklu kasa far bant beton'.split()
sign=(-1,1)
tau=2*pi
parts={}

# Aynı malzeme ve pahtaki parçaları tek ağda topla.
def mesh(v,f,m,w=0,smooth=0):
    a,b,c=parts.setdefault((m,w),([],[],[]))
    n=len(a)
    c.extend(range(len(b),len(b)+smooth))
    a.extend(v)
    b.extend([tuple(i+n for i in p) for p in f])

def finish():
    for (m,w),(a,b,c) in parts.items():
        d=bpy.data.meshes.new(m)
        d.from_pydata(a,[],b)
        bm=bmesh.new()
        bm.from_mesh(d)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(d)
        bm.free()
        for i in c: d.polygons[i].use_smooth=True
        d.update()
        o=bpy.data.objects.new(m,d)
        bpy.context.collection.objects.link(o)
        ortak.ata(o,ortak.malzeme(m,*MAL[m],isima=1.6 if m==F else 0))
        if w: ortak.pah(o,w,1)
    parts.clear()

def loft(rows,m,w=0,smooth=False,loop=False):
    n=len(rows[0])
    k=n*len(rows)
    f=[(i+j,i+(j+1)%n,(i+n+(j+1)%n)%k,(i+n+j)%k)
       for i in range(0,k if loop else k-n,n) for j in range(n)]
    h=len(f)
    if not loop: f.extend([tuple(reversed(range(n))),tuple(range(k-n,k))])
    mesh(sum(rows,[]),f,m,w,h if smooth else 0)

def plate(x,width,p,m=Y,w=.015,axis=0):
    def point(t,a,b):
        return ((t,a,b),(a,t,b),(a,b,t))[axis]
    loft([[point(x+s*width/2,a,b) for a,b in p] for s in sign],m,w)

def box(x,y,z,a,b,c,m=Y,w=0):
    plate(x,a,[(y+j*b/2,z+k*c) for j,k in [(-1,0),(1,0),(1,1),(-1,1)]],m,w)

def path(p,r,m=D,n=8,rect=None,w=0):
    p=list(map(V,p))
    u=None
    rows=[]
    for i,a in enumerate(p):
        t=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized()
        if u is None: u=V((1,0,0)) if abs(t.x)<.95 else V((0,1,0))
        v=t.cross(u).normalized()
        u=v.cross(t)
        if rect:
            rows.append([a+u*(j*rect[0]/2)+v*(k*rect[1]/2) for j,k in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        else:
            q=r[i] if isinstance(r,list) else r
            rows.append([a+q*(u*cos(j*tau/n)+v*sin(j*tau/n)) for j in range(n)])
    loft(rows,m,w,not rect and n>=8)

def rod(a,b,r,m=S,n=10): path([a,b],r,m,n)
def beam(a,b,d,m=Y,e=None,w=0): path([a,b],0,m,rect=(d,e or d),w=w)
def X(x,y,z,l,r,m=S,n=12): rod((x-l/2,y,z),(x+l/2,y,z),r,m,n)
def A(x,y,z,l,r,m=S,n=12): rod((x,y-l/2,z),(x,y+l/2,z),r,m,n)
def Z(x,y,z,l,r,m=S,n=12): rod((x,y,z),(x,y,z+l),r,m,n)

def ram(a,b,r):
    a,b=V(a),V(b)
    def seg(t,q,d,m): rod(a.lerp(b,t),a.lerp(b,q),r*d,m,12)
    seg(0,.66,1,Y)
    seg(.63,.695,1.13,D)
    seg(.69,1,.65,L)
    seg(.05,.09,1.09,S)

def lamp(x,y,z,s=1,r=.085,m=F):
    A(x,y-s*.065,z,.14,r*1.35,D)
    A(x,y+s*.008,z,.026,r*1.13,S)
    A(x,y+s*.022,z,.019,r,m)

def rail(p,r=.024,m=Y):
    if len(p)>5:
        q=list(map(V,p))
        p=[q[0]]+[a.lerp(b,t) for a,b in zip(q,q[1:]) for t in (.24,.76)]+[q[-1]]
    path(p,r,m,8)

def wheels(axles,x,r,b):
    # Boğumlu yanak, iki sıra şaşırtmalı diş ve planet göbek
    for y in axles:
        X(0,y,r,2*x,.21,D)
        for s in sign:
            a=s*x
            rows=[]
            for h,k in [(-.45,.48),(-.5,.65),(-.48,.85),(-.39,.955),(.39,.955),(.48,.85),(.5,.65),(.45,.48)]:
                rows.append([(a+h*b,y+k*r*cos(i*tau/32),r+k*r*sin(i*tau/32)) for i in range(32)])
            loft(rows,T,smooth=True,loop=True)
            for i in range(20):
                for j in sign:
                    t=(i+.12*j)*tau/20
                    def tread(h,k,q):
                        return (a+j*h*b,y+r*k*cos(t+q),r+r*k*sin(t+q))
                    loft([[tread(h,k,q+offset) for k,q in [(.887,-.11),(1,-.09),(1,.09),(.887,.11)]]
                          for h,offset in [(.005,0),(.37,.087),(.48,.058)]],T)
            for h,k in [(.49,.59),(.47,.804)]:
                loft([[(a+s*b*(h+d),y+r*(k+e)*cos(i*tau/24),r+r*(k+e)*sin(i*tau/24)) for i in range(24)]
                      for d,e in [(0,-.028),(.032,-.013),(.032,.012),(0,.028)]],T,smooth=True,loop=True)
            X(a,y,r,b*.93,r*.53,D,24)
            for h,l,k,m,n in [(.46,.08,.504,Y,24),(.498,.035,.435,H,24),(.52,.055,.33,Y,20),(.56,.11,.235,D,16),(.616,.024,.18,S,16)]:
                X(a+s*h*b,y,r,b*l,r*k,m,n)
            for i in range(10):
                X(a+s*.56*b,y+r*.28*cos(i*tau/10),r+r*.28*sin(i*tau/10),.034,.027,S,6)

def guard(s,x,y,z,b):
    plate(s*x,b,[(y-.99,z-.24),(y-.76,z),(y+.75,z),(y+.98,z-.2),(y+.98,z-.11),(y+.78,z+.095),(y-.8,z+.095),(y-.99,z-.14)],Y,.012)
    beam((s*.53,y+.34,z-.368),(s*x,y+.34,z+.028),.089,D)
    box(s*x,y-.97,z-.64,b*.94,.04,.46,B)

def hinge(y):
    for z in (.49,1.18):
        box(0,y,z,.6,1.08,.14,Y,.03)
        Z(0,y,z-.04,.23,.205,S)
    Z(0,y,.52,.8,.155,D)
    for s in sign:
        ram((s*.54,y-.68,.86),(s*.52,y+.66,.83),.087)
        for i in range(3):
            rail([(s*(.28+.075*i),y+t,1.3+.08*i+.21*cos(3*t)) for t in [-.66,-.39,0,.39,.66]],.032,T)

def cab(x,y,z,b,h):
    # Basamak, eğik ön cam, silecek ve koruyucu tavan
    a=b/2
    box(x,y,z-.094,1.07,b,.104,Y,.026)
    t=y+(.524 if y<0 else -.459)
    box(x,t,z-1.29,1.04,.435,1.21,Y,.035)
    p=[(y-a,z),(y+a,z),(y+a-.13,z+h),(y-a+.04,z+h)]
    plate(x,1.015,p,'cam',.022)
    for s in sign:
        for j,k in [(0,3),(1,2)]:
            beam((x+s*.49,*p[j]),(x+s*.49,*p[k]),.098,D,.105,.012)
        box(x+s*.497,y-.14,z,.052,.056,h,D)
        box(x+s*.534,t,z-.42,.025,.402,.4,D)
        box(x+s*.55,t,z-.4,.025,.37,.355,Y,.01)
        box(x+s*.57,t,z-.16,.035,.18,.038,D)
        rail([(x+s*.51,y+a-.09,z+h-.13),(x+s*.645,y+a+.07,z+h-.09),(x+s*.645,y+a+.07,z+h-.27)],.019,D)
        box(x+s*.645,y+a+.07,z+h-.4,.105,.075,.24,D,.025)
        box(x+s*.645,y+a+.029,z+h-.38,.082,.015,.19,S)
    box(x,y,z+h-.035,1.18,b+.13,.085,D,.022)
    for s in sign:
        box(x+s*.507,y+.259,z,.041,.033,h,D)
        for i in range(2):
            box(x+s*.526,y-a+.07,z+.128+i*.35,.046,.09,.102,S,.008)
    box(x,y,z+h+.035,1.24,b+.19,.09,Y,.028)
    A(x-.36,y+a,z+.01,.094,.039,D)
    rod((x-.36,y+a+.023,z),(x+.14,y+a-.057,z+h*.63),.017,T)
    rod((x-.13,y+a-.015,z+h*.3),(x+.34,y+a-.09,z+h*.89),.022,T)
    for i in range(3):
        box(x-.5,t,z-1.24+.26*i,.28,.54,.065,D,.012)
        for k in range(4): box(x-.58+.05*k,t,z-1.18+.26*i,.017,.5,.013,S)
    rail([(x-.54,t-.197,z-.83),(x-.64,t-.197,z-.76),(x-.64,t-.197,z+.22),(x-.51,t-.197,z+.29)])
    Z(x+.36,y-.4,z+h+.115,.045,.095,D)
    Z(x+.36,y-.4,z+h+.16,.115,.072,O)

def stack(x,y,z):
    Z(x,y,z,.58,.142,D,16)
    for i in range(6): Z(x,y,z+.1+i*.075,.022,.15,S,16)
    path([(x,y,z+.53),(x,y,z+.71),(x,y-.07,z+.79),(x,y-.21,z+.82)],.093,D,12)

def vent(s,x,y,z,b,h):
    box(s*x,y,z,.044,b,h,D,.012)
    for i in range(1,10): box(s*(x+.03),y-b/2+i*b/10,z+.026,.035,.027,h-.052,S)
    for j in sign:
        for k in (.04,h-.04): X(s*(x+.03),y+j*(b/2-.042),z+k,.025,.019,L,6)

def rocks(bucket=False):
    rng=random.Random(19)
    # Engebeli yüzey ve üstüne kırıklı cevher
    m='yuk'
    n,k=(12,6) if bucket else (13,19)
    def pos(i,j):
        u,v=i/n,j/k
        x=(u-.5)*(2.32 if bucket else 2.68)
        y=3.39+1.24*v if bucket else -4.39+4.68*v
        f=sin(pi*u)*sin(pi*v)
        z=.15+.82*(1-v)+.24*f if bucket else 2.08+.4*f+.12*v
        return x,y,z+rng.uniform(-.065,.065)
    rows=[]
    for j in range(k+1):
        top=[pos(i,j) for i in range(n+1)]
        rows.append(top+[(x,y,.097 if bucket else 1.801) for x,y,z in reversed(top)])
    loft(rows,m)
    for j in range(k):
        for i in range(n):
            x,y,z=rows[j][i]
            a=rng.uniform(.078,.164)
            x+=rng.uniform(.061,.146)
            y+=rng.uniform(.046,.152)
            rows2=[]
            for h,d in [(-.125,.68),(.045,1.13),(rng.uniform(.105,.2),.59)]:
                rows2.append([(x+a*d*cos(t)+.024*rng.random(),y+a*d*sin(t),min(2.782,z+h+rng.uniform(-.037,.037))) for t in [q*tau/5+h for q in range(5)]])
            loft(rows2,m)


def nose(s,y,w,z):
    # Gömme radyatör ve çeki kulağı
    box(0,y-s*.14,z,w,.24,.75,D,.04)
    for i in range(12):
        box(0,y,z+.05+.058*i,w-.12,.047,.022,S)
    for j in range(-2,3):
        box(j*w*.18,y+s*.032,z+.025,.04,.047,.69,D)
    box(0,y-s*.15,z-.41,w+.81,.42,.4,D,.06)
    for j in sign:
        box(.16*j,y+s*.075,z-.36,.08,.18,.21,H,.02)
        x=j*(w/2+.205)
        box(x,y-s*.19,z,.42,.37,.71,Y,.055)
        box(x,y,z+.27,.395,.08,.31,D,.028)
        for q in sign: lamp(x+.092*q,y+s*.054,z+.422,s,.068,R if s<0 and q==j else F)
        for q in range(3):
            box(x+(q-1)*.118,y+s*.012,z+.086,.11,.038,.087,W if q==1 else R)
        for q in range(4):
            A(j*(.38+.2*q),y+s*.063,z-.21,.025,.035,S,6)
    X(0,y+s*.13,z-.25,.46,.043,S)

def kamyon():
    wheels([3,-1.3,-3.2],1.15,.82,.58)
    hinge(.65)
    box(0,-1.96,.59,1.51,4.48,.63,D,.07)
    for s in sign:
        box(s*.64,-2.04,1.13,.21,4.41,.59,Y,.03)
        box(s*1.13,-4.17,.69,.67,.065,.89,B)
        beam((s*.54,-3.91,1.1),(s*1.18,-4.31,1.6),.145,D)
        box(s*1.13,-4.25,1.31,.59,.2,.22,D,.022)
        for j in sign: lamp(s*1.13+.14*j,-4.36,1.42,-1,.072,R)
        X(s*.82,-4.03,1.51,.25,.141,S)
        ram((s*.755,-1.02,.81),(s*.755,-.31,1.87),.088)
    p=[(-5.0331,2.015),(-4.24,1.695),(-.1,1.695),(.69,2.05),(.925,2.63),(.799,2.635),(.58,2.14),(-.13,1.805),(-4.22,1.805),(-5.01,2.13)]
    plate(0,2.81,p,H,.015)
    for s in sign:
        plate(s*1.426,.098,[p[0],p[1],p[2],p[3],p[4],(-4.72,2.425)],H,.016)
        for a,b in zip(p,p[1:4]): beam((s*1.48,*a),(s*1.48,*b),.12,Y,.114,.012)
        beam((s*1.442,-4.73,2.419),(s*1.442,.91,2.626),.18,Y,.115,.014)
        for i in range(6):
            y=-4.37+i*.845
            beam((s*1.49,y,1.8 if i==0 else 1.71),(s*1.49,y+.28,2.44+.031*i),.103,Y,.134,.012)
            box(s*1.48,y+.49,2.274,.019,.29,.065,W if i%2 else R)
    box(0,2.99,.58,1.57,3.82,.87,D,.065)
    plate(.23,1.18,[(1.28,1.22),(4.84,1.22),(4.86,1.65),(3.65,1.91),(1.28,1.91)],Y,.055)
    box(-.58,3.69,1.28,.53,2.28,.54,Y,.035)
    for s in sign:
        guard(s,1.145,3,1.704,.74)
        box(s*1.078,4.45,1.04,.62,1,.72,Y,.06)
        vent(s,1.383,4.47,1.16,.71,.43)
        rail([(s*1.32,2.61,1.78),(s*1.32,2.72,2.055),(s*1.32,3.83,2.055),(s*1.32,3.96,1.77)])
        for i in range(2): lamp(s*(.9+.28*i),4.975,1.598,1,.082)
    nose(1,4.987,1.66,.94)
    cab(-.807,1.752,1.817,1.39,.693)
    box(1.08,1.67,.9,.64,1.17,.98,H,.052)
    vent(1,1.4,1.67,1.1,.92,.57)
    stack(.98,1.59,1.87)
    for j in sign:
        box(.18+j*.485,2.817,1.899,.035,1.28,.032,H)
        for y in (2.29,3.31): Z(.18+j*.485,y,1.923,.026,.029,S,6)
        beam((j*.665,3.66,1.864),(j*.665,4.784,1.638),.045,H)
        for i in range(4): box(j*1.484,2.266+.11*i,1.742,.029,.096,.063,R if i%2 else W)
        rail([(j*1.26,4.261,1.721),(j*1.26,4.313,1.859),(j*1.26,4.672,1.859),(j*1.26,4.723,1.738)],.022,D)
    for i in range(10): box(.18,2.31+i*.114,1.9,.87,.067,.04,D)
    rocks()

def yukleyici():
    wheels([-1.75,1.75],.946,.8,.594)
    hinge(.12)
    box(0,-2.58,.54,1.22,4.18,.91,D,.08)
    plate(0,2.42,[(-4.89,.61),(-2.68,.61),(-2.61,1.61),(-3.17,1.88),(-4.81,1.79)],Y,.065)
    nose(-1,-4.827,1.65,1.01)
    for s in sign:
        for y in (-1.75,1.75): guard(s,.939,y,1.66,.691)
        for i in range(2): vent(s,1.207,-4.204+i*.915,1.021,.8,.522)
        plate(s*1.18,.27,[(-4.91,.62),(-4.57,.44),(-3.39,.47),(-3.12,.89),(-4.91,1.045)],H,.044)
        for i in range(5):
            X(s*1.32,-4.68+.26*i,.742,.027,.038,S,6)
        rail([(s*1.119,-4.66,1.77),(s*1.119,-4.58,2.02),(s*1.119,-3.41,2.08),(s*1.119,-3.29,1.81)])
        beam((s*.56,1.224,1.08),(s*.848,.945,1.757),.127,H)
        box(s*.864,.871,1.68,.445,.31,.28,D,.037)
        for i in sign: lamp(s*.864+i*.097,1.04,1.823,1,.073)
        box(s*.864,1.209,1.951,.44,.053,.039,H)
        beam((s*.86,1,1.913),(s*.86,1.212,1.962),.042,D)
        for y in (-4.612,-3.814,-2.893):
            box(s*1.23,y,1.081,.061,.073,.377,H,.012)
            for z in (1.134,1.411): X(s*1.265,y,z,.039,.023,S,6)
        for j in range(4): box(s*1.313,-4.762+j*.159,.882,.035,.144,.079,W if j%2 else R)
        box(s*1.299,3.477,.482,.069,.455,.193,D,.016)
        for j in range(3): X(s*1.328,3.343+.135*j,.579,.04,.037,S,6)
        beam((s*1.322,3.357,.311),(s*1.322,4.347,.264),.042,S,.102,.009)
    box(0,-3.99,1.83,1.52,1.41,.085,D,.022)
    for i in range(14): box(0,-4.58+i*.092,1.91,1.42,.04,.028,S)
    stack(.807,-2.974,1.71)
    box(.79,-1.237,1.426,.8,1.63,.463,Y,.05)
    Z(.754,-1.63,1.88,.293,.175,D)
    Z(.754,-1.63,2.15,.062,.21,S)
    cab(-.646,-1.123,1.76,1.49,.679)
    box(0,1.401,.58,1.195,2.01,.676,H,.047)
    for s in sign:
        x=s*.438
        plate(x,.215,[(.51,1.04),(.62,1.57),(1.73,1.73),(2.76,1.116),(3.232,.46),(3.02,.303),(2.494,.885),(1.61,1.352),(.75,1.245)],Y,.033)
        ram((x,.716,.81),(x,2.39,1.195),.119)
        for y,z in [(.75,1.383),(2.388,1.153),(3.07,.48),(1.81,1.53)]:
            X(x,y,z,.286,.127,D)
            X(x,y,z,.311,.082,S)
        rail([(s*.55,.7,1.51),(s*.55,1.68,1.69),(s*.55,2.39,1.241)],.025,T)
    X(0,1.81,1.53,1,.133,H)
    beam((0,1.974,1.19),(0,1.72,2.012),.197,Y,.229,.017)
    ram((0,.578,1.46),(0,1.72,1.969),.132)
    beam((0,1.951,1.28),(0,3.17,1.033),.16,D)
    for y,z in [(1.72,1.97),(1.95,1.28),(3.12,1.046)]: X(0,y,z,.358,.116,S)
    p=[(4.81,.021),(3.58,.021),(3.29,.135),(3.055,.424),(3.01,.894),(3.28,1.39)]
    plate(0,2.56,p+[(3.38,1.36),(3.129,.838),(3.165,.44),(3.45,.18),(3.65,.107),(4.81,.107)],S,.013)
    for s in sign:
        plate(s*1.276,.113,p+[(3.782,1.23),(4.73,.243)],H,.018)
        beam((s*1.29,3.72,1.251),(s*1.29,4.75,.193),.11,S,.164,.015)
    for i in range(9):
        plate((i-4)*.29,.21,[(4.51,.032),(4.95,0),(4.95,.068),(4.58,.164)],D,.012)
    rocks(True)







def jumbo():
    wheels([.4,-3],.95,.62,.42)
    plate(0,1.42,[(-5.1,.54),(1.95,.48),(2.09,1.09),(1.17,1.26),(-.89,1.26),(-1.21,1.52),(-3.855,1.52),(-4.03,.87),(-5.1,.82)],H,.053)
    box(0,-2.453,1.34,2.11,2.81,.54,Y,.051)
    box(.43,-2.49,1.86,.95,2.36,.23,D,.045)
    for i in range(16): box(.43,-3.53+i*.136,2.081,.84,.051,.033,S)
    stack(-.654,-3.31,1.842)
    for i in range(3): Z(-.59,-1.58-.451*i,1.843,.331,.186,W)
    cab(0,-.095,1.77,1.579,.82)
    box(0,-.095,2.706,2.21,1.94,.121,Y,.04)
    box(0,-.09,1.24,1.85,1.77,.467,Y,.056)
    Z(.356,-.478,2.813,.06,.117,D)
    Z(.356,-.478,2.866,.126,.086,O)
    for s in sign:
        box(s*.443,-5.043,.656,.407,.108,.254,D,.018)
        lamp(s*.46,-5.065,.777,-1,.079,R)
        for j in range(4): box(s*(.099+j*.156),-5.093,.588,.142,.014,.07,W if j%2 else R)
        for i in (range(3) if s==1 else ()):
            Z(-.59,-1.58-.451*i,2.161,.048,.197,D)
            Z(-.59,-1.58-.451*i,2.202,.051,.083,S)
        rail([(s*.55,-4.8,.734),(s*.55,-5.016,.987),(s*.55,-5.042,1.303)],.034,S)
    X(0,-5.042,1.295,1.153,.042,S)
    # Makaralı kablo besleme
    X(0,-4.492,1.454,1.73,.234,S)
    for i in range(15):
        X((i-7)*.076,-4.492,1.454,.073,.548,T,24)
    for s in sign:
        X(s*.605,-4.492,1.454,.077,.602,Y,24)
        X(s*.657,-4.492,1.454,.048,.45,D,20)
        for j in range(6):
            t=j*tau/6
            beam((s*.691,-4.492,1.454),(s*.691,-4.492+.51*cos(t),1.454+.51*sin(t)),.051,H,.087)
        X(s*.766,-4.492,1.454,.251,.14,S)
        for y in (-4.811,-4.173): beam((s*.78,y,.655),(s*.78,-4.492,1.471),.134,D)
        for y in (-3,.4): guard(s,.954,y,1.292,.536)
        for i in range(2): vent(s,1.055,-3.091+i*1.25,1.447,1.115,.328)
        rail([(s*.952,-3.687,1.855),(s*.952,-3.585,2.237),(s*.952,-1.361,2.237),(s*.952,-1.233,1.861)])
        for j in sign:
            beam((s*.91,j*.78-.09,1.37),(s*.993,j*.866-.09,2.767),.086,D)
            lamp(s*.818,j*.95-.09,2.681,j,.092)
        for i in range(4): box(s*.877,-1.581,.404+i*.236,.556,.509,.064,D,.01)
        for j in sign: box(s*1.057,-1.581+j*.222,.412,.054,.054,.979,S)
        for y in (-4.617,1.68):
            x=s*(1.368 if y<0 else 1.499)
            beam((s*.521,y,.73),(x*.862,y,.925),.326,Y,.422,.026)
            box(x,y,0,.478,.458,.081,D,.015)
            Z(x,y,.077,.094,.149,S)
            ram((x*.822,y,1.263),(x,y,.159),.134)
            Z(x*.822,y,1.22,.12,.146,D)
            lamp(s*1.026,y+(.198 if y>0 else -.198),.943,1 if y>0 else -1)
        # Döner mesnet, teleskop ve iki ayrı kotta delgi kızağı
        a=(s*.549,1.877,1.361)
        b=(s*.876,4.27,1.687+(s+1)*.35)
        x=s*1.146
        z=b[2]+.349
        Z(a[0],a[1],.88,.514,.278,D,16)
        beam(a,b,.375,Y,.411,.029)
        for t in (.11,.58,.938):
            beam(V(a).lerp(V(b),t),V(a).lerp(V(b),t+.057),.414,H,.452,.013)
        X(*a,.544,.254,Y)
        X(*a,.582,.15,S)
        ram((s*.589,1.847,.704),V(a).lerp(V(b),.72),.127)
        beam(b,(x,5.21,z-.183),.256,S,.257,.017)
        X(*b,.52,.212,D)
        X(*b,.571,.144,Y)
        Z(x,5.159,z-.33,.291,.187,Y)
        box(x,5.854,z-.094,.283,4.31,.188,S,.023)
        for j in sign:
            box(x+j*.144,5.85,z+.044,.06,4.305,.069,L)
            box(x+j*.136,5.85,z-.09,.053,4.305,.044,D)
        box(x,4.348,z+.107,.335,1.086,.146,Y,.019)
        A(x,4.438,z+.291,1.148,.12,D)
        for y in (4,4.408,4.861): A(x,y,z+.291,.126,.154,Y)
        A(x,6.512,z+.291,3.092,.034,S)
        for y in (5.218,6.519,7.868):
            box(x,y,z+.066,.223,.121,.217,H,.013)
            A(x,y,z+.291,.17,.093,D)
        A(x,8.071,z+.291,.158,.067,H,8)
        for i in range(5):
            q=i*.054
            rail([(s*(u+q),y,h) for u,y,h in [(.41,1.038,1.529),(.621,1.549,1.855),(.844,2.027,1.753),(.82,2.707,1.292),(.925,3.488,z-.574),(1.16,4.404,z-.482),(1.383,4.593,z-.227),(1.39,4.34,z+.032),(1.21,3.609,z+.157),(1.019,3.479,z+.29),(1.048,3.989,z+.29)]],.026,T if i!=1 else D)
        rail([(x+s*.16,4.54,z+.239),(x+s*.27,4.756,z+.067),(x+s*.28,5.64,z-.172),(x+s*.28,6.096,z-.163),(x+s*.227,6.23,z),(x,6.08,z+.032)],.044,T)

def siginak():
    box(0,-.013,.185,1.954,4.808,1.913,O,.061)
    box(0,0,2.092,2.098,4.995,.108,O,.026)
    for s in sign:
        x=s*.794
        plate(x,.191,[(-2.6,.175),(-2.36,0),(2.36,0),(2.6,.175),(2.55,.227),(-2.55,.227)],D,.02)
        for z in (.222,1.997): box(s*1.001,0,z,.098,4.891,.098,H,.012)
        for i in range(7):
            y=(i-3)*.793
            box(s*1.002,y,.263,.093,.095,1.779,O,.012)
            box(0,y,2.143,1.955,.058,.057,H) if s==1 else None
            for z in (.363,1.919): X(s*1.044,y,z,.012,.023,S,6)
            if i<6:
                box(s*.98,y+.395,1.521,.017,.686,.095,W)
                for z in (.572,.837,1.169):
                    box(s*.982,y+.394,z,.028,.552,.066,O,.012)
        vent(s,.994,-1.985,1.16,.597,.321)
        box(s*.589,-2.441,.389,.422,.06,1.412,D,.03)
        for i in range(2):
            a=s*(.481+.23*i)
            path([(a,-2.493,z) for z in (.42,.48,1.53,1.607,1.705)],[.07,.103,.103,.041,.041],G,12)
            for z in (.673,1.318): Z(a,-2.493,z,.08,.107,S)
        box(s*.76,2.404,1.713,.38,.136,.216,D,.021)
        lamp(s*.76,2.507,1.831,1,.084,F if s<0 else R)
        for y in (-1.81,1.81):
            box(s*.858,y,2.141,.266,.317,.057,S,.008)
            for j in sign: Z(s*.858,y+j*.105,2.193,.007,.031,D,6)
        box(s*.757,2.409,.48,.339,.064,.301,D,.01)
        for i in range(5): box(s*.757,2.441,.512+i*.055,.291,.036,.024,S)
        for i in range(3):
            box(s*1.029,-1.57+1.57*i,.247,.04,.582,.053,W)
    box(0,2.404,.279,1.16,.097,1.749,D,.04)
    box(0,2.477,.313,1.078,.091,1.682,W,.036)
    for r,y,m in [(.236,2.526,S),(.187,2.549,T),(.163,2.564,'cam')]: A(0,y,1.536,.028,r,m,24)
    for i in range(10): A(.211*sin(i*tau/10),2.55,1.536+.211*cos(i*tau/10),.023,.014,D,6)
    for z in (.55,1.17,1.762):
        box(-.493,2.529,z,.28,.04,.088,S)
        Z(-.552,2.55,z-.035,.159,.035,D)
    A(.322,2.543,1.076,.069,.082,D)
    X(.228,2.578,1.076,.251,.021,S)
    box(.759,2.407,1.016,.339,.083,.478,G,.012)
    box(.759,2.452,1.211,.231,.014,.07,W)
    box(.759,2.456,1.13,.07,.019,.231,W)
    rail([(-.769,2.366,.716),(-.769,2.561,.77),(-.769,2.561,1.482),(-.769,2.363,1.524)],.027,S)
    box(0,2.448,.151,1.35,.304,.088,S,.013)


def agiz():
    # Kemerin kesiti boyunca sürekli, iki yüzlü kalın sac
    def arch(y,d):
        p=[(-3.18-d,y,.563)]
        for i in range(7):
            t=i*pi/12
            p.append((-2.08-(1.1+d)*cos(t),y,5.17+(1.1+d)*sin(t)))
        return p+[(-x,y,z) for x,y,z in reversed(p)]
    def shell(seq,m):
        loft([arch(y,d)+arch(y,d-.026)[::-1] for y,d in seq],m)
    seq=[(-5.2+i*.65+j,d) for i in range(16) for j,d in [(0,.215),(.18,.215),(.283,.329),(.503,.329)]]
    shell(seq+[(5.2,.215)],L)
    for s in sign:
        for z in (.791,3.514,5.044):
            box(s*3.509,0,z,.043,10.39,.091,S)
            for i in range(9): X(s*3.532,(i-4)*1.25,z+.045,.03,.028,D,6)
        for y in (-5.107,5.11):
            box(s*3.409,y,.563,.147,.133,4.598,S)
        for i in range(2):
            y=-4.468+8.936*i
            box(s*3.204,y,.552,.422,.223,.094,D)
    for i in range(9):
        y=(i-4)*1.253
        shell([(y-.123,.021),(y+.123,.021)],D)
        loft([arch(y+j*.032,.202)+arch(y+j*.032,.016)[::-1] for j in sign],S)
        for s in sign:
            x=s*3.249
            box(x,y,.558,.471,.35,.077,S)
            for j in sign:
                Z(x+s*.18,y+j*.101,.63,.066,.031,D,6)
            for z in (3.38,5.105):
                box(x,y,z,.293,.329,.085,D)
                for j in sign:
                    for k in sign: Z(x+j*.106,y+k*.118,z-.012,.123,.028,L,6)
            for z in (1.652,4.594):
                box(s*3.139,y,z,.151,.28,.14,S)
                X(s*3.058,y,z+.07,.034,.046,D,6)
    for s in sign:
        box(s*3.236,0,0,.786,10.4,.591,C,.055)
        for z in (.942,1.226):
            box(s*2.93,0,z,.094,10.38,.163,Y,.021)
        for i in range(9):
            y=(i-4)*1.25
            box(s*3.008,y,.526,.144,.137,.955,D)
            box(s*2.874,y,.97,.026,.134,.098,R)
        box(s*1.577,-4.904,6.248,.118,.161,.956,D)
        lamp(s*1.958,-5.155,6.247,-1,.111)
        for i in range(5):
            z=.67+i*.368
            box(s*3.195,-5.152,z,.254,.065,.364,Y if i%2==0 else T)
    box(0,-5.026,6.546,4.471,.127,.917,S,.027)
    box(0,-5.102,6.604,4.35,.047,.798,G,.017)
    for i in range(2):
        for s in sign: A(s*2.103,-5.134,6.673+i*.661,.037,.031,L,6)

def ring(y,z,r,l,m,th=.095,n=24):
    loft([[(d*cos(t*tau/n),a,z+d*sin(t*tau/n)) for t in range(n)]
          for a,d in [(y-l/2,r),(y+l/2,r),(y+l/2,r-th),(y-l/2,r-th)]],m,smooth=True,loop=True)

def fan():
    Z(0,0,-1,1.786,2.897,C,36)
    Z(0,0,.772,.166,2.326,D,32)
    Z(0,0,.919,.229,2.169,L,32)
    # Dilimli dirsek ve redüksiyon
    rows=[]
    for i in range(9):
        t=pi/2*i/8
        r=1.57-i*.0275
        rows.append([(r*cos(a*tau/32),1.65-(1.65+r*sin(a*tau/32))*cos(t),1.02+(1.65+r*sin(a*tau/32))*sin(t)) for a in range(32)])
    loft(rows,L,smooth=True)
    for i in (2,4,6,8):
        t=pi/2*i/8
        p=V((0,1.65-1.65*cos(t),1.02+1.65*sin(t)))
        d=V((0,.046*sin(t),.046*cos(t)))
        rod(p-d,p+d,1.635-i*.0275,S,32)
    z=2.67
    for y,b,r,m in [(2.62,2,1.35,L),(4.86,2.526,1.571,Y),(6.935,1.689,1.513,D)]:
        A(0,y,z,b,r,m,32)
    for y in [2.053,2.266,2.479,2.692,2.905,3.118]: ring(y,z,1.402,.078,D)
    for i in range(9): ring(6.25+i*.173,z,1.548,.119,L)
    A(0,9.026,z,2.589,[1.49,2.064],L,32)
    for y,r in [(1.852,1.516),(3.574,1.723),(4.061,1.664),(5.79,1.661),(6.109,1.72),(7.81,1.67),(9.46,1.974),(10.394,2.165)]:
        ring(y,z,r,.174,S,.278)
        for i in range(12):
            t=i*tau/12
            A((r-.061)*cos(t),y,z+(r-.061)*sin(t),.222,.046,D,6)
    A(0,10.34,z,.065,2.028,T,32)
    for i in range(-10,11):
        a=i*.188
        b=sqrt(4.13-a*a)
        X(0,10.417,z+a,2*b,.019,L,6)
        Z(a,10.453,z-b,2*b,.02,S,6)
    for r in (.456,1.295,2.068): ring(10.452,z,r,.071,D,.062)
    for y in (3.939,5.834,9.449):
        box(0,y,-.296,3.31,.674,.821,C,.043)
        for s in sign:
            beam((s*1.269,y,.477),(s*.982,y,1.673),.28,D,.34,.026)
            box(s*1.267,y,.514,.622,.518,.13,S)
    A(-1.884,3.966,2.099,.089,.551,D,24)
    for i in range(-5,6):
        h=i*.091
        X(-1.884,3.913,2.099+h,2*sqrt(.263-h*h),.024,S,6)
    for i in range(14):
        t=i*tau/14
        Z(2.229*cos(t),2.229*sin(t),.925,.084,.065,S,6)
    # Klemens kutulu, soğutma kanatlı motor
    box(-1.827,4.83,1.306,1.476,2.029,.165,D,.031)
    for y in (4.18,5.47): beam((-2.326,y,1.33),(-1.146,y,.368),.18,S)
    A(-1.884,4.83,2.099,1.697,.663,G,24)
    for i in range(16):
        t=tau*i/16
        A(-1.884+.656*cos(t),4.88,2.099+.656*sin(t),1.232,.053,S,6)
    A(-1.884,5.703,2.099,.216,.666,D,20)
    box(-1.966,4.788,2.688,.492,.546,.259,G,.024)
    rail([(-1.94,4.821,2.867),(-1.69,4.82,3.513),(-.872,4.82,4.153),(0,4.82,4.328),(.926,4.82,4.149),(1.833,4.82,3.026),(2.476,4.82,1.391)],.059,T)
    box(3.6,4.5,0,2.4,4.5,.228,C,.037)
    box(3.6,4.5,.222,2.221,4.319,2.29,W,.042)
    box(3.6,4.5,2.49,2.398,4.494,.127,S,.023)
    for s in sign:
        for i in range(4):
            y=2.924+i*1.052
            box(3.6+s*1.116,y,.314,.039,1.023,2.079,L)
            for j in range(8): box(3.6+s*1.158,y,1.633+j*.081,.063,.822,.039,D)
            box(3.6+s*1.155,y+.374,.97,.067,.045,.267,D)
        for i in range(12): box(3.6,4.5+s*2.176,.543+i*.13,1.766,.064,.056,S)

def kacis():
    # Açık kuyu, dört kenarlı beton bilezik
    for s in sign:
        box(s*1.309,0,-.398,.782,3.4,.754,C,.031)
        box(0,s*1.31,-.4,1.839,.78,.753,C,.03)
        for j in sign:
            x,y=s*1.1,j*1.1
            box(x,y,.342,.297,.297,.073,S)
            box(x,y,.402,.113,.115,2.394+j*.115,G,.014)
            for k in sign: Z(x+k*.104,y,.409,.05,.024,D,6)
            beam((x,y,2.206+j*.116),(x-.451*s,y,2.746+j*.116),.071,G)
        for z in (.461,1.323,2.174):
            box(s*1.1,0,z,.083,2.164,.078,G)
            box(0,s*1.1,z,2.147,.086,.074,G)
        for i in range(-8,9):
            box(s*1.098,i*.12,.514,.016,.016,1.711,S)
            box(i*.12,s*1.098,.514,.016,.016,1.711,S)
        for i in range(13):
            box(s*1.11,0,.589+i*.121,.017,2.124,.014,S)
            box(0,s*1.11,.589+i*.121,2.124,.017,.014,S)
        beam((s*1.1,-1.34,2.621),(s*1.1,1.34,2.9),.097,D)
        rail([(s*.27,.597,-1),(s*.27,.597,1.889),(s*.27,.671,1.982),(s*.27,1.118,1.982)],.032,Y)
        for z in (.55,1.34): A(s*.27,.838,z,.5,.027,S)
    for i in range(10): X(0,.596,-.919+.271*i,.555,.023,S,8)
    for i in range(29):
        x=(i-14)*.094
        beam((x,-1.348,2.69+.04*(i%2)),(x,1.348,2.971+.04*(i%2)),.097,L,.057)
    box(0,-1.158,1.705,1.604,.062,.499,G,.017)
    for s in sign:
        box(s*.722,-1.194,1.738,.022,.018,.429,W)
        box(0,-1.198,1.955+s*.194,1.436,.017,.021,W)
    for s in sign:
        beam((s*1.351,-1.34,2.677),(s*1.351,1.34,2.956),.044,S,.116)
        box(0,s*1.339,2.656+s*.14,2.79,.049,.105,S)
        for j in sign:
            box(s*1.456,j*1.369,.343,.304,.38,.028,D)
            for k in sign: Z(s*1.456,j*1.369+k*.106,.366,.046,.039,S,6)
    box(0,-1.197,1.847,.384,.022,.143,W)
    box(0,-1.202,1.769,.137,.026,.314,W)
    rail([(1.196,-.833,1.422),(1.166,-.819,1.758),(1.113,-.849,2.343),(1.072,-.74,2.497),(1.076,0,2.529),(.615,0,2.518),(.615,0,2.322)],.022,T)
    # Kilitli kapı ve tavan vinci
    for x in (-.986,.986): box(x,-1.14,.498,.052,.052,1.688,G)
    for z in (.661,1.563): Z(-1.04,-1.178,z,.157,.042,D)
    box(.929,-1.195,1.197,.302,.076,.106,H,.012)
    box(0,0,2.481,2.253,.133,.186,Y,.014)
    for s in sign:
        box(s*1.093,0,2.581,.154,.228,.195,D,.012)
        box(s*1.094,0,2.207,.084,.09,.39,G)
        box(s*.31,0,2.164,.113,.469,.056,H)
    box(0,0,-.921,2.01,2.01,.04,T)
    for x in (-.327,.327): box(x,0,2.078,.056,.381,.433,D,.019)
    X(0,0,2.265,.76,.162,T,20)
    for i in range(12): X((i-5.5)*.046,0,2.265,.031,.174,S)
    X(.55,0,2.265,.46,.143,Y,16)
    Z(0,-.157,1.202,.996,.012,D)
    Z(0,-.157,1.156,.136,.058,Y)
    rail([(0,-.157,1.156),(-.041,-.157,1.063),(0,-.157,1.017),(.067,-.157,1.038),(.078,-.157,1.093)],.021,S)
    box(1.146,-.835,1.038,.201,.364,.511,Y,.022)
    for i,m in enumerate((R,G)): X(1.259,-.835,1.214+.16*i,.046,.05,m)


views={'kamyon':(0,1.35,20.6,128,19),'yukleyici':(0,1.22,19.7,-52,18),'jumbo':(1.4,1.35,26.8,-57,21),'siginak':(0,1.07,11.9,132,17),'agiz':(0,3.31,28.5,28,15),'fan':(3.9,1.91,28,-137,26),'kacis':(0,1.39,11.5,41,12)}
HEPSI={'y_kamyon':kamyon,'y_yukleyici':yukleyici,'y_jumbo':jumbo,
       'y_siginak':siginak,'y_agiz':agiz,'y_fan':fan,'y_kacis':kacis}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for ad in [a for a in args if not a.startswith('--')] or HEPSI:
        ortak.temizle()
        HEPSI[ad]()
        finish()
        bpy.context.view_layer.update()
        if '--deneme' not in args: ortak.disa_aktar(ad,ao_boy=1.28,ao_isin=8)
        if '--resim' in args:
            y,z,d,a,b=views[ad[2:]]
            if '--ters' in args: a,b=a+180,12
            box(0,0,-1.02,2000,2000,1,C)
            finish()
            ortak.onizle(os.path.join(ortak.CIKTI,ad+'.png'),(0 if ad!='y_fan' else 1,y,z),d,(a,b),w=720,h=480,ornek=12)








