exec(open('rail.py',encoding='utf-8-sig').read())
from collections import defaultdict
import json
from mathutils import Matrix
setup(1920,5)
print('Loading study',flush=True)
blocks=list(b.data.collections['01 · 校园建筑'].children)
footprints=json.load(open('buildings.json',encoding='utf8'))
stage=b.data.collections.new('Assembly')
S.collection.children.link(stage)
for layer in list(b.context.view_layer.layer_collection.children):
 if layer.name[:2] in ['01','03','04','05','06','09']:layer.exclude=True
S.view_settings.exposure=-.52
sun=next(o for o in S.objects if o.type=='LIGHT' and o.data.type=='SUN')
sun.rotation_euler=Vector((.82,.44,-.59)).to_track_quat('-Z','Y').to_euler()
sun.data.angle=.046
sun.data.energy=6.6
def obj(n,data):
 o=b.data.objects.new(n,data);stage.objects.link(o);return o
def material(n,color,rough=.55,metal=0):
 m=b.data.materials.new(n);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=(*color,1)
 bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 return m
ivory=material('Ivory',(.81,.81,.79))
glass=material('Arctic',(.14,.236,.30),.24,.28)
alloy=material('Profiles',(.47,.54,.60),.36,.27)
gold=material('Brass',(.88,.475,.135),.28,.4)
chalk=material('Cast',(.56,.61,.65))
line=material('Trace',(.99,.55,.12))
bs=line.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(1,.45,.07,1);bs.inputs['Emission Strength'].default_value=1.2
def mask_grid(mat,tex=None):
 nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
 def node(kind,*args):
  x=nt.nodes.new('ShaderNode'+kind)
  for k,a in enumerate(args):
   if hasattr(a,'is_output'):nt.links.new(a,x.inputs[k])
   else:x.inputs[k].default_value=a
  return x
 def calc(op,a,c):
  o=node('Math',a,c);o.operation=op;return o.outputs[0]
 def mix(k,a,c):return node('MixRGB',k,a,c).outputs[0]
 co=node('SeparateXYZ',node('NewGeometry').outputs['Position'])
 def lines(q,period,sz):return calc('LESS_THAN',calc('FRACT',calc('DIVIDE',q,period),0),sz)
 grid=calc('MAXIMUM',*[lines(e,32.5,.014) for e in co.outputs[:2]])
 if tex:
  texnode=node('TexImage');texnode.image=tex
  rgb=node('SeparateXYZ',texnode.outputs[0])
  grass=calc('GREATER_THAN',rgb.outputs[1],calc('MULTIPLY',rgb.outputs[0],1.12))
  color=mix(grass,mix(calc('LESS_THAN',rgb.outputs[0],.235),(.52,.58,.65,1),(.15,.23,.29,1)),(.30,.395,.43,1))
  color=mix(calc('MULTIPLY',.18,grid),color,(1,1,1,1))
 else:color=mix(grid,(.014,.029,.052,1),(.043,.078,.107,1))
 nt.links.new(color,bs.inputs[0])
for o in b.data.collections['02 · 道路与铺装'].objects:
 if o.type!='MESH':continue
 m=o.data.materials[0]
 if '地形' in m.name:
  image=next(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
  o.data.materials[0]=base=material('Contour',(.7,.7,.7));mask_grid(base,image)
 else:o.data.materials[0]=chalk
def box(n,w,d,h,p,mat):
 mesh=b.data.meshes.new(n)
 mesh.from_pydata([(x*w*.5,y*d*.5,z*h) for z in [0,1] for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 mesh.materials.append(mat);o=obj(n,mesh);o.location=p;return o
slate=material('Grid',(.04,.06,.09));mask_grid(slate)
box('Desk',5900,5900,1,(0,0,-17),slate)
box('Mount',1040,1040,13,(-19.5,-37.05,-13.8),alloy)
box('Rim',1041,1041,1.4,(-19.5,-37.05,-13.25),gold)
def W(x,y,z):return Vector(((x-830)*.65,(743-z)*.65,y*.65))
motions=[]
def motion(o,at,dur,kind='rise',delta=0):
 motions.append((o,at,dur,kind,delta,o.location.copy()))
def path(name,pts,rad,material,start,duration,disappear):
 data=b.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=rad;data.bevel_resolution=0;data.resolution_u=1
 s=data.splines.new('POLY');s.points.add(len(pts)-1)
 for pt,v in zip(s.points,pts):pt.co=(*v,1)
 data.materials.append(material)
 q=obj(name,data);motion(q,start,duration,'path',disappear)
# Draw the actual footprints, the boulevard axis and the four corners of the ground sheet.
for j in range(4):
 p=[(-539,-557), (500,-557),(500,482),(-539,482)]
 a,c=p[j],p[(j+1)%4]
 path('Edge',[(a[0],a[1],6.2),(c[0],c[1],6.2)],.86,line,.02+.13*j,1.38,3.86)
path('Axis',[W(1055,7.1,1337),W(1033,7.1,952)],.65,line,.23,1.29,6.59)
def profile(n,at,r,d,h,angle):
 a=radians(angle);co=cos(a);si=sin(a)
 v=[W(x+xx*co+zz*si,h,z-xx*si+zz*co) for xx,zz in [(-r,-d),(r,-d),(r,d),(-r,d),(-r,-d)]]
 path('Plan %02d'%i,v,.68 if i not in [79,80,81] else .23,line,at,.83,at+(2.45 if i!=79 else 3.4))
def ground(z):
 def rise(t):
  t=min(1,max(0,t));return t*t*(3-2*t)
 return .82*rise((1381-z)/55)+1.34*rise((1252-z)/174)+1.48*rise((1054-z)/139)+1.2*rise((602-z)/63)+1.06*rise((387-z)/135)-.53*rise((150-z)/48)
# Regroup the original mesh islands by their actual height and bay, preserving panel subdivisions.
groups=defaultdict(list);palette=[ivory,glass,alloy,gold,chalk]
def kind(n):
 if '玻璃' in n:return 1
 if any(t in n for t in ['屋面','花池','踏面']):return 4
 if any(t in n for t in ['金属','型材','构件','切缝']):return 2
 if any(t in n for t in ['建筑细节','铜','标牌']):return 3
 return 0
def add(key,v,f,ma):groups[key].append((v,f,ma))
def batches(o):
 me=o.data
 v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v)
 v=v.reshape(-1,3)@np.array(o.matrix_world.to_3x3()).T+o.matrix_world.translation[:]
 me.calc_loop_triangles()
 f=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',f)
 return v,f.reshape(-1,3)
def make(key,stuff):
 ii=0;vs=[];fs=[];mi=[]
 for v,f,m in stuff:
  if not len(v) or not len(f):continue
  vs.append(v);fs.append(f+ii);mi.append(np.full(len(f),m,'i'));ii+=len(v)
 if ii==0:return
 v=np.concatenate(vs);f=np.concatenate(fs);mi=np.concatenate(mi)
 center=v.mean(0);center[2]=v[:,2].min()
 me=b.data.meshes.new(key)
 me.vertices.add(len(v));me.vertices.foreach_set('co',np.float32(v-center).ravel())
 me.loops.add(f.size);me.loops.foreach_set('vertex_index',np.int32(f).ravel())
 me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
 for m in palette:me.materials.append(m)
 me.polygons.foreach_set('material_index',mi);me.update(calc_edges=True)
 q=obj(key,me);q.location=center;return q
for c in blocks:
 i=int(c.name[1:3]);name,x,z,w,d,H,angle=footprints[i];base=ground(z)
 lib=i in [79,80,81]
 start=1.25+(.6*(x-300)+.91*(z-100))*.00325
 if z>1090:start=5.46+.003*(1350-z)+.38*sin(x*.19)
 if i==94:start=4.88
 if lib:start=10.45
 profile(i, max(.04,start*.46-.72) if not lib else 7.98,w*.5,d*.5,base+.45,angle)
 groups.clear()
 for o in c.objects:
  if o.type!='MESH' or not o.data.materials:continue
  n=o.data.materials[0].name
  if any(a in n for a in ['灌木','地被','叶','枝','乔木','修剪','植被','绿篱','树干','冠层','土壤']):continue
  if not lib and '窗组' in o.name and '金属' in n:continue
  if not lib and ('切缝' in n or ('不锈钢' in n and len(o.data.vertices)>5500)):continue
  if i==79 and n in ('建筑细节 / 57','建筑细节 / 58'):
   letter=b.data.objects.new('Inscription',o.data);stage.objects.link(letter);letter.matrix_world=o.matrix_world
   motion(letter,15.43 if n.endswith('57') else 15.79,1.13,'lower',2.6)
   continue
  m=kind(n);v,f=batches(o)
  if len(v)<3:continue
  if not lib:
   group='roof' if '屋面' in n else 'infill' if m==1 or '窗组' in o.name else 'body'
   add(group,v,f,m)
   continue
  # Build the staircase from its separate stone slabs and lay curtain-wall frames bay by bay.
  isstep=any(u in n for u in ['踏面','台阶','窗台','花池'])
  bays=any(u in n for u in ['型材','明铝','外墙','石材','构件','拉丝'])
  if i==79 and (isstep or bays) and len(v)%8==0 and len(f)*2==len(v)*3:
   boxes=v.reshape(-1,8,3);faces=f.reshape(-1,12,3)-np.arange(len(boxes))[:,None,None]*8
   if faces.min()>=0 and faces.max()<8:
    mid=boxes.mean(1)
    slot=np.clip(np.rint((mid[:,0]-131.3)/2.6),-10,10).astype(int)
    if isstep:slot=np.clip(np.rint((mid[:,1]+164.6)/.48),0,22).astype(int)
    for j in np.unique(slot):
     keep=slot==j
     part='tread' if isstep else 'panel' if '型材' in n or '明铝' in n else 'core'
     add(part+str(j),boxes[keep].reshape(-1,3),(faces[keep]+np.arange(keep.sum())[:,None,None]*8).reshape(-1,3),m)
    continue
  group='finish' if m==3 else 'cap' if '屋面' in n else 'glaze' if m==1 else 'mullion' if m==2 else 'structure'
  add(group,v,f,m)
 for group,stuff in groups.items():
  q=make('%02d_%s'%(i,group),stuff)
  if not q:continue
  if not lib:
   if group=='roof':motion(q,start+1.13,.77,'lower',5.7)
   elif group=='infill':motion(q,start+.48,1.15,'fit',1.4)
   else:motion(q,start,1.26,'rise')
  elif i!=79:
   a=10.28+(.39 if i==80 else 0)
   if group in ['glaze','mullion','finish']:motion(q,a+1.15,1.52,'fit',3)
   else:motion(q,a,1.95,'rise')
  elif group.startswith('tread'):motion(q,10.43+.078*int(group[5:]),.88,'rise')
  elif group.startswith('core'):motion(q,11.17+.063*(10-int(group[4:])),1.62,'rise')
  elif group.startswith('panel'):motion(q,12.57+(.081*(10-int(group[5:]))),1.53,'fit',2.9)
  elif group=='finish':motion(q,15.47,1.12,'fit',1.6)
  elif group=='glaze':motion(q,13.36,1.58,'fit',3.4)
  elif group=='cap':motion(q,14.68,1.64,'lower',8)
  elif group=='mullion':motion(q,12.25,1.54,'fit',3.1)
  else:motion(q,11.30,1.71,'rise')
# Guide curves use the library's own front edge and module spacing.
for side in [-1,1]:
 path('Plinth',[W(1032,4.22,996.3),W(1032+side*21.4,4.22,996.3),W(1032+side*21.4,9.70,980.4)],.09,line,9.9,1.09,12.3)
for j in range(-4,5):
 x=1032+j*8.6
 path('Setting out',[W(x,3.5,979.4),W(x,21.5,979.4)],.054,line,11.1+.115*(4-j),1.19,13.42+.12*(4-j))
path('Canopy',[W(1070,20.4,984),W(994,20.4,984)],.064,line,12.46,1.8,14.43)
# Inlaid traces on the promenade and library structural set-out in local axes.
graphite=material("Oxide · reglets",(.045,.135,.185),.48,.25)
def L(a,h,z):
 co=cos(radians(4));si=sin(radians(4))
 return W(1032+a*co+z*si,3.42+h,949-a*si+z*co)
def guide(seq,begin,duration,done,size,metal=graphite):
 path('Assembly datum',[L(*p) for p in seq],size,metal,begin,duration,done)
for sign in [-1,1]:
 pts=[W(1054+sign*10,2.,1260),W(1047+sign*10,2.32,1163),W(1038+sign*10,3.46,1058),W(1034+sign*10,3.7,1000)]
 path('Boulevard · directrix',pts,.24,line,7.18,2.41,9.76)
 for side in [19,31]:
  pts=[W(1054+sign*side,1.9,1260),W(1047+sign*side,2.56,1163),W(1038+sign*side,3.52,1058),W(1034+sign*side,3.8,1000)]
  path('Boulevard · kerb',pts,.124,graphite,7.28+side*.014,1.64,10.06)
for j in range(18):
 z=1246-13*j;h=ground(z)+.31;xc=1036+(z-1058)*.075
 path('Station',[W(xc-32,h,z),W(xc+32,h,z)],.084,graphite,7.51+j*.095,.56,9.6+.068*j)
for r in (12,14.2):
 for sign in (-1,1):
  path('Square',[W(1036+sign*r*sin(a),3.45,1035+r*cos(a)) for a in np.linspace(0,pi,48)],.105,line,8.4+(r-12)*.22,1.34,10.81)
for wing in [-1,1]:
 for j,h in enumerate([0,7.3,14.6,22]):
  guide([(0,h,29),(wing*36,h,29),(wing*36,h,-29),(0,h,-29)],8.66+.29*j,1.61,11.82+j*.34,.106,graphite if j!=3 else line)
 for i in range(6):
  guide([(wing*36,.24,29-i*11.6),(wing*36,22,29-i*11.6)],9.04+.112*i,.96,11.52+.12*i,.091)
 for j,h in enumerate([.25,20]):
  guide([(wing*36,h,29),(wing*78,h,28.4),(wing*122,h,22),(wing*122,h,-5)],8.61+.38*j,1.52,11.12+.3*j,.107)
 for k in range(8):
  guide([(wing*(38+11.6*k),0,29-1.04*k),(wing*(38+11.6*k),20,29-1.04*k)],8.97+.103*k,1.14,10.97+.11*k,.08)
for k in range(13):
 x=36-k*6
 guide([(x,0,29),(x,22,29),(x,22,-29),(x,0,-29)],8.97+.054*k,1.56,11.54+.09*k,.089)
 guide([(x,16.4,35),(x,16.4,29),(x,22,26.5)],11.47+.095*k,1.1,13.17+.115*k,.061,line)
for h in [16.4,22.6,26]:
 guide([(-37,h,35 if h==16.4 else 29),(37,h,35 if h==16.4 else 29)],10.3+.04*h,1.45,13.28+.065*h,.059)
for j in range(13):
 guide([(-21.4,.25,47-1.35*j),(21.4,.25,47-1.35*j)],9.86+j*.055,.72,10.65+j*.108,.055)

def smooth(u):
 return 0. if u<=0 else 1. if u>=1 else u*u*u*(10+u*(6*u-15))
def animate(f):
 t=f/24
 for ob,at,dur,action,delta,p in motions:
  u=smooth((t-at)/dur)
  if action=='path':
   fade=smooth((t-delta)/.67)
   if abs(ob.data.bevel_factor_end-u)>1e-6:ob.data.bevel_factor_end=u
   if abs(ob.data.bevel_factor_start-fade)>1e-6:ob.data.bevel_factor_start=fade
   continue
  invisible=u==0.
  if ob.hide_render!=invisible:ob.hide_render=invisible
  if invisible:continue
  sz=.002+.998*u
  factor=sz if action=='rise' else 1
  lateral=.76+.24*u if action=='fit' else 1
  newz=p.z+delta*(1-u)
  if abs(ob.scale.z-factor)>.000001 or abs(ob.scale.x-lateral)>.000001:ob.scale=(lateral,lateral,factor)
  if abs(ob.location.z-newz)>.00001:ob.location.z=newz
print('Moving groups',len(motions),flush=True)
for f in range(456):
 S.cycles.samples=4 if f<168 else 5
 animate(f);render('study',f)
