import stewart as S, itertools, math
for sd in (140,200):
    tr=S.traj(sd=sd); res=[]
    for a,rb,tb,rp,tp,hs in itertools.product([28,32,35],[60,64],[20,24],[38,44],[8,14],[30,38]):
        pl=S.Plat(a,rb,tb,rp,tp,hs); w=S.worst(pl,tr,1)
        res.append((round(w,1),a,rb,tb,rp,tp,hs,round(pl.s,1)))
    res.sort(); print(sd,res[:5])
