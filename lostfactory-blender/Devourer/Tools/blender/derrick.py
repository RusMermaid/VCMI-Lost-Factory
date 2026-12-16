"""The lamp hoist is a single luffing truss with a pair of stays.
The stays are wound on the heel drum, led over the crest and terminated by
the adjustable cross-pin at the nose. The lamp is free to swing at that pin.
"""
from shop import *
def geometry(s,up,base,mid,heel,bend,head):
    s.at('15a   Tackle • drum and sheaves','Derrick')
    trim='gold' if up else 'shine'
    body='copper' if up else 'steel'
    metal='polish' if up else 'steel'
    pin='gold' if up else 'chrome'
    # Drum, stepped locking collars, grease grooves and a copper strap. The
    # winding crosses the drum as a continuous helix of dark steel rope.
    s.turn('Hoist drum',base,Y,[(-.212,.225),(-.178,.224),(-.166,.181),(-.137,.161),(.137,.161),(.166,.181),(.178,.224),(.212,.225),(.212,.126),(-.212,.126)],body,56,True,.007)
    for side in (-1.,1.):
        n=Y*side
        s.band('Drum brake',base+n*.182,n,.218,.034,.038,'iron',48,.004)
        s.tor('Drum shoe',base+n*.207,n,.221,.009,trim,44,10)
    # The wraps on each side lead out symmetrically from the midpoint.
    def radial(t):return X*cos(t)+Z*sin(t)
    def angle(n):return atan2(n.z,n.x)
    def normal(a,b,ra,rb):
        unit=(b-a).normalized()
        dr=(ra-rb)/(b-a).length
        return unit*dr+unit.cross(Y)*(1.-dr*dr)**.5
    def wrap(p,r,first,last,offset=0.,steps=12):
        return [p+radial(first+(last-first)*k/steps)*r+Y*(offset*(k/steps-1)) for k in range(steps+1)]
    r=.179
    middle=.15 if up else .14
    outer=.104
    v1=normal(base,mid,r,middle)
    v2=normal(mid,head,middle,outer)
    for side in (-1.,1.):
        n=Y*side
        # Cable carries a slight winding pitch. The outer face of each
        # pulley is built up from machined retaining plates and a bearing.
        a=base+n*.098;b=mid+n*.098;c=head+n*.059
        winding=wrap(a,r,angle(v1)+2.54*TAU,angle(v1),.099*side,105)
        s.tube('Three winds • wire rope',winding,.018,'polish',9)
        path=[winding[-1]]+wrap(b,middle,angle(v1),angle(v2),0.,10)+wrap(c,outer,angle(v2),rad(-63),0.,20)
        last=path[-1]
        end=head-X*.193-Z*.062+n*.071
        path+=[lerp(last,end,.39)-Z*.01,end]
        s.tube('Restrained steel stay',path,.018,'polish',11)
        s.tube('Stay • bright edge',[q+n*.016 for q in path],.004,'old' if up else 'steel',8)
        for main,axis,rad0,depth in [(True,b,middle,.031),(False,c,outer,.027)]:
            s.turn('Rope sheave',axis,n,[(-depth,.76*rad0),(-depth,rad0+.019),(-.018,rad0+.016),(-.016,rad0-.011),(0.,rad0-.019),(.016,rad0-.011),(.018,rad0+.016),(depth,rad0+.019),(depth,.76*rad0)],'belly',52,True,.003)
            for sign in (-1.,1.):
                s.tor('Sheave • wear rim',axis+n*depth*sign,n,rad0+.016,.006,pin,44,8)
        # Little round swage, a clevis and a real lower stop at the nose.
        tip=end+X*.109-Z*.028
        s.cyl('Rope thimble',end,tip,.029,trim,16,.005)
        s.disc('Nose saddle',end,n,.052,.127,'iron',28,.006)
        s.bolt(end+n*.068,n,.032,pin,'Saddle screw',False)
        # Flared cheek straps. Slots between the lattice members stay clear
        # from an elevated battle camera.
        s.at('15b   Tackle • cheeks and clips','Derrick')
        pad=mid+n*.247
        back=(base-mid).normalized();front=(head-mid).normalized();low=(bend-mid).normalized()
        scale=1.12 if up else .926
        face=[(-.122,.119),(-.407,-.231),(-.368,-.326),(-.196,-.226),(-.113,-.412),(-.002,-.414),(.034,-.213),(.418,-.141),(.399,.003),(.079,.139)]
        # Recessed between the chord and the raised axle cap.
        web=[pad+X*x*scale+Z*y*scale-n*.043 for x,y in face]
        s.prism('Crest keeper',web,n*.037,'belly' if up else 'iron',.009)
        s.tube('Crest • rolled guard',[x+n*.037 for x in web[-3:]+web[:2]],.014,trim,10)
        for dx,dz in [(-.323,-.226),(-.069,-.342),(.312,-.073)]:
            v=pad+X*dx*scale+Z*dz*scale
            s.disc('Crest rivet • seat',v,n,.038,.021,'iron',18,.004)
            s.bolt(v+n*.011,n,.025,pin,'Crest rivet',False)
        center=head+n*.122
        edge=[(-.37,-.051),(-.294,-.107),(.052,-.111),(.102,-.056),(.107,.069),(.048,.125),(-.236,.079),(-.321,.071)]
        patch=[center+X*x+Z*z for x,z in edge]
        s.prism('End bracket',patch,n*.032,'belly' if up else 'polish',.008)
        s.tube('Visible edge of end casting',[v+n*.032 for v in patch[4:]],.011,trim,10)
        s.bolt(center-X*.246+n*.033,n,.038,pin,'Tie bolt')
        # A true pivot for the ram clevis, fitted over the pin at the end
        # of the moving rod. It sits roughly halfway along the rear slope.
        topA=base+n*.26;topB=mid+n*.188
        support=lerp(topA,topB,.531)
        mount=support+n*.108
        line=(mid-base).normalized()
        s.beam('Lift • welded pad',support-line*.159+n*.046,support+line*.155+n*.046,.061,.157,'old' if up else 'iron',.014,n,.071,.172)
        s.disc('Lift • transverse gudgeon',mount,n,.078,.217,metal,36,.008)
        s.tor('Lift • outer ring',mount+n*.088,n,.071,.017,trim,34,9)
        s.disc('Lift • locking boss',mount+n*.109,n,.069,.029,metal,32,.004)
        s.bolt(mount+n*.123,n,.044,trim,'Lift • ram screw',False)
        for d in (-1.,1.):
            s.bolt(support+n*.077+line*d*.115,n,.026,pin,'Lift • pillow bolt',False)
        # One polished raised lip on a darker web on the upper chord.
        q0=mid+n*.19;q1=head+n*.105
        axis=(q1-q0).normalized()
        out=axis.cross(n)*side
        p=lerp(q0,q1,.083)+n*.042+out*(.041 if up else .025)
        q=lerp(q0,q1,.894)+n*.041+out*(.041 if up else .025)
        s.beam('Dark web in rolled channel',p-out*.034,q-out*.034,.025,.061,'old' if up else 'iron',.004,n)
        s.beam('Hoist channel • front edge',p,q,.033,.02,trim if up else 'steel',.004,n)
        for d in (.084,.25,.53,.787,.906):
            v=lerp(p,q,d)+n*.016-out*.034
            s.disc('Flush channel rivet',v,n,.016,.011,trim if up else 'chrome',12,.003)
        s.at('15a   Tackle • drum and sheaves','Derrick')
    # A captive pin runs through both cheeks. The lamp hangs from the
    # central relieved channel and can be adjusted independently.
    s.band('Clevis bush',head,Y,.11,.063,.027,'iron',48,.004)
    for d in (-1,1):
        s.tor('Bearing ring',head+Y*d*.029,Y,.107,.009,pin,44,9)
    s.at('15   Riveted lattice boom','Derrick')
