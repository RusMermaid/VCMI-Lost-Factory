"""Pack an exact private copy of the 50-part inspection board without executing HTML."""
from pathlib import Path
import sys,base64,hashlib,json,csv,itertools
directory=Path(sys.argv[1])
review=Path(sys.argv[2])
source=Path(sys.argv[3])
# The final uncovered game view stays in the separate owner's copy.
reference=source.read_bytes()
assert hashlib.sha256(reference).hexdigest()=='0eef5b86d2e6d4085bfc55f9cdba45bef80b61f1707abebe6b5f63a373b8ffc1'
data=json.loads(reference.split(b'const pack=',1)[1].split(b';\n',1)[0])
serial=(directory/'Overlay/art.ids').read_bytes()
live=(directory/'Overlay/game.ids').read_bytes()
visits=json.loads(review.read_text(encoding='utf8'))
with (directory/'Layers/Registration.csv').open('r',encoding='utf8') as f:
    steps=[int(r['visit'])-1 for r in csv.DictReader(f)]
assert len(serial)==len(live)==322048 and len(steps)==50
assert bytes(steps[v]for v in serial)==live
packed=bytearray()
for v,group in itertools.groupby(serial):
    packed.append(v);packed.extend(sum(1 for q in group).to_bytes(2,'little'))
encode=lambda buf:base64.b64encode(buf).decode('ascii')
card=dict(ink='data:image/png;base64,'+encode((directory/'Full.png').read_bytes()),end=data['end'],mask=encode(packed),map=steps,images=[r['panel_rgb_sha256']for r in visits])
result=Path(__file__).with_name('board.html').read_bytes().replace(b'/*DATA*/',json.dumps(card,separators=(',',':')).encode('ascii'))
assert result==reference, 'The drawing or records changed. Use a new proof for edited artwork.'
with (directory/'Copperjaw-Puzzle.html').open('xb') as f:f.write(result)
print('PASS paired reveal viewer',hashlib.sha256(result).hexdigest())
