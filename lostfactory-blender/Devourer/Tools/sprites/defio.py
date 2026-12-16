"""Common one-palette H3 format-1 writer and independent decoder.
Codec and OKLab fitter adapted from the owner's RusMermaid-VCMI-Sources
defread.py and indexed.py. New scenes, palettes and artwork are separate.
"""
from scipy.spatial import cKDTree
import struct, json, hashlib
from pathlib import Path
import numpy as np
from PIL import Image

RESERVED = bytes(
    x
    for c in [
        (0, 255, 255),
        (255, 150, 255),
        (255, 100, 255),
        (255, 50, 255),
        (255, 0, 255),
        (255, 255, 0),
        (180, 0, 255),
        (0, 255, 0),
    ]
    for x in c
)
ALPHA = [0, 64, 64, 128, 128, 0, 127, 63]  # ScalableImageParameters::addColors uses 256


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path, signature=(66, 450, 400)):
    data = Path(path).read_bytes()

    def word(at, n=1):
        return struct.unpack_from("<" + "I" * n, data, at)

    kind, width, height, count = word(0, 4)
    assert (kind, width, height) == signature
    assert 1 <= count <= 64
    palette = data[16:784]
    assert len(palette) == 768 and palette[:24] == RESERVED
    rgb = np.frombuffer(palette, "u1").astype("i4").reshape(256, 3)
    assert (np.abs(rgb[8:, None, :] - rgb[None, :8, :]).max(axis=2) > 8).all(), "body/control collision"
    p = 784
    entries = {}
    names = set()
    offsets = []
    for _ in range(count):
        g, k, zero1, zero2 = word(p, 4)
        p += 16
        assert not zero1 and not zero2 and g not in entries and 0 < k < 100
        ns = []
        for _ in range(k):
            name = data[p : p + 13].split(b"\0", 1)[0].decode("ascii")
            p += 13
            assert name.endswith(".PCX") and name not in names and len(name) < 13
            names.add(name)
            ns.append(name)
        entries[g] = list(zip(ns, word(p, k)))
        p += 4 * k
        offsets.extend(o for n, o in entries[g])
    assert offsets == sorted(set(offsets)) and offsets[0] == p
    ends = dict(zip(offsets, offsets[1:] + [len(data)]))
    frames = {}
    for g, grp in entries.items():
        for i, (name, pos) in enumerate(grp):
            size, fmt, w, h, sw, sh, left, top = word(pos, 8)
            assert fmt == 1 and (w, h) == (width, height) and size == ends[pos] - pos - 32
            assert 0 < sw <= w - left and 0 < sh <= h - top
            start = pos + 32
            rowptr = word(start, sh)
            assert rowptr[0] == 4 * sh
            indices = np.zeros((h, w), "u1")
            for y, rowoff in enumerate(rowptr):
                p = start + rowoff
                end = start + rowptr[y + 1] if y + 1 != sh else ends[pos]
                line = bytearray()
                while p < end:
                    c, n = data[p], data[p + 1] + 1
                    p += 2
                    if c == 255:
                        line += data[p : p + n]
                        p += n
                    else:
                        line.extend(bytes([c]) * n)
                assert p == end and len(line) == sw
                indices[top + y, left : left + sw] = np.frombuffer(line, "u1")
            bb = Image.fromarray(indices).getbbox()
            assert bb == (left, top, left + sw, top + sh)
            frames[g, i] = (name, indices)
    return palette, frames


def rgba(palette, a, selected=None):
    colors = np.empty((256, 4), "u1")
    colors[:, 3] = 255
    colors[:, :3] = np.frombuffer(palette, "u1").reshape(256, 3)
    colors[:8, :3] = 0
    colors[:8, 3] = ALPHA
    if selected is not None:
        colors[5:8, :] = (*selected, 255)
    return Image.fromarray(colors[a])


def perceptual(colors):
    # OKLab with a small direct sRGB component to preserve very small highlights.
    a = colors.astype(float) / 255.0
    linear = np.where(a > 0.04045, ((a + 0.055) / 1.055) ** 2.4, a / 12.92)
    cones = np.cbrt(
        linear
        @ np.array(
            [
                [0.41222147, 0.53633254, 0.05144599],
                [0.2119035, 0.68069955, 0.10739696],
                [0.08830246, 0.28171884, 0.6299787],
            ]
        ).T
    )
    lab = (
        cones
        @ np.array(
            [
                [0.210454, 0.793618, -0.004072],
                [1.977998, -2.428592, 0.450594],
                [0.025904, 0.782772, -0.808676],
            ]
        ).T
    )
    return np.hstack([lab * np.array([1.0, 1.32, 1.19]), a * 0.195])


def fit(samples, goal=248, fixed=None):
    # Weighted Lloyd refinement over occupied 5-bit bins. Every entry is trained
    # exclusively on opaque surface pixels. Control colours never enter the fit.
    if fixed is not None:
        fixed=np.asarray(fixed,dtype='u1').reshape(-1,3)
        goal-=len(fixed)
        assert goal>24
        factors=np.array([65536,256,1],dtype='i4')
        regular=samples[~np.isin(samples@factors,fixed@factors)]
        if len(regular)>goal:samples=regular
    n = len(samples)
    base = Image.fromarray(np.pad(samples, ((0, (-n) % 256), (0, 0)), mode="wrap").reshape(-1, 256, 3))
    q = base.quantize(colors=goal, method=Image.Quantize.MEDIANCUT, dither=0)
    colors = np.array(q.getpalette(), float).reshape(-1, 3)[:goal]
    ix = (samples.astype("i4") // 8) @ np.array([1024, 32, 1])
    hist = np.bincount(ix, minlength=32768)
    ok = hist > 0
    weights = hist[ok].astype(float)
    pooled = np.stack(
        [np.bincount(ix, weights=ch, minlength=32768)[ok] / weights for ch in samples.T], axis=1
    )
    features = perceptual(pooled)
    for _ in range(26):
        dist, label = cKDTree(perceptual(colors)).query(features)
        mass = np.bincount(label, weights, minlength=goal)
        total = np.stack(
            [np.bincount(label, weights=ch * weights, minlength=goal) for ch in pooled.T], axis=1
        )
        colors = total / np.maximum(mass[:, None], 1)
        # Assign any vacant centre to a visually costly outlier.
        if np.any(mass == 0):
            colors[mass == 0] = pooled[np.argsort(-(dist**2 * weights))[: (mass == 0).sum()]]
    colors = np.rint(np.clip(colors, 0, 255)).astype("u1")
    colors = colors[np.argsort(perceptual(colors)[:, 0])]
    assert len(colors) == goal
    if fixed is not None:colors=np.concatenate((fixed,colors),0)
    return RESERVED + colors.tobytes(), cKDTree(perceptual(colors))


def linecode(row):
    # H3 format 1. A marker of 0xff introduces a literal run, including palette 255.
    raw = bytearray()
    out = bytearray()

    def flush():
        if raw:
            out.extend((255, len(raw) - 1))
            out.extend(raw)
            raw.clear()

    while row:
        c = row[0]
        n = 1
        if c != 255:
            while n < min(len(row), 256) and row[n] == c:
                n += 1
        if n >= 3:
            flush()
            out.extend((c, n - 1))
        else:
            n = min(n, 256 - len(raw))
            raw.extend(row[:n])
            if len(raw) == 256:
                flush()
        row = row[n:]
    flush()
    return bytes(out)


def compressed(a):
    l, t, r, b = Image.fromarray(a).getbbox()
    rows = []
    offsets = []
    start = 4 * (b - t)
    for row in a[t:b, l:r]:
        part = linecode(row.tobytes())
        offsets.append(start)
        start += len(part)
        rows.append(part)
    payload = struct.pack("<%dI" % len(rows), *offsets) + b"".join(rows)
    return struct.pack("<6I2i", len(payload), 1, a.shape[1], a.shape[0], r - l, b - t, l, t) + payload


def encode(path, palette, groups, kind=0x42):
    n = len(groups)
    h, w = next(iter(groups.values()))[0][1].shape
    assert len(palette) == 768 and all(
        a.shape == (h, w) for entries in groups.values() for pcx, a in entries
    )
    header = bytearray(struct.pack("<4I", kind, w, h, n) + palette)
    pos = 16 + 768 + 16 * n + sum(len(group) * 17 for group in groups.values())
    frames = []
    for g, group in sorted(groups.items()):
        header.extend(struct.pack("<4I", g, len(group), 0, 0))
        for pcx, a in group:
            assert len(pcx) <= 12
            header.extend(pcx.encode("ascii").ljust(13, b"\0"))
        for pcx, a in group:
            header.extend(struct.pack("<I", pos))
            frame = compressed(a)
            frames.append(frame)
            pos += len(frame)
    file = bytes(header) + b"".join(frames)
    assert len(file) == pos
    path.write_bytes(file)
    return sha(file)
