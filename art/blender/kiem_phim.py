"""Kiểm phim: trượt chân, giật, và xuyên khối (BVH trên lưới đã biến dạng). Thoát khác 0 nếu hỏng.
Blender -b --python-exit-code 1 -P kiem_phim.py -- [bước khung=3] [dau] [cuoi]
"""
import itertools
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY))

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

import phim
from khoi import quay
from lam_phim import dung_phim

a = [int(x) for x in sys.argv[sys.argv.index("--") + 1 :]] if "--" in sys.argv else []
buoc, dau, cuoi = (a + [3, 0, phim.N][len(a) :])[:3]
import khoi

khoi.CHI_TIET = 1
ds = list(range(dau, cuoi, buoc))
s, nv, vat, d = dung_phim(ds)
loi = []

# 1. chân chạm đất không được trượt; vận tốc khớp không được nhảy
def cham_dat(ma, k, f, i):
    """Vai diễn tự báo chân nào đang trụ; đoạn Tiêu Cục trượt phanh là cố ý nên không tính."""
    return k[f][5][i]


truot, giat = {}, {}
for ma, k in d.items():
    te, tg = (0.0, 0), (0.0, 0, "")
    for f in range(1, phim.N):
        for i, b in enumerate("LR"):
            if cham_dat(ma, k, f, i) and cham_dat(ma, k, f - 1, i):
                p = [quay(0, 0, k[g][3]) @ k[g][7][f"ban_chan_{b}"] + k[g][2] for g in (f - 1, f)]
                l = float(np.linalg.norm((p[1] - p[0])[:2]))
                if l > te[0]:
                    te = (l, f)
        if f > 1:
            for x in ("hong", "dau", "ban_tay_L", "ban_tay_R"):
                p = [quay(0, 0, k[g][3]) @ k[g][7][x] + k[g][2] for g in (f - 2, f - 1, f)]
                g2 = float(np.linalg.norm(p[2] - 2 * p[1] + p[0]))
                if g2 > tg[0]:
                    tg = (g2, f, x)
    truot[ma], giat[ma] = (round(te[0] * 1000, 1), te[1]), (round(tg[0] * 1000), tg[1], tg[2])
print("TRUOT_CHAN mm/khung (tệ nhất, khung):", truot)
print("GIA_TOC mm/khung^2 (tệ nhất, khung, khớp):", giat)
for ma, k in d.items():
    xoay = max(range(1, phim.N), key=lambda f: abs(k[f][3] - k[f - 1][3]))
    do = abs(k[xoay][3] - k[xoay - 1][3])
    print("XOAY", ma, round(do, 1), "độ/khung ở", xoay)
    if do > 24:
        loi.append(f"{ma} quay ngoắt {do:.0f} độ ở khung {xoay}")
for ma, (l, f) in truot.items():
    if l > 8:  # mm, khoảng một điểm ảnh ở cỡ khung 1080
        loi.append(f"trượt chân {ma} {l} mm ở khung {f}")

# 2. xuyên khối
dg = bpy.context.evaluated_depsgraph_get()
bo_phan = {}


def cay(obs):
    """Cây BVH của các mặt thật (bỏ vỏ mực), kèm tên xương trội của từng mặt để biết bộ phận nào chạm."""
    V, F, X = [], [], []
    for o in obs:
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        n, M = len(V), o.matrix_world
        vl = [x.material and x.material.name.startswith("vien") for x in o.material_slots]
        V += [M @ v.co for v in m.vertices]
        ten = [g.name for g in o.vertex_groups]
        for p in m.polygons:
            if not vl[p.material_index]:
                F.append(tuple(n + i for i in p.vertices))
                g = max(m.vertices[p.vertices[0]].groups, key=lambda g: g.weight, default=None)
                X.append(ten[g.group] if g and ten else o.name)
        e.to_mesh_clear()
    c = BVHTree.FromPolygons(V, F)
    bo_phan[id(c)] = (X, V, F)
    return c


def sau_nhat(c, t):
    """(số cặp mặt, bộ phận hay chạm nhất, độ sâu mm): độ sâu = đỉnh nằm trong vật, xa mặt gần nhất."""
    cap = c.overlap(t)
    if not cap:
        return None
    X, V, F = bo_phan[id(c)]
    dem = Counter(X[i] for i, _ in cap)
    d = 0.0
    for v in {j for i, _ in cap for j in F[i]}:
        p, n, _, kc = t.find_nearest(V[v])
        if p is not None and (V[v] - p).dot(n) < 0:
            d = max(d, kc)
    return len(cap), dem.most_common(1)[0][0], round(d * 1000)


tinh = {x: cay([o]) for x, o in vat.items() if x == "ban" or x.startswith(("ghe_", "da_", "thong"))}
cham = {}
for f in ds:
    s.frame_set(f)
    dg.update()
    c = {ma: cay([o for x, o in n.vat.items() if not x.startswith("mat_")]) for ma, n in nv.items()}
    for a1, a2 in itertools.combinations(c, 2):
        n = sau_nhat(c[a1], c[a2])
        if n:
            cham.setdefault(f"{a1} × {a2}", []).append((f, n))
    for ma in c:
        for x, t in tinh.items():
            if x == f"ghe_{ma}" and f >= phim.NHIP[ma]["toi"]:
                continue  # đang ngồi thì chạm ghế của mình là đúng
            n = sau_nhat(c[ma], t)
            if n:
                cham.setdefault(f"{ma} × {x}", []).append((f, n))
SAU = 25  # mm: khe giữa mép bàn và ghế chỉ 29 cm, vạt áo quệt ghế tới mức này vẫn khuất dưới bàn
for k, v in cham.items():
    f, (n, bp, d_mm) = max(v, key=lambda x: x[1][2])
    bps = Counter(x[1][1] for x in v)
    print("CHAM", k, "khung", v[0][0], "-", v[-1][0], "| sâu nhất", d_mm, "mm ở khung", f, dict(bps), "XUYÊN" if d_mm > SAU else "lướt")
    ao = all(x[1][1] == "vay" for x in v) and "ghe_" in k  # vạt áo phủ lên ghế của chính mình là vải chạm ghế
    if d_mm > SAU and not ao:
        loi.append(f"xuyên {k}")
print("STAGE_DONE kiem_phim" if not loi else "STAGE_FAILED " + "; ".join(loi))
sys.exit(1 if loi else 0)
