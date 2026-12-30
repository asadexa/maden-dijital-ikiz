import os, sys, math, argparse, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import bpy
import bmesh
from mathutils import Vector
from ortak import temizle, malzeme, ata, pah, onizle, disa_aktar

# Metres, Z up, bucket faces -Y. Axles at Y = +/-1.60.
parser = argparse.ArgumentParser()
parser.add_argument('--view', choices=['front','rear','detail','none'], default='none')
parser.add_argument('--revision', type=int, default=3)
parser.add_argument('--export', action='store_true')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
t0=time.time()
temizle()
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.scene.unit_settings.scale_length=1
M={}
for name,rgb,rough,metal,emission in [
 ('boya',(.94,.57,.045),.32,.32,0),('boya_koyu',(.095,.12,.125),.38,.55,0),
 ('celik',(.39,.44,.47),.26,.82,0),('asinmis',(.25,.23,.19),.47,.78,0),
 ('lastik',(.025,.03,.033),.83,0,0),('kara',(.012,.018,.022),.48,.15,0),
 ('hortum',(.032,.038,.04),.63,.04,0),('reflektor',(.92,.92,.64),.27,.30,0),
 ('far',(.7,.88,1),.19,.20,2.8),('tepe',(1,.19,.012),.22,.2,1)]:
 M[name]=malzeme(name,rgb,rough,metal,emission)

def mesh(name,verts,faces,mat,bevel=0,seg=2):
 d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update()
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);ata(o,M[mat])
 if bevel:pah(o,bevel,seg)
 return o

def box(name,loc,dims,mat='boya',bevel=.015,seg=3):
 if args.revision>=2:seg=min(seg,2)
 x,y,z=(a*.5 for a in dims)
 o=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
 [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mat,bevel,seg)
 o.location=loc;return o

def profile(name,x1,x2,yz,mat='boya',bevel=.015):
 n=len(yz)
 return mesh(name,[(x,y,z) for x in [x1,x2] for y,z in yz],
 [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat,bevel)

def cyl(name,a,b,r,mat='celik',n=32,bevel=.006):
 if args.revision>=2:n=max(6,round(n*.65)) if n>16 else n
 a,b=Vector(a),Vector(b)
 half=(b-a).length*.5
 verts=[(r*math.cos(math.tau*i/n),r*math.sin(math.tau*i/n),z) for z in [-half,half] for i in range(n)]
 faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 o=mesh(name,verts,faces,mat,bevel,1 if args.revision>=2 else 2);o.location=(a+b)*.5;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
 return o

def tube(name,pts,r=.018,mat='hortum',res=3):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=8 if args.revision>=2 else 12;d.bevel_depth=r;d.bevel_resolution=min(res,2) if args.revision>=2 else res
 s=d.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
 for p,co in zip(s.bezier_points,pts):p.co=co;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);ata(o,M[mat]);return o

def beam(name,a,b,width,depth,mat='boya',bevel=.015):
 a,b=Vector(a),Vector(b)
 o=box(name,(a+b)*.5,(width,depth,(b-a).length),mat,bevel);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o

def bolt(name,pt,axis=(1,0,0),r=.023):
 p=Vector(pt);d=Vector(axis)
 cyl(name+'_washer',p-d*.006,p+d*.005,r*1.36,'celik',16,.002)
 return cyl(name+'_hex',p+d*.005,p+d*.024,r,'celik',6,.002)

def ringx(name,c,prof,mat,n=64):
 if args.revision>=3:n=min(n,64)
 x,y,z=c;k=len(prof)
 v=[(x+a,y+r*math.sin(math.tau*i/n),z+r*math.cos(math.tau*i/n)) for i in range(n) for a,r in prof]
 f=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)]
 o=mesh(name,v,f,mat)
 for p in o.data.polygons:p.use_smooth=True
 return o

def hydraulic(name,a,b,c,r=.068):
 av,bv,cv=Vector(a),Vector(b),Vector(c);d=(cv-av).normalized()
 cyl(name+'_barrel',av,bv,r,'boya',40);cyl(name+'_gland',bv-d*.045,bv+d*.025,r*1.15,'boya_koyu',40)
 cyl(name+'_polished_rod',bv,cv,r*.51,'celik',40,.002)
 for p in [av,cv]:
  cyl(name+'_eye',p-Vector((.072,0,0)),p+Vector((.072,0,0)),r*1.12,'boya',32)
  cyl(name+'_pin',p-Vector((.085,0,0)),p+Vector((.085,0,0)),r*.5,'celik',24)
 tube(name+'_feed',[av+Vector((0,0,r)),av+Vector((0,.13,.14)),av+Vector((0,.38,.08))],.016)

# Low engine casting, panel gaps and ventilation.
profile('rear_box_frame',-.69,.69,[(.22,.48),(3.83,.48),(4,.68),(4,1.03),(3.62,1.26),(.9,1.20),(.25,.85)],'boya_koyu',.055)
profile('engine_cast_shell',-.78,.78,[(1.02,.83),(3.93,.83),(4,1.25),(3.77,1.61),(1.12,1.61)],'boya',.055)
box('rear_impact_bumper',(0,3.93,.68),(1.98,.14,.28),'boya_koyu',.045)
box('engine_top_seam',(0,2.63,1.626),(1.45,2.15,.022),'kara',.01)
box('engine_top_service_lid',(0,2.63,1.651),(1.40,2.10,.035),'boya',.022)
for side in [-1,1]:
 x=side*.796
 for y,length in [(1.51,.64),(2.30,.84),(3.24,.88)]:
  box('door_gasket',(x,y,1.27),(.018,length,.56),'kara',.016)
  box('access_panel',(x+side*.014,y,1.28),(.022,length-.028,.52),'boya',.018)
  for yy in [y-length*.34,y+length*.34]:bolt('captive_door_screw',(x+side*.029,yy,1.475),(side,0,0),.011)
  box('latch_recess',(x+side*.03,y+.15,1.26),(.022,.12,.075),'kara',.012)
  tube('folding_latch',[(x+side*.056,y+.11,1.25),(x+side*.068,y+.11,1.28),(x+side*.068,y+.19,1.28),(x+side*.056,y+.19,1.25)],.008,'celik',2)
 box('side_grille_recess',(side*.831,2.5,1.28),(.025,.88,.36),'kara',.014)
 for i in range(12):
  o=box('angled_air_louver',(side*.853,2.105+i*.071,1.28),(.034,.035,.305),'boya_koyu',.004,2);o.rotation_euler.x=.23
 for y in [1.10,1.86,2.98,3.72]:box('panel_hinge',(side*.832,y,1.03),(.035,.09,.065),'celik',.006)
 box('rear_side_rubrail',(side*.84,3.21,.94),(.12,1.36,.13),'boya_koyu',.025)
 box('rear_reflective',(side*.907,3.30,.96),(.008,.60,.055),'reflektor',.004)
 profile('rear_fender',min(side*.70,side*1.08),max(side*.70,side*1.08),[(.80,1.15),(.92,1.43),(2.25,1.43),(2.43,1.14),(2.35,1.11),(2.20,1.34),(.98,1.34),(.88,1.12)],'boya',.015)
 box('mudflap',(side*.88,2.37,.85),(.39,.045,.47),'lastik',.008)
 for yy in [2.95,3.70]:tube('engine_grab_rail',[(side*.65,yy,1.69),(side*.65,yy,1.88),(side*.65,yy+.19,1.90),(side*.65,yy+.23,1.69)],.023,'boya_koyu')
box('radiator_black_recess',(0,3.965,1.21),(1.28,.032,.45),'kara',.024)
for j in range(15):box('rear_radiator_fin',(-.59+j*.084,3.989,1.21),(.032,.02,.39),'boya_koyu',.003,2)
for z in [1.08,1.22,1.36]:box('grille_guard_bar',(0,4.007,z),(1.22,.018,.012),'celik',.003,2)
box('tow_mount',(0,3.99,.67),(.28,.10,.23),'boya',.022)
ringx('rear_towing_eye',(0,4.02,.63),[(-.045,.056),(-.045,.105),(.045,.105),(.045,.056)],'asinmis',32)
for s in [-1,1]:
 box('rear_light_housing',(s*.77,3.982,1.19),(.25,.07,.15),'kara',.023)
 box('rear_work_lens',(s*.80,4.024,1.20),(.13,.012,.094),'far',.01)
 box('rear_marker_lens',(s*.70,4.024,1.20),(.045,.012,.095),'tepe',.006)
 box('rear_reflector',(s*.69,4.009,.74),(.36,.008,.065),'reflektor',.004)
box('exhaust_mount',(.38,3.13,1.69),(.30,.40,.06),'boya_koyu')
cyl('exhaust_muffler',(.38,3.13,1.69),(.38,3.13,1.98),.105,'boya_koyu',40)
tube('exhaust_elbow',[(.38,3.13,1.94),(.38,3.13,2.09),(.38,3.28,2.12),(.38,3.37,2.12)],.047,'asinmis')
cyl('exhaust_dark_mouth',(.38,3.365,2.12),(.38,3.375,2.12),.037,'kara',32,0)
for z in [1.76,1.89]:cyl('exhaust_shield_band',(.38,3.13,z-.012),(.38,3.13,z+.012),.113,'celik',40,.002)
cyl('intake_pipe',(-.22,2.64,1.67),(-.22,2.64,1.88),.08,'kara',32)
cyl('intake_rain_cap',(-.22,2.64,1.88),(-.22,2.64,1.92),.13,'boya_koyu',40)

# Articulation joint, yokes and hydraulic steering.
for z in [.53,.90]:
 profile('front_articulation_yoke',-.34,.34,[(-.64,z-.07),(.12,z-.07),(.28,z),(.12,z+.07),(-.64,z+.07)],'boya',.018)
 box('rear_articulation_lug',(0,.18,z+.10),(.47,.49,.10),'boya_koyu',.026)
cyl('central_kingpin',(0,0,.40),(0,0,1.16),.12,'celik',48)
for z in [.47,.65,.94,1.10]:cyl('kingpin_collar',(0,0,z-.027),(0,0,z+.027),.18,'boya_koyu',40)
bolt('kingpin_top',(0,0,1.165),(0,0,1),.042)
for s in [-1,1]:
 hydraulic('steering_ram',(s*.58,.72,.66),(s*.60,.04,.66),(s*.63,-.65,.66),.068)
 for i in range(3):
  x=s*(.22+i*.065)
  tube('articulation_hose',[(x,.71,1.04),(x,.38,1.13),(x+s*.13,-.05,1.23),(x+s*.10,-.42,1.06),(x,-.70,1.04)],.021)
  cyl('hydraulic_coupling',(x,.71,1.02),(x,.81,1.02),.032,'celik',6,.003)
box('front_chassis',(0,-1.38,.67),(1.36,2.05,.43),'boya_koyu',.05)
profile('front_cowl',-.62,.62,[(-2.37,.63),(-2.30,1.03),(-1.0,1.17),(-.42,.94),(-.42,.65)],'boya',.04)

# Shaped carcasses, real chevron blocks, dish rims and fasteners.
for y in [-1.60,1.60]:
 cyl('axle_housing',(-.92,y,.68),(.92,y,.68),.14,'boya_koyu',40)
 cyl('differential',(-.28,y,.68),(.28,y,.68),.25,'boya_koyu',40)
 for s in [-1,1]:
  x=s*.855;z=.68
  ringx('rubber_carcass',(x,y,z),[(-.235,.43),(-.239,.51),(-.219,.59),(-.18,.634),(-.10,.646),(.10,.646),(.18,.634),(.219,.59),(.239,.51),(.235,.43)],'lastik',80)
  for sign in [-1,1]:
   ringx('sidewall_mold_ring',(x,y,z),[(sign*.235,.449),(sign*.240,.456),(sign*.239,.468),(sign*.233,.474)],'lastik',80)
   ringx('sidewall_shoulder_ring',(x,y,z),[(sign*.224,.548),(sign*.228,.556),(sign*.222,.565),(sign*.219,.562)],'lastik',80)
  for i in range(36):
   theta=math.tau*i/36
   for row in [-1,1]:
    v=[]
    for radius in [.631,.680]:
     for ax,dt in [(row*.014,-.045),(row*.213,-.006),(row*.211,.072),(row*.012,.037)]:
      angle=theta+dt;v.append((x+ax,y+radius*math.sin(angle),z+radius*math.cos(angle)))
    mesh('chevron_tread_block',v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'lastik',.007,1 if args.revision>=2 else 3)
  outer=x+s*.23
  ringx('rim_flange',(x,y,z),[(s*.17,.285),(s*.17,.423),(s*.234,.435),(s*.248,.414),(s*.225,.393),(s*.19,.302)],'celik',64)
  cyl('rim_dish',(x+s*.15,y,z),(x+s*.195,y,z),.383,'boya',64,.015)
  cyl('wheel_hub',(x+s*.184,y,z),(x+s*.251,y,z),.17,'boya_koyu',48,.013)
  cyl('hub_cap',(x+s*.25,y,z),(x+s*.265,y,z),.112,'boya',40,.008)
  for i in range(10):
   ang=i*math.tau/10;bolt('wheel_lug',(x+s*.205,y+.265*math.sin(ang),z+.265*math.cos(ang)),(s,0,0),.022)
  for i in range(6):
   ang=i*math.tau/6;bolt('hub_screw',(x+s*.27,y+.083*math.sin(ang),z+.083*math.cos(ang)),(s,0,0),.009)
  cyl('tire_valve',(outer,y-.33,z-.08),(outer+s*.035,y-.33,z-.08),.009,'kara',12,.002)

# Side-facing operator compartment and ROPS canopy.
box('operator_floor',(-.43,.91,.89),(1.06,1.69,.13),'boya_koyu',.035)
box('floor_rubber_mat',(-.45,.86,.971),(.88,1.43,.025),'lastik',.018)
for y in [.38,.63,.88,1.13,1.38]:box('floor_grip_rib',(-.53,y,.991),(.70,.018,.012),'lastik',.003,2)
for x in [-.95,.08]:
 for y in [.16,1.74]:
  box('ROPS_foot',(x,y,1.01),(.19,.19,.08),'boya',.013)
  beam('ROPS_pillar',(x,y,1.03),(x,y,2.10),.075,.075,'boya_koyu',.012)
  bolt('ROPS_foot_bolt',(x-.045,y,1.055),(0,0,1),.017)
box('ROPS_roof',(-.43,.95,2.145),(1.20,1.82,.11),'boya',.045)
box('roof_dark_underside',(-.43,.95,2.08),(1.08,1.71,.022),'boya_koyu',.01)
for y in [.13,1.77]:box('roof_end_rail',(-.43,y,2.035),(1.08,.055,.08),'boya_koyu',.01)
box('operator_lower_side_panel',(-.97,1.37,1.12),(.055,.66,.35),'boya',.02)
box('operator_inner_firewall',(.12,1.15,1.33),(.065,1.08,.71),'boya',.022)
box('seat_suspension',(-.30,1.14,1.11),(.36,.46,.25),'boya_koyu',.02)
for z in [1.04,1.10,1.16]:box('seat_suspension_bellows',(-.30,1.14,z),(.40,.49,.028),'lastik',.01)
box('seat_cushion',(-.43,1.14,1.30),(.49,.57,.14),'lastik',.055,4)
o=box('seat_backrest',(-.145,1.14,1.55),(.14,.57,.47),'lastik',.05,4);o.rotation_euler.y=-.10
box('seat_lumbar_pad',(-.225,1.14,1.48),(.06,.45,.21),'kara',.035)
box('seat_headrest',(-.10,1.14,1.86),(.14,.34,.16),'lastik',.04)
for y in [.80,1.47]:
 box('armrest',(-.37,y,1.49),(.35,.075,.07),'lastik',.025)
 beam('armrest_stem',(-.22,y,1.28),(-.22,y,1.46),.035,.035,'celik',.004)
 cyl('joystick_boot',(-.58,y,1.47),(-.58,y,1.52),.048,'lastik',24)
 tube('joystick',[(-.58,y,1.5),(-.61,y,1.59),(-.64,y,1.63)],.015,'kara')
 box('joystick_grip',(-.64,y,1.64),(.045,.045,.08),'kara',.018)
tube('seatbelt',[(-.28,.84,1.36),(-.53,.96,1.39),(-.53,1.31,1.39),(-.27,1.43,1.36)],.024,'kara',2)
box('seatbelt_buckle',(-.53,1.31,1.405),(.055,.065,.02),'celik',.008)
box('instrument_console',(-.60,.29,1.40),(.57,.26,.22),'boya_koyu',.035)
o=box('display_bezel',(-.59,.22,1.538),(.25,.17,.035),'kara',.013);o.rotation_euler.x=.28
box('display_face',(-.59,.217,1.559),(.205,.128,.006),'celik',.006)
for x in [-.79,-.38]:cyl('console_switch',(x,.28,1.51),(x,.28,1.54),.019,'kara',16,.003)
for y in [.79,1.03]:
 o=box('foot_pedal',(-.79,y,1.02),(.19,.11,.03),'celik',.009);o.rotation_euler.y=.30
 for j in range(4):box('pedal_rib',(-.86+j*.038,y,1.044),(.009,.095,.01),'kara',.002,1)
for z,x in [(.40,-1.02),(.64,-1.01)]:
 box('entry_step',(x,.56,z),(.26,.64,.055),'boya_koyu',.012)
 for i in range(9):box('step_serrated_tread',(x,.30+i*.065,z+.032),(.23,.022,.018),'celik',.003,1)
for y in [.27,.84]:beam('step_hanger',(-.92,y,.4),(-.92,y,.9),.045,.045,'boya_koyu',.006)
tube('entry_grab_handle',[(-1.005,.19,1.03),(-1.015,.19,1.52),(-1.015,.25,1.60),(-.96,.30,1.60)],.022,'celik')
tube('cabin_rear_safety_rail',[(-.96,1.73,1.15),(-.96,1.73,1.58),(-.45,1.73,1.58),(-.10,1.73,1.52)],.021,'boya_koyu')
cyl('beacon_base',(-.48,1.42,2.20),(-.48,1.42,2.24),.085,'kara',32)
cyl('amber_beacon',(-.48,1.42,2.24),(-.48,1.42,2.35),.069,'tepe',40,.012)
cyl('beacon_top',(-.48,1.42,2.35),(-.48,1.42,2.36),.057,'tepe',32,.005)

# Forged lift arms and connected Z linkage.
arm=[(-.63,.80),(-.71,1.24),(-1.40,1.46),(-2.14,1.53),(-2.92,1.07),(-3.00,.79),(-2.80,.72),(-2.00,1.17),(-1.41,1.14),(-.92,.72)]
for s in [-1,1]:
 xc=s*.58
 profile('forged_lift_arm',xc-.10,xc+.10,arm,'boya',.027)
 profile('lift_arm_wear_cheek',xc+s*.115-.012,xc+s*.115+.012,[(-.85,.95),(-1.4,1.27),(-2.02,1.36),(-2.50,1.10),(-2.07,1.43),(-1.40,1.35)],'boya_koyu',.009)
 for y,z,r in [(-.79,.96,.14),(-2.84,.88,.13),(-1.69,1.30,.11)]:
  cyl('boom_pin_boss',(xc-.13,y,z),(xc+.13,y,z),r,'boya',40)
  cyl('boom_pin',(xc-.16,y,z),(xc+.16,y,z),r*.52,'celik',32)
  bolt('pin_retainer',(xc+s*.164,y,z),(s,0,0),.029)
 hydraulic('lift_cylinder',(s*.42,-.74,.69),(s*.42,-1.43,1.14),(s*.42,-1.78,1.40),.089)
 tube('boom_pressure_line',[(s*.71,-.62,1.0),(s*.74,-1.10,1.38),(s*.74,-1.67,1.54),(s*.70,-2.03,1.58)],.016)
 for y,z in [(-1.18,1.43),(-1.85,1.57)]:box('hose_clamp',(s*.71,y,z),(.065,.045,.055),'celik',.006)
beam('boom_crossmember',(-.58,-1.99,1.32),(.58,-1.99,1.32),.19,.19,'boya',.022)
profile('central_Z_rocker',-.11,.11,[(-2.13,1.84),(-2.36,1.91),(-2.65,.97),(-2.51,.84),(-2.38,.96),(-2.29,1.36)],'boya_koyu',.024)
for y,z in [(-2.23,1.79),(-2.38,1.40),(-2.55,.96)]:
 cyl('Z_link_pin',(-.18,y,z),(.18,y,z),.075,'celik',32)
 bolt('Z_pin_retainer',(.185,y,z),(1,0,0),.032)
hydraulic('bucket_tilt_cylinder',(0,-.74,1.35),(0,-1.58,1.60),(0,-2.23,1.79),.096)
for s in [-1,1]:
 beam('bucket_tilt_link',(s*.15,-2.55,.96),(s*.15,-2.96,.68),.075,.12,'asinmis',.012)
 profile('bucket_ear',s*.58-.065,s*.58+.065,[(-2.96,.56),(-2.70,.67),(-2.70,.96),(-2.96,1.12)],'boya',.014)

# Curved bucket shell, interior liner, cheeks, cutting edge and replaceable teeth.
bucket_back=-3.10 if args.revision>=3 else -2.90
curve=[(bucket_back,1.23),(bucket_back,1.04)]
for i in range(1,19):
 a=-math.pi*.5*i/18;curve.append((-3.75+(.65 if args.revision>=3 else .85)*math.cos(a),1.04+.85*math.sin(a)))
curve += [(-4.10,.19),(-4.36,.19)]
outline=curve+[(y+.058,z-.065) for y,z in reversed(curve)]
profile('bucket_curved_shell',-1.055,1.055,outline,'boya',.008)
verts=[(x,y-.006,z+.008) for x in [-1.016,1.016] for y,z in curve];n=len(curve)
mesh('bucket_inner_steel_liner',verts,[(i,i+1,n+i+1,n+i) for i in range(n-1)],'asinmis')
sidepoly=[(-4.39,.205),(-4.12,.52),(-3.64,.94),(-2.93,1.26),(-2.84,1.20),(-2.84,1.02),(-2.91,.65),(-3.22,.32),(-3.72,.12),(-4.30,.12)]
if args.revision>=3:
 sidepoly=[(-4.39,.205),(-4.12,.52),(-3.70,.94),(-3.13,1.26),(-3.04,1.20),(-3.04,1.02),(-3.11,.65),(-3.40,.29),(-3.72,.12),(-4.30,.12)]
for s in [-1,1]:
 profile('bucket_sidewall',min(s*1.012,s*1.085),max(s*1.012,s*1.085),sidepoly,'boya',.014)
 profile('bucket_side_wear_plate',min(s*1.09,s*1.107),max(s*1.09,s*1.107),[(-4.34,.22),(-3.98,.53),(-3.48,.66),(-3.30,.47),(-3.74,.23)],'asinmis',.009)
 tube('bucket_upper_rim',[(s*1.06,-4.34,.25),(s*1.06,-3.70,.96),(s*1.06,bucket_back-.02,1.25)],.029,'asinmis',2)
 for y,z in [(-4.06,.36),(-3.72,.45),(-3.40,.52)]:bolt('bucket_side_bolt',(s*1.111,y,z),(s,0,0),.019)
beam('bucket_top_reinforcement',(-1.05,bucket_back,1.23),(1.05,bucket_back,1.23),.095,.10,'boya',.012)
box('bucket_cutting_edge',(0,-4.31,.195),(2.12,.19,.08),'asinmis',.012)
for i in range(8):
 x=-.94+i*.269
 profile('replaceable_bucket_tooth',x-.087,x+.087,[(-4.23,.23),(-4.46,.235),(-4.60,.145),(-4.50,.105),(-4.23,.14)],'asinmis',.012)
 bolt('tooth_retainer',(x,-4.31,.244),(0,0,1),.022)
for x in [-.81,-.40,0,.40,.81]:
 profile('bucket_bottom_runner',x-.055,x+.055,[(-4.20,.12),(-3.72,.12),(-3.20,.28),(-2.91,.61),(-2.88,.68),(-3.26,.35),(-3.73,.18),(-4.20,.17)],'asinmis',.006)

for s in [-1,1]:
 box('front_light_pedestal',(s*.87,-1.06,1.20),(.14,.16,.30),'boya_koyu',.022)
 box('front_LED_housing',(s*.87,-1.13,1.38),(.34,.14,.16),'kara',.024)
 for dx in [-.105,-.035,.035,.105]:
  box('front_LED_reflector',(s*.87+dx,-1.205,1.38),(.058,.016,.11),'celik',.009)
  box('front_LED_emitter',(s*.87+dx,-1.216,1.38),(.040,.008,.077),'far',.008)
 tube('front_light_guard',[(s*.87-.19,-1.20,1.30),(s*.87-.19,-1.20,1.49),(s*.87+.19,-1.20,1.49),(s*.87+.19,-1.20,1.30)],.014,'boya_koyu',2)
 tube('front_light_cable',[(s*.87,-1.08,1.36),(s*.88,-.92,1.21),(s*.71,-.70,1.04)],.012)

anchors={'far_sol':(-.87,-1.221,1.38),'far_sag':(.87,-1.221,1.38),'tepe':(-.48,1.42,2.30),'arka_far':(.80,4.034,1.20)}

# Retained revision gates allow reproducing the visual review passes.
if args.revision>=2:
 # Clear the seat bay without booleans; split engine and outboard tank.
 for name in ['engine_cast_shell','rear_box_frame']:
  bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
 profile('engine_cast_shell',-.78,.78,[(1.90,.83),(3.93,.83),(4,1.25),(3.77,1.61),(1.90,1.61)],'boya',.035)
 profile('rear_box_frame',-.69,.69,[(.22,.48),(3.83,.48),(4,.68),(4,1.03),(3.62,1.26),(1.90,1.20),(1.90,.82),(.25,.82)],'boya_koyu',.035)
 box('outboard_hydraulic_tank',(.46,1.46,1.22),(.55,.85,.74),'boya',.028)
 cyl('hydraulic_filler_cap',(.47,1.59,1.59),(.47,1.59,1.65),.063,'kara',24,.006)
 for name in ['engine_top_seam','engine_top_service_lid']:
  o=bpy.data.objects[name];o.location.y=2.87;o.scale.y=.82
 # Remove only the small service door occupying the left operator space.
 for o in list(bpy.context.scene.objects):
  if o.location.x<-.77 and 1.15<o.location.y<1.85 and o.name.startswith(('door_gasket','access_panel','captive_door_screw','latch_recess')):
   bpy.data.objects.remove(o,do_unlink=True)
 for o in list(bpy.context.scene.objects):
  if o.name.startswith('folding_latch'):
   p=o.data.splines[0].bezier_points[0].co
   if p.x<-.77 and 1.15<p.y<1.85:
    bpy.data.objects.remove(o,do_unlink=True)
    continue
  if o.name.startswith('bucket_ear'):o.location.y+=.15
 # Smooth inner radius; recalculate closed-shell normals for dependable export.
 for p in bpy.data.objects['bucket_inner_steel_liner'].data.polygons:p.use_smooth=True
 for o in list(bpy.context.scene.objects):
  if o.type=='MESH' and o.name!='bucket_inner_steel_liner':
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
 # Replaceable inside wear bars sit flush with the curved liner.
 for x in [-.78,-.39,0,.39,.78]:
  box('interior_floor_wear_bar',(x,-3.99,.209),(.105,.43,.018),'asinmis',.005)
  for y in [-4.12,-3.85]:bolt('liner_flush_fastener',(x,y,.218),(0,0,1),.012)
if args.revision>=3:
 M['boya'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.40
 bpy.data.objects['radiator_black_recess'].location.y=4.012
 for o in list(bpy.context.scene.objects):
  if o.name.startswith('rear_radiator_fin'):o.location.y=4.04
  if o.name.startswith('grille_guard_bar'):o.location.y=4.065
 for o in list(bpy.context.scene.objects):
  if o.name.startswith(('bucket_ear','bucket_bottom_runner')):bpy.data.objects.remove(o,do_unlink=True)
 for s in [-1,1]:
  contact=[(y+.055,z-.065) for y,z in curve if .46<z-.065<1.18]
  profile('bucket_external_ear',s*.58-.065,s*.58+.065,[contact[-1],(-2.70,.67),(-2.70,.96)]+contact[:-1],'boya',.009)
 for x in [-.81,-.40,0,.40,.81]:
  profile('bucket_underside_runner',x-.055,x+.055,[(-4.20,.10),(-3.72,.10),(-3.36,.23),(-3.10,.58),(-3.06,.65),(-3.39,.30),(-3.73,.13),(-4.20,.14)],'asinmis',.006)
 # Service deck grille, perimeter grab rails, filler necks and weld seams.
 box('top_air_intake_recess',(.18,2.53,1.679),(.78,.66,.022),'kara',.018)
 for i in range(10):box('top_air_intake_slat',(.18,2.25+i*.062,1.698),(.73,.028,.018),'boya_koyu',.004,1)
 for x in [-.62,.62]:
  for y in [2.10,3.58]:bolt('deck_captive_screw',(x,y,1.68),(0,0,1),.014)
  tube('engine_longitudinal_handrail',[(x,2.90,1.69),(x,2.90,1.87),(x,3.73,1.87),(x,3.73,1.69)],.019,'boya_koyu',1)
 cyl('fuel_neck',(-.43,3.33,1.67),(-.43,3.33,1.74),.067,'boya_koyu',24,.004)
 cyl('fuel_cap',(-.43,3.33,1.74),(-.43,3.33,1.765),.081,'celik',24,.004)
 box('fuel_cap_handle',(-.43,3.33,1.79),(.10,.024,.038),'boya_koyu',.005)
 for s in [-1,1]:
  for y in [-.59,-.28,.10]:
   box('hose_bundle_clasp',(s*.29,y,1.15),(.21,.042,.025),'celik',.005,1)
  tube('bucket_ear_weld',[(s*.65,y+.008,z) for y,z in contact[::3]],.005,'asinmis',1)
  for i in range(4):
   yy=-4.16+i*.13
   mesh('bucket_cheek_edge_scuff',[(s*1.111,yy,.26+i*.09),(s*1.112,yy+.10,.31+i*.09),(s*1.112,yy+.07,.32+i*.09)],[(0,1,2)],'celik')
 # Fine wear strokes are geometry so they survive the packed JS exporter.
 for i in range(20):
  x=-.91+i*.094;yy=-4.22+(i%4)*.045;length=.11+(i%5)*.033
  mesh('cutting_floor_scuff',[(x,yy,.1995),(x+.004,yy+length,.1995),(x+.010,yy+.04,.1995)],[(0,2,1)],'celik')
 # Roof drip rails and mirror are subordinate to the canopy silhouette.
 for x in [-1.015,.155]:box('canopy_drip_edge',(x,.95,2.185),(.016,1.65,.02),'boya_koyu',.004,1)
 tube('mirror_arm',[(-.94,.19,1.97),(-1.05,.02,1.98),(-1.06,-.10,1.90)],.012,'boya_koyu',1)
 box('mirror_casing',(-1.06,-.10,1.84),(.055,.16,.17),'kara',.018)
 box('mirror_face',(-1.091,-.10,1.84),(.008,.13,.14),'celik',.010)

objs=[o for o in bpy.context.scene.objects if o.type in {'MESH','CURVE'}]
dg=bpy.context.evaluated_depsgraph_get();dg.update();tri=0;bounds=[]
for o in objs:
 e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles();tri+=len(me.loop_triangles)
 bounds.extend([o.matrix_world @ Vector(c) for c in o.bound_box])
 assert len(o.data.materials)==1,(o.name,'material count')
 assert o.data.materials[0].name in M,o.name
 e.to_mesh_clear()
lo=[min(p[i] for p in bounds) for i in range(3)];hi=[max(p[i] for p in bounds) for i in range(3)]
print('YUKLEYICI_CHECK',{'triangles':tri,'objects':len(objs),'min':lo,'max':hi,'anchors':anchors,'build_seconds':round(time.time()-t0,2)},flush=True)
if args.export or args.view=='none':
 assert 60000<=tri<=110000,tri
 disa_aktar('yukleyici',objs=objs,ao=True,ao_boy=.32,ao_isin=6,ankraj=anchors)
if args.view!='none':
 views={'front':((0,-.1,1.0),14.3,(-52,25),48),'rear':((0,.2,1.02),14.3,(137,24),48),'detail':((-.10,-1.1,1.05),10.3,(-62,29),48)}
 target,dist,angle,lens=views[args.view]
 out=os.path.join(os.path.dirname(__file__),'onizleme',f'yukleyici_r{args.revision}_{args.view}.png')
 onizle(out,hedef=target,uzak=dist,aci=angle,odak=lens,w=1200,h=800,ornek=12)
print('YUKLEYICI_DONE_SECONDS',round(time.time()-t0,2),flush=True)
