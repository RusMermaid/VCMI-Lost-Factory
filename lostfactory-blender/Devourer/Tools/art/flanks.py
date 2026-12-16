"""Juxtapose the near and far sides using real turntable plates."""
import sys,json
from pathlib import Path
from PIL import Image, PngImagePlugin
src,dst=map(Path,sys.argv[1:3])
def proof():
    sheet=Image.new('RGB',(1792,1792))
    for j,u in enumerate(['Devourer','Copperjaw']):
        for i,a in enumerate([0,92]):
            p=src/u/('%03d.png'%a)
            card=Image.open(p)
            assert card.size==(896,896)
            sheet.paste(card,(896*i,896*j))
    meta=PngImagePlugin.PngInfo()
    meta.add_text('Title','Devourer and Copperjaw | Both sides')
    meta.add_text('Description','Two camera positions in each full 3D scene. Original private fan work for RusMermaid.')
    dst.parent.mkdir(parents=True,exist_ok=True)
    sheet.save(dst,pnginfo=meta)
    assert Image.open(dst).size==(1792,1792)
if __name__=='__main__':proof()
