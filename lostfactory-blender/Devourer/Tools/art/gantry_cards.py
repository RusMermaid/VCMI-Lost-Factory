"""Native and sixfold plate of the four custom building icons."""
from pathlib import Path
import argparse
from PIL import Image
from coppersmith import Card,IVORY,GOLD,COPPER,WASH,SMOKE

def draw(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    board=Card(2224,1428)
    board.heading('The assembly line','Town Hall and campaign artwork at 6× and 1×','VCMI 1.8   /   PIXEL ART')
    raw=Image.new('RGBA',(2*150+58*2+12*3,70))
    at=0
    for i,(tag,label,unit) in enumerate([('Gantry','Gantry','Devourer'),('Gantry-Up','Upgraded Gantry','Copperjaw')]):
        y=253+i*548
        board.txt(68,y,label,34,IVORY,'Serif')
        board.txt(968,y,unit,23,GOLD,'Sans','rm')
        board.txt(1032,y,'Campaign',26,IVORY,'Serif')
        board.txt(1444,y,'Native size',24,WASH)
        board.rule(68,y+32,2154)
        for k,wh,left,right in [('hall',(150,70),518,1519),('bonus',(58,64),1206,1667)]:
            im=Image.open(folder/(tag+'-'+k+'.png'))
            assert im.size==wh and im.mode=='RGB'
            board.art(im,left,y+280,6,True)
            board.art(im,right,y+127,1,True)
            raw.paste(im,(at,(70-im.height)//2))
            at+=im.width+12
        board.txt(1444,y+220,'150 × 70',21,SMOKE,'SansMono')
        board.txt(1640,y+220,'58 × 64',21,SMOKE,'SansMono')
        board.rule(1444,y+272,2154,False)
        board.txt(1444,y+324,'Press and conveyor' if not i else 'Twin stacks and flywheel',31,IVORY,'Serif')
        first='The amber lantern rides up to the doors.' if not i else 'The new drive sits to the right of the doors.'
        last='Follow the copper hoods above the steps.' if not i else 'Gold edging picks out the hoods and bearings.'
        board.txt(1444,y+384,first,24,WASH,maxw=681)
        board.txt(1444,y+426,last,24,WASH,maxw=681)
    board.foot('The close view catches the lantern on the ascent. The full-height tile shows it at the foot of the escalator.')
    board.write(out/'Gantry-Cards.png')
    assert at-12==raw.width
    raw.save(out/'Gantry-Icons-1x.png',optimize=True)
    for k in [0,1]:
        for ident,x0,n,mid,h in [('hall',k*232,150,518,70),('bonus',k*232+162,58,1206,64)]:
            target=raw.crop((x0,(70-h)//2,x0+n,(70+h)//2)).convert('RGB')
            y=533+548*k
            seen=board.pic.crop((mid-n*3,y-h*3,mid+n*3,y+h*3))
            assert target.resize((n*6,h*6),Image.Resampling.NEAREST).tobytes()==seen.tobytes()
    print('PASS native and enlarged crops',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path,help='Folder Content/Sprites/devourer/works')
    p.add_argument('out',type=Path)
    draw(**vars(p.parse_args()))
