"""Bảng xem năm nam bựa: trước, nghiêng, sau, cận mặt thường, cận mặt cười. Dựng thẳng từ nhan_vat.py (bản web).
Blender -b --python-exit-code 1 -P nam_b.py -- <thư mục tạm> [phái ...]     mỗi phái một dải ảnh; ghép lại bằng `magick -append`
"""
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy

import dong_tac as dt
from blender_cau import NhanVat, den_nang, may_quay, ngam, render, thanh_vat, vat_lieu, xoa_canh
from khoi import Khoi, hop
from nhan_vat import PHAI

a = sys.argv[sys.argv.index("--") + 1 :]
ra = Path(a[0])
ra.mkdir(parents=True, exist_ok=True)
GOC = [("thuong", (0, -6.5, 1.0), (0, 0, 0.68), 1.62), ("thuong", (-4.6, -4.6, 1.5), (0, 0, 0.68), 1.62), ("thuong", (4.2, 5.0, 1.8), (0, 0, 0.68), 1.62),
       ("thuong", (-1.2, -6.0, 1.15), (0, 0, 1.06), 0.78), ("cuoi", (1.6, -6.0, 1.15), (0, 0, 1.06), 0.78)]
for ma in a[1:] or PHAI:
    s = xoa_canh()
    den_nang()
    may = may_quay()
    may.data.type = "ORTHO"
    s.world.color = (0.75, 0.62, 0.40)
    thanh_vat("san", Khoi().them(hop(20, 20, 0.1), "#d9c08c"), [vat_lieu("san", kieu="toon")], vien=0).location = (0, 0, -0.05)
    nv = NhanVat(ma)
    L, lech, *_ = dt.lay_mau(dt.c_dung_tho(ma))[0]
    nv.dat(L, lech)
    dem = {x: sum(len(p.vertices) - 2 for p in o.data.polygons) for x, o in nv.vat.items()}
    print("DEM", ma, dem)
    tep = []
    for i, (mat, tu, toi, rong) in enumerate(GOC):
        nv.net_mat(mat)
        may.data.ortho_scale = rong
        ngam(may, tu, toi)
        tep.append(str(ra / f"_{ma}_{i}.png"))
        render(ra / f"_{ma}_{i}.png", 480, 480, 12)
    subprocess.run(["magick", *tep, "+append", str(ra / f"{ma}.png")], check=True)
    for t in tep:
        Path(t).unlink()
print("STAGE_DONE nam_b")
