"""Original 32 by 32 portraits, inked directly on the Heroes creature grid.

Digits are steel, lowercase is copper and capitals are yellow metal. X is
painted white. The six other colours in each detail are for glass and slime.
A dot leaves the underlying pixel alone. No raster is sampled by this module.
"""
import json
from pathlib import Path
from PIL import Image
import numpy as np
BASE=Path(__file__).resolve().parents[1]/'blender'

def shade_table():
    bronze=json.loads((BASE/'copper.json').read_text())
    gold=[c['srgb']for c in json.loads((BASE/'gold.json').read_text())]
    shades={
      '0123456789':'050506 131113 222124 373538 565354 747474 929396 b5b7bc d6d9db f4f6ff'.split(),
      'abcdefghijkl':[bronze[k] for k in (0,3,5,7,9,12,15,17,19,22,25,26)],
      'ABCDEFGHIJKL':[gold[k] for k in (0,3,5,7,11,15,19,22,25,27,29,31)],
      'rstuvwx':'1f2107 46530d 717e10 99ad15 bbc72c e4f55b f5ffbd'.split(),
      'RSTUVWXY':'551201 922106 cc4200 f4760b ffb331 fff59d fffeff ffc58a'.split()}
    table={}
    for letters,values in shades.items():
        assert len(letters)==len(values)
        for k,rgb in zip(letters,values):
            table[k]=tuple(bytes.fromhex(rgb))+(255,)
    return table

def portrait(up):
    s=Image.new('RGBA',(32,32))
    lut=shade_table()
    def block(x,y,rows,translate=''):
        if translate:table=str.maketrans(*translate)
        for v,line in enumerate(rows.strip('\n').splitlines()):
            t=line.strip()
            if translate:t=t.translate(table)
            for u,ink in enumerate(t):
                if ink=='.':continue
                if ink=='_':
                    if 0<=x+u<32 and 0<=y+v<32:s.putpixel((x+u,y+v),(0,0,0,0))
                else:
                    assert 0<=u+x<32 and 0<=v+y<32,(x+u,y+v,t)
                    s.putpixel((u+x,y+v),lut[ink])
    # Rear cowl, the bolted bed and the arc of the jaws. The cut is grounded
    # at the bottom of the portrait just like a bust, never floating in space.
    block(0,7,"""
    .......0211211311331000
    .....1348BFIIC4gkjjigda0
    ...135ciIIFKIfjljkkjgfca
    ..146hDKKJGIdhiklkjjhgfdcb
    .02hjEHIJHGdicjgiihefgihgfc
    023liEGHGGDcegidfgjigFdc2210
    03egiDEFFFDcdceeb000011010000
    1deb10BCEDDb10000111000100100
    2fc002101210001020001110100
    1a002443222112200122200100
    200135553200111001000010
    200245332100012010000
    2002333221100021000
    0001222210001100120
    0101122111000010000110100000
    21102434211001001001000100110
    2dabb1335211001010020001102100
    2eihed0bc52231011212100012000
    36gkd20bcb2245341100221233000
    57ifd01ecfb00333755554444300
    7233103ffcba011032244666530
    313da2ffecdaa010cbbbba1100
    45ecd0cbabba01001dca0010
    13gfd1013213502011b0000
    28ifec14557844110cda
    """, ('EFGHIJghij','FGHIJKFGHI') if up else '')
    # Foreshortened shoulder and lower steam line
    block(0,25,"""
    0442a1b01cccb0
    0cki753402edcb0
    dkj732220affdc0
    f813430210bgfba0
    4226523100afcba0
    112361200115e400
    41a1210cde2533310
    """,('578','EHI') if up else '')
    # Exposed side gear and the drive pin. The upper drive link leads to the
    # edge of the black lip, leaving room for the open mouth in the middle.
    block(6,15,"""
    .........05431
    .....024563310
    ...027755420
    .1366422100
    024321000
    0155410
    0443420
    1501310
    0433210
    0222100
    .000210
    """, ('34567','cEFIJ') if up else '')
    # Teeth form a single alternating row in the base design. Dark roots sit
    # inside the rim. Each bright bevel narrows to a one-pixel tip.
    steel='01346789'
    gilt='0CEGHIJK'
    for x,y,metal in ((12,18,0),(16,17,1),(20,15,0),(24,14,1)):
        block(x,y,"""
        1330
        6873
        .9831
        .6731
        ..43
        ...1
        """,(steel,gilt) if up or metal else '')
    block(27,14,"""
    1300
    .763
    .4810
    ..630
    ..41
    ..3
    """,(steel,gilt) if up else '')
    for x,y,metal in ((13,21,1),(17,22,0),(21,22,1),(25,21,0)):
        block(x,y,"""
        ...3
        ..43
        ..73
        .784
        5983
        3541
        """,(steel,gilt) if up or metal else '')
    block(10,24,"""
    130
    251310
    046673320
    a023457643220....11
    .0bbc234567665667510
    ....cedb12233344310
    ......bbddddccba00
    .........000000
    """, ('234567','112345') if up else '')
    block(11,12,"""
    .............11324
    ..........1424565531
    .......023574322430
    .....13474321100
    ...1464711100
    243442010
    23210
    100
    """, ('23456','11234') if up else '')
    # Thick shoulders of the seam and the focused glass eye, one pixel of
    # brilliant enamel backed by amber and a cool turned retaining ring.
    block(12,7,"""
    .a0000
    0267841
    173SS52
    12VXS30
    .2UU320
    ..2431
    """, ('3457','3EFH') if up else '')
    if up:
        block(0,12,"""
        .bgGBb00
        2hIicFa1
        3HC1cGFb0
        1F27Bbi70
        3d5jDDe50
        3c0BEa420
        3521E0c10
        0Gg522H20
        0bGHCeg1
        .00FCb0
        """)
        block(11,18,"""
        .T
        1U1S
        STS
        ..R
        """)
        block(9,20,"""
        .FGF1
        fiBhc
        DC1ID
        cj4B1
        1e1a0
        """)
        block(2,22,"""
        1bc1
        dgc14j
        cFIEd1
        113411
        """)
    else:
        block(0,12,"""
        .25a7531
        17tsrs320
        5xvwvutr4
        6Xvuuvus3
        4wsvwvt31
        3vttvwt21
        2sutuvs41
        14ruus310
        01345310
        .0bbb10
        """)
    # Stacks and their small support bracket
    block(0,2,"""
    ....1110
    ...289630
    ...132310
    24532520
    79735171
    24216351
    1b51c7ba0
    026310
    02410
    """,('23679','BDEHI') if up else '')
    # Lift boom has its own negative space, two diagonal webs and a hook.
    block(5,0,"""
    .........13100
    ........17554331000
    .......16631456544331000
    ......1641261020222434310
    .....1632210..2....1125630
    ....1620231....1......0120
    ...1620630
    ..1646200
    .027410
    125310
    3421
    """, ('1234567','1abcgIJ') if up else '')
    block(26,4,"""
    .03140
    ..020
    .dhfd0
    .TSjS0
    .fWVe0
    .eXWg0
    .cVUd0
    .bcfd0
    ..020
    """,('bcdfhjk','BDEGHIK') if up else '')
    # Open the side-elevation profile at the lower hinge. Some subsurface
    # jaws meet this rail but the foreground runs in front of it.
    block(3,23,"""
    ........451
    .c21101.542
    .b66532.343
    cb432021.46
    b0523210b04
    .2b2120..00
    """, ('3456','CFGH') if up else '')
    block(13,7,"""
    ..1b220
    267941f
    72UW23c
    1WXXT1c
    1VTS11
    .2421
    """,('34679','BEGIJ') if up else '')
    if up:
        # Copper quadrants on opposite sides of the sight. A polished gold
        # rib catches the same light as the bracket of the steam chest.
        block(6,8,"""
        .............ikifb
        ....hkK......gkjgb
        ...FIKL......cikjigb
        fgILLKH......GIIKIGig
        1FGKHIhi....FGHIHIdd
        .eIIGfedd..dcabceeeED
        ..1Ghfcdbaabc..
        """)
        block(0,12,"""
        .fKIHfe0
        hJKIgGIC0
        HG1bBaeJ1
        Hb2fG2eIb0
        Ge3fi2aIC0
        Dd1F1cKHb0
        CiC2chF22
        2GghgC3f
        .CDIGd1F
        .0ADEdhG
        """)
        block(0,22,"""
        2ebdhjf351Ie02
        dfhIKIHbCD354c0
        chIGIjgAFFdiFc1
        1bc2de2Ie132Id0
        bfgIJI1dC3bgEBd
        gkHHdC3aB1cGBA11
        iHg2aEe1EbeHDBcbI
        EcbFD21bCbejHBddehc
        1BdEG11CdceeFB11dfghdcbb
        EhhGd1dC1bCFebA1bbdgedcba0
        """)
        block(9,2,"""
        .....JhIHIHIikg
        ....Ihf..bg..dGHGghge
        ...Igeb........cCje
        ..IcBd
        .GheGG
        GidIa
        IHGd
        jcb
        """)
        block(0,3,"""
        ...gIJEd
        ...1bCb
        dGEBhbC
        iJGeGdHe
        bCBbCCc
        2dHd.G
        1diG
        """)
        block(20,12,"""
        ....FEFj
        ..FHIkJhGD1
        .I3dD3..1...
        """)
        block(21,28,"""
        .112553322
        fefdgiIge
        chgiHFdb
        ..da..
        """)
    else:
        block(6,9,"""
        ....glg......hhifd
        ...ifKJ......edgjhig
        gegKJIh......hdjigfed
        .aHIGedh....ikkiegb
        .ahgfedcba.dbcba
        .01hgbbb22
        """)
        block(0,21,"""
        231eg20
        agjigbb
        dgjihbg
        gikihed2
        75221ab87
        1ehj76154a
        gkjgf32230
        ifd63435210
        713476202fijgdc1
        11biE1113cidi543bb
        34hfg2223cfgdkecgha
        """)
        block(15,29,"""
        ..cchijijigfgg
        ....bceghfeg
        """)
    # One pixel of light at the tooth points and into the joint, so that
    # the lower row can be counted against the black throat.
    block(14,22,"""
    ..E...2...D...6
    .IH...5..GH..84
    .JG..73..HE..95
    .IG..84..KI..83
    ..C..72..HF..63
    """,('23456789','BCDEGIJK') if up else '')
    if up:
        block(0,13,"""
        ..IGHee
        .H30cAeI
        .F1iF1eJ
        .E1gi1aI
        .F2H14dI
        .F31dgG2
        .JHjgG1
        .EHIHc
        """)
        block(9,22,"""
        1hHc
        G45D
        F12I
        eGHE
        """)
    else:
        block(10,22,"""
        3562
        7315
        4216
        2563
        """)
    # Blend adjacent midtones within the covered area. The glass, edges and
    # bright metal glints retain their full value on this one-pixel grid.
    src=np.asarray(s,'f')
    light=src[...,:3]@np.array([.24,.62,.14])
    pad=np.pad(src,((1,1),(1,1),(0,0)),mode='constant')
    acc=np.zeros_like(src)
    norm=np.zeros_like(light)
    for x,y in [(0,1),(1,0),(2,1),(1,2)]:
        other=pad[y:y+32,x:x+32]
        weight=(other[...,3]>0).astype('f')
        acc+=other*weight[...,None]
        norm+=weight
    mid=np.maximum(0.,np.minimum(1.,np.minimum((light-11)/63.,(227.-light)/60.)))
    amount=mid*(.413 if up else .377)
    out=src+amount[...,None]*(acc/np.maximum(norm[...,None],1)-src)
    luma=out[...,:3]@np.array([.24,.62,.14])
    value=np.interp(luma,[0,11,36,78,121,166,213,255],
        [6,21,49,90,125,161,211,255] if up else [2,12,38,78,119,164,214,255])
    chroma=(out[...,:3]-luma[...,None])*np.minimum(1.20,(value+20.)/(luma+20.))[...,None]
    out[...,:3]=np.clip(np.rint(value[...,None]+chroma),0,255)
    # Return the lit copper and gold strokes to their genuine colour stops.
    # Metalled edges over a dissimilar background keep their mixture.
    from swatch import GOLD,COPPER,WEIGHTS
    for alphabet,register in [('ABCDEFGHIJKL',GOLD),('abcdefghijkl',COPPER)]:
        ink=np.zeros_like(light,dtype=bool)
        for key in alphabet:ink|=(src==lut[key]).all(axis=-1)
        axis=register@WEIGHTS
        idx=np.searchsorted(.5*(axis[1:]+axis[:-1]),value)
        out[...,:3][ink]=register[idx][ink]
    out[...,3]=src[...,3]
    return Image.fromarray(out.astype('uint8'))
if __name__=='__main__':
    import sys
    d=Path(sys.argv[1]);d.mkdir(parents=True,exist_ok=True)
    for i,k in enumerate(['devourer','copperjaw']):
        portrait(bool(i)).save(d/(k+'-small.png'))
