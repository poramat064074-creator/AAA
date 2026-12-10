"""NIGHTFALL: reduce Freya.blend for mobile, add procedural Idle/Walk/Run, export GLB.
Run:  blender -b Freya.blend --python tools/process_freya.py -- <out.glb>
"""
import bpy, bmesh, math, sys
from mathutils import Matrix, Euler, Quaternion, Vector

OUT = sys.argv[sys.argv.index("--") + 1]
KEEP_MESHES = ["Body","Eyebrows","Eyelashes","Eyes","Hair","Mouth","Skirt","Stockings","Top","Under"]
TARGET_TRIS = {"Body":10000,"Hair":6000,"Top":4000,"Skirt":1500,"Stockings":2500,"Under":800,
               "Eyes":900,"Mouth":700,"Eyebrows":300,"Eyelashes":400}
TEX_SIZE = {"Body":1024,"Hair":512,"Top":1024,"Skirt":512,"Stockings":512,"Under":256,
            "Eyes":256,"Mouth":256,"Eyebrows":256,"Eyelashes":256}

# ---------- 1. cleanup ----------
for o in list(bpy.data.objects):
    if o.name in KEEP_MESHES or o.name == "Unity_Rig":
        continue
    bpy.data.objects.remove(o, do_unlink=True)
rig = bpy.data.objects["Unity_Rig"]
for c in rig.pose.bones:
    for con in list(c.constraints):
        c.constraints.remove(con)
def _unexclude(lc):
    lc.exclude = False; lc.hide_viewport = False
    for c in lc.children: _unexclude(c)
_unexclude(bpy.context.view_layer.layer_collection)
for o in bpy.data.objects:
    if o.name not in bpy.context.scene.objects:
        bpy.context.scene.collection.objects.link(o)
for o in bpy.data.objects:
    o.hide_set(False); o.hide_viewport = False
    if o.type == 'MESH':
        for m in list(o.modifiers):
            if m.type == 'SUBSURF':
                o.modifiers.remove(m)

# ---------- 2. remove glass cornea faces ----------
eyes = bpy.data.objects["Eyes"]
gi = [i for i,s in enumerate(eyes.material_slots) if s.material and s.material.name == "Glass"]
if gi:
    bm = bmesh.new(); bm.from_mesh(eyes.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in gi], context='FACES')
    bm.to_mesh(eyes.data); bm.free()
    for i in reversed(gi):
        eyes.active_material_index = i
        bpy.context.view_layer.objects.active = eyes
        eyes.data.materials.pop(index=i)

# ---------- 3. decimate ----------
def tris(o):
    o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
report = {}
for name in KEEP_MESHES:
    o = bpy.data.objects[name]
    bpy.context.view_layer.objects.active = o
    before = tris(o)
    ratio = min(1.0, TARGET_TRIS[name] / max(before,1))
    if ratio < 0.98:
        md = o.modifiers.new("Dec", 'DECIMATE'); md.decimate_type='COLLAPSE'; md.ratio = ratio
        bpy.ops.object.modifier_move_to_index(modifier="Dec", index=0)
        bpy.ops.object.modifier_apply(modifier="Dec")
    report[name] = (before, tris(o))
print("DECIMATE", report, "TOTAL", sum(v[1] for v in report.values()))

# ---------- 4. textures: downscale + rebuild simple materials ----------
def img(n):
    return bpy.data.images.get(n)
def shrink(im, size):
    if im and (im.size[0] > size or im.size[1] > size):
        im.scale(size, size)
    return im
import os
os.makedirs("/tmp/nf_tex", exist_ok=True)
def repack(im, fmt, tag):
    """Write the scaled pixel buffer to disk and reload it (exporter then embeds the small file)."""
    if not im: return None
    rs = bpy.context.scene.render.image_settings
    rs.file_format = fmt
    rs.color_mode = 'RGBA' if fmt == 'PNG' else 'RGB'
    rs.color_depth = '8'
    rs.quality = 85
    path = f"/tmp/nf_tex/{tag}.{'png' if fmt=='PNG' else 'jpg'}"
    im.save_render(path, scene=bpy.context.scene)
    new = bpy.data.images.load(path)
    new.name = tag
    return new
def merge_alpha(base, alpha):
    if not base or not alpha: return
    w,h = base.size
    if alpha.size[0]!=w: alpha.scale(w,h)
    try:
        import numpy as np
        b = np.empty(w*h*4, dtype=np.float32); a = np.empty(w*h*4, dtype=np.float32)
        base.pixels.foreach_get(b); alpha.pixels.foreach_get(a)
        b[3::4] = a[0::4]
        base.pixels.foreach_set(b)
    except ImportError:
        b = list(base.pixels); a = list(alpha.pixels)
        b[3::4] = a[0::4]; base.pixels[:] = b
    base.update()

SPEC = {  # material : (obj, base, normal, rough, alpha_img, mode)
 "Body":      ("Body","Body_09F39A_BaseColor.png","Body_09F39A_Normal.png","Body_09F39A_Roughness.png",None,"OPAQUE"),
 "Eyebrows":  ("Eyebrows","Eyebrows_BaseColor+Alpha.png.001","Eyebrows_Normal.png",None,None,"CLIP"),
 "Eyelashes": ("Eyelashes","Eyelashes _BaseColor+Alpha.png","Eyelashes_Normal.png",None,None,"CLIP"),
 "Eyes":      ("Eyes","Eyes_AE6E9B_BaseColor.png","Eyes_AE6E9B_Normal.png","Eyes_AE6E9B_Roughness.png",None,"OPAQUE"),
 "Hair":      ("Hair","Hair_09F39A_BaseColor.png","Hair_09F39A_Normal.png",None,"Hair-Alpha.png","CLIP"),
 "Cap":       ("Hair","Cap_09F39A_BaseColor.png","Cap_09F39A_Normal.png",None,"Cap-Alpha.png","CLIP"),
 "Mouth":     ("Mouth","Mouth_D39F27_BaseColor.png","Mouth_D39F27_Normal.png","Mouth_D39F27_Roughness.png",None,"OPAQUE"),
 "skirt":     ("Skirt","Skirt_EBC837_BaseColor.png","Skirt_EBC837_Normal.png","Skirt_EBC837_Roughness.png",None,"OPAQUE"),
 "Stockings": ("Stockings","Stockings_7A61E1_BaseColor.png","Stockings_7A61E1_Normal.png","Stockings_7A61E1_Roughness.png","Stockings_7A61E1_Alpha.png","BLEND"),
 "Top":       ("Top","Top_A4FFDC_BaseColor.png","Top_A4FFDC_Normal.png","Top_A4FFDC_Roughness.png",None,"OPAQUE"),
 "Under":     ("Under","Under_02552D_BaseColor.png","Under_02552D_Normal.png","Under_02552D_Roughness.png",None,"OPAQUE"),
}
for mname,(oname,b,n,r,a,mode) in SPEC.items():
    mat = bpy.data.materials.get(mname)
    if not mat: print("MISSING MATERIAL", mname); continue
    size = TEX_SIZE[oname]
    ib, inn, ir, ia = img(b), img(n), img(r) if r else None, img(a) if a else None
    for im in (ib, inn, ir, ia): shrink(im, size)
    if ia: merge_alpha(ib, ia)
    has_alpha = (mode != "OPAQUE") or (ia is not None)
    ib  = repack(ib,  'PNG' if has_alpha else 'JPEG', f"{mname}_base")
    inn = repack(inn, 'PNG',  f"{mname}_normal")
    ir  = repack(ir,  'JPEG', f"{mname}_rough")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.7
    if ib:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = ib; ib.colorspace_settings.name = 'sRGB'
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
        if mode != "OPAQUE":
            nt.links.new(t.outputs["Alpha"], bsdf.inputs["Alpha"])
    if inn:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = inn; inn.colorspace_settings.name = 'Non-Color'
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.0
        nt.links.new(t.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if ir:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = ir; ir.colorspace_settings.name = 'Non-Color'
        nt.links.new(t.outputs["Color"], bsdf.inputs["Roughness"])
    mat.blend_method = {"OPAQUE":"OPAQUE","CLIP":"CLIP","BLEND":"BLEND"}[mode]
    if mode == "CLIP": mat.alpha_threshold = 0.5
    mat.use_backface_culling = (mode == "OPAQUE")
# drop every image no material uses anymore
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)

# ---------- 5. procedural animation ----------
pb = rig.pose.bones
bones = rig.data.bones
def rest3(name): return bones[name].matrix_local.to_3x3().normalized()
def RX(a): return Matrix.Rotation(a,3,'X')
def RY(a): return Matrix.Rotation(a,3,'Y')
def RZ(a): return Matrix.Rotation(a,3,'Z')

def setrot(name, Rw):
    """Rw: rotation in ARMATURE axes (applied on top of parent's motion)."""
    if name not in pb: return
    M = rest3(name)
    q = (M.inverted() @ Rw @ M).to_quaternion()
    p = pb[name]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = q
def setloc(name, v):
    M = rest3(name)
    pb[name].location = M.inverted() @ Vector(v)
def keyall(frame):
    for p in pb:
        if p.rotation_mode != 'QUATERNION': continue
        p.keyframe_insert("rotation_quaternion", frame=frame)
        if any(abs(x) > 1e-7 for x in p.location): p.keyframe_insert("location", frame=frame)

def reset_pose():
    for p in pb:
        p.rotation_mode = 'QUATERNION'
        p.rotation_quaternion = (1,0,0,0); p.location = (0,0,0); p.scale = (1,1,1)

def make_action(name, frames, fn):
    reset_pose()
    act = bpy.data.actions.new(name); act.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = act
    # make sure every bone has a quaternion rest key so the exporter bakes cleanly
    for f in range(frames + 1):
        reset_pose()
        fn((f % frames) / frames)      # last frame == first frame (loop)
        keyall(1 + f)
    for fc in act.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    act.frame_range = (1, frames + 1)
    return act

def locomotion(thigh, knee, arm, elbow, lean, bob, adduct, twist, sway):
    def fn(t):
        ph = 2*math.pi*t
        for side, off, sgn in (("L",0.0,1), ("R",math.pi,-1)):
            s = math.sin(ph+off); c = math.cos(ph+off)
            th = -thigh*s                                  # forward = negative X
            kn = knee*max(0.0, math.cos(ph+off-0.35))**1.2 # flex while leg swings through
            kn += 0.08
            setrot(f"DEF-thigh.{side}", RX(th))
            setrot(f"DEF-shin.{side}", RX(kn))
            setrot(f"DEF-foot.{side}", RX(-(th+kn)*0.55))
            # arms swing opposite to legs
            setrot(f"DEF-upper_arm.{side}", RX(arm*s) @ RY(sgn*adduct))
            setrot(f"DEF-forearm.{side}", RX(-(elbow + 0.25*elbow*(0.5-0.5*s))))
        setloc("DEF-spine", (0, 0, -bob*0.5 + bob*math.cos(2*ph)))
        for n,w in (("DEF-spine.001",0.5),("DEF-spine.002",0.5)):
            setrot(n, RX(lean*w) @ RZ(twist*w*math.sin(ph)) @ RY(sway*w*math.sin(ph)))
        setrot("DEF-spine.006", RX(-lean*0.4) @ RZ(-twist*0.5*math.sin(ph)))
    return fn

def idle(t):
    ph = 2*math.pi*t; br = math.sin(ph)
    for side, sgn in (("L",1),("R",-1)):
        setrot(f"DEF-upper_arm.{side}", RY(sgn*(0.55 + 0.02*br)) @ RX(0.03*br))
        setrot(f"DEF-forearm.{side}", RX(-0.22))
    setloc("DEF-spine", (0,0,-0.004*br))
    setrot("DEF-spine.002", RX(0.015*br))
    setrot("DEF-spine.003", RX(0.02*br))
    setrot("DEF-spine.006", RZ(0.05*math.sin(ph*0.5)) @ RX(-0.01*br))

make_action("Idle", 90, idle)
make_action("Walk", 36, locomotion(thigh=0.42, knee=0.75, arm=0.32, elbow=0.30, lean=0.04, bob=0.012, adduct=0.55, twist=0.10, sway=0.03))
make_action("Run",  20, locomotion(thigh=0.85, knee=1.45, arm=0.75, elbow=1.15, lean=0.22, bob=0.030, adduct=0.45, twist=0.22, sway=0.05))
reset_pose(); rig.animation_data.action = bpy.data.actions["Idle"]

# ---------- 6. export ----------
for o in bpy.data.objects: o.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=OUT, export_format='GLB', use_selection=False,
    export_apply=False, export_skins=True, export_all_influences=False,
    export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
    export_optimize_animation_size=True, export_def_bones=False,
    export_image_format='AUTO', export_materials='EXPORT', export_yup=True,
    export_cameras=False, export_lights=False)
print("EXPORTED", OUT)
