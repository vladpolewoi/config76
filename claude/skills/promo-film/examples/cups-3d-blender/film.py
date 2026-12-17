"""Blender (EEVEE) renderer for the brag film.

  blender -b --factory-startup -P film.py -- --shot 1 --wraps colour --frames 0,12,37 --out DIR [--samples 48] [--probe]

Builds one shot (1-3 = hero cup, 4 = the stand), keys every frame of the shot from tl.py and renders the
asked frames as 16-bit PNG. Units: metres. The wall texture is the snapshot wrap, flattened on white and
cropped to the wall (prep_tex.py); it wraps by angle, seam at the back.
"""
import bpy, bmesh, math, os, sys, json, time
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

W = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, W)
import tl  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default

SHOT = int(arg("--shot", "1"))
WRAPS = arg("--wraps", "colour")
OUT = arg("--out", f"{W}/frames/{WRAPS}")
SAMPLES = int(arg("--samples", "48"))
PROBE = "--probe" in argv
F0, F1 = tl.SHOTS[SHOT]

def frames_spec(s):
    if s in (None, "all"):
        return list(range(F0, F1 + 1))
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-"); out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return [f for f in out if F0 <= f <= F1]
FRAMES = frames_spec(arg("--frames"))

MM = 0.001
RB, RT, H = 53.34 / 2, 74.55 / 2, 85.4          # wall, mm
R_MID = (RB + RT) / 2                            # 31.9725: u -> angle
RIM_R, RIM_TUBE, RIM_Z = 38.55, 1.35, 86.65      # rolled rim curl: outer r 39.9, top 88
H_TOP = 86.6                                     # wall runs up into the curl (white above 85.4)

LOOK = dict(
    bg=(0.82, 0.77, 0.70),        # cyclorama albedo (linear) — warm stone, times a screen gradient
    paper=(0.93, 0.93, 0.92),     # plain paper (inside, rim)
    print_rough=0.42, print_spec=0.22,
    key=(-0.75, -1.10, 0.75, 31.0, 0.9),   # x, y, z, W, size (m)
    fill=(1.10, -0.90, 0.30, 14.0, 1.4),
    rim=(0.75, 0.80, 0.45, 8.0, 0.35),
    top=(0.0, 0.10, 1.30, 6.0, 1.0),
    world=0.024,
    grad=(0.90, 0.14, 0.07),     # backdrop albedo x (a + b*y_screen - c*x_screen^2)
    exposure=-0.40,
)

# ----------------------------------------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    sc.render.fps = tl.FPS
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "16"
    sc.render.image_settings.compression = 15
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = LOOK["exposure"]
    sc.display_settings.display_device = "sRGB"
    ee = sc.eevee
    ee.taa_render_samples = SAMPLES
    ee.use_raytracing = True
    try:
        ee.ray_tracing_method = "SCREEN"
    except Exception:
        pass
    ee.use_fast_gi = True
    ee.fast_gi_distance = 0.25
    ee.use_shadows = True
    ee.shadow_ray_count = 2
    ee.shadow_step_count = 8
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    ee.motion_blur_steps = 1
    sc.render.film_transparent = False
    sc.render.filter_size = 1.2
    w = bpy.data.worlds.new("w"); sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    bgn = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    bgn.inputs["Color"].default_value = (0.92, 0.90, 0.87, 1)
    bgn.inputs["Strength"].default_value = LOOK["world"]
    out = w.node_tree.nodes.get("World Output") or w.node_tree.nodes.new("ShaderNodeOutputWorld")
    w.node_tree.links.new(bgn.outputs[0], out.inputs[0])
    return sc


def material(name, color=None, image=None, rough=0.5, spec=0.5):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = spec
    if image:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = image; t.interpolation = "Linear"; t.extension = "EXTEND"
        nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    elif color:
        p.inputs["Base Color"].default_value = (*color, 1)
    o = nt.nodes.get("Material Output") or nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(p.outputs[0], o.inputs["Surface"])
    return m


_paper = None
def paper():
    global _paper
    if _paper is None:
        _paper = material("paper", LOOK["paper"], rough=0.6, spec=0.3)
    return _paper


def tex_image(cid, half=False):
    path = f"{W}/tex/{WRAPS}{'-half' if half else ''}/{cid}.png"
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = "sRGB"
    return im


def make_cup(name, cid, half=False, NS=384, NZ=24):
    """Cup at the origin, base on z=0, art u=0 facing -Y. Returns the object."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    r = lambda z: RB + (RT - RB) * z / H

    def grid(rad, z0, z1, flip, mat, nz):
        rows = []
        for i in range(nz + 1):
            z = z0 + (z1 - z0) * i / nz
            row = []
            for j in range(NS + 1):
                ph = -math.pi + 2 * math.pi * j / NS
                rr = rad(z)
                row.append((bm.verts.new((rr * math.sin(ph) * MM, -rr * math.cos(ph) * MM, z * MM)),
                            j / NS, z / H))
            rows.append(row)
        for i in range(nz):
            for j in range(NS):
                q = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]
                if flip:
                    q = q[::-1]
                f = bm.faces.new([v for v, _, _ in q]); f.material_index = mat; f.smooth = True
                for loop, (_, u, v) in zip(f.loops, q):
                    loop[uvl].uv = (u, v)

    grid(r, 0.0, H_TOP, False, 0, NZ)                                     # printed wall
    grid(lambda z: r(z) - 0.45, 7.0, H_TOP, True, 1, 8)                   # inside wall
    # inside bottom + outside bottom
    for zb, up in ((7.0, True), (0.3, False)):
        rr = r(zb) - (0.45 if up else 0)
        vs = [bm.verts.new((rr * math.sin(-math.pi + 2 * math.pi * j / 96) * MM,
                            -rr * math.cos(-math.pi + 2 * math.pi * j / 96) * MM, zb * MM)) for j in range(96)]
        f = bm.faces.new(vs if up else vs[::-1]); f.material_index = 1
    # rolled rim (torus)
    NT = 20
    ring = []
    for j in range(NS):
        ph = 2 * math.pi * j / NS
        col = []
        for k in range(NT):
            a = 2 * math.pi * k / NT
            rr = RIM_R + RIM_TUBE * math.cos(a)
            z = RIM_Z + RIM_TUBE * math.sin(a)
            col.append(bm.verts.new((rr * math.sin(ph) * MM, -rr * math.cos(ph) * MM, z * MM)))
        ring.append(col)
    for j in range(NS):
        for k in range(NT):
            a, b = ring[j][k], ring[(j + 1) % NS][k]
            c, d = ring[(j + 1) % NS][(k + 1) % NT], ring[j][(k + 1) % NT]
            f = bm.faces.new([a, d, c, b]); f.material_index = 1; f.smooth = True
    bm.normal_update()
    bm.to_mesh(mesh); bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    mesh.materials.append(material(f"print-{cid}", image=tex_image(cid, half),
                                   rough=LOOK["print_rough"], spec=LOOK["print_spec"]))
    mesh.materials.append(paper())
    return ob


def cyclorama(wall_y=0.75, radius=0.55, width=8.0, near=-6.0, top=4.0, base_z=0.0):
    """Floor that curves up into a wall: one seamless surface."""
    prof = [(near, base_z)]
    y0 = wall_y - radius
    prof.append((y0, base_z))
    for i in range(1, 24):
        a = (math.pi / 2) * i / 24
        prof.append((y0 + radius * math.sin(a), base_z + radius * (1 - math.cos(a))))
    prof.append((wall_y, base_z + radius)); prof.append((wall_y, top))
    mesh = bpy.data.meshes.new("cyc")
    verts, faces = [], []
    for y, z in prof:
        verts += [(-width / 2, y, z), (width / 2, y, z)]
    for i in range(len(prof) - 1):
        a = 2 * i
        faces.append((a, a + 1, a + 3, a + 2))
    mesh.from_pydata(verts, [], faces)
    for p in mesh.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("cyc", mesh)
    bpy.context.scene.collection.objects.link(ob)
    m = material("bg", LOOK["bg"], rough=0.95, spec=0.1)
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    tc = N("ShaderNodeTexCoord"); sep = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Window"], sep.inputs[0])
    def op(kind, a, b=None, val=None):
        n = N("ShaderNodeMath"); n.operation = kind
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                L(x, n.inputs[i])
        return n.outputs[0]
    gy = LOOK["grad"]
    xx = op("MULTIPLY", op("SUBTRACT", sep.outputs["X"], 0.5), 2.0)
    f = op("ADD", op("MULTIPLY", sep.outputs["Y"], gy[1]), gy[0])           # vertical: darker low
    f = op("SUBTRACT", f, op("MULTIPLY", op("MULTIPLY", xx, xx), gy[2]))      # sides darker
    rgb = N("ShaderNodeRGB"); rgb.outputs[0].default_value = (*LOOK["bg"], 1)
    mul = N("ShaderNodeVectorMath"); mul.operation = "SCALE"
    L(rgb.outputs[0], mul.inputs[0]); L(f, mul.inputs["Scale"])
    L(mul.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    mesh.materials.append(m)
    return ob


def area(name, x, y, z, watts, size, target=(0, 0, 0.045), shape="DISK", size_y=None):
    l = bpy.data.lights.new(name, "AREA")
    l.shape = shape; l.size = size
    if size_y:
        l.size_y = size_y
    l.energy = watts
    l.color = (1, 1, 1)
    try:
        l.use_shadow_jitter = True
    except Exception:
        pass
    ob = bpy.data.objects.new(name, l)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (x, y, z)
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def lights(scale=1.0, target=(0, 0, 0.045)):
    for nm in ("key", "fill", "rim", "top"):
        x, y, z, w, s = LOOK[nm]
        area(nm, x * scale, y * scale, z * scale, w * scale * scale, s * scale, target=target,
             shape="RECTANGLE" if nm == "rim" else "DISK", size_y=(s * scale * 3) if nm == "rim" else None)


# ----------------------------------------------------------------------------------------------- camera
SENSOR = 36.0
LENS = 260.0
ELEV = math.radians(8.5)
S_A = 10.6                                     # px per mm at the cup axis in the A-frame
D_A = 1920 * LENS / (SENSOR * S_A)             # mm


def make_camera():
    cd = bpy.data.cameras.new("cam")
    cd.lens, cd.sensor_width, cd.sensor_fit = LENS, SENSOR, "AUTO"
    cd.clip_start, cd.clip_end = 0.05, 50
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def place_camera(cam, scale, zt, ys, elev=ELEV, lens=LENS, target_xy=(0.0, 0.0), dist=None):
    d = (dist if dist is not None else D_A / scale) * MM
    t = Vector((target_xy[0], target_xy[1], zt * MM))
    cam.location = t + Vector((0, -math.cos(elev) * d, math.sin(elev) * d))
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.shift_y = (ys - 960) / 1920


# ----------------------------------------------------------------------------------------------- keys
def key_all(ob_paths, f_range, fn):
    """fn(f) -> list of (ob, path, value) ; keyed at every frame with linear interpolation."""
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    for f in f_range:
        for ob, path, val in fn(f):
            setattr_path(ob, path, val)
            ob.keyframe_insert(data_path=path, frame=f)


def setattr_path(ob, path, val):
    if path == "location":
        ob.location = val
    elif path == "rotation_euler":
        ob.rotation_euler = val
    elif path == "data.shift_y":
        ob.data.shift_y = val
    elif path == "data.lens":
        ob.data.lens = val


def key_camera(cam, f_range, fn):
    """fn(f) places the camera; keys location/rotation/shift/lens."""
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    for f in f_range:
        fn(f)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("shift_y", frame=f)
        cam.data.keyframe_insert("lens", frame=f)


def key_range():
    return range(F0 - 1, F1 + 2)


def clampf(f):
    return min(max(f, F0), F1)


def extrap(fn, f):
    """Value of fn at f; outside the shot, linear extrapolation from the shot edge (for motion blur)."""
    if F0 <= f <= F1:
        return fn(f)
    e = F0 if f < F0 else F1
    n = e + (1 if f < F0 else -1)
    a, b = fn(e), fn(n)
    if isinstance(a, dict):
        return {k: a[k] + (a[k] - b[k]) for k in a}
    return a + (a - b)


# ----------------------------------------------------------------------------------------------- shots
def build_hero():
    sc = reset()
    cid = tl.HERO[SHOT]
    cup = make_cup("cup", cid)
    cyclorama()
    lights()
    cam = make_camera()
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    for f in key_range():
        y = extrap(tl.yaw, f)
        cup.rotation_euler = (0, 0, -math.radians(y))
        cup.keyframe_insert("rotation_euler", frame=f)
    def place(f):
        c = extrap(tl.hero_cam, f)
        place_camera(cam, c["scale"], c["zt"], c["ys"], elev=math.radians(c["elev"]), target_xy=(0.0, c["ty"] * MM))
    key_camera(cam, key_range(), place)
    return sc, cam, [cup]


# The stand
RISE, DEPTH, COL = 78.0, 110.0, 118.0          # mm (fitted: standfit.py)
STEP0 = 40.0                                   # height of the front step's top above the floor (mm)
TRAVEL = [0, 420, 450, 480, 520, 560]           # mm of sideways travel per row
STAND_CAM = dict(lens=53.5, elev=7.0, dist=1350.0, zt=40.0 + 2.5 * 78.0 + 44.0, ty=2.5 * 110.0, ys=1063.0)
DRIFT = 0.03


def row_y(k):
    return k * DEPTH                            # mm, tread centre of row k (front = 0)


def row_z(k):
    return STEP0 + k * RISE


def stand_cam_params(f):
    s = tl.stand_drift(f)
    c = dict(STAND_CAM)
    c["dist"] = STAND_CAM["dist"] * (1 + DRIFT * s)
    c["zt"] = STAND_CAM["zt"] + 8.0 * s
    return c


def place_stand_cam(cam, f):
    c = stand_cam_params(f)
    place_camera(cam, 1.0, c["zt"], c["ys"], elev=math.radians(c["elev"]), lens=c["lens"],
                 target_xy=(0.0, c["ty"] * MM), dist=c["dist"])


def build_stand():
    sc = reset()
    cyclorama(wall_y=1.25, radius=0.6)
    # stepped stand: one box per step from its front edge to the back
    mat = material("stand", (0.70, 0.655, 0.595), rough=0.9, spec=0.1)
    back = row_y(5) + DEPTH / 2 + 60
    for k in range(6):
        y0 = row_y(k) - DEPTH / 2
        bpy.ops.mesh.primitive_cube_add(size=1)
        b = bpy.context.active_object
        b.name = f"step{k}"
        b.scale = (2.6, (back - y0) * MM, row_z(k) * MM)
        b.location = (0, (y0 + back) / 2 * MM, row_z(k) / 2 * MM)
        b.data.materials.append(mat)
        bev = b.modifiers.new("bev", "BEVEL"); bev.width = 0.0025; bev.segments = 3
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    lights(scale=2.2, target=(0, 0.25, 0.2))
    cam = make_camera()
    key_camera(cam, key_range(), lambda f: place_stand_cam(cam, f))
    # final camera position for the facing correction
    place_stand_cam(cam, F1)
    camx, camy = cam.location.x, cam.location.y
    cups = []
    for k, row in enumerate(tl.STAND):
        for c, cid in enumerate(row):
            ob = make_cup(f"cup-{k}-{c}", cid, half=True, NS=192, NZ=12)
            x, y = (c - 1) * COL * MM, row_y(k) * MM
            th = math.atan2(camx - x, -(camy - y))
            ob.rotation_euler = (0, 0, th - math.radians(tl.ART))
            ob["home"] = (x, y, row_z(k) * MM)
            ob["row"] = k
            cups.append(ob)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    for f in key_range():
        ff = clampf(f)
        for ob in cups:
            k = ob["row"]
            hx, hy, hz = ob["home"]
            off = tl.row_offset(k, ff) * TRAVEL[k] * MM
            ob.location = (hx + off, hy, hz)
            ob.keyframe_insert("location", frame=f)
    return sc, cam, cups


# ----------------------------------------------------------------------------------------------- probe
def project(sc, cam, co):
    v = world_to_camera_view(sc, cam, Vector(co))
    return (round(v.x * 1080, 1), round((1 - v.y) * 1920, 1))


def probe_hero(sc, cam, cup, f):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    M = cup.matrix_world
    def surf(u, z):                         # point on the wall at flat u (mm), height z (mm)
        ph = u / R_MID
        rr = RB + (RT - RB) * z / H
        return M @ Vector((rr * math.sin(ph) * MM, -rr * math.cos(ph) * MM, z * MM))
    pts = {}
    # silhouette: rim far top, rim near bottom, base front, rim left/right (world, cup axis frame)
    pts["rim_top"] = project(sc, cam, (0, RIM_R * MM + RIM_TUBE * MM, (RIM_Z + RIM_TUBE) * MM))
    pts["rim_left"] = project(sc, cam, (-(RIM_R + RIM_TUBE) * MM, 0, H * MM))
    pts["rim_right"] = project(sc, cam, ((RIM_R + RIM_TUBE) * MM, 0, H * MM))
    pts["base_front"] = project(sc, cam, (0, -RB * MM, 0))
    out = dict(frame=f, pts=pts)
    if SHOT == 1:
        # QR modules (per set) and corner box 5 modules out
        qz0, qz1 = (19.0, 37.0) if WRAPS == "colour" else (19.67, 37.67)
        qc = (qz0 + qz1) / 2
        out["qr"] = {n: project(sc, cam, surf(76 + du, qc + dz)) for n, (du, dz) in
                     dict(tl=(-9, 9), tr=(9, 9), bl=(-9, -9), br=(9, -9), c=(0, 0)).items()}
        m = 9 + 3.6
        out["box"] = {n: project(sc, cam, surf(76 + du, qc + dz)) for n, (du, dz) in
                      dict(tl=(-m, m), tr=(m, m), bl=(-m, -m), br=(m, -m)).items()}
        out["date"] = {n: project(sc, cam, surf(76 + du, dz)) for n, (du, dz) in
                       dict(tl=(-10, 11.6), br=(10, 9.5)).items()}
    return out


def probe_stand(sc, cam, cups, f):
    sc.frame_set(f)
    res = []
    for ob in cups:
        M = ob.matrix_world
        def P(u, z):
            ph = u / R_MID + math.radians(tl.ART)
            rr = RB + (RT - RB) * z / H
            return project(sc, cam, M @ Vector((rr * math.sin(ph) * MM, -rr * math.cos(ph) * MM, z * MM)))
        # arch of the picture: u -31.5 +- 22, z 15..73
        res.append(dict(name=ob.name, row=ob["row"],
                        arch_bl=P(-31.5 - 22, 15), arch_br=P(-31.5 + 22, 15), arch_top=P(-31.5, 73),
                        rim_l=project(sc, cam, ob.location + Vector((-(RIM_R + RIM_TUBE) * MM, 0, H * MM))),
                        rim_r=project(sc, cam, ob.location + Vector(((RIM_R + RIM_TUBE) * MM, 0, H * MM))),
                        rim_top=project(sc, cam, ob.location + Vector((0, (RIM_R + RIM_TUBE) * MM, (RIM_Z + RIM_TUBE) * MM))),
                        base=project(sc, cam, ob.location + Vector((0, -RB * MM, 0)))))
    return res


# ----------------------------------------------------------------------------------------------- main
if __name__ == "__main__":
    t0 = time.time()
    if SHOT in (1, 2, 3):
        sc, cam, cups = build_hero()
    else:
        sc, cam, cups = build_stand()
    os.makedirs(OUT, exist_ok=True)
    if PROBE:
        data = {}
        for f in FRAMES:
            data[f] = probe_hero(sc, cam, cups[0], f) if SHOT < 4 else probe_stand(sc, cam, cups, f)
        p = f"{OUT}/probe-shot{SHOT}.json"
        json.dump(data, open(p, "w"), indent=1)
        print("PROBE", p)
    else:
        print(f"BUILD {time.time() - t0:.1f}s")
        times = []
        for f in FRAMES:
            t = time.time()
            sc.frame_set(f)
            sc.render.filepath = f"{OUT}/f{f:04d}.png"
            bpy.ops.render.render(write_still=True)
            times.append(time.time() - t)
            print(f"FRAME {f} {times[-1]:.2f}s", flush=True)
        if times:
            print(f"DONE {len(times)} frames, mean {sum(times) / len(times):.2f}s (first {times[0]:.2f}s)")
