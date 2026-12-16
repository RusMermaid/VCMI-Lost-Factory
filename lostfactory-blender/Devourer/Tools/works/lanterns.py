"""Casting bays, transfer car and lantern delivery on the Gantry.
The travelling load uses the same optics.lamp generator as the creature.
Dimensions follow the wider scale used for the architecture.
"""
from shop import *
import math
from math import cos,sin,pi
import optics

# The casing and small saddle move as one delivery.
SCALE=2.589
HOOK=V((0.,0.,.328+.47*SCALE))
def ease(x):
    x=max(0.,min(1.,x))
    return x*x*(3.-2.*x)
def unit_lamp(m,up,point,bone):
    # Reuse our actual six-pane cage, rolled bail, canopy and vent tooling.
    # Work in a temporary builder so none of the unit rig is imported.
    temp=Shop(m.scene,{},1)
    optics.lamp(temp,up,Z*.838)
    keys={'polish':'seam','wick':'ember','vermilion':'pane','filament':'lamp',
          'iron':'seam','steel':'nickel','copper':'copper','shine':'shine','gold':'gold'}
    for (group,parent,name,mat,bev,smooth),items in temp.parts.items():
        key=('09  Unit lamp and travelling shoe',bone,'Cargo • '+name,keys[mat],bev*SCALE,smooth)
        for vs,fs in items:
            m.parts[key].append(([point+V(v)*SCALE for v in vs],fs))
    assert len(temp.bound)==1
    source,_=temp.bound[0]
    source.location=point+source.location*SCALE
    source.data.energy=48.0 if up else 51.0
    source.data.shadow_soft_size=.36
    source.data.color=(1.,.301,.053)
    source.name='Freight • glow inside the globe'
    source.data.name='Freight • warm spill'
    temp.collections[temp.group].objects.unlink(source)
    m.link(source,bone,'09  Unit lamp and travelling shoe')
    for group in temp.collections.values():
        if not group.objects:bpy.data.collections.remove(group)
    return source

def cradle(m,up,a,name="Unit lantern"):
    c=a+HOOK
    body='copper' if up else 'bronze'
    edge='gold' if up else 'nickel'
    m.bone(name,c,c+Z*.44,'Hull','Lamp')
    m.at('09  Unit lamp and travelling shoe',name)
    light=unit_lamp(m,up,c,name)
    # The slotted carrier foot is guided by two bronze rails in both ports.
    bed=a+Z*.053+Y*.11
    m.block('Moving saddle',bed,(1.978,.531,.081),'steel',.021)
    m.block('Tray sole',bed+Z*.093-Y*.099,(1.533,.552,.144),body,.029)
    m.turn('Spun collar',bed-Y*.11,Z,[(.071,.349),(.134,.452),(.207,.461),(.284,.293),(.329,.249)],'seam',32,False,.016)
    m.band('Pin collet',bed-Y*.11+Z*.268,Z,.342,.086,.118,edge,28,.012)
    for k in [-1,1]:
        m.block('Clamp',bed+X*k*.797+Z*.091,(.207,.472,.114),edge,.023)
        m.bolt(bed+X*k*.803+Z*.14,Z,.088,'steel','Clamp bolt',False)
    m.parent='Hull'
    return light
