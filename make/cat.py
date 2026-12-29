"""A ginger cat in four poses, grown from soft blobs and then given fur.
Every blob is a capsule: two ends, two radii, the way the fur lies, how far
along the cat it is (for the stripes) and how white it is."""
import bpy, numpy as np, math
from mathutils import Vector
import openvdb

def V(*a): return np.array(a, float)
def unit(v): return v / (np.linalg.norm(v) + 1e-9)

class Cat:
    def __init__(s): s.p = []; s.extra = []
    def cap(s, a, b, ra, rb, s0=0., s1=0., white=0., fur=1., flow=None, k=.02):
        a, b = V(*a), V(*b)
        f = unit(b - a) if flow is None else unit(V(*flow))
        s.p.append(dict(a=a, b=b, ra=ra, rb=rb, s0=s0, s1=s1, w=white, fur=fur, f=f, k=k))
    def path(s, pts, rs, s0, s1, white=0., **kw):
        n = len(pts) - 1
        for i in range(n):
            w = white(i / n) if callable(white) else white
            s.cap(pts[i], pts[i+1], rs[i], rs[i+1], s0+(s1-s0)*i/n, s0+(s1-s0)*(i+1)/n, w, **kw)
    def head(s, c, f, u, asleep=True, big=1.17):
        i, j = len(s.p), len(s.extra); s._head(c, f, u, asleep); c = V(*c)
        for p in s.p[i:]:
            p['a'] = c+(p['a']-c)*big; p['b'] = c+(p['b']-c)*big; p['ra'] *= big; p['rb'] *= big; p['k'] *= big
        s.extra[j:] = [(k, [c+(q-c)*big for q in P], r if k == 'whisker' else r*big) for k, P, r in s.extra[j:]]
    def _head(s, c, f, u, asleep):
        c = V(*c); f = unit(V(*f)); u = V(*u); u = unit(u - f*(u@f)); r = np.cross(f, u)
        P = lambda x, y, z: c + f*x + r*y + u*z          # forward, side, up
        back = -f
        s.cap(P(-.012,0,.002), P(.010,0,.002), .047, .044, -.05, -.02, 0, .45, back, .012)
        for q in (-1, 1):
            s.cap(P(.014,q*.020,-.014), P(.022,q*.016,-.016), .027, .023, -.02, -.02, .3, .4, back+q*r*.4, .012)
            s.cap(P(.043,q*.0085,-.0165), P(.046,q*.0085,-.0165), .0135, .012, 0, 0, 1, .22, back+q*r, .006)
            # ears: a fan of thin capsules, so they come out flat
            for t in np.linspace(-1, 1, 7):
                s.cap(P(-.006,q*(.029+t*.015),.030-abs(t)*.004), P(-.004,q*(.039+t*.002),.079-abs(t)*.012), .0065, .0028, 0, 0, 0, .18, u, .004)
            s.extra.append(('inner', [P(.0035,q*.024,.044), P(.0035,q*.045,.041), P(.0015,q*.0395,.072)], 0))
            # eyes
            if asleep:
                arc = [P(.0475-.010*abs(t)-.006*max(t*1,0), q*(.021+.0105*t), .0035-.0055*(1-t*t)) for t in np.linspace(-1,1,9)]
                s.extra.append(('lid', arc, .0019))
            else:
                s.extra.append(('eye', [P(.0355,q*.0195,.006)], .0098))
                s.extra.append(('pupil', [P(.0432,q*.0212,.0062)], .0042))
        s.cap(P(.036,0,-.029), P(.040,0,-.029), .010, .009, 0, 0, 1, .22, back, .006)
        s.cap(P(.030,0,.004), P(.050,0,-.007), .013, .009, 0, 0, .15, .2, back, .008)
        s.extra.append(('nose', [P(.0585,0,-.0085)], .0052))
        for q in (-1, 1):
            for j in range(4):
                b = P(.050,q*.014,-.016-.003*j)
                s.extra.append(('whisker', [b, b+f*.012+r*q*.03+u*(.006-.005*j), b+f*.010+r*q*.062+u*(.004-.010*j)], .00033))

    def field(s, X, extra=False):
        """distance, and with extra the blended flow, stripe place, white, fur"""
        D = None; ds = []
        for p in s.p:
            ab = p['b'] - p['a']; L = ab @ ab + 1e-12
            t = np.clip(((X - p['a']) @ ab) / L, 0, 1)
            d = np.linalg.norm(X - p['a'] - t[...,None]*ab, axis=-1) - (p['ra'] + (p['rb']-p['ra'])*t)
            ds.append((d, t))
            if D is None: D = d
            else:
                k = p['k']; h = np.maximum(k - np.abs(D - d), 0) / k
                D = np.minimum(D, d) - h*h*k*.25
        if not extra: return D
        dd = np.stack([d for d, _ in ds]); W = np.exp(-(dd - dd.min(0)) / .005); W /= W.sum(0)
        mix = lambda vals: sum(w*v for w, v in zip(W, vals))
        flow = sum(w[...,None]*p['f'] for w, p in zip(W, s.p))
        return (D, flow, mix([p['s0']+(p['s1']-p['s0'])*t for p,(_,t) in zip(s.p,ds)]),
                mix([p['w'] for p in s.p]), mix([p['fur'] for p in s.p]))

def pose_curl():
    c = Cat(); A = lambda deg, R, z: (R*math.cos(math.radians(deg)), R*.92*math.sin(math.radians(deg)), z)
    c.path([A(215,.125,.075), A(180,.125,.083), A(140,.115,.092), A(95,.11,.098), A(50,.11,.098), A(10,.115,.092), A(-25,.115,.080)],
           [.056,.078,.088,.092,.094,.092,.080], .05, .50)
    c.cap(A(-5,.12,.075), A(-48,.135,.055), .075, .052, .42, .50)                 # haunch
    c.path([A(-55,.125,.028), A(-75,.12,.022), A(-88,.12,.020)], [.026,.020,.019], .5, .6, lambda t: t*1.2)
    c.path([A(200,.12,.05), A(225,.15,.03), A(250,.165,.020)], [.036,.024,.020], .1, .2, lambda t: t*1.6)
    c.path([A(-18,.190,.035), A(-40,.200,.026), A(-62,.203,.022), A(-85,.203,.021), A(-108,.203,.020), A(-130,.200,.019), A(-150,.197,.018)],
           [.026,.022,.021,.021,.021,.020,.014], .5, .95, lambda t: 1. if t > .8 else 0., k=.008)
    c.head((-.012,-.118,.088), (.42,-.80,-.34), (.10,-.10,1))
    return c

def pose_loaf():
    c = Cat()
    c.path([(-.10,0,.115), (-.055,0,.092), (.0,0,.094), (.06,0,.096), (.115,0,.086)], [.056,.080,.090,.093,.084], .05, .5)
    for q in (-1,1):
        c.cap((.10,q*.045,.062), (.05,q*.060,.045), .062, .044, .48, .42)
        c.path([(-.075,q*.04,.05), (-.125,q*.034,.026), (-.150,q*.022,.021)], [.040,.024,.020], .1, .2, lambda t: t*1.6)
    c.cap((-.09,0,.075), (-.125,0,.085), .055, .040, 0, 0, .9, 1, (0,0,-1))
    c.path([(.18,.0,.035), (.18,-.06,.026), (.14,-.115,.022), (.08,-.135,.021), (.02,-.135,.020), (-.04,-.128,.019), (-.08,-.118,.017)],
           [.026,.022,.021,.021,.020,.020,.014], .5, .95, lambda t: 1. if t > .8 else 0., k=.008)
    c.head((-.142,-.008,.172), (-.66,-.75,-.12), (0,-.05,1))
    return c

def pose_stretch():
    c = Cat()
    c.path([(-.19,.01,.056), (-.13,.012,.066), (-.05,.02,.070), (.04,.022,.070), (.12,.012,.070), (.17,-.004,.062)], [.046,.066,.070,.072,.070,.060], .05, .5)
    c.cap((-.12,-.03,.055), (.10,-.03,.052), .050, .052, 0, 0, .75, 1, (1,-.2,0))
    for (a,b,d,z) in (((-.14,-.04),(-.185,-.13),(-.215,-.215),.024), ((-.12,-.05),(-.120,-.15),(-.150,-.235),.022)):
        c.path([(*a,.05),(*b,z),(*d,z-.003)], [.036,.021,.020], .1, .25, lambda t: t*2)
    for (a,b,d,z) in (((.17,-.02),(.15,-.12),(.235,-.205),.028), ((.15,-.03),(.10,-.12),(.175,-.225),.023)):
        c.path([(*a,.058),(*b,z+.006),(*d,z-.004)], [.056,.028,.019], .45, .6, lambda t: t*2)
    c.path([(.22,.02,.045), (.29,.045,.026), (.35,.04,.021), (.41,.01,.020), (.455,-.035,.018)], [.026,.022,.021,.020,.013], .5, .95, lambda t: 1. if t > .7 else 0.)
    c.head((-.258,-.012,.062), (-.50,-.84,.10), (-.42,.32,.85))
    return c

def pose_sit():
    c = Cat()
    c.path([(.055,0,.080), (.030,0,.125), (-.010,0,.180), (-.045,0,.230), (-.065,0,.285)], [.082,.082,.072,.060,.046], .5, .05, flow=(.4,0,-1))
    c.cap((-.055,0,.19), (-.075,0,.25), .050, .040, 0, 0, .9, 1, (0,0,-1))
    for q in (-1,1):
        c.cap((.050,q*.045,.065), (-.005,q*.058,.055), .062, .040, .45, .5)
        c.cap((-.02,q*.066,.018), (-.065,q*.066,.017), .020, .018, .5, .5, 1, .5)
        c.path([(-.050,q*.032,.17), (-.078,q*.028,.09), (-.082,q*.027,.022)], [.034,.022,.018], .1, .3, lambda t: t*1.8, fur=.7)
        c.cap((-.084,q*.027,.018), (-.100,q*.027,.016), .019, .016, 0, 0, 1, .4)
    c.path([(.125,0,.035), (.16,-.04,.024), (.15,-.10,.022), (.10,-.135,.021), (.04,-.142,.020), (-.02,-.135,.019), (-.06,-.12,.016)],
           [.028,.022,.021,.021,.020,.020,.013], .5, .95, lambda t: 1. if t > .8 else 0., k=.008)
    c.head((-.085,0,.338), (-.86,-.42,.10), (0,0,1), asleep=False)
    return c

POSES = dict(curl=pose_curl, loaf=pose_loaf, stretch=pose_stretch, sit=pose_sit)

def material(name, col=None, rough=.6, attr=None, sheen=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    if col: b.inputs['Base Color'].default_value = (*col, 1)
    if attr:
        a = m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = attr
        m.node_tree.links.new(a.outputs['Color'], b.inputs['Base Color'])
    return m

GINGER, DARK, CREAM = V(.70,.31,.095), V(.42,.135,.032), V(.86,.77,.64)

def build(pose, hairs=170000, seed=1, name='cat'):
    rng = np.random.default_rng(seed); c = POSES[pose](); h = .0024
    lo = np.min([np.minimum(p['a'],p['b'])-max(p['ra'],p['rb']) for p in c.p], 0) - .015
    hi = np.max([np.maximum(p['a'],p['b'])+max(p['ra'],p['rb']) for p in c.p], 0) + .015
    n = np.ceil((hi-lo)/h).astype(int)
    G = np.zeros(n, np.float32)
    ys, zs = np.meshgrid(np.arange(n[1]), np.arange(n[2]), indexing='ij')
    for i in range(n[0]):
        X = lo + h*np.stack([np.full(ys.shape, i), ys, zs], -1); G[i] = c.field(X)
        G[i] = np.maximum(G[i], .002 - X[...,2])                       # flat where it meets the floor
    g = openvdb.FloatGrid(1.0); g.copyFromArray(G)
    pts, quads = g.convertToQuads(0.0)
    pts = lo + h*np.asarray(pts, float); quads = np.asarray(quads)[:, ::-1]
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    me = bpy.data.meshes.new(name+'_skin'); me.from_pydata(pts.tolist(), [], quads.tolist()); me.shade_smooth()
    ob = bpy.data.objects.new(name+'_skin', me); bpy.context.collection.objects.link(ob); ob.parent = root

    # outward normals from the field itself
    def normal(P):
        e = .0015; N = np.stack([c.field(P+e*np.eye(3)[i]) - c.field(P-e*np.eye(3)[i]) for i in range(3)], -1)
        return N / (np.linalg.norm(N, axis=1, keepdims=True)+1e-9)
    def colour(P, jitter):
        _, F, S, W, fur = c.field(P, True)
        wob = .35*np.sin(P[:,0]*47+1.3) + .35*np.sin(P[:,1]*53+.4) + .3*np.sin(P[:,2]*61)
        st = np.sin(S*2*math.pi*21 + wob*1.6)
        st = np.clip((st-.15)*2.6, 0, 1) * np.clip(S*30, 0, 1)
        col = GINGER + (DARK-GINGER)*(st*.8)[:,None]
        w = np.clip((W-.45)*5 + jitter*.4, 0, 1)[:,None]
        return col*(1-w) + CREAM*w, F, fur
    col, _, _ = colour(pts, 0)
    at = me.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.c_[col*.7, np.ones(len(col))].astype(np.float32).ravel())
    me.materials.append(material('skin', attr='tint', rough=.9))

    for i, (kind, P, r) in enumerate(c.extra):                         # sit the eyelids and nose on the skin
        if kind in ('lid','nose'):
            Q = np.array(P)
            for _ in range(4): Q = Q - (c.field(Q)-.0012)[:,None]*normal(Q)
            c.extra[i] = (kind, list(Q), r)
    # fur
    tri = np.r_[quads[:,[0,1,2]], quads[:,[0,2,3]]]
    A = pts[tri]; area = np.linalg.norm(np.cross(A[:,1]-A[:,0], A[:,2]-A[:,0]), axis=1)
    pick = rng.choice(len(tri), hairs, p=area/area.sum()); u = rng.random((hairs,2)); fl = u.sum(1) > 1; u[fl] = 1-u[fl]
    R = A[pick,0] + u[:,:1]*(A[pick,1]-A[pick,0]) + u[:,1:]*(A[pick,2]-A[pick,0])
    R = R[R[:,2] > .004]
    for kind, P, r in c.extra:                                         # keep the face clear
        if kind in ('lid','nose','eye'):
            gap = .0045 if kind == 'lid' else r + .001
            for q in P: R = R[np.linalg.norm(R-q, axis=1) > gap]
        if kind == 'inner':
            m = np.mean(P, 0); R = R[np.linalg.norm(R-m, axis=1) > .009]
    N = normal(R); col, F, fur = colour(R, rng.normal(size=len(R)))
    F = F - (F*N).sum(1, keepdims=True)*N
    F /= np.linalg.norm(F, axis=1, keepdims=True)+.15
    clump = np.stack([np.sin(R@V(310,170,90)+i*2.1) for i in range(3)], -1)
    Dn = .42*N + .85*F + .16*clump + rng.normal(size=R.shape)*.13
    Dn /= np.linalg.norm(Dn, axis=1, keepdims=True)
    L = (.0135*fur*rng.uniform(.6,1.15,len(R)))[:,None]
    t = np.array([0,.35,.7,1.])[None,:,None]
    P = R[:,None] + (L*Dn)[:,None]*t - (N*L*.22)[:,None]*t*t + V(0,0,-1)*(L*.06)[:,None]*t*t
    P[...,2] = np.maximum(P[...,2], .0015)
    cu = bpy.data.hair_curves.new(name+'_fur'); cu.add_curves([4]*len(R))
    cu.attributes['position'].data.foreach_set('vector', P.astype(np.float32).ravel())
    ra = cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT')
    ra.data.foreach_set('value', np.tile(np.array([.00033,.0003,.0002,.00004], np.float32), len(R)))
    shade = rng.uniform(.8,1.2,len(R))[:,None]
    ca = cu.attributes.new('tint','FLOAT_COLOR','CURVE')
    ca.data.foreach_set('color', np.c_[np.clip(col*shade,0,1), np.ones(len(R))].astype(np.float32).ravel())
    cu.materials.append(material('fur', attr='tint', rough=.55))
    hob = bpy.data.objects.new(name+'_fur', cu); bpy.context.collection.objects.link(hob); hob.parent = root

    mats = dict(lid=material('lid',(.05,.018,.01)), nose=material('nose',(.62,.20,.17),.4), eye=material('eye',(.42,.50,.10),.08),
                pupil=material('pupil',(.004,.004,.004),.08), whisker=material('whisker',(.9,.88,.84),.4), inner=material('inner',(.72,.36,.28),.8))
    for kind, Pp, r in c.extra:
        if kind in ('eye','pupil','nose'):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=Pp[0], segments=24, ring_count=16); o = bpy.context.object; bpy.ops.object.shade_smooth()
        elif kind == 'inner':
            m = bpy.data.meshes.new('inner'); m.from_pydata([tuple(q) for q in Pp], [], [(0,1,2)]); o = bpy.data.objects.new('inner', m); bpy.context.collection.objects.link(o)
        else:
            k = bpy.data.curves.new(kind,'CURVE'); k.dimensions='3D'; k.bevel_depth=r; sp = k.splines.new('NURBS' if kind=='whisker' else 'POLY'); sp.points.add(len(Pp)-1)
            for a, b in zip(sp.points, Pp): a.co = (*b, 1)
            sp.use_endpoint_u = True
            o = bpy.data.objects.new(kind, k); bpy.context.collection.objects.link(o)
        o.data.materials.append(mats[kind]); o.parent = root
    return root
