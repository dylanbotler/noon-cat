"""One room, twelve noons. Run: blender -b --python make/room.py -- MONTH OUT.png [width] [samples]
x runs into the room from the window wall, which faces due south. Metres.
The room is at 45 degrees north and the time is solar noon on the 21st."""
import sys, os, math, json, random; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, cat
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]
M = int(a[0]); OUT = a[1]; WIDTH = int(a[2]) if len(a) > 2 else 960; SPP = int(a[3]) if len(a) > 3 else 48
SUN = json.load(open(HERE+'/sun.json'))[M-1]; EL = math.radians(SUN['height'])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rnd = random.Random(7)
DEEP, WIDE, HIGH, THICK = 4.5, 3.1, 2.55, .14
SILL, TOP, W0, W1 = .42, 2.15, .75, 2.15

def mat(name, col, rough=.65, **k): return cat.material(name, col, rough)
def noisy(m, col2, scale=(1,1,1), amount=1., detail=4):
    t = m.node_tree; N = t.nodes; b = N['Principled BSDF']; c1 = tuple(b.inputs['Base Color'].default_value)
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale
    no = N.new('ShaderNodeTexNoise'); no.inputs['Detail'].default_value = detail; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = c1; mx.inputs['B'].default_value = (*col2, 1)
    r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .35; r.inputs[2].default_value = .65; r.inputs[4].default_value = amount
    L = t.links.new; L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], no.inputs['Vector']); L(no.outputs[0], r.inputs[0]); L(r.outputs[0], mx.inputs['Factor']); L(mx.outputs['Result'], b.inputs['Base Color'])
    return m
def box(x0, x1, y0, y1, z0, z1, m, bevel=0., parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); o = bpy.context.object
    o.scale = (x1-x0, y1-y0, z1-z0); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 5 if bevel > .015 else 2; bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def rod(p, q, r0, r1, m, parent=None, n=20):
    p, q = Vector(p), Vector(q); bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r0, radius2=r1, depth=(q-p).length, location=(p+q)/2, rotation=(q-p).to_track_quat('Z','Y').to_euler())
    o = bpy.context.object; o.data.materials.append(m)
    bpy.ops.object.shade_auto_smooth(angle=.7) if False else None
    if parent: o.parent = parent
    return o
def ball(p, r, m, scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=32, ring_count=16); o = bpy.context.object; o.scale = scale; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o

wall = mat('wall', (.43,.50,.42), .9); noisy(wall, (.46,.53,.45), (1.2,1.2,1.2))
trim = mat('trim', (.80,.78,.72), .5); white = mat('white', (.8,.8,.77), .8); wood = noisy(mat('wood', (.30,.15,.07), .45), (.20,.09,.04), (2,2,14))

# floor: boards running into the room
for i in range(int((WIDE+1.7)/.155)):
    y = WIDE - (i+1)*.155; x = -rnd.random()*1.5
    while x < DEEP:
        L = rnd.uniform(1.1,2.1); v = rnd.uniform(.86,1.12)
        m = mat('board', (.50*v,.375*v,.255*v), .42); noisy(m, (.40*v,.285*v,.18*v), (1.3,22,1), .8)
        x0, x1 = max(x, 0), min(x+L, DEEP)
        if x1 > x0+.01: box(x0+.001, x1-.001, y+.0013, y+.1537, -.03, 0, m, .002)
        x += L
box(0, DEEP, -1.6, WIDE, -.05, -.031, mat('gap', (.05,.03,.02)))
# walls and ceiling: the ceiling is only there to keep the sun out
Y0 = -1.6
box(0, DEEP+.14, WIDE, WIDE+.14, -.05, HIGH, wall); box(DEEP, DEEP+.14, Y0, WIDE, -.05, HIGH, wall)
box(-THICK, 0, Y0-3, W0, -.05, HIGH+1, wall); box(-THICK, 0, W1, WIDE+.14, -.05, HIGH+1, wall)
box(-THICK, 0, W0, W1, -.05, SILL, wall); box(-THICK, 0, W0, W1, TOP, HIGH+1, wall)
box(-THICK, DEEP+.14, Y0-3, WIDE+.14, HIGH, HIGH+.1, white)
box(0, DEEP, WIDE-.018, WIDE, 0, .13, trim, .006); box(0, .018, Y0, WIDE, 0, .13, trim, .006); box(DEEP-.018, DEEP, Y0, WIDE, 0, .13, trim, .006)
# window: frame outside the opening, thin bars, a sill
for y0,y1,z0,z1 in ((W0-.08,W0,SILL-.02,TOP+.08),(W1,W1+.08,SILL-.02,TOP+.08),(W0,W1,TOP,TOP+.08)): box(0,.022,y0,y1,z0,z1,trim,.005)
box(-THICK, .035, W0-.10, W1+.10, SILL-.035, SILL+.004, trim, .008)
yc = (W0+W1)/2; b = .016
box(-.10,-.065, yc-b*1.4, yc+b*1.4, SILL, TOP, trim)
for z in (SILL+(TOP-SILL)*f for f in (1/3, 2/3)): box(-.095,-.07, W0, W1, z-b*.8, z+b*.8, trim)

# rug
rug = noisy(mat('rug', (.62,.56,.45), .95), (.50,.44,.35), (40,40,40)); ring = mat('ring', (.055,.13,.16), .95)
RX, RY = 2.02, 1.42
for r0, z, m in ((.86,.008,ring),(.80,.0105,rug),(.60,.012,ring),(.575,.0135,rug)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=r0, depth=z, location=(RX,RY,z/2)); bpy.context.object.data.materials.append(m)

# chair, turned a little towards us, no arms so nothing hides the seat
CH = bpy.data.objects.new('chair', None); bpy.context.collection.objects.link(CH)
cloth = noisy(mat('cloth', (.028,.115,.14), .95), (.04,.15,.175), (90,90,90))
SEAT = .43
box(-.36,.36,-.36,.36,.20,.34,cloth,.04,CH); box(-.38,.34,-.355,.355,.31,SEAT,cloth,.05,CH)
bk = box(.27,.43,-.36,.36,.30,1.0,cloth,.06,CH); bk.rotation_euler = (0,.17,0); bk.location.x += .045
for sx in (-.29,.30):
    for sy in (-.29,.29): rod((sx*1.1,sy*1.08,0),(sx,sy,.22),.014,.024,wood,CH)
CH.location = (3.70,1.55,0); CH.rotation_euler = (0,0,math.radians(22))

# shelf on the back wall, with books that have been read lying down
SX = 2.55
box(SX,SX+1.25,WIDE-.24,WIDE,1.42,1.45,wood,.004)
x = SX+.06; pal = [(.45,.10,.06),(.62,.42,.12),(.07,.16,.22),(.55,.50,.40),(.16,.24,.13),(.30,.07,.10),(.70,.62,.5)]
READ = M - 1
for i in range(20-READ):
    w = .028+.016*((i*7)%5)/4; h = .19+.06*((i*5)%7)/6; box(x,x+w-.002,WIDE-.21,WIDE-.05,1.45,1.45+h,mat('book',pal[(i*3)%7],.7),.003); x += w
# read ones pile up beside the chair
z = 0
for i in range(READ):
    t = .026+.014*((i*3)%5)/4; o = box(-.115,.115,-.085,.085,-t/2,t/2,mat('book',pal[(i*3+2)%7],.7),.003); o.location = (4.24+.008*math.sin(i*9),.92+.01*math.sin(i*5),z+t/2); o.rotation_euler = (0,0,.35*math.sin(i*4.3)); z += t+.0005

# a calendar in the room, showing where the light and the cat are
MONTHS = 'January February March April May June July August September October November December'.split()
CX, CZ = 1.62, 1.50; paper = mat('paper', (.86,.83,.75), .9); ink = mat('ink', (.03,.05,.06), .9)
box(CX-.17,CX+.17,WIDE-.008,WIDE,CZ-.25,CZ+.25,paper); box(CX-.155,CX+.155,WIDE-.0095,WIDE,CZ+.03,CZ+.235,mat('pic',(.10,.20,.21),.9))
def words(t, x, z, size, m):
    c = bpy.data.curves.new('t','FONT'); c.body = t; c.size = size; c.align_x = 'CENTER'; o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); o.location = (x, WIDE-.0105, z); o.rotation_euler = (math.pi/2,0,0); c.materials.append(m)
words(MONTHS[M-1], CX, CZ-.035, .052, ink)
import datetime
d0 = datetime.date(2027,M,1); nd = (datetime.date(2027+M//12, M%12+1, 1)-d0).days
for d in range(nd):
    k = d + d0.weekday(); words(str(d+1), CX-.126+.042*(k%7), CZ-.085-.029*(k//7), .021, ink)
light = lambda z: z/math.tan(EL)
REACH = light(TOP)-THICK; NEAR = light(SILL)
sx = lambda x: CX-.145+.29*min(x,DEEP)/DEEP
box(sx(NEAR),sx(REACH),WIDE-.0105,WIDE,CZ+.06,CZ+.10,mat('sunpatch',(.95,.80,.42),.9))

# a plant that has a good year
pot = mat('pot', (.55,.23,.12), .8); PX, PY = .52, 2.62
rod((PX,PY,0),(PX,PY,.30),.13,.175,pot,n=48); rod((PX,PY,.26),(PX,PY,.315),.188,.19,pot,n=48); rod((PX,PY,.30),(PX,PY,.317),.165,.165,mat('soil',(.04,.025,.015),1),n=48)
leafm = noisy(mat('leaf', (.055,.19,.05), .4), (.10,.27,.07), (9,9,9)); leafm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .0
def leaf(base, az, size, droop):
    vs, fs = [], []; n = 12; stem = size*.75; d = Vector((math.cos(az),math.sin(az),0)); s = Vector((-d.y,d.x,0)); up = Vector((0,0,1))
    tip = base + d*stem*.55 + up*stem*.8
    rod(base, tip, .006, .0045, leafm, n=8)
    for i in range(n+1):
        t = i/n; w = size*.36*math.sin(math.pi*t**.72)**.9 if 0 < t < 1 else 0; c = tip + d*size*(t-.08) + up*size*(.18*t - droop*t*t)
        for q in (-1,-.5,0,.5,1): vs.append(tuple(c + s*w*q + up*w*(.30*abs(q)) + d*(-size*.12*abs(q)*(1-t))))
    for i in range(n):
        for j in range(4): k = i*5+j; fs.append((k,k+1,k+6,k+5))
    me = bpy.data.meshes.new('leaf'); me.from_pydata(vs,[],fs); me.shade_smooth(); me.materials.append(leafm); o = bpy.data.objects.new('leaf',me); bpy.context.collection.objects.link(o)
    o.modifiers.new('s','SUBSURF').render_levels = 1
nl = 2 + round(M*1.35); H = .05 + .088*M
stalk = lambda t: Vector((PX+.05*math.sin(t*3.1)*t, PY+.035*math.sin(t*4)*t, .31+H*t))
for i in range(12): rod(stalk(i/12), stalk((i+1.1)/12), .013-.007*i/12, .0125-.007*i/12, leafm, n=10)
for i in range(nl):
    t = (i+1)/nl; leaf(stalk(t), i*2.4+.6, (.13+.013*M)*(1.12-.45*t), .55-.3*t)

# outside: a hill, one tree, whatever the season has done to them
S = {1:'snow',2:'snow',3:'bare',4:'bud',5:'green',6:'green',7:'deep',8:'deep',9:'turn',10:'gold',11:'bare',12:'snow'}[M]
ground = dict(snow=(.82,.85,.9),bare=(.24,.23,.12),bud=(.20,.30,.09),green=(.13,.29,.06),deep=(.17,.26,.06),turn=(.24,.26,.08),gold=(.30,.22,.07))[S]
crown = dict(bud=(.75,.42,.47),green=(.16,.36,.07),deep=(.07,.20,.05),turn=(.42,.32,.06),gold=(.72,.26,.04)).get(S)
gm = mat('ground', ground, 1.); ball((-5,4,-11.6), 12, gm)
bpy.context.object.modifiers.new('s','SUBSURF').render_levels = 2
bark = mat('bark', (.10,.065,.045), 1.); TX, TY = -2.0, 6.9
def branch(p, d, L, r, k):
    q = p + d*L; rod(p, q, r, r*.7, bark, n=9)
    if k == 0:
        if crown:
            for _ in range(7):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd.uniform(.07,.13)*(.6 if S == 'bud' else 1), location=q+Vector([rnd.gauss(0,.13) for _ in range(3)])); bpy.context.object.data.materials.append(cm[rnd.randrange(3)])
        return
    for _ in range(3): branch(q, (d + Vector([rnd.gauss(0,.48) for _ in range(3)]) + Vector((0,0,.12))).normalized(), L*.72, r*.62, k-1)
if crown: cm = [mat('leaves', tuple(c*v for c in crown), .8) for v in (.8,1.,1.25)]
branch(Vector((TX,TY,-.55)), Vector((.03,.0,1)), .85, .075, 4)

# the cat
#        pose      x     y     z     turn  size
SPOT = {1:('curl',2.72,1.18,.0,0),2:('loaf',1.95,1.22,.0137,0),3:('curl',1.25,1.30,.006,35),4:('stretch',.86,1.35,0,28),
        5:('sit',.62,1.22,0,0),6:('stretch',.50,1.42,0,64),7:('stretch',2.35,.62,.012,-8),8:('curl',.60,1.30,0,-20),
        9:('loaf',1.10,1.28,0,-14),10:('stretch',1.95,1.15,.0137,10),11:('curl',2.55,1.25,.0137,25),12:('curl',0,0,SEAT,0)}
pose, x, y, z, turn = SPOT[M]
c = cat.build(pose, 220000); c.scale = (1.22,)*3
if M == 12: c.parent = CH; c.location = (-.05,-.03,SEAT-.003); c.rotation_euler = (0,0,math.radians(-22)); x, y = 3.65, 1.52
else: c.location = (x,y,z); c.rotation_euler = (0,0,math.radians(turn))
ball((sx(x), WIDE-.011, CZ+.08), .0095, mat('dot',(.75,.22,.03),.9), (1,.3,1))

# light
low = 1-math.sin(EL)
bpy.ops.object.light_add(type='SUN', location=(-4,yc,5)); s = bpy.context.object
s.rotation_euler = Vector((math.cos(EL),0,-math.sin(EL))).to_track_quat('-Z','Y').to_euler(); s.data.energy = 11; s.data.angle = math.radians(.53); s.data.color = (1,.90-.10*low,.74-.22*low)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
bg.inputs[0].default_value = {'snow':(.62,.78,1,1),'gold':(.50,.72,1,1)}.get(S,(.42,.68,1,1)); bg.inputs[1].default_value = .75
bpy.ops.object.light_add(type='AREA', location=(2.4,-3.6,2.3)); f = bpy.context.object; f.data.size = 3.5; f.data.energy = 34; f.data.color = (1,.93,.85); f.rotation_euler = (Vector((2.3,1.6,.8))-f.location).to_track_quat('-Z','Y').to_euler()

bpy.ops.object.camera_add(location=(2.62,-5.6,2.35)); cam = bpy.context.object; sc.camera = cam
cam.rotation_euler = (Vector((2.2,1.5,.90))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens = 52; cam.data.clip_end = 300
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8; sc.cycles.sample_clamp_indirect = 6
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 1.0
r.resolution_x = WIDTH; r.resolution_y = round(WIDTH*150/210); r.filepath = os.path.abspath(OUT); r.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print('REACH', M, round(NEAR,2), round(REACH,2))
