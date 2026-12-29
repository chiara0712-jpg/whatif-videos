import json, math, numpy as np
DUR=json.load(open('timing.json'))[-1][1]+1.2; FPS=30; SUB=8; dt=1/(FPS*SUB)
CX,CY=540,1540; NR=10; R0,DR=95,27; BR=16; G=1400
rng=np.random.default_rng(7)
def rings(gen):
    r=np.random.default_rng(100+gen)
    out=[dict(R=R0+i*DR, a0=r.uniform(0,6.28), w=(1 if i%2 else -1)*(1.2+0.15*i+r.uniform(0,.5)), gap=0.95-0.035*i, alive=True) for i in range(NR)]
    GENS[gen]=[[x['a0'],x['w'],x['gap']] for x in out]; return out
GENS={}
gen=0; RG=rings(gen); x,y=CX,CY; vx,vy=420.,-300.; t=0; frames=[]; breaks=[]; regen_at=None
def ang(r,t): return (r['a0']+r['w']*t)%(2*math.pi)
for f in range(int(DUR*FPS)+2):
    for s in range(SUB):
        vy+=G*dt; x+=vx*dt; y+=vy*dt; t+=dt
        dx,dy=x-CX,y-CY; d=math.hypot(dx,dy)
        alive=[r for r in RG if r['alive']]
        if alive:
            r=alive[0]
            if d+BR>=r['R']:
                th=math.atan2(dy,dx)%(2*math.pi); rel=(th-ang(r,t))%(2*math.pi)
                if rel<r['gap']:
                    if d-BR>r['R']: r['alive']=False; breaks.append([round(t,3),RG.index(r),gen,round(x,1),round(y,1)])
                else:
                    nx,ny=dx/d,dy/d; vn=vx*nx+vy*ny
                    if vn>0:
                        vx-=2*vn*nx; vy-=2*vn*ny
                        sp=math.hypot(vx,vy); tgt=max(sp,900)+rng.uniform(0,120)
                        vx,vy=vx/sp*tgt+rng.uniform(-60,60),vy/sp*tgt
                        x,y=CX+nx*(r['R']-BR-0.5),CY+ny*(r['R']-BR-0.5)
        else:
            Rb=R0+NR*DR+20
            if d+BR>=Rb:
                nx,ny=dx/d,dy/d; vn=vx*nx+vy*ny
                if vn>0: vx-=2*vn*nx; vy-=2*vn*ny
                x,y=CX+nx*(Rb-BR-0.5),CY+ny*(Rb-BR-0.5)
            if regen_at is None: regen_at=t+0.5
            if t>=regen_at: gen+=1; RG=rings(gen); x,y=CX,CY; vx,vy=rng.uniform(-400,400),-350; regen_at=None
    frames.append([round(x,1),round(y,1),gen])
json.dump(dict(gens=GENS,frames=frames,breaks=breaks,cx=CX,cy=CY,nr=NR,r0=R0,dr=DR,br=BR),open('sim.json','w'))
print(len(breaks),'breaks',[b[0] for b in breaks][:30])
