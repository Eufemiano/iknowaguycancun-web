# python scene.py OUTDIR W H SPP frame [frame...] | start:end:step
import bpy, sys, math, random, os, time
import numpy as np
from mathutils import Vector, Matrix
OUT, W, H, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
FR = []
for a in sys.argv[5:]:
    if ':' in a: s, e, k = map(int, a.split(':')); FR += list(range(s, e, k))
    else: FR.append(int(a))
os.makedirs(OUT, exist_ok=True)
FPS = 30; TOTAL = 210
R = 1.0; C = Vector((0, 0, 1.25)); WZ = 0.90
rnd = random.Random(4); nprnd = np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- helpers ----------
def srgb(h):
    h = h.lstrip('#'); v = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v) + (1,)
def mat(name, color, rough=.5, metal=0, emit=0, coat=0, trans=0, sss=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    c = srgb(color) if isinstance(color, str) else color
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    if emit: m.cycles.emission_sampling = 'NONE'
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Scale'].default_value = .05
    return m
def mesh(name, v, f, m=None, smooth=False, col=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v], [], f); me.update()
    if col is not None:
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.asarray(col, dtype=np.float32).ravel())
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
def prim(fn, m, smooth=False, bevel=0, **k):
    fn(**k); o = bpy.context.object; o.data.materials.append(m)
    if smooth: o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    return o
box = lambda m, loc, dim, bevel=0, **k: (lambda o: (setattr(o, 'scale', dim), bpy.ops.object.transform_apply(location=False, rotation=False, scale=True), o)[2])(prim(bpy.ops.mesh.primitive_cube_add, m, bevel=bevel, size=1, location=loc, **k))
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def vcol_mat(name, rough, bump=None, bscale=10, bstr=.2, spec=.5):
    m = mat(name, '#ffffff', rough); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Specular IOR Level'].default_value = spec
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = bscale; n.inputs['Detail'].default_value = 4
        g = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['Object'], n.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bstr; bp.inputs['Distance'].default_value = .02
        nt.links.new(n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); m['_n'] = n.name
    return m

# ---------- diorama ----------
shore = lambda x: -.17 + .10 * np.sin(2.6 * x + .6) + .16 * x * x
def height(x, y):
    d = y - shore(x); land = .085 * ss(-.02, .36, d) ; sea = -.16 * ss(0, .45, -d)
    return land + sea
roady = lambda x: .20 + .10 * x * x
def disc(n_r, n_a, rad):
    P = [(0, 0)]; F = []
    for i in range(1, n_r + 1):
        for j in range(n_a): a = 2 * math.pi * j / n_a; P.append((rad * i / n_r * math.cos(a), rad * i / n_r * math.sin(a)))
    for j in range(n_a): F.append((0, 1 + j, 1 + (j + 1) % n_a))
    for i in range(n_r - 1):
        for j in range(n_a): a = 1 + i * n_a; b = a + n_a; F.append((a + j, b + j, b + (j + 1) % n_a, a + (j + 1) % n_a))
    return np.array(P), F
P, F = disc(110, 220, .930)
x, y = P[:, 0], P[:, 1]; z = height(x, y); d = y - shore(x)
grass = ss(.16, .26, d + .025 * np.sin(17 * x) + .02 * np.sin(29 * y + 11 * x))
road = ss(.062, .054, abs(y - roady(x)))
sand, wet, gr, asp = [np.array(srgb(c)[:3]) for c in ('#F4DFB6', '#C9A877', '#4E8B3A', '#3A3A3D')]
wt = ss(.05, -.01, d)[:, None]
col = (sand * (1 - wt) + wet * wt) * (1 - grass[:, None]) + gr * grass[:, None]
col = col * (1 - road[:, None]) + asp * road[:, None]
rn = ss(.35, .75, np.hypot(x, y)); col *= (1 + nprnd.normal(0, .05, (len(x), 1)) * rn[:, None])
z = z + nprnd.normal(0, .0012, len(z)) * (1 - road) * rn
mesh('land', np.c_[x, y, z + WZ], F, vcol_mat('land', .85, True, 60, .35), True, np.c_[np.clip(col, 0, 1), np.ones(len(x))])
# road dashes
cream = mat('cream', '#F3EBDD', .45)
for i in range(17):
    xx = -.8 + i * .1; yy = roady(xx); a = math.atan(.2 * xx)
    box(mat('dash', '#F5C400', .6), (xx, yy, WZ + float(height(np.array(xx), np.array(yy))) + .0015), (.042, .006, .002), rotation=(0, 0, a))
# water
P, F = disc(90, 200, .934); x, y = P[:, 0], P[:, 1]; d = shore(x) - y
keep = np.array([True] * len(x))
aq, tq, dp, fo = [np.array(srgb(c)[:3]) for c in ('#8FF0DF', '#16C2C2', '#0578A8', '#FFFFFF')]
a = ss(0, .16, d)[:, None]; b = ss(.14, .75, d)[:, None]
wc = (aq * (1 - a) + tq * a) * (1 - b) + dp * b
f1 = np.exp(-((d - .012 - .010 * np.sin(23 * x)) / .012) ** 2) + .55 * np.exp(-((d - .085 - .014 * np.sin(15 * x + 1)) / .008) ** 2)
f1 = np.clip(f1, 0, 1)[:, None]; wc = wc * (1 - f1) + fo * f1
water_m = vcol_mat('water', .06, True, 16, .55, .6)
water = mesh('water', np.c_[x, y, np.full(len(x), WZ)], F, water_m, True, np.c_[wc, np.ones(len(x))])
# pyramid
stone = mat('stone', '#CDBB98', .9); px, py = .36, .60; pz = WZ + .083
for i in range(9): w = .40 - i * .036; box(stone, (px, py, pz + .0145 + i * .027), (w, w, .029), .003, rotation=(0, 0, .35))
box(stone, (px, py, pz + .275), (.095, .095, .055), .003, rotation=(0, 0, .35)); box(mat('door', '#2b241a', .9), (px + math.sin(.35) * .047, py - math.cos(.35) * .047, pz + .27), (.03, .008, .04), rotation=(0, 0, .35))
for s in range(26): t = s / 26; r_ = .205 - t * .16; box(stone, (px + math.sin(.35) * r_, py - math.cos(.35) * r_, pz + t * .245), (.085, .02, .014), rotation=(0, 0, .35))
# palms
trunk_m = mat('trunk', '#8A6A47', .9); leafs = [mat('leaf%d' % i, c, .42) for i, c in enumerate(('#2F7D32', '#3F9440', '#6BA53A'))]; coco = mat('coco', '#5a3a1e', .6)
for lm in leafs:
    nt = lm.node_tree; b_ = nt.nodes['Principled BSDF']; tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = srgb('#A8D84A'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .35
    nt.links.new(b_.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
PALMS = []
def palm(x, y, h, lean, seed):
    q = random.Random(seed); z0 = WZ + float(height(np.array(x), np.array(y))) - .01; n, k = 26, 10; v = []; f = []
    top = None
    for i in range(n + 1):
        t = i / n; cx = lean[0] * t * t; cy = lean[1] * t * t; r = h * (.040 * (1 - t) ** 2 + .021) * (1.10 if i % 2 else .95)
        for j in range(k): a = 2 * math.pi * j / k; v.append((cx + r * math.cos(a), cy + r * math.sin(a), h * t))
        top = Vector((cx, cy, h))
    for i in range(n):
        for j in range(k): f.append((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j))
    o = mesh('trunk', v, f, trunk_m, True); o.location = (x, y, z0)
    crown = bpy.data.objects.new('crown', None); sc.collection.objects.link(crown); crown.parent = o; crown.location = top
    for i in range(4): c_ = prim(bpy.ops.mesh.primitive_uv_sphere_add, coco, True, radius=h * .032, segments=12, ring_count=8); c_.parent = crown; c_.location = (h * .045 * math.cos(i * 1.7), h * .045 * math.sin(i * 1.7), -h * .035)
    nf = 15
    for i in range(nf):
        az = 2 * math.pi * i / nf + q.uniform(-.15, .15); L = h * q.uniform(.50, .62); el = [1.05, .55, .15][i % 3] + q.uniform(-.1, .1)
        v = []; f = []; S = 30; px_ = 0; pz_ = 0; an = el; sp = []
        for s in range(S + 1): sp.append((px_, pz_, an)); px_ += L / S * math.cos(an); pz_ += L / S * math.sin(an); an -= (el + 1.15) / S * 1.0
        for s in range(1, S + 1):
            X_, Z_, A_ = sp[s]; t = s / S; ll = L * .30 * math.sin(math.pi * min(1, t * .86 + .10)) ** .7; wd = L / S * .42
            for sd in (-1, 1):
                b0 = len(v); dr = ll * (.35 + .25 * q.random()); fw = ll * .55
                v += [(X_ - wd, 0, Z_), (X_ + wd, 0, Z_), (X_ + fw * .55 + wd * .8, sd * ll * .55, Z_ - dr * .28), (X_ + fw * .55 - wd * .8, sd * ll * .55, Z_ - dr * .28), (X_ + fw, sd * ll * .95, Z_ - dr)]
                f += [(b0, b0 + 1, b0 + 2, b0 + 3), (b0 + 3, b0 + 2, b0 + 4)]
        for s in range(S):  # spine
            X_, Z_, _ = sp[s]; X2, Z2, _ = sp[s + 1]; b0 = len(v); w_ = h * .006 * (1.2 - s / S); v += [(X_, -w_, Z_ + .001), (X_, w_, Z_ + .001), (X2, w_, Z2 + .001), (X2, -w_, Z2 + .001)]; f.append((b0, b0 + 1, b0 + 2, b0 + 3))
        fr = mesh('frond', v, f, leafs[q.randrange(3)]); fr.parent = crown; fr.rotation_euler = (0, 0, az); PALMS.append((fr, az, q.uniform(0, 6)))
for i, p in enumerate([(-.52, .02, .62, (-.10, -.04)), (-.70, .30, .50, (-.05, .03)), (-.30, .44, .66, (.06, .03)), (.56, .02, .56, (.10, -.05)), (.70, .32, .44, (.04, .02)), (.03, .46, .56, (-.05, .02)), (-.12, .72, .55, (.03, 0)), (.16, .06, .36, (.07, -.03)), (-.50, .60, .55, (-.04, .02))]): palm(*p, 10 + i)
# palapas + loungers
thatch = mat('thatch', '#B08A4E', .95); red = mat('red', '#D7261E', .4); white = mat('white', '#ffffff', .5)
for (x_, y_) in ((-.22, -.03), (.36, -.045)):
    z_ = WZ + float(height(np.array(x_), np.array(y_)))
    prim(bpy.ops.mesh.primitive_cylinder_add, trunk_m, radius=.006, depth=.14, location=(x_, y_, z_ + .06))
    for k_ in range(3): prim(bpy.ops.mesh.primitive_cone_add, thatch, vertices=40, radius1=.082 - k_ * .02, radius2=.004, depth=.05, location=(x_, y_, z_ + .125 + k_ * .014))
    for s_ in (-1, 1): box(red if s_ < 0 else white, (x_ + s_ * .05, y_ - .02, z_ + .014), (.026, .068, .008), .002, rotation=(.10, 0, .1))
# SUV (length 1 local, +x forward)
silver = mat('silver', '#C9CCD0', .22, .75, coat=1); gls = mat('carglass', '#0b0f14', .05, coat=1); blk = mat('blk', '#111111', .5); rim = mat('rim', '#d8d8d8', .2, 1); hl = mat('hl', '#fff6dd', .2, emit=6); tl = mat('tl', '#ff1408', .2, emit=2.5)
suv = bpy.data.objects.new('suv', None); sc.collection.objects.link(suv); parts = []
def prism(m, prof, w, bevel):
    n = len(prof); v = [(a, -w / 2, b) for a, b in prof] + [(a, w / 2, b) for a, b in prof]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)]
    o = mesh('p', v, f, m); b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 4; b.limit_method = 'ANGLE'; return o
parts.append(prism(silver, [(-.5, .13), (.49, .13), (.5, .30), (.46, .375), (.20, .42), (-.47, .43), (-.5, .36)], .42, .025))
parts.append(prism(gls, [(-.455, .42), (.20, .41), (.055, .60), (-.40, .61)], .37, .02))
parts.append(prism(silver, [(-.43, .595), (.065, .588), (.03, .628), (-.38, .638)], .365, .014))
for xx in (-.17, .015): parts.append(box(silver, (xx, 0, .51), (.022, .378, .19)))
parts.append(box(blk, (0, 0, .135), (.98, .43, .05), .01))
for xx in (-.30, .305):
    for yy in (-.195, .195):
        parts.append(prim(bpy.ops.mesh.primitive_cylinder_add, blk, True, .012, radius=.108, depth=.075, vertices=40, location=(xx, yy, .108), rotation=(math.pi / 2, 0, 0)))
        parts.append(prim(bpy.ops.mesh.primitive_cylinder_add, rim, False, .006, radius=.066, depth=.082, vertices=10, location=(xx, yy, .108), rotation=(math.pi / 2, 0, 0)))
for yy in (-.15, .15): parts.append(box(hl, (.487, yy, .325), (.02, .09, .035), .005)); parts.append(box(tl, (-.492, yy, .35), (.02, .09, .04), .005))
parts.append(box(blk, (.493, 0, .27), (.02, .19, .07), .005))
for yy in (-.13, .13): parts.append(box(blk, (-.16, yy, .652), (.42, .012, .012), .004))
for p in parts: p.parent = suv
suv.scale = (.235,) * 3
# clouds
cl = mat('cloud', '#ffffff', .9, sss=.3)
for (x_, y_, z_, s_) in ((-.33, .45, 1.93, .085), (.36, .40, 1.86, .075)):
    for k_ in range(26): u_ = rnd.uniform(-1, 1); prim(bpy.ops.mesh.primitive_uv_sphere_add, cl, True, radius=s_ * rnd.uniform(.28, .62) * (1.15 - .6 * abs(u_)), location=(x_ + u_ * s_ * 1.75, y_ + rnd.uniform(-.04, .04), z_ + s_ * rnd.uniform(0, .75) * (1 - u_ * u_)), segments=24, ring_count=16)

# ---------- globe, base ----------
gm = bpy.data.materials.new('glass'); gm.use_nodes = True; nt = gm.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); tb = nt.nodes.new('ShaderNodeBsdfTransparent'); gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02
fr = nt.nodes.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value = .28; rp = nt.nodes.new('ShaderNodeMath'); rp.operation = 'MULTIPLY'; rp.inputs[1].default_value = .85
lp = nt.nodes.new('ShaderNodeLightPath'); mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; m1 = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(fr.outputs['Fresnel'], rp.inputs[0]); nt.links.new(rp.outputs[0], mm.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'], mm.inputs[1])
nt.links.new(mm.outputs[0], m1.inputs[0]); nt.links.new(tb.outputs[0], m1.inputs[1]); nt.links.new(gl.outputs[0], m1.inputs[2]); nt.links.new(m1.outputs[0], o_.inputs[0])
globe = prim(bpy.ops.mesh.primitive_uv_sphere_add, gm, True, radius=R, location=C, segments=128, ring_count=64)
ink = mat('ink', '#151312', .22, coat=1); brass = mat('brass', '#E8C27A', .22, 1); redg = mat('redg', '#D7261E', .3, emit=.8)
def lathe(m, prof, n=160):
    v = [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for r, z in prof for j in range(n)]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
    return mesh('lathe', v, f, m, True)
lathe(ink, [(0, 0), (1.05, 0), (1.10, .015), (1.115, .05), (1.10, .09), (1.05, .12), (1.0, .17), (.965, .30), (.945, .46), (.93, .56), (.0, .56)])
lathe(brass, [(.93, .545), (.975, .55), (.985, .575), (.975, .60), (.90, .605)]);
lathe(brass, [(1.055, .112), (1.075, .118), (1.068, .134), (1.03, .14)])
# snow fill under diorama
lathe(mat('under', '#F4DFB6', .9), [(0, .60), (.80, .62), (.88, .72), (.925, .80), (.931, .88)])
f_an = bpy.data.fonts.load('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf')
# engraved letters wrapped on the base
def ring_text(txt, zc, size, rad, m, spacing):
    curs = []; tot = 0
    for ch in txt:
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = ch; cu.font = f_an; cu.size = size; cu.extrude = .012; cu.bevel_depth = .002; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); cu.materials.append(m); bpy.context.view_layer.update(); w = o.dimensions.x if ch != ' ' else size * .22; curs.append((o, w)); tot += w + spacing
    p = -tot / 2
    for o, w in curs:
        a = (p + (w + spacing) / 2) / rad; p += w + spacing; o.location = (rad * math.sin(a), -rad * math.cos(a), zc); o.rotation_euler = (math.radians(83), 0, a)
    return tot
tt = ring_text('I KNOW A GUY', .325, .235, .972, cream, .022)
a = (tt / 2 + .035) / .97; prim(bpy.ops.mesh.primitive_uv_sphere_add, redg, True, radius=.026, location=(.985 * math.sin(a), -.985 * math.cos(a), .262))

# ---------- winter outside ----------
OUTSIDE = []
g = 140; xs = np.linspace(-9, 9, g); ys = np.linspace(-5.2, 13, g); X, Y = np.meshgrid(xs, ys); rr = np.hypot(X, Y)
Z = .05 * np.sin(1.3 * X + .4) * np.cos(1.1 * Y) + .03 * np.sin(3.1 * X + 2 * Y) + .22 * np.exp(-((rr - 1.28) / .16) ** 2) * (.75 + .25 * np.sin(5 * np.arctan2(Y, X) + 1)) * (Y > -9) + .6 * ss(4, 12, Y)
Z = np.where(rr < 1.12, -.02, Z) ; Z = np.where((Y < 0) & (rr < 1.9), Z * .55, Z)
snow_m = mat('snow', '#EEF4FF', .7, sss=.25); nt = snow_m.node_tree; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 40; n.inputs['Detail'].default_value = 6; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .03; nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal'])
OUTSIDE.append(mesh('snow', np.c_[X.ravel(), Y.ravel(), Z.ravel()], [(j * g + i, j * g + i + 1, (j + 1) * g + i + 1, (j + 1) * g + i) for j in range(g - 1) for i in range(g - 1)], snow_m, True))
pine = mat('pine', '#1B3A33', .9); psnow = mat('psnow', '#5F7196', .9)
for i in range(16):
    x_ = rnd.uniform(-5.5, 5.5); y_ = rnd.uniform(5, 10); s_ = rnd.uniform(1.6, 3.0)
    for k_ in range(5):
        r_ = s_ * (.36 - k_ * .06); OUTSIDE.append(prim(bpy.ops.mesh.primitive_cone_add, pine, vertices=24, radius1=r_, radius2=r_ * .25, depth=s_ * .32, location=(x_, y_, .5 + s_ * (.2 + k_ * .19))))
        OUTSIDE.append(prim(bpy.ops.mesh.primitive_cone_add, psnow, vertices=24, radius1=r_ * .80, radius2=r_ * .2, depth=s_ * .22, location=(x_, y_ - .02, .5 + s_ * (.265 + k_ * .19))))
bulb = mat('bulb', '#FFB45A', .3, emit=26)
for i in range(46): OUTSIDE.append(prim(bpy.ops.mesh.primitive_uv_sphere_add, bulb, segments=10, ring_count=6, radius=.035, location=(rnd.uniform(-4, 4), rnd.uniform(4.2, 8), rnd.uniform(.9, 3.9))))
# snowflakes: one mesh updated per frame
NF = 1500; oct_v = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); oct_f = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
fp = np.c_[nprnd.uniform(-3.2, 3.2, NF), nprnd.uniform(-4.2, 4, NF), nprnd.uniform(0, 5, NF)]; fs = nprnd.uniform(.006, .017, NF); fv = nprnd.uniform(.35, .75, NF); fph = nprnd.uniform(0, 6.28, NF)
flakes = mesh('flakes', np.zeros((NF * 6, 3)), [tuple(i * 6 + k for k in t) for i in range(NF) for t in oct_f], mat('flake', '#ffffff', .6, emit=.55), True)
def set_flakes(t, cam):
    p = fp.copy(); p[:, 2] = (p[:, 2] - fv * t) % 5; p[:, 0] += .12 * np.sin(1.3 * t + fph); s = fs.copy()
    s[np.linalg.norm(p - np.array(C), axis=1) < R + .03] = 0; s[(np.hypot(p[:, 0], p[:, 1]) < 1.0) & (p[:, 2] < .7)] = 0
    s[np.linalg.norm(p - np.array(cam), axis=1) < .55] = 0
    flakes.data.vertices.foreach_set('co', (p[:, None, :] + oct_v[None] * s[:, None, None]).ravel()); flakes.data.update()

# ---------- lights ----------
def light(kind, loc, e, color, size=1, target=None):
    l = bpy.data.lights.new('l', kind); l.energy = e; l.color = srgb(color)[:3]
    if kind == 'AREA': l.size = size
    if kind in ('POINT', 'SPOT'): l.shadow_soft_size = size
    if kind == 'SUN': l.angle = size
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc
    if target is not None: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
sun_in = light('AREA', (-.38, -.42, 1.98), 26, '#FFE2B0', .14, (.05, .25, .95))   # little sun inside the globe
fill_in = light('AREA', (.1, -.1, 2.12), 7, '#BFE6FF', .5, (0, .2, .9))
key = light('AREA', (-3.2, -3.5, 4.6), 170, '#8FB4FF', 2.2, (0, 0, .8))
rimL = light('AREA', (3.4, 2.6, 3.2), 230, '#6F9BFF', 1.6, (0, 0, 1.1))
front = light('AREA', (1.6, -4.4, 1.1), 42, '#FFD9A8', 1.0, (0, -.9, .35))
sun = light('SUN', (-1.2, -1.6, 2.2), 0, '#FFE9C4', .02, (0, 0, 0))
for l in (sun_in, fill_in, key, rimL, front): l.visible_camera = False; l.visible_glossy = l in (key, rimL)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB'); cr2 = nt.nodes.new('ShaderNodeValToRGB'); mxw = nt.nodes.new('ShaderNodeMixRGB')
cr.color_ramp.elements[0].position = 0; cr.color_ramp.elements[0].color = srgb('#5B6FA8'); cr.color_ramp.elements[1].position = .55; cr.color_ramp.elements[1].color = srgb('#0D1633')
cr2.color_ramp.elements[0].position = 0; cr2.color_ramp.elements[0].color = srgb('#BFE6FF'); cr2.color_ramp.elements[1].position = .42; cr2.color_ramp.elements[1].color = srgb('#0A6FE0')
nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs['Z'], cr.inputs[0]); nt.links.new(sx.outputs['Z'], cr2.inputs[0]); nt.links.new(cr.outputs[0], mxw.inputs[1]); nt.links.new(cr2.outputs[0], mxw.inputs[2]); nt.links.new(mxw.outputs[0], bg.inputs[0])

# ---------- camera ----------
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.clip_start = .004; cam.dof.use_dof = True
# time, position, look-at, hfov
KEY = [(0.0, (0.10, -4.70, 1.72), (0, 0, 1.52), 33), (2.4, (-.16, -4.05, 1.60), (0, 0, 1.44), 33), (3.8, (-.16, -2.35, 1.42), (0, .05, 1.24), 38), (4.7, (-.10, -1.02, 1.20), (.02, .20, 1.10), 50), (5.6, (-.06, -.46, 1.08), (-.02, .42, 1.16), 60), (6.4, (-.10, -.12, 1.08), (-.12, .50, 1.42), 64), (7.0, (-.13, .02, 1.09), (-.17, .48, 1.62), 66)]
def cr_interp(t, idx):
    K = KEY; i = max(0, min(len(K) - 2, next((k for k in range(len(K) - 1) if t <= K[k + 1][0]), len(K) - 2)))
    t0, t1 = K[i][0], K[i + 1][0]; u = max(0, min(1, (t - t0) / (t1 - t0))); val = lambda k: np.atleast_1d(np.array(K[k][idx], float))
    def tan(k):
        if k == 0 : return (val(1) - val(0)) / (K[1][0] - K[0][0]) * .8
        if k == len(K) - 1: return (val(k) - val(k - 1)) / (K[k][0] - K[k - 1][0]) * .6
        return (val(k + 1) - val(k - 1)) / (K[k + 1][0] - K[k - 1][0])
    h = t1 - t0; return (2 * u**3 - 3 * u**2 + 1) * val(i) + (u**3 - 2 * u**2 + u) * h * tan(i) + (-2 * u**3 + 3 * u**2) * val(i + 1) + (u**3 - u**2) * h * tan(i + 1)
def smooth(a, b, x): return float(ss(a, b, x))
def setup(fr):
    t = fr / FPS * 1.25; p = Vector(cr_interp(t, 1)); l = Vector(cr_interp(t, 2)); fov = float(cr_interp(t, 3)[0])
    co.location = p; co.rotation_euler = (l - p).to_track_quat('-Z', 'Y').to_euler(); cam.lens = 18 / math.tan(math.radians(fov) / 2)
    dist = (Vector((0, -.42, 1.0)) - p).length; cam.dof.focus_distance = max(.62, dist)
    ins = smooth(3.7, 5.1, t); cam.dof.aperture_fstop = .85 * (1 - ins) + 5 * ins
    mxw.inputs[0].default_value = ins; bg.inputs[1].default_value = .55 * (1 - ins) + 1.35 * ins; sc.view_settings.exposure = .35 + .40 * ins
    key.data.energy = 170 * (1 - ins); rimL.data.energy = 230 * (1 - ins); front.data.energy = 42 * (1 - ins)
    sun_in.data.energy = 26 * (1 - ins); fill_in.data.energy = 7 * (1 - ins); sun.data.energy = 7.5 * ins
    hide = t > 4.75
    for o in OUTSIDE: o.hide_render = hide
    flakes.hide_render = hide; globe.hide_render = t > 4.62
    if not hide: set_flakes(t, p)
    x_ = -.66 + 1.02 * (t / 6.2); y_ = roady(x_); suv.location = (x_, y_, WZ + float(height(np.array(x_), np.array(y_))) + .002); suv.rotation_euler = (0, 0, math.atan(.2 * x_))
    nd = water_m.node_tree.nodes[water_m['_n']]; nd.inputs['W'].default_value = t * .45
    for f_, az, ph in PALMS: f_.rotation_euler = (.035 * math.sin(2.1 * t + ph), .045 * math.sin(1.7 * t + ph * 1.3), az + .03 * math.sin(1.3 * t + ph))


# ---------- WEATHER WEEK (continuous shot from frame 126) ----------
from mathutils import Euler
CROWNS = {}
for f_, az, ph in PALMS: CROWNS.setdefault(f_.parent.name, f_.parent)
stormm = mat('stormcloud', '#6b7480', .95); STORM = []
_ball = prim(bpy.ops.mesh.primitive_uv_sphere_add, stormm, True, radius=1, segments=16, ring_count=10); _ball.hide_render = True
for i in range(74):
    ca = rnd.uniform(-1.7, 1.7); cb = rnd.uniform(.75, 2.6); cs = rnd.uniform(.8, 1.4) * (.7 + .25 * cb); hi = i < 34; cb = rnd.uniform(.45, 1.15) if hi else cb; cz = (1.80 + rnd.uniform(0, .42)) if hi else 1.62 + .30 * cb
    for k_ in range(9):
        u_ = rnd.uniform(-1, 1); o = bpy.data.objects.new('sb', _ball.data); sc.collection.objects.link(o); o['r'] = cs * rnd.uniform(.055, .115); o.location = (ca + u_ * .26 * cs, cb + rnd.uniform(-.1, .1), cz + rnd.uniform(-.03, .10) * cs); o['z'] = o.location.z; STORM.append(o)
hl.cycles.emission_sampling = 'AUTO'
WCOL = water_m.node_tree; hs = WCOL.nodes.new('ShaderNodeHueSaturation'); lk = [l for l in WCOL.links if l.to_socket.name == 'Base Color'][0]; src = lk.from_socket; dst = lk.to_socket; WCOL.links.remove(lk); WCOL.links.new(src, hs.inputs['Color']); WCOL.links.new(hs.outputs[0], dst)
wbump = [n for n in WCOL.nodes if n.type == 'BUMP'][0]
for l in (key, rimL, front, sun_in, fill_in): l.data.energy = 0; l.hide_render = True
sky2 = cr2.color_ramp.elements
#        top        horizon    world sun  sunRGB     sunpos              exp  storm wind  wsat wval bump head cloudcol
ST = dict(
 sun  =('#0A6FE0','#BFE6FF', 1.35, 7.5, '#FFE9C4', (-1.2,-1.6,2.2), .75, 0.,  .10, 1.0, 1.0, .55, 6,  '#ffffff'),
 dusk =('#1B2A66','#FF9A5C', .55, 1.6, '#FF9A50', (2.4,-.6,.5),    .85, .0, .15, .9,  .55, .55, 30, '#d98a70'),
 night=('#050A20','#16245A', .9, 1.5, '#8FB0FF', (.4,-1.2,2.4),   .95, .30, .25, .8,  .25, .6,  40, '#1a2038'),
 storm=('#2C3946','#7E8E99', 1.25, .5, '#C8D8E8', (-.6,-1.2,2.4),  .85, 1.0, 1.0, .45, .50, 1.0, 34, '#59636f'),
 grey =('#7E97AD','#D3DEE6', 1.05, .9, '#E8EEF5', (-.8,-1.4,2.3),  .62, .80, .60, .65, .78, .85, 14, '#c3ccd5'),
 clear=('#2A86E6','#D5EEFF', 1.30, 6.0,'#FFE6BE', (-1.4,-1.3,2.0), .75, .0, .28, .95, .95, .6,  6,  '#ffffff'))
TL = [(0,'sun'),(1.75,'sun'),(1.98,'dusk'),(2.18,'night'),(2.45,'storm'),(5.15,'storm'),(5.40,'night'),(5.68,'grey'),(8.05,'grey'),(8.28,'night'),(8.42,'dusk'),(8.66,'clear'),(11,'clear')]
DAYS = [(-9,2.18),(2.30,5.35),(5.50,8.25),(8.40,11)]
def lerp(a, b, u): return a + (b - a) * u
def state(t):
    i = next((k for k in range(len(TL) - 1) if t <= TL[k + 1][0]), len(TL) - 2); u = float(ss(0, 1, (t - TL[i][0]) / (TL[i + 1][0] - TL[i][0]))); A, B = ST[TL[i][1]], ST[TL[i + 1][1]]; r = []
    for a, b in zip(A, B):
        if isinstance(a, str): a, b = np.array(srgb(a)), np.array(srgb(b))
        elif isinstance(a, tuple): a, b = np.array(a, float), np.array(b, float)
        r.append(lerp(a, b, u))
    return r
_old = setup
def setup(fr):
    _old(fr if fr < 126 else 126); tw = fr / FPS * 1.25
    if fr < 126: 
        for o in STORM: o.hide_render = True
        return
    t = (fr - 126) / FPS; p0 = Vector(co.location); K = 126 / FPS * 1.25; l0 = Vector(cr_interp(K, 2)); f0 = float(cr_interp(K, 3)[0])
    u = float(ss(0, 1.5, t)); v0 = (Vector(cr_interp(K, 1)) - Vector(cr_interp(K - .02, 1))) / .02 * 1.25
    g_ = Vector((-.10 + .20 * t / 10.3, -.60 + .10 * t / 10.3, 1.095)); p = (p0 + v0 * (t * math.exp(-t * 2.2))) * (1 - u) + g_ * u; l = l0 * (1 - u) + Vector((.02, .42, 1.215)) * u
    co.location = p; co.rotation_euler = (l - p).to_track_quat('-Z', 'Y').to_euler(); cam.lens = 18 / math.tan(math.radians(f0 * (1 - u) + 62 * u) / 2)
    top, hor, ws, se, sc_, sp, ex, st, wd, sat, val, bmp, hd, cc = state(t)
    mxw.inputs[0].default_value = 1; sky2[0].color = hor; sky2[1].color = top; bg.inputs[1].default_value = ws; sun.data.energy = se; sun.data.color = sc_[:3]; sun.data.angle = .02 + .5 * st
    sun.location = sp; sun.rotation_euler = (-Vector(sp)).to_track_quat('-Z', 'Y').to_euler(); sc.view_settings.exposure = ex
    stormm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = cc
    cl.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = cc
    for o in STORM: o.hide_render = st < .02; o.location.z = o['z'] + 1.1 * (1 - min(1, st / .8)) ** 1.0; o.scale = (1.15 * o['r'], o['r'], .8 * o['r'])
    hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = val; wbump.inputs['Strength'].default_value = bmp
    water_m.node_tree.nodes[water_m['_n']].inputs['W'].default_value = 126 / FPS * 1.25 * .45 + .45 * t * 1.25 + .5 * max(0, t - 2.2)
    hl.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = hd; tl.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.5 + hd * .2
    for i, c_ in enumerate(CROWNS.values()):
        j = .10 * math.sin(7.3 * t + i * 1.7) + .06 * math.sin(12.1 * t + i); c_.rotation_euler = (0, wd * (.34 + j), .10 * wd * math.sin(5 * t + i)); c_.parent.rotation_euler = (0, wd * (.085 + .02 * math.sin(3.1 * t + i)), 0)
    for f_, az, ph in PALMS: k = 1 + 2.2 * wd; f_.rotation_euler = (.035 * k * math.sin((2.1 + 5 * wd * 0) * tw + ph) + .05 * wd * math.sin(9 * t + ph), .045 * k * math.sin(1.7 * tw + ph * 1.3), az + .03 * math.sin(1.3 * tw + ph))
    d = next((k for k, (a, b) in enumerate(DAYS) if a <= t < b), None)
    if d is None: x_ = 2
    elif d == 0: x_ = -.66 + 1.02 * (K / 6.2) + (1.02 * 1.25 / 6.2) * t + .12 * t * t
    else: a, b = DAYS[d]; x_ = -.62 + 1.15 * ((t - a) / (b - a)) ** .92
    suv.hide_render = False; vis = abs(x_) < .86
    for q in parts: q.hide_render = not vis
    if vis: y_ = roady(x_); suv.location = (x_, y_, WZ + float(height(np.array(x_), np.array(y_))) + .002); suv.rotation_euler = (0, 0, math.atan(.2 * x_))

# ---------- render ----------
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04
try: cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_prefilter = 'FAST'
except Exception as e: print('DENOISE?', e)
cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 12; cy.transmission_bounces = 2; cy.sample_clamp_indirect = 4; cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True; sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 96
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
sc.view_settings.exposure = .35
for f in FR:
    p = f'{OUT}/{f:04d}.jpg'
    if os.path.exists(p): continue
    t0 = time.time(); setup(f); sc.render.filepath = p + '.tmp.jpg'; bpy.ops.render.render(write_still=True); os.rename(p + '.tmp.jpg', p); print('FRAME', f, round(time.time() - t0, 1), flush=True)
