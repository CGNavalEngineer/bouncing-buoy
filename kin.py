import json, math, numpy as np
from scipy.optimize import fsolve
A=json.load(open('assembly.json')); P=A['P']; Z0=A['Z0']
PH=np.radians(P['legs'])
U=[np.array([math.cos(f),math.sin(f),0]) for f in PH]; T=[np.array([-math.sin(f),math.cos(f),0]) for f in PH]
def Rm(roll,pitch,yaw=0.0):
    cr,sr,cp,sp,cy,sy=map(float,(np.cos(roll),np.sin(roll),np.cos(pitch),np.sin(pitch),np.cos(yaw),np.sin(yaw)))
    Rx=np.array([[1,0,0],[0,cr,-sr],[0,sr,cr]]);Ry=np.array([[cp,0,sp],[0,1,0],[-sp,0,cp]]);Rz=np.array([[cy,-sy,0],[sy,cy,0],[0,0,1]])
    return Rz@Ry@Rx
LOCAL=[P['rp']*u+P['d']*t for u,t in zip(U,T)]
def pose(h,roll,pitch):
    def f(v):
        R=Rm(roll,pitch,v[2]); Tr=np.array([v[0],v[1],Z0+h])
        return [ (R@l+Tr)@t - P['d'] for l,t in zip(LOCAL,T)]
    v=fsolve(f,[0,0,0])
    return Rm(roll,pitch,v[2]), np.array([v[0],v[1],Z0+h])
def ik(h,roll,pitch):
    R,Tr=pose(h,roll,pitch); out=[]
    for l,u in zip(LOCAL,U):
        Aw=R@l+Tr; r=Aw@u; dx=r-P['rs']; dz=Aw[2]-P['hs']
        Rr=math.hypot(dx,dz); K=(P['L']**2-Rr**2-P['a']**2)/(2*P['a'])
        if abs(K/Rr)>1: return None
        al=math.atan2(dz,dx); c=math.acos(K/Rr)
        c1=[((t+math.pi)%(2*math.pi))-math.pi for t in (-al+c,-al-c)]
        th=min(c1,key=abs)
        knee=np.array([P['rs']-P['a']*math.cos(th), P['hs']+P['a']*math.sin(th)])
        out.append(dict(theta=th,knee=knee,anchor_rz=np.array([r,Aw[2]]),Aw=Aw))
    return R,Tr,out
