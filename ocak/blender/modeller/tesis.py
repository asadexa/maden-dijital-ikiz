"""Maden sahası. Blender -b -P model.py -- [ad ...] [--resim]"""
import os, sys
from math import sin, cos, tau, ceil
from mathutils import Vector as V
import bpy
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(ROOT, '..'), os.path.join(ROOT, '..', '..', '..', 'film', 'blender')]
import ortak
from araclar import kutu as K, silindir as C, kiris as B, levha as L, mesh, MAL
ortak.CIKTI = os.path.join(ROOT, '..', '..', '..', 'data', 'ocak', 'model')
MAL.update(beton=((.43,.41,.37),.89,0), turuncu=((1,.135,.008),.52,0),
           yesil=((.018,.25,.13),.45,.1), far=((1,.93,.75),.2,0,2))
S = (-1,1)
D,A,W,Y,R,G,T,F = "koyu","celik","beyaz","boya","kirmizi","oluklu","beton","far"

def k(x,y,z,a,b,h,m=A,w=0):
    return K(x,y,z,a,b,h,m,w)

def c(x,y,z,h,r,m=A,n=12,r2=None):
    return C((x,y,z),(x,y,z+h),r,m,n,r2)

def hat(pts,r,m=A,n=8):
    for a,b in zip(pts,pts[1:]):
        C(a,b,r,m,n)

def halka(p,eksen,kesit,m,n=48):
    # Eksen boyunca konum, yarıçap. Kesit içten dışa başlar.
    q=V(eksen).to_track_quat('Z','Y')
    v=[V(p)+q@V((r*cos(tau*i/n),r*sin(tau*i/n),z))
       for z,r in kesit for i in range(n)]
    f=[]
    for j in range(len(kesit)):
        a,b=j*n,(j+1)%len(kesit)*n
        for i in range(n):
            u=(i+1)%n
            f.append((a+i,a+u,b+u,b+i))
    o=mesh(v,f,m)
    if m==W:
        for e in o.data.edges:
            e.use_edge_sharp=e.vertices[0]//n==e.vertices[1]//n
    for face in o.data.polygons:
        face.use_smooth=True

def koni():
    for z,h,r,m in [(0,.057,.258,"lastik"),(.054,.024,.246,"turuncu")]:
        p=[(x*r,y*r,z0) for z0 in (z,z+h) for x,y in
           [(-.75,-1),(.75,-1),(1,-.75),(1,.75),(.75,1),(-.75,1),(-1,.75),(-1,-.75)]]
        ortak.pah(mesh(p,[tuple(range(7,-1,-1)),tuple(range(8,16))]+
            [(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)],m),.006,2)
    c(0,0,.076,.027,.22,"turuncu",48,.202)
    halka((0,0,0),(0,0,1),[(.097,.17),(.098,.198),(.119,.192),(.852,.046),
          (.862,.049),(.895,.048),(.9,.043),(.9,.033),(.89,.029),(.85,.03)],"turuncu")
    for z in (.31,.59):
        r=.193-.199*(z-.119)
        halka((0,0,0),(0,0,1),[(z,r-.004),(z,r),(z+.137,r-.0273),(z+.137,r-.0313)],W)
    for x in S:
        for y in S:
            c(x*.189,y*.189,.077,.004,.021,"lastik")

def levha():
    k(0,0,1.22,2.28,.092,1.18,W,.04)
    k(0,.047,1.275,2.17,.016,1.07,"yesil",.007)
    for z in (1.4,2.22):
        k(0,-.065,z,2.2,.06,.082,A,.008)
    for x in (-.82,.82):
        k(x,-.14,0,.36,.42,.13,T,.022)
        k(x,-.14,.128,.23,.24,.022,D,.005)
        c(x,-.14,.148,2.19,.056,A,20)
        c(x,-.14,2.33,.022,.062,D)
        for s in S:
            for t in S:
                c(x+s*.085,-.14+t*.085,.146,.028,.018,A,6)
        for z in (1.44,2.26):
            k(x,-.19,z-.031,.158,.028,.062,A,.006)
            for s in S:
                C((x+s*.066,-.219,z),(x+s*.066,-.087,z),.012,D,6)
                C((x+s*.066,.052,z),(x+s*.066,.064,z),.012,A,8)

def bariyer():
    kesit=[(.305,.13),(.17,.35),(.113,.88),(.087,.905)]
    for x,w in [(-1.245,.5),(0,1.45),(1.245,.5)]:
        k(x,0,0,w,.605,.105,T,.009)
    z=.094
    L(-1.5,1.5,[(-.305,z),(.305,z)]+kesit+[(-y,h) for y,h in kesit[::-1]],T,.011)
    for s in S:
        x=1.19*s
        for t in S:
            for i,m in enumerate((R,W,R)):
                K(x+(i-1)*.12,t*.131,.69,.118,.016,.108,m,.005,(t*.107,0,0))
            for z in (.44,.61):
                y=t*(.17-(z-.35)*.107)
                C((x,y-t*.006,z),(x,y+t*.004,z),.018,D,12)
        hat([(s*.59,0,.89),(s*.59,0,.96),(s*.62,0,.99),(s*.73,0,.99),
             (s*.76,0,.96),(s*.76,0,.89)],.014,A)

def lastik():
    # Açık göbek, şişkin yanak ve şaşırtmalı kaya dişleri
    halka((0,0,0),(0,1,0),[(-.28,.537),(-.345,.56),(-.35,.62),(-.38,.74),
        (-.373,.91),(-.334,1.048),(-.29,1.12),(.29,1.12),(.334,1.048),
        (.373,.91),(.38,.74),(.35,.62),(.345,.56),(.28,.537)],"lastik",64)
    for s in S:
        for r,y in [(.62,.353),(.94,.368),(.97,.36)]:
            halka((0,s*y,0),(0,1,0),[(-.009,r-.012),(-.009,r+.012),(.009,r+.012),(.009,r-.012)],"lastik")
        for i in range(32):
            a=tau*(i+.24*s)/32
            v=[]
            for r in (1.055,1.2):
                for u,y in [(-.064,0),(.066,0),(.107,.19),(.076,.342),(-.055,.342),(-.028,.19)]:
                    v.append((r*sin(a+u),s*y,r*cos(a+u)))
            f=[tuple(range(5,-1,-1)),tuple(range(6,12))]+[(j,(j+1)%6,(j+1)%6+6,j+6) for j in range(6)]
            mesh(v,f if s>0 else [q[::-1] for q in f],"lastik",.012)

def isik():
    panel()
    k(0,0,.385,1.49,2.45,.18,D,.036)
    k(0,0,.55,1.4,2.32,.99,Y,.065)
    k(0,0,1.525,1.46,2.38,.068,Y,.023)
    C((-.97,0,.35),(.97,0,.35),.073,D)
    for s in S:
        x=s*.87
        halka((x,0,.35),(1,0,0),[(-.098,.174),(-.122,.213),(-.12,.29),
              (-.091,.34),(.091,.34),(.12,.29),(.122,.213),(.098,.174)],"lastik",32)
        def gobek(r,u,v,m,n=16):
            C((x+s*u,0,.35),(x+s*v,0,.35),r,m,n)
        gobek(.186,-.105,.107,G,24)
        gobek(.148,.104,.111,D,24)
        gobek(.101,.11,.127,A)
        gobek(.055,.122,.17,G)
        for i in range(6):
            y,z=.078*cos(i*tau/6),.35+.078*sin(i*tau/6)
            C((x+s*.12,y,z),(x+s*.143,y,z),.014,D,6)
        L(x-.154,x+.154,[(-.51,.46),(-.29,.755),(.29,.755),(.51,.46),(.47,.44),
                          (.266,.711),(-.266,.711),(-.47,.44)],A,.009)
        for y in (-.43,.43):
            k(x,y,.49,.34,.058,.06,D)
        for y in (-.573,.573):
            k(s*.7,y,.622,.021,1.093,.84,D,.008)
            k(s*.715,y,.634,.024,1.066,.815,Y,.01)
            k(s*.73,y*.33,1.02,.026,.062,.144,D,.01)
            for z in (.73,1.29):
                c(s*.733,y*1.82,z,.086,.021,A)
        k(s*.73,.62,.86,.019,.61,.46,D,.007)
        for i in range(8):
            k(s*.745,.62,.89+i*.052,.027,.557,.019,A)
        k(s*.61,-1.227,.425,.184,.038,.094,R,.014)
        B((s*.598,1,.465),(0,2.36,.465),.108,A)
        for t in S:
            X,y=s*1.36,t*.968
            B((s*.59,y,.432),(X,y,.432),.096,A)
            c(X,y,0,.045,.135,D)
            c(X,y,.043,.59,.034,A)
            c(X,y,.305,.387,.054,Y)
            B((X,y,.69),(X,y+.167,.69),.026,D)
    k(0,2.35,.406,.144,.45,.12,A,.024)
    c(0,2.55,.386,.093,.094,D)
    k(0,-1.163,.775,1.09,.04,.579,D,.016)
    for i in range(10):
        k(0,-1.19,.808+i*.053,1,.03,.02,A)
    c(.45,.62,1.58,.27,.071,D)
    C((.45,.62,1.824),(.45,.83,1.89), .049,A)
    c(0,-.6,1.58,.134,.217,D)
    for i in range(5):
        z=1.68+1.44*i
        c(0,-.6,z,1.46,.122-i*.017,D if i==0 else A,12)
        c(0,-.6,z+1.365,.087,.136-i*.017,Y if i<4 else D)
    hat([(.19,-.6,1.58),(.19,-.6,3.1),(.15,-.6,4.57),(.106,-.6,6),
         (.1,-.6,7.44),(.074,-.6,8.89)],.017,"lastik")
    k(0,-.6,8.842,2.07,.103,.103,D,.012)
    for x in (-.78,-.26,.26,.78):
        c(x,-.6,8.94,.16,.042,A)
        k(x,-.6,9.054,.44,.187,.326,D,.028)
        k(x,-.498,9.07,.408,.038,.295,A,.014)
        k(x,-.476,9.089,.37,.02,.256,F,.008)
        for j in range(7):
            k(x+(j-3)*.054,-.702,9.09,.023,.047,.25,A)
        for j in (-1,0,1):
            k(x+j*.095,-.464,9.09,.007,.008,.25,D)


def pencere(x,y,z,w,h):
    k(x,y,z,w,.105,h,D,.014)
    k(x,y+.052,z+.064,w-.128,.03,h-.128,"cam")
    k(x,y+.074,z+.04,.04,.035,h-.08,G)
    k(x,y+.052,z-.035,w+.14,.22,.048,G)

def konteyner(x,y,z,m,ofis=False):
    k(x,y,z+.04,6,2.36,2.5,m,.034)
    for s in S:
        for t in S:
            u,v=x+2.97*s,y+1.15*t
            if ofis:
                k(u,v,0,.34,.34,z+.03,T)
            k(u,v,z+.02,.13,.14,2.56,A if ofis else m)
            for h in (0,2.47):
                k(u,v,z+h,.164,.156,.13,D if ofis else A)
        for h in (.031,2.456):
            k(x,y+s*1.19,z+h,5.89,.076,.114,A if ofis else m)
        if not ofis:
            for j in range(21):
                k(x+(j-10)*.276,y+s*1.193,z+.15,.135,.069,2.3,m)
            for j in S:
                k(x+3*s,y+j*.554,z+.125,.055,1.064,2.31,m)
                for a in (.27,.86):
                    k(x+3.056*s,y+j*a,z+.166,.068,.038,2.21,A)
                    k(x+3.094*s,y+j*a,z+.672,.024,.22,.043,D)
        else:
            for i in range(7):
                k(x+s*3,y+(i-3)*.3,z+.19,.044,.04,2.21,G)
    for j in range(13):
        k(x+(j-6)*.44,y,z+2.536,.094,2.31, .049,m if not ofis else G)
    if not ofis:
        return
    for q in (-1.6,1.4):
        pencere(x+q,y+1.212,z+.95,1.19,1.03)
    k(x,y+1.211,z+.044,.94,.09,2.17,D)
    k(x,y+1.266,z+.073,.847,.047,2.09,G,.014)
    k(x,y+1.299,z+1.23,.58,.028,.67,"cam")
    k(x+.29,y+1.33,z+.995,.146,.081,.044,D)
    k(x,y+1.382,z+2.248,1.18,.47,.069,A)
    for i in range(2):
        k(x,y+1.47+i*.334,0,1.18,.34,.365-i*.18,T,.017)
    k(x+2.44,y+1.352,z+.68,.751,.375,.577,W,.025)
    C((x+2.49,y+1.53,z+.96),(x+2.49,y+1.563,z+.96),.218,D,16)
    for j in range(5):
        k(x+2.49,y+1.568,z+.79+j*.083,.41,.021,.023,G)
    k(x,y-1.19,z+1.7,3,.06,.46,"cam")

def tank(x):
    c(x,-5,.13,5.87,2.1,W,40)
    c(x,-5,5.992,.31,2.149,G,40,.31)
    c(x,-5,6.286,.18,.38,D,16)
    for z in (.21,2,4,5.85):
        c(x,-5,z,.075,2.13,A,32)
    c(x,-5,4.31,.26,2.116,R,40)
    for s in S:
        c(x+s*.25,-2.59,.153,6.79,.04,Y,8)
        for z in (1,3,5.72):
            B((x+s*.25,-2.59,z),(x+s*.25,-3,z),.062,A)
    for j in range(20):
        k(x,-2.59,.359+j*.295,.514,.044,.036,A)
    hat([(x+1,-3.28,.89),(x+1,-2.165,.89),(x+1,-2.165,.46)],.092,A)
    c(x+1,-2.165,.82,.324,.061,D)
    c(x+1,-2.165,1.13,.048,.161,R)
    hat([(x-1,-5,6.09),(x-1,-5,6.79),(x-1,-4.59,6.79),(x-1,-4.59,6.58)],.095,D)

def santiye():
    bakim()
    L(-14,14,[(-9,0),(-9,7),(0,10),(9,7),(9,0)],G,.045)
    for s in S:
        L(-14.45,14.45,[(0,9.98),(s*9.48,6.82),(s*9.48,7.01),(0,10.17)],A)
        for i in range(57):
            x=(i-28)*.5
            B((x,0,10.174),(x,s*9.47,7.017),.055,G)
            k(x,s*9,.215,.060,.084,6.73,G)
        for i in range(37):
            y=(i-18)*.49
            k(s*14,y,.18,.09,.06,9.79-abs(y)/3,G)
        k(s*14,0,0,.17,18.17,.31,T)
        k(0,s*9.04,6.25,28.22,.12,.36,D)
        k(0,s*9.46,6.757,29,.24,.24,G,.02)
        for x in (-13.73,13.73,-4.27,4.27):
            k(x,s*9.09,0,.205,.25,6.72,A)
            hat([(x,s*9.46,6.82),(x,s*9.46,6.43),(x,s*9.29,6.18),
                 (x,s*9.29,.44),(x,s*9.6,.22)],.094,G)
        for y in (-5,0,5):
            k(s*14.064,y,4.166,.091,3.7,1.42,D)
            k(s*14.12,y,4.23,.058,3.55,1.29,"cam")
            for i in range(5):
                k(s*14.16,y+(i-2)*.69,4.193,.046,.042,1.37,G)
        k(s*14.07,0,7,.13,3,1.45,D)
        for i in range(9):
            k(s*14.2,0,7.06+.16*i,.22,2.91,.069,G)
    k(0,0,10.12,29,.415,.146,G,.028)
    for x in (-8.5,0,8.5):
        k(x,9.081,0,6.22,.128,5.83,D,.026)
        for i in range(9):
            k(x,9.151,.054+.62*i,5.91,.065,.587,A,.012)
        for j in range(6):
            k(x+(j-2.5)*.95,9.19,3.246,.799,.06,.334,"cam",.024)
        for s in S:
            k(x+s*3.02,9.217,0,.131,.162,5.73,Y)
            c(x+s*3.31,9.67,0,1.32,.116,Y)
            c(x+s*3.31,9.67,.87,.22,.119,D)
        k(x,9.37,5.76,6.63,.89,.119,A,.015)
        k(x,9.29,5.594,1.21,.24,.174,F)
        k(x,-9.064,3.79,6.4,.087,1.3,"cam")
        for i in range(8):
            k(x+(i-3.5)*.79,-9.13,3.77,.055,.075,1.34,A)
        k(x,0,9.82,3.73,1.78,.85,D)
        for j in range(4):
            k(x,0,10.23+j*.118,3.8,1.86,.045,G)
        k(x,0,10.66,4,2.04,.144,G,.025)
    for i in range(5):
        konteyner(-26-i%3*7.5,4-i//3*13,.35,W,True)
    for i in range(6):
        konteyner(-40+i*7,-26,0,(R,Y,G)[i%3])
    k(29.2,-5,0,17,7,.155,T)
    for s in S:
        k(29.2+s*8.38,-5,.146,.24,7,.575,T,.023)
        k(29.2,-5+s*3.38,.146,16.54,.24,.575,T,.023)
    for x in (24,29.2,34.4):
        tank(x)
    C((22,-2.165,.476),(36.65,-2.165,.476),.105,A)
    for x in (22,27,32,36.5):
        k(x,-2.165,.15,.2,.35,.254,D)
    for x,y in ((-18,15),(20,15),(42,-10)):
        k(x,y,0,.84,.84,.81,T,.046)
        c(x,y,.8,11.2,.165,A,10,.085)
        k(x,y,11.67,1.86,.146,.165,D)
        for s in S:
            k(x+s*.63,y,11.8,.625,.427,.462,D,.032)
            k(x+s*.63,y+.215,11.85,.543,.051,.369,F)


def kork(a,b):
    a,b=V(a),V(b)
    for h in (.54,1.08):
        v=V((0,0,h))
        B(a+v,b+v,.052,Y)
    n=ceil((b-a).length/1.68)
    for i in range(n+1):
        u=a.lerp(b,i/n)
        B(u,u+V((0,0,1.09)), .049,Y)

def bant(a,b):
    # Yerel eksenler tambur merkezlerinden türetilir.
    from mathutils import Matrix
    a,b=V(a),V(b)
    boy=(b-a).length
    y=(b-a).normalized()
    x=V((y.y,-y.x,0)).normalized()
    z=x.cross(y)
    def p(u,v,w):
        return a+x*u+y*v+z*w
    def parca(u,v,w,g,l,h,m,egim=0):
        o=k(0,0,0,g,l,h,m)
        o.matrix_world=Matrix.Translation(p(u,v,w)) @ Matrix((x,y,z)).transposed().to_4x4() @ Matrix.Rotation(egim,4,'Y')
    n=ceil(boy/2.83)
    d=boy/n
    parca(0,boy/2,0,1.5,boy,.091,"bant")
    parca(0,boy/2,-.69,1.42,boy,.061,"bant")
    for s in S:
        for h in (-1.21,.1):
            parca(s*.957,boy/2,h,.146,boy,.165,A)
        parca(s*.866,boy/2,.139,.071,boy,.302,Y)
        parca(s*.504,boy/2,.536,1.035,boy,.06,G,s*.21)
        for i in range(n):
            v=i*d
            h,j=(-1.2,.1) if i%2 else (.1,-1.2)
            B(p(s*.953,v,h),p(s*.953,v+d,j),.089,A)
            parca(s*.94,v,-1.2,.085,.094,1.34,A)
            parca(s*.919,v,.105,.062,.078,.38,A)
    for h,m in [(-.24,D),(-.149,G)]:
        parca(1.13,boy/2,h,.293,boy,.057,m)
    for i in range(n):
        v=i*d
        parca(.124,v,-.351,2.36,.142,.11,A)
        parca(1.137,v,-.25,.202,.112,.146,A)
        C(p(-.93,v,-.124),p(.93,v,-.124),.128,D,6)
        for s in S:
            B(p(0,v,.694),p(s*1.02,v,.48),.055,A)
    for v in (0,boy):
        C(p(-1.04,v,-.301),p(1.04,v,-.301),.385,D,20)
        C(p(-1.16,v,-.301),p(1.16,v,-.301),.207,A,12)
        parca(0,v,-.911,2,.23,.19,A)
    parca(1.341,boy,-.64,.513,.85,.728,Y)
    C(p(1.34,boy-.38,-.275),p(1.34,boy-1.28,-.275),.273,D)
    for s in S:
        parca(s*.861,boy+.066,-1.207,.101,1.24,1.62,"kasa")
    parca(0,boy+.642,-1.199,1.69,.12,1.59,"kasa")
    if boy>30:
        for s in S:
            parca(s*1.54,boy-1,-1.22,1.01,3.66,.134,A)
            for t in (-2.69,.65):
                parca(s*1.45,boy+t,-1.37,1.4,.222,.182,D)
                B(p(s*.962,boy+t,-.56),p(s*1.92,boy+t,-1.31),.089,A)
                kork(p(s*1.057,boy+t,-1.15),p(s*1.99,boy+t,-1.15))
            kork(p(s*2,boy-2.73,-1.15),p(s*2,boy+.76,-1.15))
    # Çaprazlı ayaklar, son açıklık stok sahası için konsol.
    for i in range(1,ceil(boy/14)):
        v=boy*i/ceil(boy/14)
        mid=p(0,v,-1.305)
        if i==ceil(boy/14)-1 and boy>30:
            for s in S:
                top=p(s*1.107,v,3.39)
                B(p(s*1.107,v,-1.311),top,.197,A)
                B(top,p(s*.973,v-7,.09),.076,D)
                B(top,p(s*.973,boy-2.94,.09),.076,D)
            B(p(-1.19,v,3.37),p(1.19,v,3.37),.166,Y)
        B(p(-1.36,v,-1.305),p(1.36,v,-1.305),.24,A)
        for s in S:
            u=mid+x*s*1.16
            k(u.x,u.y,0,.92,.92,.62,T,.04)
            B((u.x,u.y,.57),u,.235,A)
            B(u-V((0,0,2)),p(s*.943,v+2.64,-1.19),.135,A)
            B(u-V((0,0,2)),p(s*.943,v-2.64,-1.19),.135,A)
        for j in range(3):
            s=(-1)**j
            u=mid+x*s*1.16
            r=mid-x*s*1.16
            B((u.x,u.y,.6+j*(u.z-.6)/3),(r.x,r.y,.6+(j+1)*(u.z-.6)/3),.124,A)

def tesis():
    ayrinti()
    from araclar import dolu
    k(0,0,0,13,10,1.23,T,.07)
    k(0,0,1.2,11.55,9.61,4.2,D,.08)
    k(0,0,5.24,13,10,.26,A,.035)
    for s in S:
        for j in range(7):
            k(-5.7+j*1.9,s*4.85,1.18,.247,.255,4.09,A)
        for j in range(5):
            k(s*5.84,-4+j*2,1.2,.24,.22,4.08,A)
        L(s*5-.15,s*5+.15,[(-4.5,5.5),(4.5,5.5),(6.5,9.5),(-6.5,9.5)],"kasa",.035)
        L(-5,5,[(s*4.4,5.5),(s*4.6,5.5),(s*6.6,9.5),(s*6.4,9.5)],"kasa",.024)
        k(s*5,0,9.32,.533,13.42,.267,Y)
        k(0,s*6.48,9.31,9.89,.444,.296,Y)
        for j in range(7):
            B((s*5.18,(j-3)*1.439,5.45),(s*5.18,(j-3)*2.091,9.44),.186,Y)
            B(((j-3)*1.51,s*4.62,5.44),((j-3)*1.51,s*6.59,9.44),.197,Y)
        kork((s*6.36,-4.84,5.5),(s*6.36,4.84,5.5))
        k(s*8.98,7,0,5.1,1,9.35,T,.055)
        L(s*11.18-.25,s*11.18+.25,[(7,0),(39,0),(39,.42),(12,9.8),(7,9.8)],T,.045)
    L(-10.94,10.94,[(7.46,0),(39,0),(12,9.32),(7.46,9.32)],"yuk")
    k(0,6.965,0,13,.963,9.267,T)
    dolu(-4.96,4.96,-5.45,5.45,7.53,1.64,5)
    k(0,0,5.49,9.93,8.88,2.05,"yuk")
    # Elek evi ve alt taşıyıcı şase
    k(-30,-4,9,9,9,9,G,.06)
    k(-30,-4,18,9.8,9.8,.4,D,.035)
    for i in range(19):
        k(-34.5+.5*i,-4,18.38,.055,9.65,.08,A)
    for s in S:
        for t in S:
            x,y=-30+s*4,-4+t*4
            k(x,y,0,1.44,1.44,.84,T,.08)
            k(x,y,.81,.74,.74,.12,D)
            k(x,y,.92,.414,.414,8.15,A)
            B((x,y,1),(x,-4-t*4,8.9),.204,A)
            B((x,y,1),(-30-s*4,y,8.9),.203,A)
        for j in range(19):
            k(-30+s*4.51,-8.32+j*.48,9,.097,.064,9,G)
            k(-34.32+j*.48,-4+s*4.51,9,.064,.097,9,G)
        for z in (8.54,13.11,17.49):
            k(-30,-4+s*4.51,z,9.42,.232,.374,D)
            k(-30+s*4.51,-4,z,.247,9,.374,D)
        for j in range(4):
            x=-33.27+j*2.18
            k(x,-4+s*4.56,14.97,1.99,.142,1.57,D)
            k(x,-4+s*4.644,15.06,1.83,.059,1.38,"cam")
            k(x,-4+s*4.682,15.06,.066,.045,1.39,G)
        x=-30+s*1.83
        k(x,-4,6.89,3.24,6.5,2.12,D)
        L(x-1.55,x+1.55,[(-7,7),(-1,7),(-3,4.51),(-5,4.51)],A)
        for i in range(3):
            k(x,-4,7.11+i*.61,3.45,6.78,.234,Y)
        C((x,-7.33,7.95),(x,-7.72,7.95),.472,A)
        C((x,-7.71,7.95),(x,-7.84,7.95),.245,D)
    k(-30,-4,8.79,11,11,.214,A)
    for y in (-9.39,1.39):
        kork((-35.36,y,9),(-24.64,y,9))
    # Kumanda ve sahanlıklı dönüşlü merdiven
    k(-24,3,8.84,3,5,.16,D)
    k(-24,3.61,9,2.82,3.47,2.88,W,.045)
    k(-24,3.61,11.83,3.17,3.87,.189,D)
    pencere(-24,5.366,10.02,2.53,1.54)
    for s in S:
        k(-24+s*1.41,3.63,10.03,.116,3.05,1.51,"cam")
        for y in (1,5.16):
            k(-24+s*1.24,y,0,.27,.27,8.91,A)
    for i in range(4):
        x=-22.02+1.1*(i%2)
        y=1 if i%2==0 else 5
        t=1 if i%2==0 else -1
        z=i*2.25
        for j in range(12):
            k(x,y+t*(j+.5)/3,z+(j+1)*.1875-.087,1,.321,.088,G)
        for s in S:
            u=x+s*.49
            B((u,y,z+.048),(u,y+4*t,z+2.298),.11,D)
            if s==-t or i==0:
                kork((u,y,z+.085),(u,y+4*t,z+2.335))
        v=y+t*4.5
        k(-21.47,v,z+2.1,2.22,1,.151,A)
        kork((-22.54,v+t*.45,z+2.25),(-20.4,v+t*.45,z+2.25))
    for y in (.65,5.35):
        for x in (-20.51,-22.42):
            k(x,y,0,.127,.127,8.94,A)
    # Toz emiş hattı ve siklon
    dirsek()
    taslar()
    c(-30,4,10,5.77,1.56,A,24)
    c(-30,4,6.77,3.25,.29,G,24,1.55)
    for z in (10,12,14,15.66):
        c(-30,4,z,.132,1.61,Y,24)
    for s in S:
        for t in S:
            k(-30+s,4+t,0,.193,.193,10.56,D)
    for a,b in [((-5,0,2.5),(-27,-3,17.5)),((-33,-6,10.5),(-63,-36.5,15.5)),
                ((-33,-1,10.5),(-110,-7,12.6)),((-28,-9,10.5),(-20.5,-85,13.6))]:
        bant(a,b)
    for x in (14,20):
        for s in S:
            k(x,-8+s*2.55,0,2.35,.39,.33,T)
        k(x,-8,.3,2.5,6,2.6,W,.038)
        k(x,-8,2.88,2.68,6.21,.169,A)
        pencere(x,-4.98,1.37,1.94,1.1)


def bakim():
    # Merdiven kafesleri ve seviye göstergeleri
    for x in (24,29.2,34.4):
        for j in range(5):
            z=2.41+j*1.02
            pts=[(x+.397*cos(i*tau/16),-2.605+.607*sin(i*tau/16),z) for i in range(9)]
            for a,b in zip(pts,pts[1:]):
                B(a,b,.047,Y)
            for s in S:
                k(x+s*.323,-2.605,z-.022,.154,.046,.046,Y)
        for j in (0,2,4,6,8):
            k(x+.397*cos(j*tau/16),-2.605+.607*sin(j*tau/16),2.39,.04,.04,4.13,Y)
        k(x-1.19,-3.261,.84,.148,.183,4.91,D)
        for j in range(17):
            k(x-1.19,-3.158,1+j*.272,.109,.046,.04,W)
        for a in (.44,2.38,4.3):
            k(x-1.187,-3.314,a,.28,.34,.082,A)
    for i in range(5):
        x,y=-26-i%3*7.5,4-i//3*13
        k(x,y-1.237,2.52,3.21,.19,.068,A)
        for j in (-1,0,1):
            k(x+j*.947,y-1.238,2.026,.047,.05,.529,G)
        for s in S:
            k(x+s*1.518,y-1.219,.5,.075,.09,2.36,G)
            k(x+s*1.517,y+1.403,2.346,1.51,.475,.064,A)
            for z in (.67,1.38,2.24):
                k(x+s*.415,y+1.295,z,.042,.066,.093,A)
        for j in range(6):
            k(x+2.16+j*.125,y+1.542,1.068,.023,.04,.51,G)
    for x in (-8.5,0,8.5):
        for j in range(5):
            k(x+(j-2)*1.16,9.189,.079,.023,.017,5.5,D)
        k(x,9.212,.204,5.91,.062,.084,D)
        for s in S:
            k(x+s*2.87,9.215,1.029,.131,.084,.27,G)
            k(x+s*3.068,9.289,5.161,.166,.057,.289,R)
    for s in S:
        k(s*12.61,9.088,0,1.41,.124,2.69,D)
        k(s*12.61,9.171,.056,1.237,.063,2.54,A)
        k(s*12.61,9.213,1.31,.934,.045,.951,"cam")
        k(s*12.21,9.251,.971,.247,.11,.052,Y)
        k(s*12.61,9.454,2.752,1.85,.962,.106,G)

def ayrinti():
    # Kırıcı motoru, kayış muhafazası ve aşınma plakaları
    for x in (-3.57,3.57):
        C((x,-4.68,3.43),(x,-5.32,3.43),1.47,A,24)
        C((x,-5.31,3.43),(x,-5.49,3.43),1.29,"kasa",24)
        C((x,-5.48,3.43),(x,-5.61,3.43),.529,D)
        for i in range(10):
            a=tau*i/10
            u,v=x+.94*cos(a),3.43+.94*sin(a)
            C((u,-5.47,v),(u,-5.57,v),.093,A,6)
    k(0,-5.24,1.15,3.62,1.06,3.99,A,.11)
    for i in range(12):
        k(0,-5.78,1.51+i*.283,3,.136,.128,D)
    for s in S:
        for j in range(4):
            y=8.7+j*6
            h=9.32-max(0,y-12)*.345
            k(s*11.46,y,0,.53,.69,h,T,.048)
        for j in range(10):
            v=8.17+j*3
            h=9.8-max(0,v-12)*9.38/27
            k(s*11.18,v,h-.09,.336,.226,.516,Y)
            k(s*11.18,v,h+.272,.35,.231,.083,W)
        for j in range(5):
            k(s*5.19,0,5.82+j*.743,.113,9.33+j*.732,.098,A)
        for j in range(7):
            x=-33.8+j*1.27
            k(x,-4+s*4.561,10.05,.82,.115,1.88,A)
            for i in range(6):
                k(x,-4+s*4.642,10.14+i*.29,.766,.11,.096,D)
    for x in (-24.9,-23.11):
        k(x,.874,0,.64,.64,.335,T,.032)
    for y in (.65,5.35):
        for x in (-20.51,-22.42):
            k(x,y,0,.55,.55,.485,T,.027)
        for i in range(2):
            B((-22.42,y,.39+i*4.5),(-20.51,y,4.41+i*4.5),.091,A)
    for x in (-31,-29):
        for y in (3,5):
            k(x,y,0,.661,.661,.548,T,.042)
    # Müstakil elektrik odaları
    for x in (14,20):
        for s in S:
            k(x+s*1.257,-8.91,.33,.083,1.36,2.27,D)
            k(x+s*1.311,-8.91,.37,.047,1.27,2.13,G)
            k(x+s*1.345,-8.48,1.27,.048,.092,.24,D)
            k(x+s*1.43,-8.91,0,.4,1.58,.173,T)
            k(x+s*1.26,-6.55,1.19,.075,1.23,1.09,D)
            for i in range(7):
                k(x+s*1.329,-6.55,1.25+i*.144,.102,1.11,.052,A)
        for j in range(8):
            k(x,-10.71+j*.769,3.03,2.61,.068,.06,G)
    # Bina çevresinde erişim korkulukları
    for x in (-35.38,-24.62):
        kork((x,-9.29,9),(x,.37,9))
    k(-24,1.847,9.01,1.22,.095,2.26,D)
    k(-24,1.772,9.08,1.11,.073,2.12,G)
    k(-24,1.728,10.16,.879,.046,.89,"cam")
    for y in (1.88,3.6,5.21):
        k(-22.53,y,9,.103,.1,2.87,A)
    for s in S:
        B((-24+s*1.24,1,.15),(-24+s*1.24,5.16,8.78),.122,A)


def dirsek():
    # Birbirine teğet iki çeyrek daire ve aradaki düz kanal
    hatlar=[(-4,18.34,0)]
    for i in range(9):
        a=tau*i/32
        hatlar.append((-3-cos(a),20+sin(a),a))
    for i in range(9):
        a=tau*i/32+tau/4
        hatlar.append((3-cos(a),20+sin(a),a))
    hatlar.append((4,15.48,tau/2))
    v=[(-30+.54*cos(u),y+.54*sin(u)*cos(a),h-.54*sin(u)*sin(a))
       for y,h,a in hatlar for u in [tau*j/16 for j in range(16)]]
    f=[]
    for i in range(len(hatlar)-1):
        for j in range(16):
            r=i*16+j
            t=i*16+(j+1)%16
            f.append((r,t,t+16,r+16))
    o=mesh(v,f,G)
    for face in o.data.polygons:
        face.use_smooth=True
    for y in (-2.83,-.93,.97,2.87):
        C((-30,y,21),(-30,y+.109,21),.59,A,16)
    for y in (-4,4):
        c(-30,y,19.65,.113,.59,A,16)
    c(-30,4,16.41,.154,.595,A,16)
    c(-30,4,6.07,.78,.351,D,16)
    for t in S:
        for i in (0,1):
            B((-30+t,3+2*i,.39),(-30+t,5-2*i,6.74),.105,A)
        B((-31,4+t,.32),(-29,4+t,6.79),.104,A)

def taslar():
    from random import Random
    import bmesh
    rng=Random(81)
    for i in range(147):
        x,y=rng.uniform(-4.36,4.36),rng.uniform(-4.75,4.75)
        t=1-max(abs(x)/4.96,abs(y)/5.45)**2.6
        h=7.53+1.64*t
        r=rng.uniform(.23,.68)
        b=bmesh.new()
        bmesh.ops.create_icosphere(b,subdivisions=1,radius=r)
        for v in b.verts:
            v.co*=rng.uniform(.74,1.26)
            v.co.z*=.84
            v.co.x*=1.23
            v.co+=V((x,y,h-.14))
        d=bpy.data.meshes.new("cevher")
        b.to_mesh(d)
        b.free()
        o=bpy.data.objects.new("cevher",d)
        bpy.context.collection.objects.link(o)
        ortak.ata(o,ortak.malzeme("yuk",*MAL["yuk"]))

def panel():
    k(0,1.159,.728,1.079,.054,.673,D,.024)
    k(0,1.193,.757,1.014,.04,.606,A,.016)
    k(-.195,1.224,.916,.523,.044,.34,D,.019)
    k(-.195,1.249,1.023,.411,.016,.178,"cam",.006)
    k(0,1.238,1.39,1.125,.237,.053,Y,.011)
    for j in range(5):
        k(-.372+j*.089,1.249,.956, .049,.021,.033,W)
    for x in (.161,.369):
        for z in (.9,1.19):
            C((x,1.203,z),(x,1.269,z),.081,D,16)
            C((x,1.262,z),(x,1.288,z),.055,R if z>1 and x>.3 else G,12)
    for x in (-.482,.482):
        for h in (.787,1.323):
            C((x,1.21,h),(x,1.229,h),.013,D,6)
    k(0,2.358,.521,.074,.25,.069,D,.01)
    for s in S:
        hat([(s*.46,1.287,.46),(s*.4,1.74,.289),(s*.16,2.18,.441)],.016,D)
        for j in range(28):
            a=tau*j/28
            K(s*.87,.336*sin(a),.35+.336*cos(a),.174,.039,.014,"lastik",0,(-a,0,0))
    # Takviyeli kaldırma kulağı
    halka((0,.192,1.68),(1,0,0),[(-.026,.066),(-.026,.129),(.026,.129),(.026,.066)],D,24)
    for i in range(5):
        z=1.68+i*1.44
        k(.093-i*.009,-.6,z+1.365,.22-i*.021,.07,.064,D)


def kadraj(t,d,aci):
    # Tüm köşeleri perspektife yansıtıp kenarda pay bırak.
    a,h=[u*tau/360 for u in aci]
    bak=V((sin(a)*cos(h),-cos(a)*cos(h),sin(h)))
    sag=V((cos(a),sin(a),0))
    ust=bak.cross(sag)
    for o in bpy.context.scene.objects:
        for v in o.bound_box:
            r=o.matrix_world@V(v)-V(t)
            d=max(d,r.dot(bak)+max(abs(r.dot(sag))/.275,abs(r.dot(ust))/.181))
    return d


HEPSI={"tesis":tesis,"santiye":santiye,"isik":isik,"donati_koni":koni,"donati_levha":levha,"donati_bariyer":bariyer,"donati_lastik":lastik}
KAMERA={"isik":((0,0,4.53),28,(148,14)), "donati_koni":((0,0,.41),3.05,(153,18)),
        "donati_levha":((0,0,1.2),7.3,(158,14)), "donati_bariyer":((0,0,.45),6.4,(22,16)),
        "donati_lastik":((0,0,.515),5.8,(33,13)),
        "tesis":((-32,-22,6),265,(28,31)), "santiye":((-1,-6,3),166,(158,29))}
if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    for ad in [a for a in args if not a.startswith("--")] or HEPSI:
        ortak.temizle()
        HEPSI[ad]()
        bpy.context.view_layer.update()
        if "--resim" not in args or "--ikisi" in args:
            ortak.disa_aktar(ad,ao_boy=3 if ad in ("tesis","santiye") else .58,ao_isin=8)
        if "--resim" in args:
            t,d,aci=KAMERA[ad]
            if "--ters" in args:
                aci=(aci[0]+155,24)
            if "--detay" in args and ad in ("tesis","santiye"):
                t,d,aci={"tesis":((-3,0,6.55),51,(51,24)),
                         "santiye":((-31,0,1.87),54,(145,21))}[ad]
            if "--yakin" in args and ad in ("tesis","santiye","isik"):
                t,d,aci={"tesis":((-23,-2,9),73,(137,17)),
                         "santiye":((18,0,4),83,(133,18)),
                         "isik":((0,.32,.91),7.8,(146,23))}[ad]
            if not any(flag in args for flag in ("--detay","--yakin")) and ad!="donati_lastik":
                d=kadraj(t,d,aci)
            # Zemin yalnızca fotoğrafta görünür.
            k(0,0,-.102,1300,1300,.1,D)
            ortak.onizle(os.path.join(ortak.CIKTI,ad+".png"),t,d,aci,w=720,h=480,ornek=12)
