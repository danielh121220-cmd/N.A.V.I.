import bpy
import json
import math
import os
from mathutils import Matrix, Vector

ROOT = r"C:\Users\hered\OneDrive\Escritorio\NAVI\hardware\cad\v15_delta_mecanica"
STL = os.path.join(ROOT, "stl")
V5 = os.path.join(os.path.dirname(ROOT), "v5_delta_pro_plus")
SCREEN_STATES = ["ojos", "parpadeo", "izq", "der", "leyendo", "feliz"]
ANIM = os.path.join(ROOT, "render", "anim")
UI = os.path.join(ROOT, "render", "ui")
OUT = os.path.join(ROOT, "render", "escenas_blender")
SCENES = ["s01_intro", "s02_giro", "s02b_pantalla", "s03_toque", "s04_obturador", "s05_inclinacion", "s05b_encaje", "s06_tapa", "s07_explosion", "s09_final"]

R = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
G = R @ Matrix.Scale(0.001, 4)


def srgb(c):
    return tuple(((v / 255.0 + 0.055) / 1.055) ** 2.4 if v / 255.0 > 0.04045 else v / 255.0 / 12.92 for v in c)


BLUE = srgb((26, 88, 214)) + (1,)
ORANGE = srgb((250, 106, 40)) + (1,)
GRAPH = srgb((38, 42, 50)) + (1,)
RUBBER = srgb((30, 32, 36)) + (1,)
WHITE = srgb((236, 238, 240)) + (1,)


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)
    for im in list(bpy.data.images):
        bpy.data.images.remove(im)


def principled(name, color, rough=0.4, metal=0.0, coat=0.0, trans=0.0, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.15
    b.inputs["Transmission Weight"].default_value = trans
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (2.0, 2.0, 2.0)
        b.inputs["Subsurface Scale"].default_value = 0.004
    b.inputs["Emission Strength"].default_value = 0.0
    return m


def screen_mat():
    m = bpy.data.materials.new("pantalla_tft")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[0], inv.inputs[1])
    nt.links.new(inv.outputs[0], comb.inputs[0])
    nt.links.new(sep.outputs[1], comb.inputs[1])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(UI, "pantalla_timeline.mp4"))
    t.image.source = "MOVIE"
    t.extension = "CLIP"
    t.image_user.frame_start = 1
    t.image_user.frame_offset = 0
    t.image_user.frame_duration = t.image.frame_duration
    t.image_user.use_auto_refresh = True
    t.image_user.use_cyclic = False
    nt.links.new(comb.outputs[0], t.inputs[0])
    prev = t.outputs[0]
    nt.links.new(prev, em.inputs[0])
    em.inputs[1].default_value = 1.15
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def material_for(n):
    if n in ("cuerpo_delta_frontal", "llavero_delta"):
        return principled(n, BLUE, 0.32, coat=0.35)
    if n == "llavero_bloom":
        return principled(n, srgb((235, 96, 40)) + (1,), 0.38, coat=0.2)
    if n == "llavero_kuro":
        return principled(n, srgb((22, 22, 26)) + (1,), 0.4, coat=0.2)
    if n == "llavero_bean":
        return principled(n, srgb((120, 78, 52)) + (1,), 0.45)
    if n == "llavero_nimbo":
        return principled(n, srgb((236, 238, 244)) + (1,), 0.4)
    if n == "llavero_pebble":
        return principled(n, srgb((150, 196, 150)) + (1,), 0.42)
    if n == "arbol_de_mascotas_bayoneta":
        return principled(n, srgb((120, 124, 132)) + (1,), 0.3, metal=0.6)
    if n == "mod_tft":
        return principled(n, srgb((16, 18, 22)) + (1,), 0.15, coat=0.6)
    if n in ("linea_naranja", "aro_de_color", "obturador_camara", "perilla_izquierda", "perilla_derecha"):
        return principled(n, ORANGE, 0.35, coat=0.2)
    if n == "banda_tpu":
        return principled(n, RUBBER, 0.8)
    if n == "tapa_trasera_bisagra_panal":
        return principled(n, GRAPH, 0.45, coat=0.15)
    if n == "difusor_bayoneta":
        return principled(n, (0.92, 0.95, 1.0, 1), 0.45, trans=0.0, sss=0.6)
    if n.startswith("guia_luz"):
        return principled(n, (0.95, 0.97, 0.95, 1), 0.2, trans=0.0, sss=0.8)
    if n in ("marco_oled", "marco_tft"):
        return principled(n, (0.82, 0.83, 0.85, 1), 0.22, metal=1.0)
    if n in ("base_horquilla", "base_cuna_inclinable", "base_cuna_encajable", "bandeja_esp32"):
        return principled(n, WHITE, 0.42, coat=0.1)
    if n == "placa_de_aula":
        return principled(n, GRAPH, 0.5)
    if n == "llavero_delta_ojos":
        return principled(n, WHITE, 0.4)
    if n in ("mod_oled_pantalla", "mod_tft_pantalla"):
        return screen_mat()
    if n == "mod_pn532":
        return principled(n, srgb((190, 20, 25)) + (1,), 0.45)
    if n in ("mod_oled",):
        return principled(n, srgb((20, 60, 150)) + (1,), 0.45)
    if n == "mod_vl53l0x":
        return principled(n, srgb((110, 40, 150)) + (1,), 0.45)
    if n == "mod_anillo_leds":
        return principled(n, (0.9, 0.9, 0.85, 1), 0.3)
    if n == "mod_usbc":
        return principled(n, (0.8, 0.8, 0.82, 1), 0.25, metal=1.0)
    return principled(n, (0.03, 0.03, 0.035, 1), 0.45, metal=0.2)


def import_part(n):
    src = os.path.join(V5, n + ".stl") if (n.startswith("llavero_") or n.startswith("arbol_")) else os.path.join(STL, n + ".stl")
    bpy.ops.wm.stl_import(filepath=src)
    o = bpy.context.selected_objects[0]
    o.name = n
    o.data.name = n
    for p in o.data.polygons:
        p.use_smooth = True
    try:
        o.data.set_sharp_from_angle(angle=math.radians(32))
    except Exception:
        mod = o.modifiers.new("suave", "SMOOTH_BY_ANGLE") if hasattr(bpy.types, "SmoothByAngleModifier") else None
    o.data.materials.clear()
    o.data.materials.append(material_for(n))
    o.rotation_mode = "QUATERNION"
    return o


def backdrop():
    verts, faces = [], []
    prof = []
    yb, zb, rad = -0.052, 0.40, 0.45
    for k in range(40):
        prof.append((yb, -2.5 + k * (zb + 2.5) / 39))
    for k in range(1, 48):
        a = math.radians(90 * k / 47)
        prof.append((yb + rad - rad * math.cos(a), zb + rad * math.sin(a)))
    prof.append((yb + rad + 2.5, zb + rad))
    for xs in (-3.0, 3.0):
        for (py, pz) in prof:
            verts.append(Vector((xs, pz, py)))
    n = len(prof)
    for k in range(n - 1):
        faces.append((k, k + 1, n + k + 1, n + k))
    me = bpy.data.meshes.new("fondo")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new("fondo", me)
    bpy.context.scene.collection.objects.link(o)
    m = principled("fondo", srgb((246, 247, 250)) + (1,), 0.95)
    me.materials.append(m)
    return o


def area(name, loc, target, size, power, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, "AREA")
    d.shape = "RECTANGLE"
    d.size, d.size_y = size
    d.energy = power
    d.color = color
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    direc = Vector(target) - Vector(loc)
    o.rotation_euler = direc.to_track_quat("-Z", "Y").to_euler()
    return o


def look_matrix(pos, foc, up):
    f = (foc - pos).normalized()
    r = f.cross(up).normalized()
    u = r.cross(f)
    m = Matrix((
        (r.x, u.x, -f.x, pos.x),
        (r.y, u.y, -f.y, pos.y),
        (r.z, u.z, -f.z, pos.z),
        (0, 0, 0, 1)))
    return m


def cadp(p):
    v = G @ Vector((p[0], p[1], p[2], 1.0))
    return Vector((v.x, v.y, v.z))


def cadv(p):
    v = R.to_3x3() @ Vector(p)
    return v


def setup_world():
    w = bpy.data.worlds.new("estudio") if not bpy.context.scene.world else bpy.context.scene.world
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (1, 1, 1, 1)
    bg.inputs[1].default_value = 0.12


def build():
    clear()
    sc = bpy.context.scene
    names = set()
    data = {}
    for s in SCENES:
        with open(os.path.join(ANIM, s + ".json")) as f:
            data[s] = json.load(f)
        names |= set(data[s]["names"])
    objs = {n: import_part(n) for n in sorted(names)}
    backdrop()
    setup_world()
    area("clave", (-0.55, -0.75, 0.55), (0, 0, 0.07), (0.9, 0.6), 22, (1.0, 0.97, 0.93))
    area("relleno", (0.75, -0.55, 0.25), (0, 0, 0.07), (0.8, 0.8), 4, (0.92, 0.95, 1.0))
    area("contra", (0.15, 0.8, 0.6), (0, 0, 0.09), (0.6, 0.3), 30, (1.0, 1.0, 1.0))
    area("cenital", (0.0, -0.1, 1.0), (0, 0, 0.05), (0.7, 0.7), 3)
    camd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", camd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    camd.sensor_fit = "VERTICAL"
    camd.clip_start = 0.01
    camd.clip_end = 20
    start = 1
    ranges = {}
    for s in SCENES:
        fr = data[s]["frames"]
        ranges[s] = (start, start + len(fr) - 1)
        for i, f in enumerate(fr):
            fn = start + i
            for n in objs:
                o = objs[n]
                if n not in f["m"]:
                    vis = False
                    mm = None
                else:
                    vis = f["vis"].get(n, True)
                    mm = f["m"][n]
                M = Matrix([mm[0:4], mm[4:8], mm[8:12], mm[12:16]]) if mm else Matrix.Identity(4)
                o.matrix_world = G @ M
                o.keyframe_insert("location", frame=fn)
                o.keyframe_insert("rotation_quaternion", frame=fn)
                o.keyframe_insert("scale", frame=fn)
                o.hide_render = not vis
                o.keyframe_insert("hide_render", frame=fn)
                o.hide_viewport = not vis
                o.keyframe_insert("hide_viewport", frame=fn)
                mat = o.data.materials[0]
                if n in ("guia_luz_roja", "guia_luz_amarilla", "guia_luz_verde"):
                    rgb = f["em"].get(n, [0, 0, 0])
                    mx = max(rgb) if rgb else 0.0
                    b = mat.node_tree.nodes["Principled BSDF"]
                    col = [c / mx for c in rgb] if mx > 1e-4 else [1, 1, 1]
                    b.inputs["Emission Color"].default_value = (col[0], col[1], col[2], 1)
                    b.inputs["Emission Strength"].default_value = mx * (6.0 if n == "difusor_bayoneta" else 12.0)
                    b.inputs["Emission Color"].keyframe_insert("default_value", frame=fn)
                    b.inputs["Emission Strength"].keyframe_insert("default_value", frame=fn)
            pos, foc, up, fov = f["cam"]
            cam.matrix_world = look_matrix(cadp(pos), cadp(foc), cadv(up))
            cam.keyframe_insert("location", frame=fn)
            cam.keyframe_insert("rotation_euler", frame=fn)
            camd.angle_y = math.radians(fov)
            camd.keyframe_insert("lens", frame=fn)
        start += len(fr)
    for o in list(objs.values()) + [cam]:
        ad = o.animation_data
        if ad and ad.action:
            for fc in getattr(ad.action, "fcurves", []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    sc.frame_start = 1
    sc.frame_end = start - 1
    sc.render.resolution_x = 1920
    sc.render.resolution_y = 1080
    sc.render.fps = 30
    sc["rangos"] = json.dumps(ranges)
    return ranges


def render_settings(engine="CYCLES", samples=48):
    sc = bpy.context.scene
    sc.render.engine = engine
    if engine == "CYCLES":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        sc.cycles.device = "GPU"
        sc.cycles.samples = samples
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.adaptive_threshold = 0.03
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = "OPTIX"
        sc.cycles.max_bounces = 6
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.35
    sc.render.film_transparent = False


if __name__ == "__main__":
    build()
    render_settings()


def render_scenes(samples=40):
    sc = bpy.context.scene
    render_settings("CYCLES", samples)
    rng = json.loads(sc["rangos"])
    os.makedirs(OUT, exist_ok=True)
    if hasattr(sc.render.image_settings, "media_type"):
        sc.render.image_settings.media_type = "VIDEO"
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"
    sc.render.ffmpeg.codec = "H264"
    sc.render.ffmpeg.constant_rate_factor = "HIGH"
    sc.render.ffmpeg.ffmpeg_preset = "GOOD"
    for s in SCENES:
        a, b = rng[s]
        dst = os.path.join(OUT, s + ".mp4")
        if os.path.exists(dst):
            continue
        sc.frame_start, sc.frame_end = a, b
        tmp = os.path.join(OUT, s + "_tmp_")
        sc.render.filepath = tmp
        bpy.ops.render.render(animation=True)
        for f in os.listdir(OUT):
            if f.startswith(s + "_tmp_") and f.endswith(".mp4"):
                os.replace(os.path.join(OUT, f), dst)
        print("listo", s, flush=True)
