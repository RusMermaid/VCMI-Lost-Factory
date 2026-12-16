"""Clone the private mod into a fresh disposable QA folder. Never writes to the source or user profile."""
import sys,os,shutil,json,hashlib
from pathlib import Path
if len(sys.argv) not in (4,5):raise SystemExit("chance.py mod_dir new_dir 0|20|30|100 [--try-arc]")
a,b=map(Path,sys.argv[1:3])
rate=int(sys.argv[3]);assert 0<=rate<=100
assert a.resolve()!=b.resolve() and not b.exists()
shutil.copytree(a,b)
p=b/'Content'/'config'/'devourer'/'creatures.json'
data=json.loads(p.read_text(encoding='utf-8'))
assert len(data)==2
for row in data.values():row['abilities']['devouring']['val']=rate
if len(sys.argv)==5:
    assert sys.argv[4]=='--try-arc'
    for row in data.values():row['abilities']['trialArc']={'type':'THREE_HEADED_ATTACK'}
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(rate,hashlib.sha256(p.read_bytes()).hexdigest())
