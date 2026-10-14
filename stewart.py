import json, math, itertools, numpy as np
D=json.load(open('/home/claude/bb3d/buoy_data.json'))
fs=D['rate']; X=np.array(D['x']); Y=np.array(D['y']); Z=np.array(D['z'])
def d2(v,w=4):
    k=np.ones(2*w+1)/(2*w+1); n=len(v); vs=np.convolve(np.r_[v[-w:],v,v[:w]],k,'same')[w:-w]
    return (np.roll(vs,-1)-2*vs+np.roll(vs,1))*fs*fs
AX,AY=d2(X),d2(Y)
SEA_Z=150.0; Z0T=99.5
def traj(sh=140, sd=200, gain=4.0, tmax=10):
    # model frame: +x = east, +y = north
    px=Y*1000/sd; py=X*1000/sd; pz=np.clip(Z*1000/sh,-20,20)
    # tilt: surface normal leans with slope; pitch about x from north slope, roll from east slope
    sx=-AY/9.81*gain; sy=-AX/9.81*gain     # slopes dz/dx(east), dz/dy(north)
    ry=np.arctan(sx)  # rotation about +y lifts... sign only matters for appearance
    rx=-np.arctan(sy)
    m=np.hypot(rx,ry); lim=np.radians(tmax); f=np.where(m>lim,lim/np.maximum(m,1e-9),1)
    return np.c_[px,py,pz,rx*f,ry*f]
def Rm(rx,ry):
    cx,sx,cy,sy=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry)
    return np.array([[cy,sx*sy,cx*sy],[0,cx,-sx],[-sy,sx*cy,cx*cy]])
class Plat:
    def __init__(s,a=22,rb=60,tb=20,rp=42,tp=12,hs=35,z0=Z0T):
        s.a,s.hs,s.z0=a,hs,z0
        s.B=[];s.beta=[];s.P=[]
        for c in (90,210,330):
            for sg in (1,-1):
                fb=math.radians(c+sg*tb); be=fb+sg*math.pi/2; fp=math.radians(c+sg*(60-tp))
                s.B.append(np.array([rb*math.cos(fb),rb*math.sin(fb),hs])); s.beta.append(be)
                s.P.append(np.array([rp*math.cos(fp),rp*math.sin(fp),0.0]))
        H=s.B[0]+a*np.array([math.cos(s.beta[0]),math.sin(s.beta[0]),0])
        dxy=np.hypot(*(s.P[0][:2]-H[:2])); s.s=math.hypot(dxy,z0-hs)
        s.zp=SEA_Z-z0   # pivot (waterline) above anchor plane
    def ik(s,p):
        x,y,z,rx,ry=p; R=Rm(rx,ry); c=np.array([0,0,s.zp])
        T=np.array([x,y,s.z0+z]); out=[]
        for B,be,P in zip(s.B,s.beta,s.P):
            Q=T+c+R@(P-c); L=Q-B
            e=2*s.a*L[2]; f=2*s.a*(math.cos(be)*L[0]+math.sin(be)*L[1]); g=L@L-(s.s**2-s.a**2)
            r=math.hypot(e,f)
            if abs(g/r)>1: return None
            out.append(math.degrees(math.asin(g/r)-math.atan2(f,e)))
        return out
def worst(pl,tr,step=2):
    w=0
    for p in tr[::step]:
        a=pl.ik(p)
        if a is None: return 999
        w=max(w,max(map(abs,a)))
    return w
if __name__=='__main__':
    for sd in (140,200):
        tr=traj(sd=sd); print('drift scale',sd,'max drift mm',np.hypot(tr[:,0],tr[:,1]).max().round(1))
        best=[]
        for a,rb,tb,rp,tp in itertools.product([18,20,22,25],[58,62,66],[18,22],[38,42,46],[8,12,16]):
            if 2*rb*math.sin(math.radians(tb))<40: continue
            pl=Plat(a,rb,tb,rp,tp); w=worst(pl,tr,4)
            best.append((w,a,rb,tb,rp,tp,round(pl.s,1)))
        best.sort(); print(best[:6])
