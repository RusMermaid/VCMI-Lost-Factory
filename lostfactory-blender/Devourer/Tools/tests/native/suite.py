# SPDX-License-Identifier: GPL-2.0-or-later
"""Exercise an existing unmodified Linux VCMI build in new private XDG directories.
The checker binary is compiled separately by compile.py. The mod, HotA and
retail inputs are used read-only. Never run against a live game's profile.
"""
from pathlib import Path
import sys,tempfile,subprocess,os,json,shutil,argparse,hashlib,re
HERE=Path(__file__).resolve().parent
CASES={
    'traits':[('stock','traits'),('normal','traits','revised'),('bare','traits','revised')],
    'registry':[('stock','works'),('normal','works','art')],
    'forced':[('zero','roll','0'),('full','roll','100')]+[('full',k)for k in
              ('all','limits','edge','hazards','placement','weaken','mines','extra','removal')],
    'continuity':[('full','continuity')],
    'concurrent':[('full','concurrent')],
    'venom':[('stock','venom','stock'),('normal','venom','normal')],
    'durations':[('full','durations')],
    'mass':[('full','mass')],
    'landing':[('full','landing')],
    'roster':[('full','roster')],
    'carry':[('full','carry')],
    'exchange':[('stock','exchange','200','original'),('normal','exchange','200','overlay')],
    'front':[('normal','formation','750')],
    'response':[('normal','response','200')],
    'approach':[('normal','approach','200')],
    'normal':[('normal','rates'),('normal','split')],
    'art':[('normal','art')],
}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def runtime_files(folder):
    # Copy only the mod. Never stage repository metadata or Blender work in tests.
    files=[folder/'mod.json']
    for name in ('Content','screenshots'):
        files.extend(p for p in (folder/name).rglob('*') if p.is_file())
    return sorted(files)

def digest(folder):
    data=hashlib.sha256()
    for file in runtime_files(folder):
        data.update(file.relative_to(folder).as_posix().encode())
        data.update(bytes.fromhex(sha(file)))
    return data.hexdigest()

def write(file,obj):
    file.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')

def context(a,base,mode):
    root=base/mode
    modfolder=root/'data/vcmi/Mods'
    cfg=root/'config/vcmi'
    env=dict(os.environ)
    for var,sub in [('HOME','home'),('XDG_CONFIG_HOME','config'),('XDG_DATA_HOME','data'),('XDG_CACHE_HOME','cache'),
                    ('XDG_RUNTIME_DIR','run'),('XDG_STATE_HOME','state'),('TMPDIR','tmp')]:
        (root/sub).mkdir(mode=0o700,parents=True)
        env[var]=str(root/sub)
    cfg.mkdir(exist_ok=True)
    modfolder.mkdir(parents=True)
    (modfolder.parent/'Data').symlink_to(a.data,target_is_directory=True)
    (modfolder/'hota').symlink_to(a.hota,target_is_directory=True)
    mods=['core','vcmi','hota']
    if mode!='stock':
        mods.append('lostfactory')
        replica=modfolder/'lostfactory'
        for src in runtime_files(a.mod):
            dst=replica/src.relative_to(a.mod)
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,dst)
        assert digest(replica)==digest(a.mod)
        if mode in ('full','zero'):
            file=replica/'Content/config/devourer/creatures.json'
            config=json.loads(file.read_text(encoding='utf8'))
            assert len(config)==2
            for unit in config.values():
                unit['abilities']['devouring']['val']=100 if mode=='full' else 0
            write(file,config)
            diff=[p for p in runtime_files(a.mod) if sha(replica/p.relative_to(a.mod))!=sha(p)]
            assert len(diff)==1 and diff[0].name=='creatures.json'
    write(cfg/'modSettings.json',dict(activePreset='default',presets={'default':dict(mods=mods,settings={'hota':{'factory.bonuses icons':False}} if mode=='bare' else {})}))
    write(cfg/'settings.json',dict(general=dict(language='english'),launcher=dict(setupCompleted=True,updateOnStartup=False,autoCheckRepositories=False)))
    env.update(SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',LANG='C.UTF-8',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
        MARKS='1',CARDS='1',GANTRY_ART='1',LD_LIBRARY_PATH=str(a.engine)+os.pathsep+env.get('LD_LIBRARY_PATH',''))
    return env

def trait_case(a,mode,lines,baseline):
    """Compare every serialized bonus with stock. Icons and captions are UI.
    Only two Skeleton Transformer entries may leave the non-7B roster."""
    from collections import Counter
    data='\n'.join(lines)
    enabled='OK (hota.factory.bonuses icons)' in data
    assert enabled==(mode!='bare'),(mode,enabled)
    assert not any('Error:' in line and 'devourer/' in line.lower() for line in lines)
    assert not any('Data in lostfactory is invalid' in line for line in lines)
    units=[x for x in lines if x.startswith('REGULAR ')]
    values=[json.loads(x)for x in re.findall(r'^TRAIT (\{.*?^\})',data,re.M|re.S)]
    assert len(units)==19 and len(values)>150
    seven={'hota.factory:hotaDreadnought','hota.factory:hotaJuggernaut'}
    co={'hota.factory:hotaCouatl','hota.factory:crimsonCouatl'}
    stats={x.split()[1]:x for x in units if x.split()[1] not in seven}
    assert len(stats)==17
    details=Counter()
    icons=Counter()
    conversion=0;local=Counter()
    for obj in values:
        owner=obj['creature'];kind=obj['type']
        icon=obj.pop('customIcon','')
        actual=obj.pop('resolved','')
        obj.pop('description','')
        if icon:assert actual==icon
        if owner in co and kind=='SKELETON_TRANSFORMER_TARGET':
            assert mode=='stock' and obj['subtype']=='core:boneDragon'
            conversion+=1
            continue
        if icon.startswith('devourer/'):
            assert not obj['hidden']
            assert (a.mod/'Content/Sprites'/(icon+'.png')).is_file()
            local[(owner,kind,icon)]+=1
        if kind in ('KING','FLYING','MECHANICAL','SHOOTER','RANGED_RETALIATION','BLOCKS_RETALIATION'):
            icons[owner,kind,actual]+=1
        if owner in seven:continue
        details[json.dumps(obj,sort_keys=True)]+=1
    assert conversion==(2 if mode=='stock'else 0)
    if mode=='stock':
        assert not local
        baseline.update(stats=stats,details=details,icons=icons)
    else:
        assert baseline['stats']==stats
        assert baseline['details']==details,(baseline['details']-details,details-baseline['details'])
        cfg=a.mod/'Content/config/devourer'
        patches=[json.loads((cfg/(k+'.json')).read_text())for k in ('creatures','factory')]
        expected=Counter()
        inherited={'mechanical':'MECHANICAL','canFly':'FLYING','KING_1':'KING'}
        for table in patches:
            for k,u in table.items():
                for name,e in u['abilities'].items():
                    if not e or 'icon' not in e:continue
                    bonus=e.get('type') or inherited[name]
                    expected[k,bonus,e['icon'].removesuffix('.png')]+=1
        assert expected==local and expected.total()==14,(expected-local,local-expected)
        # Compare the results of icon lookup for the usual abilities. Borrow
        # the owner's two existing marks only on creatures with these traits.
        if mode=='normal':
            wanted=Counter()
            count=0
            for (unit,kind,image),n in baseline['icons'].items():
                if unit in co and kind=='FLYING':
                    image='devourer/Flying'
                    count+=n
                if unit in (seven | {'hota.factory:automaton','hota.factory:sentinelAutomaton'}) and kind=='MECHANICAL':
                    image='devourer/Mechanical'
                    count+=n
                if unit in (co | seven) and kind=='KING':
                    image='devourer/King'+('1' if unit in co else '3')
                    count+=n
                wanted[unit,kind,image]+=n
            assert count==10 and icons==wanted,(count,icons-wanted,wanted-icons)
    return (f"ROSTER {mode} Factory optional icons {enabled}, {len(stats)} non-7B and control stat lines, "
            f"{details.total()} gameplay entries, {local.total()} local icon assignments, Couatl special targets {conversion}")

def run(a):
    for k in ('engine','checker','data','hota','mod','dest'):
        setattr(a,k,getattr(a,k).resolve())
    assert (a.engine/'vcmiclient').is_file() and a.checker.is_file()
    assert (a.hota/'mod.json').exists() and (a.mod/'mod.json').exists() and a.data.is_dir()
    assert all(not a.dest.is_relative_to(directory)for directory in [a.hota,a.data,a.engine,a.mod])
    a.dest.mkdir(mode=0o700,parents=True,exist_ok=False)
    before=digest(a.mod)
    trait_baseline={}
    report={'mod_tree_sha256':before,'checks':[],'assertion_groups':0}
    cases=[case for group in a.groups for case in CASES[group]]
    assert len(set(cases))==len(cases)
    with tempfile.TemporaryDirectory(dir=a.dest)as directory:
        env={}
        for mode,*args in cases:
            if mode not in env:env[mode]=context(a,Path(directory),mode)
            name='-'.join([mode,*args])
            log=a.dest/(name+'.txt')
            cmds=[str(a.checker),*args]
            if args[0]=='art':
                cmds.append(str(a.dest/'Decoded'))
            print('Run',name,flush=True)
            with log.open('xb')as fp:
                test=subprocess.run(cmds,cwd=a.engine,env=env[mode],stdout=fp,stderr=subprocess.STDOUT,timeout=7200)
            lines=log.read_text(encoding='utf-8',errors='replace').splitlines()
            counts=[i for line in lines if (i:=re.fullmatch(r'PASS COUNT (\d+)',line))]
            if test.returncode!=0 or len(counts)!=1 or int(counts[0].group(1))<1:
                raise RuntimeError(name+' failed. See '+str(log)+'\n'+'\n'.join(lines[-9:]))
            n=int(counts[0].group(1))
            summary=[x for x in lines if x.startswith(('PASS ','CHOICE ','LANDING ','RESUMED ','MASS ','EXCHANGE ','DURATION ','POISON ','ROLLS ','CARRY ','ROSTER ','REBORN ','RESPONSE ','APPROACH ','FORMATION ','RATE ','BIAS ','ODDS ','SURFACE ','MASK ','DISTRIBUTION ','STATS ','OUTDOOR '))]
            if args[0]=='art':
                pixel=[sys.executable,'-B',str(HERE.parent/'pixels.py'),str(a.mod/'Content/Sprites/devourer'),str(a.dest/'Decoded')]
                if a.manifests:pixel+=['--manifests',str(a.manifests.resolve())]
                extra=subprocess.check_output(pixel,env=env[mode],text=True)
                summary+=extra.splitlines()
                assert len(list((a.dest/'Decoded').glob('*.bin')))==736
            if args[0]=='traits':
                entry=trait_case(a,mode,lines,trait_baseline)
                summary.append(entry);summary.extend(l for l in lines if l.startswith('FLYER '));print(entry,flush=True)
            if args[0]=='rates':
                assert sum(1 for x in lines if x.startswith('RATE '))==2
            if args[0]=='works':
                reg=[x for x in lines if x.startswith(('OUTDOOR ','SURFACE ','MASK '))]
                rows=[x for x in lines if x.startswith("FACTORY_ROW ")]
                summary+=rows+[x for x in lines if x.startswith('MANUFACTORY ')]
                assert len(rows)==8
                if mode=='stock':old=reg;original=rows
                else:
                    assert old==reg and len(reg)==6
                    assert [n for n in range(8)if original[n]!=rows[n]]==[3]
                    assert rows[3]=='FACTORY_ROW 4 lostfactory:glider lostfactory:sapperGlider'
            report['checks'].append(dict(name=name,count=n,log_sha256=sha(log),summary=summary))
            report['assertion_groups']+=n
            write(a.dest/'Native-results.json',report)
            print('PASS',name,n,flush=True)
    assert digest(a.mod)==before
    print('PASS',len(cases),'runs,',report['assertion_groups'],'test groups. Mod source unchanged.',flush=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Please enable assertions')
    p=argparse.ArgumentParser(description=__doc__)
    for n in ['engine','checker','data','hota','mod','dest']:p.add_argument(n,type=Path)
    p.add_argument('--manifests',type=Path)
    p.add_argument('--groups',nargs='+',choices=sorted(CASES),default=list(CASES))
    run(p.parse_args())
