import bpy, json, sys, math
from mathutils import Vector
mode=sys.argv[1]; out=sys.argv[2]; cam=eval(sys.argv[3]); tgt=eval(sys.argv[4]); lens=float(sys.argv[5]) if len(sys.argv)>5 else 60
bpy.ops.wm.open_mainfile(filepath='/home/claude/av/out/zeus.blend')
P=json.load(open('/home/claude/av/out/zeus.json'))['pieces']; s=bpy.context.scene
for k,m in P.items():
    o=bpy.data.objects[k]
    if mode=='nu' and m['groupe']=='Extérieur': o.hide_render=True
    if mode=='eclate': e=m['ec']; o.location+=Vector((e[0],-e[2],e[1]))
def L(loc,e,sz,c=(1,1,1)):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.size=sz;d.color=c;o=bpy.data.objects.new('l',d);o.location=loc;s.collection.objects.link(o);o.rotation_euler=(Vector((0,0,.2))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
L((-.8,-1.2,1.2),22,.7);L((1.2,-.5,.6),8,.8,(.7,.85,1));L((.3,1.2,1),20,.5,(1,.8,.6))
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;next(n for n in w.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.05,.06,.08,1)
c=bpy.data.cameras.new('c');c.lens=lens;co=bpy.data.objects.new('c',c);s.collection.objects.link(co);co.location=cam;co.rotation_euler=(Vector(tgt)-Vector(cam)).to_track_quat('-Z','Y').to_euler();s.camera=co
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.render.resolution_x=700;s.render.resolution_y=760;s.render.filepath=out;s.view_settings.view_transform='AgX'
bpy.ops.render.render(write_still=True)
