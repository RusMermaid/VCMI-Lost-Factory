"""Cast jaw beams. The tooth sockets ride inside a fully returned, open U channel."""
from shop import *
from math import exp
def jawbeam(s,up,top,outline):
    dz=Z*(1 if top else -1)
    # Rounding tightens on the nose. A tangent frame keeps every cross-section
    # perpendicular to the lip, including the two corners and the curved end.
    distances=arclen(outline);length=distances[-1]
    def frame(u):
        p=sample(outline,u)
        d=(sample(outline,u+.009)-sample(outline,u-.009)).normalized()
        n=d.cross(Z).normalized()
        return p,n
    def flourish(u):
        k=max(0,sin(pi*min(1,max(0,(u-.145)/.71))))**.884
        return k
    def place(u,r,z):
        p,n=frame(u)
        return p+n*r+dz*z
    ts=[j/132 for j in range(133)]
    trim='polish' if up else 'steel'
    # The dark facing itself stays dark on Copperjaw. Inlaid bright metal
    # is limited to the compression band behind it and the tooth ferrules.
    sections=[]
    for t in ts:
        k=flourish(t)
        r=(.127 if up else .108)+(.018 if top else .026)*k
        depth=(.154 if up else .123)+k*(.018 if top else .063)
        base=-.107 if up else -.096
        profile=[(-.103,.007),(-.107,base*.721),(-.08,base),(.056,base),(.097,base+.009),(r-.009,base+.027),
            (r,base+.061),(r+.006,.011),(r,.071),(r-.016,depth-.021),(r-.032,depth),(.018,depth+.009),(-.028,depth),(-.086,.084)]
        sections.append([place(t,a,b)for a,b in profile])
    s.loft('U • bumper',sections,trim,.005,True)
    for i,r,mat in [(5,.01,'iron' if up else 'chrome'),(9,.014,'iron' if up else 'polish')]:
        s.tube('Rolled lip • '+str(i),[q[i]for q in sections],r,mat,10)
    # Black, continuous hooked lip above a pressure-formed copper chin.
    s.tube('U • compression seal',[p[10]+dz*.004 for p in sections],.022,'iron',12)
    spans=[(.113,.276),(.285,.421),(.428,.572),(.579,.715),(.724,.887)]
    for j,(a,b) in enumerate(spans):
        front=j==2
        loops=[]
        for i in range(23):
            f=i/22.
            u=a+(b-a)*f
            k=flourish(u)
            ease=sin(pi*f)**.77
            h=.125+.02*up+(.027 if top else .066)*k
            lip=(.079+.014*up)+k*(.042 if top else .064)
            low=.064+.021*ease if top else .078+.044*ease+(.044 if front else .026)
            shoulder=.019 if up else .009
            idx=[(-.051,h-.036),(lip-.026,h-.056),(lip,h-.038),(lip+shoulder,h-.013),(lip+.004,h+.008),
                 (lip-.009,h+.031),(lip-.044,h+low*.89),(lip-.078,h+low),(lip-.117,h+low*.846),(-.076,h-.015)]
            loops.append([place(u,x,y)for x,y in idx])
        # Top parts are the turned copper return behind the black or steel beam.
        # Front and rear shells use contrasting, stepped lap joints.
        mat=('belly' if j%2 else 'copper')
        s.loft(('Gantry shoe' if not top else 'Maxillary welt')+' %02d'%j,loops,mat,.004,True)
        s.tube('Rolled jaw return',[r[6] for r in loops],.014,'gold' if up else 'shine',10)
        if up and not top:
            s.tube('Guard piping',[r[3] for r in loops],.014,'old',10)
            s.tube('Recess below bevel',[r[5] for r in loops[2:-2]],.012,'iron',10)
        # Two short peened fasteners and the flat edge of the inset screw.
        for j0 in (4,18):
            u=a+(b-a)*(j0/22)
            p,n=frame(u)
            bolt=loops[j0][4]
            axis=(n+.33*dz).normalized()
            s.disc('Band keeper • seat',bolt,axis,.033,.014,'iron',16,.004)
            s.disc('Band keeper • rivet',bolt+axis*.011,axis,.023,.016,'gold' if up else 'steel',20,.004)
    if not top:
        # A deep arc through the bottom of the jaw. The shank of each
        # removable block rests on this continuous forged seat.
        inside=[place(u,-.152,.06+.058*flourish(u))for u in ts]
        s.tube('Bite seat • inner bearer',inside,.079,'iron',16,up=Z,aspect=.93)
        for d in [-1,1]:
            def part(t):
                u=t if d<0 else 1.-t
                return place(u,.073,.287)
            path=[part(.213+j*.006)for j in range(30)]
            s.tube('Chin groove',path,.029,'polish' if up else 'belly',12)
            s.tube('Chin • polished lip',[p+dz*.02-X*.009 for p in path],.013,'gold' if up else 'shine',10)
    else:
        # Small oval recesses in the dark metal, above the main cutting edge.
        # Spanning the whole arc with a second repeated row made tooth count ambiguous.
        for i in range(5):
            middle=.205+i*.1475
            r=.136 if up else .119
            for t in [middle]:
                p,n=frame(t)
                s.disc('Tension plug',p+n*(r+.003)+dz*.033,n,.041,.023,'iron',16,.004)
                s.bolt(p+n*(r+.016)+dz*.033,n,.027,'polish' if up else 'old','Seal screw',False)
