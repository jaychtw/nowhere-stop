"""Run in Blender background factory session. World axes are X, -Z, Y from the game."""
import bpy as b, math, json,gzip,base64,os
from mathutils import Vector
from pathlib import Path
b.ops.wm.read_factory_settings(use_empty=True)
root=Path(__file__).parent
scene=b.context.scene
palette=dict(ivory='cecfc2',porcelain='eeeee4',chrome='b6c1c4',steel='828e92',gasket='1b2226',vent='424d50',blue='1671aa',navy='173578',priority='173578',back_priority='173578',amber='ffba23',lamp='fffde9',line='0076bd',teal='317978',tile='acc3be',shadow='30393c',glass='101924')
mats={}
for name,h in palette.items():
 m=mats[name]=b.data.materials.new(name)
 m.diffuse_color=(*[(i/255)**2.2 for i in bytes.fromhex(h)],1)
 if name in ['chrome','steel']:m.metallic=.8;m.roughness=.22
 m.use_nodes=True
 shader=m.node_tree.nodes.get('Principled BSDF')
 shader.inputs['Base Color'].default_value=m.diffuse_color
 shader.inputs['Metallic'].default_value=m.metallic
 shader.inputs['Roughness'].default_value=m.roughness
 if name=='lamp':
  shader.inputs['Emission Color'].default_value=(.88,1,.79,1)
  shader.inputs['Emission Strength'].default_value=5
cache={};placements=[];group='cabin'
def place(key,loc,mat,make,bev=0):
 if key not in cache:
  obj=make()
  if bev:
   mod=obj.modifiers.new('Radius','BEVEL');mod.width=bev;mod.segments=3
   mod.harden_normals=True
  cache[key]=obj
 else:
  obj=cache[key].copy()
  scene.collection.objects.link(obj)
 obj.name=group+' / '+mat
 x,y,z=loc;obj.location=(x,-z,y)
 if not obj.data.materials:obj.data.materials.append(mats[mat])
 obj.material_slots[0].link='OBJECT';obj.material_slots[0].material=mats[mat]
 placements.append((group,mat,list(cache).index(key),loc))
def mesh(v,f):
 data=b.data.meshes.new('Section')
 data.from_pydata([(x,-z,y) for x,y,z in v],[],f);data.update()
 obj=b.data.objects.new('Part',data);scene.collection.objects.link(obj);return obj
def box(m,x,y,z,w,h,d,r=0):
 def make():
  return mesh([(i*w/2,j*h/2,k*d/2) for k in (-1,1) for j in (-1,1) for i in (-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
 place((w,h,d,r),(x,y,z),m,make,r)
def tube(m,a,c,r):
 delta=Vector(c)-Vector(a)
 def make():
  n=16;u=delta.orthogonal().normalized()*r;v=delta.normalized().cross(u)
  return mesh([u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n)+delta*k for k in (0,1) for i in range(n)],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
 place(('rail',tuple(round(i,5) for i in delta),r),a,m,make)
def seat(s,z,m):
 # Injection-moulded bucket, shallow lumbar bow and a rolled waterfall edge.
 def make():
  p=[(.916,.389),(.90,.422),(.917,.459),(.97,.472),(1.13,.451),(1.245,.447),(1.29,.463),(1.315,.51),(1.32,.62),(1.354,.83),(1.365,.953),(1.388,.978),(1.426,.966),(1.424,.88),(1.38,.44),(1.33,.393),(1.2,.377),(.98,.399)]
  v=[];f=[];n=len(p)
  for t in [-1,-.92,-.72,-.36,0,.36,.72,.92,1]:
   for x,y in p:v.append((s*(x-.033*t*t*(y>.5)),y+t*t*(.031 if y<.5 else -.029),.225*t))
  for j in range(8):
   for i in range(n):
    a=n*j+i;c=n*j+(i+1)%n;f.append((a,c,c+n,a+n))
  f.extend([tuple(reversed(range(n))),tuple(range(n*8,n*9))])
  o=mesh(v,f if s==-1 else [q[::-1] for q in f])
  for poly in list(o.data.polygons)[:-2]:poly.use_smooth=True
  return o
 place(('seat',s),(0,0,z),m,make,.006)
box('porcelain',0,2.47,0,3.12,.1,19.4)
for i in range(-9,10):
 box('ivory',0,2.409,i,.69,.022,.992,.005)
 for j in range(-3,4):box('vent',j*.039,2.395,i,.016,.006,.79)
for s in [-1,1]:
 for x,y,w,h,m in [(.526,2.402,.324,.042,'steel'),(.526,2.383,.28,.025,'gasket'),(.91,2.38,.422,.10,'ivory'),(1.23,2.369,.244,.144,'porcelain'),(1.405,2.35,.12,.15,'steel')]:
  box(m,s*x,y,0,w,h,19,.012)
 for i in range(-6,7):box('lamp',s*.526,2.368,i*1.46,.243,.036,1.436,.015)
 for i in range(6):box('vent',s*(.79+i*.045),2.326,0,.017,.01,19)
 tube('chrome',(s*.756,2.098,-9.22),(s*.756,2.098,9.22),.021)
 for z in [-8.9,-5.85,-3.89,-.91,.91,3.89,5.85,8.9]:
  tube('chrome',(s*.756,2.098,z),(s*.756,2.36,z),.018)
  tube('chrome',(s*.756,2.098,z),(s*1.44,2.098,z),.016)
  tube('steel',(s*.756,2.098,z-.042),(s*.756,2.098,z+.042),.031)
 for z in [-7.4,-2.4,2.4,7.4]:
  end=abs(z)>5;d=3.8 if end else 3.2;mid=z if not end else math.copysign(7.5,z)
  box('ivory',s*1.504,.5,mid,.128,1,d)
  box('porcelain',s*1.504,2.16,mid,.128,.52,d)
  for a in [-1,1]:
   box('ivory',s*1.5,1.45,mid+a*(d/2-.134),.13,.906,.27,.018)
   box('gasket',s*1.448,1.45,mid+a*(d/2-.275),.066,.931,.052,.021)
   box('gasket',s*1.448,1.45+a*.442,mid,.066,.05,d-.53,.017)
   box('chrome',s*1.417,1.45+a*.474,mid,.065,.019,d-.41,.008)
   e=z+a*1.454
   tube('chrome',(s*.91,.36,e),(s*.91,1.52,e),.021)
   tube('chrome',(s*.91,1.52,e),(s*.756,2.1,e),.021)
   tube('chrome',(s*.91,1.12,e),(s*1.44,1.12,e),.017)
   box('ivory',s*1.168,.672,e,.504,.82,.029,.014)
   box('steel',s*1.167,.33,e,.533,.139,.058,.021)
  box('shadow',s*1.308,.17,z,.255,.34,2.82,.025)
  box('steel',s*1.198,.333,z,.54,.092,2.88,.024)
  for i in range(6):
   seat(s,z+(i-2.5)*.462,('priority' if s<0 else 'back_priority') if end and s*z>0 else ('navy' if end else 'blue'))
  box('line',s*1.434,2.246,mid,.015,.027,d)
 for z in [-4.8,0,4.8]:
  box('ivory',s*1.505,2.223,z,.15,.454,1.6)
  box('gasket',s*1.453,2.01,z,.099,.039,1.6)
  box('steel',s*1.426,.008,z,.257,.014,1.61)
  for i in range(5):box('gasket',s*(1.35+i*.038),.016,z,.012,.004,1.6)
  box('amber',s*1.248,.004,z,.083,.006,1.6)
  for t in [-1,1]:
   box('chrome',s*1.43,1,z+t*.811,.08,2,.04,.012)
   group='door%d_%d_%d'%(s,round(z),t)
   k=z+t*.4
   box('steel',s*1.5,1,k,.075,1.992,.786,.012)
   box('ivory',s*1.458,.476,k,.012,.774,.704,.005)
   box('gasket',s*1.45,1.407,k,.044,.926,.566,.021)
   box('glass',s*1.423,1.407,k,.013,.842,.486,.006)
   box('amber',s*1.445,.883,k,.024,.036,.747)
   box('gasket',s*1.45,1,k-t*.38,.041,2,.029)
   group='cabin'
 for z in [-4.8,0,4.8]:
  tube('chrome',(s*.032,1.37,z),(s*.32,2.355,z),.019)
 for x in [-1,1]:
  box('ivory',x*.987,1.207,s*9.5,1.06,2.414,.15,.025)
  tube('chrome',(x*.59,.19,s*9.32),(x*.59,1.891,s*9.32),.02)
  box('steel',x*.436,1,s*9.48,.111,2,.112,.02)
 box('steel',0,.29,s*9.48,.85,.58,.11)
 box('ivory',0,2.179,s*9.5,.958,.485,.144)
 box('vent',0,1.22,s*11.45,2.8,2.5,.12)
 box('lamp',0,1.848,s*11.36,.76,.036,.06)
for z in [-4.8,0,4.8]:
 tube('chrome',(0,0,z),(0,1.44,z),.025)
 tube('steel',(0,0,z),(0,.068,z),.083)
 tube('steel',(0,1.361,z),(0,1.46,z),.054)
group='platform'
box('steel',-4,-.092,0,5,.16,22)
box('amber',-2,.003,0,.29,.012,22)
for i in range(-10,11):
 for j in range(4):box('tile' if j!=1 else 'teal',-6.45,.401+j*.8,i,.15,.79,.991,.009)
 box('lamp',-3,2.83,i,.29,.04,.945)
 for j in range(4):box('ivory',-2.72-j,-.011,i,.993,.018,.993)
for z in [-8,-3,3,8]:
 box('teal',-4.4,1.52,z,.58,3.04,.58,.045)
 box('steel',-4.4,.13,z,.61,.26,.61,.024)
 box('line',-4.4,1.9,z,.604,.22,.604,.012)
# Floor and tunnel glass are textured by the runtime. Include proxies for studio renders.
def proxy(name,loc,scale,finish):
 b.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=b.context.object;o.name=name;o.scale=scale;o.data.materials.append(mats[finish])
proxy('Vinyl floor',(0,0,-.04),(3.1,19.4,.08),'steel')
for sign in [-1,1]:
 for z in [-7.5,-2.4,2.4,7.5]:
  proxy('Tunnel pane',(1.472*sign,-z,1.45),(.014,3.3 if abs(z)>5 else 2.7,.9),'glass')
b.ops.object.camera_add(location=(-.41,-3.64,1.43))
cam=b.context.object;scene.camera=cam;cam.data.lens=16
cam.rotation_euler=(Vector((-.98,-.5,1.37))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES';scene.cycles.samples=12
scene.render.resolution_x=1440;scene.render.resolution_y=900
for z in [-7.5,-3.75,0,3.75,7.5]:
 b.ops.object.light_add(type='AREA',location=(0,z,2.295))
 l=b.context.object.data;l.energy=67;l.color=(.84,1,.68);l.shape='RECTANGLE';l.size=1.2;l.size_y=2.9
b.context.view_layer.update()
dg=b.context.evaluated_depsgraph_get()
parts=[]
for obj in cache.values():
 data=obj.evaluated_get(dg).data;data.calc_loop_triangles()
 v=[];idx=[];lut={}
 for tri in data.loop_triangles:
  for k in tri.loops:
   def xyz(p,scale):return (round(scale*p.x),round(scale*p.z),-round(scale*p.y))
   key=xyz(data.vertices[data.loops[k].vertex_index].co,10000)+xyz(data.corner_normals[k].vector,127)
   if key not in lut:lut[key]=len(lut);v.extend(key)
   idx.append(lut[key])
 parts.append([v,idx])
payload=json.dumps([palette,parts,placements],separators=(',',':')).encode()
(root/'car.b64').write_bytes(base64.b64encode(gzip.compress(payload,9,mtime=0)))
b.ops.wm.save_as_mainfile(filepath=str(root/'Car1108.blend'),compress=True)
