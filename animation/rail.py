import bpy as b, sys, os, math, numpy as np,time
from mathutils import Quaternion,Vector
from math import pi,cos,sin,radians
# second, east, south, height, heading, down, bank, lens
K=np.array([
[0,2060,1100,1920,-73,57,0,39],
[1.8,1940,1310,1660,-64,53,0,37],
[4.1,1555,1650,1080,-40,43,3,34],
[6.0,1175,1695,526,-12,34,4,31],
[7.6,1049,1490,200,-2,28,1,27],
[8.65,1045,1310,82,-1.5,18,-1,25],
[10,1041,1160,38,-1,9,0,25],
[11.4,1042,1085,24,-5,6,1,26],
[13.35,1057,1035,14,-21,1.5,2,26],
[15.1,1052,1014,10,-24,-4,0,25],
[16.5,1036,1012,9,-5,-6,-1,24],
[18,1017,1019,12,17,-3,-1,25],
[19.8,990,1030,19,35,4,1,27],
[21,968,1036,29,42,10,3,27],
[22.6,938,1035,59,17,23,6,26],
[24.3,912,982,100,-31,25,4,26],
[25.5,890,923,98,-39,22,-1,28],
[27,866,852,58,-43,18,-2,27],
[28.7,831,805,23,-48,10,1,25],
[30,809,758,14,-29,4,-5,24],
[31.5,815,698,32,7,10,-6,25],
[33,858,628,49,30,15,-2,27],
[34.4,917,572,23,18,8,3,28],
[35.4,954,561,16,-7,3,5,27],
[36.6,947,564,38,-35,17,4,26],
[38.1,866,573,83,-63,24,2,26],
[39.7,741,538,59,-85,19,3,25],
[40.8,678,505,46,-113,16,4,24],
[42,595,419,100,-154,22,5,25],
[43.6,453,235,252,-190,29,3,27],
[45.6,135,-152,702,-217,36,1,30],
[47.1,-178,-412,1234,-221,40,0,32],
[48,-219,-455,1320,-221,41,0,32]],float)
# cubic Hermite with a short Gaussian smoothing window for second derivative continuity
T=K[:,0];D=K[:,1:];M=np.gradient(D,T,axis=0);M[0]*=.38;M[-1]*=.05
def sample(x):
 x=max(0,min(x,48));i=max(0,min(len(T)-2,np.searchsorted(T,x)-1))
 dt=T[i+1]-T[i];u=(x-T[i])/dt
 return D[i]+(D[i+1]-D[i])*u*u*(3-2*u)+dt*u*(1-u)*((1-u)*M[i]-u*M[i+1])
steps=np.arange(-.54,.541,.03);weights=np.exp(-.5*(steps/.175)**2);weights/=sum(weights)
def pos(t):return sum(sample(t+a)*w for a,w in zip(steps,weights))
def shot(f):
 x,z,y,h,d,bank,l=pos(f/24)
 cam.location=((x-830)*.65,(743-z)*.65,y*.65)
 h,d=radians(h),radians(d)
 cam.rotation_quaternion=Vector((sin(h)*cos(d),cos(h)*cos(d),-sin(d))).to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(bank))
 cam.data.lens=l
def init():
 global cam,S,R
 S=b.context.scene;R=S.render;cam=S.camera
 cam.rotation_mode='QUATERNION';cam.data.dof.use_dof=False;cam.data.clip_end=8400
 R.fps=24;S.frame_start=1;S.frame_end=1152
 S.view_settings.exposure=-.34
def setup(width,samples):
 init()
 C=b.context.preferences.addons['cycles'].preferences
 gpu=False
 try:
  C.compute_device_type='OPTIX';C.refresh_devices()
  for d in C.devices:
   d.use=d.type=='OPTIX'
   gpu=gpu or d.use
 except (TypeError,RuntimeError):
  pass
 S.cycles.device='GPU' if gpu else 'CPU'
 S.cycles.use_denoising=True
 S.cycles.denoiser='OPTIX' if gpu else 'OPENIMAGEDENOISE'
 S.cycles.samples=samples;S.cycles.max_bounces=3;S.cycles.use_adaptive_sampling=False
 S.cycles.transparent_max_bounces=8
 R.use_persistent_data=True;R.resolution_x=width;R.resolution_y=width*9//16
 R.image_settings.file_format='JPEG';R.image_settings.quality=97
def render(folder,f):
 os.makedirs(folder,exist_ok=True)
 R.filepath=os.path.abspath('%s/%04d.jpg'%(folder,f))
 if os.path.exists(R.filepath):return
 shot(f)
 b.ops.render.render(write_still=True)
