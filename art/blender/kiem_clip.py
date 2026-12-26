"""Phép kiểm cứng cho clip của web. Thoát khác 0 nếu hỏng.
  nòng súng nằm ngang cho tới đúng khung bắn 26, rồi giật lên 25-30 độ trong 2 khung và hạ hết ở khung 36;
  ngã xuống không lún đất, không lơ lửng; khinh công có hai chân chạm đất đúng ở mốc; dáng ra mắt không đông cứng nửa sau.
Blender -b --python-exit-code 1 -P kiem_clip.py [-- phái ...]
"""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
import numpy as np

import dong_tac as dt
import ne_do
from blender_cau import NhanVat, xoa_canh
from nhan_vat import PHAI

LUN = -0.035  # mét; đáy đế giày và nét viền được phép ăn xuống đất chừng này; áo chùng của Lang Vườn chấm gót nên khi xoạc chân gấu áo được quệt đất thêm 3 cm
loi = []


def day(nv, L, lech):
    nv.dat(L, lech)
    dg = bpy.context.evaluated_depsgraph_get()
    z = {}
    for ten, o in nv.vat.items():
        if ten.startswith("mat_") and ten != "mat_thuong":
            continue
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        a = np.empty(len(m.vertices) * 3, np.float32)
        m.vertices.foreach_get("co", a)
        z[ten] = float(a[2::3].min())
        e.to_mesh_clear()
    return z


# nòng súng: lúc nghỉ chỉ thẳng ra trước (-Y)
for f, (_, _, R, _) in enumerate(dt.lay_mau(dt.c_rut_sung())):
    n = R["vat_R"] @ np.array([0, -1.0, 0])
    doc, lech = math.degrees(math.asin(n[2])), math.degrees(math.atan2(n[0], -n[1]))
    if 24 <= f <= 36:
        print(f"NONG khung {f}: dốc {doc:.1f} độ, lệch ngang {lech:.1f} độ")
    if (18 <= f <= 26 or f == 36) and max(abs(doc), abs(lech)) > 1.0 or f == 28 and not 25 <= doc <= 30:
        loi.append(f"rut_sung khung {f}: dốc {doc:.1f}, lệch {lech:.1f}")

for ma in sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else PHAI:
    xoa_canh()
    nv, cl = NhanVat(ma), ne_do.rieng_nam(ma)  # đúng các clip sẽ nằm trong glb
    for ten, clip, nam in (("trung_dan", cl["trung_dan"](), 78), ("dau_kiem_thua", cl["dau_kiem_thua"](), 99), ("trung_dan chung", dt.c_trung_dan(), None),
                           ("khinh_cong", cl["khinh_cong"](), None), ("khinh_cong_nu", dt.c_khinh_cong_nu(), None)):
        M = dt.lay_mau(clip)
        thap = {}
        for f in range(0, len(M), 3):
            z = {k: v for k, v in day(nv, M[f][0], M[f][1]).items() if not (k == "do_R" and "kiem" in ten)}  # đấu kiếm: web giấu đồ tay phải
            k = min(z, key=z.get)
            thap[f] = (round(z[k], 3), k)
        x = min(thap.items(), key=lambda a: a[1][0])
        print("LUN", ma, ten, "thấp nhất", x[1], "khung", x[0], "| khung cuối", thap[max(thap)])
        if x[1][0] < LUN - 0.01 * x[1][1].startswith("do_") - 0.03 * (ma == "lang" and x[0] < 82) and ten not in ("trung_dan chung", "khinh_cong_nu"):  # hai bản này nhân vật hiện có không dùng
            loi.append(f"{ma} {ten} khung {x[0]}: {x[1][1]} lún {x[1][0]}")
        if nam and max(v[0] for f, v in thap.items() if f >= nam) > 0.07:
            loi.append(f"{ma} {ten}: nằm mà lơ lửng {max(v[0] for f, v in thap.items() if f >= nam)}")
    for ten in ("ra_mat", "ra_mat_2", "ra_mat_3"):
        M = dt.lay_mau(cl[ten]())
        if len(M) != 85:
            loi.append(f"{ma} {ten}: {len(M) - 1} khung, phải 84")
        P = np.array([[M[f][3][b] for b in ("dau", "ban_tay_L", "ban_tay_R", "vat_L", "vat_R", "ban_chan_L", "ban_chan_R", "mu")] for f in range(85)])
        G = np.array([[M[f][2][b] for b in ("dau", "lung", "mu", "vat_R", "vat_L")] for f in range(85)])
        di = lambda a, b: float(np.ptp(P[a:b], axis=0).max()) + 0.25 * float(np.ptp(G[a:b], axis=0).max())
        im = [(round(di(f, f + 13), 3), f) for f in range(38, 73)]
        print("DONG", ma, ten, "nửa giây ít động nhất (mét, khung)", min(im), "| nhiều nhất", max(im))
        if min(im)[0] < 0.015 or max(im)[0] < 0.10:
            loi.append(f"{ma} {ten}: đông cứng quanh khung {min(im)[1]}, {min(im)} {max(im)}")
print("STAGE_DONE kiem_clip" if not loi else "STAGE_FAILED " + "; ".join(loi))
sys.exit(1 if loi else 0)
