"""Run python -B audit.py from the extracted kit. Uses the standard library.
All paths and file digests refer to this directory. The original manifest
is never updated, so an artist can also use this to find edits.
"""
from pathlib import Path
from hashlib import sha256
import sys
def audit(root):
    original={}
    for line in (root/'Files.sha256').read_text(encoding='utf8').splitlines():
        checksum,path=line.split('  ',1)
        if not len(checksum)==64 or not all(c in '0123456789abcdef' for c in checksum):
            raise ValueError('Invalid manifest line')
        if not (root/path).resolve().is_relative_to(root) or path in original:
            raise ValueError('Invalid location')
        original[path]=checksum
    present={q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and
             '__pycache__' not in q.parts and q.name not in ('Files.sha256','.DS_Store','Thumbs.db')}
    changed=sorted(f for f,h in original.items() if f in present and
                   sha256((root/f).read_bytes()).hexdigest()!=h)
    missing=sorted(set(original)-present)
    extra=sorted(present-set(original))
    for word,items in [('Edited',changed),('Missing',missing),('Added',extra)]:
        for filename in items:print(word,filename)
    print(len(original)-len(changed)-len(missing),'of',len(original),'recorded files match SHA-256')
    return not changed and not missing
if __name__=='__main__':
    sys.exit(0 if audit(Path(__file__).resolve().parent) else 1)
