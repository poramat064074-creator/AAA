import bpy, math, sys
from mathutils import Vector
GLB, OUTDIR = sys.argv[sys.argv.index("--")+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
arm = [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print("ACTIONS", [a.name for a in bpy.data.actions])
cam_d = bpy.data.cameras.new("c"); cam_d.type='ORTHO'; cam_d.ortho_scale=2.2
cam = bpy.data.objects.new("c", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (6, 0, 0.9); cam.rotation_euler = (math.radians(90),0,math.radians(90))   # view from +X (side)
sun_d = bpy.data.lights.new("s",'SUN'); sun_d.energy=4
sun = bpy.data.objects.new("s", sun_d); sc.collection.objects.link(sun); sun.rotation_euler=(math.radians(50),0,math.radians(60))
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes=True
sc.world.node_tree.nodes["Background"].inputs[0].default_value=(0.5,0.5,0.55,1)
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.device='CPU'; sc.cycles.use_denoising=False
sc.render.resolution_x=360; sc.render.resolution_y=480
for name in ("Walk","Run","Idle"):
    act = next((a for a in bpy.data.actions if a.name.startswith(name)), None)
    if not act: print("no action", name); continue
    arm.animation_data.action = act
    f0,f1 = act.frame_range
    for i,k in enumerate((0, .25, .5, .75)):
        sc.frame_set(int(f0 + (f1-f0)*k))
        sc.render.filepath = f"{OUTDIR}/{name}_{i}.png"
        bpy.ops.render.render(write_still=True)
print("DONE")
