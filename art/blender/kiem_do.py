"""Đồ cầm tay có xuyên qua thân mình không (năm nam; nữ thì xem kiem_nu.py). Thoát khác 0 nếu hỏng.
  đếm mặt cắt nhau ở sáu clip đứng ngồi;
  chiều sâu bằng lưới thật (do_xuyen.py): không quá 2 cm ở mọi khung của mọi clip web dùng, trừ lúc người đã nằm đất.
Blender -b --python-exit-code 1 -P kiem_do.py [-- phái ...]
"""
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import do_xuyen
import bpy
from mathutils.bvhtree import BVHTree

import dong_tac as dt
import ne_do
from blender_cau import NhanVat, xoa_canh
from nhan_vat import PHAI

QUA = 45  # số cặp mặt cắt nhau; dưới mức này là đồ tựa vào áo
CLIP = ("ra_mat", "ra_mat_2", "ra_mat_3", "ngoi_xuong", "dung_tho", "ngoi_tho")


def cay(o, bo=()):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    ten = [g.name for g in o.vertex_groups]
    vien = [x.material.name.startswith("vien") for x in o.material_slots]
    F, X = [], []
    for p in m.polygons:
        w = ten[max(m.vertices[p.vertices[0]].groups, key=lambda g: g.weight).group]
        if not vien[p.material_index] and w not in bo:
            F.append(tuple(p.vertices))
            X.append(w)
    r = BVHTree.FromPolygons([v.co.copy() for v in m.vertices], F), X
    e.to_mesh_clear()
    return r


loi = []
for ma in sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else PHAI:
    xoa_canh()
    nv = NhanVat(ma)
    cl = ne_do.rieng_nam(ma)
    for ten in CLIP:
        xau = (0, 0, "", "")
        for f, (L, lech, *_) in enumerate(dt.lay_mau(cl[ten]())):
            if f % 2:
                continue
            nv.dat(L, lech)
            bpy.context.view_layer.update()
            for v in ("do_L", "do_R"):
                if v in nv.vat:
                    b = v[-1]  # bàn tay và ống tay đang cầm thì được chạm
                    T, X = cay(nv.vat["than"], {f"ban_tay_{b}", f"tay_duoi_{b}", f"tay_ao_{b}"})
                    c = Counter(X[i] for i, _ in T.overlap(cay(nv.vat[v])[0]))
                    n = sum(c.values())
                    if n > xau[0]:
                        xau = (n, f, v, c.most_common(1)[0][0])
        print("DO", ma, ten, "nhiều nhất", xau)
        if xau[0] > QUA:
            loi.append(f"{ma} {ten} khung {xau[1]}: {xau[2]} xuyên {xau[3]}")
    loi += do_xuyen.kiem_nguoi("nam", ma)
print("STAGE_DONE kiem_do" if not loi else "STAGE_FAILED " + "; ".join(loi))
sys.exit(1 if loi else 0)
