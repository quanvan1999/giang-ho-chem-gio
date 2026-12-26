"""Bảng khung hình clip trên thân nữ, dựng thẳng từ mã (không qua glb).

Blender -b --python-exit-code 1 -P bang_dang_nu.py -- <ảnh ra.png> <phái> <clip>[@a-b] [số khung] [x,y,z máy] [bề ngang]
clip: tên trong dong_tac_nu.cac_clip, hoặc "chung:<tên>" lấy bản dùng chung.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
import numpy as np

import dong_tac as dt
import dong_tac_nu as dn
import xuat_nu
from blender_cau import den_nang, may_quay, ngam, render, thanh_vat, vat_lieu, xoa_canh
from cau_nu import NhanVatNu
from khoi import Khoi, hop
from san_khau import ghe_dau

NGOI = {"phi_cuoc", "bi_da", "ban_tai_ban", "trung_dan_ngoi", "bat_chay", "ngoi_xuong", "ngoi_tho", "tau_hoa", "ra_chieu", "giat_minh", "cuoi", "mo_hoi"}
AN_DO_R = {*xuat_nu.xx.AN_DO_R, "rut_sung", "dau_kiem_thang", "dau_kiem_thua"}  # web giấu đồ tay phải
MAT_CHUNG = {"tau_hoa": [(0, "thuong"), (50, "lem_muoi")], "giat_minh": [(0, "giat_minh")], "cuoi": [(0, "cuoi")], "mo_hoi": [(0, "giat_minh")], "trung_dan": [(0, "thuong"), (26, "giat_minh")], "bi_da": [(0, "giat_minh")]}
# (từ khung, nét mặt) gợi ý cho web; cũng in trong NOTES
MAT = {
    ("rua", "ra_mat_2"): [(0, "thuong"), (28, "nham"), (68, "thuong")], ("rua", "ra_mat_3"): [(0, "thuong"), (18, "nham"), (44, "thuong"), (54, "nham"), (64, "giat_minh"), (69, "thuong")],
    ("dong_nat", "ra_mat"): [(0, "thuong"), (44, "cuoi"), (60, "thuong")], ("dong_nat", "ra_mat_2"): [(0, "thuong"), (24, "nham"), (34, "thuong")], ("dong_nat", "ra_mat_3"): [(0, "thuong"), (28, "cuoi"), (50, "thuong"), (66, "nham"), (70, "thuong")],
    ("lang", "ra_mat"): [(0, "thuong"), (32, "nham"), (54, "thuong"), (70, "nham")], ("lang", "ra_mat_2"): [(0, "thuong"), (34, "nham"), (50, "thuong"), (63, "nham"), (74, "thuong")], ("lang", "ra_mat_3"): [(0, "thuong"), (28, "nham"), (37, "thuong"), (52, "cuoi"), (62, "thuong"), (67, "giat_minh"), (76, "thuong")],
    ("tra_da", "ra_mat"): [(0, "thuong"), (30, "nham"), (60, "thuong")], ("tra_da", "ra_mat_2"): [(0, "thuong"), (46, "cuoi"), (64, "thuong")], ("tra_da", "ra_mat_3"): [(0, "thuong"), (28, "cuoi"), (46, "thuong"), (60, "cuoi"), (69, "thuong")],
    ("tieu_cuc", "ra_mat"): [(0, "thuong"), (40, "cuoi"), (56, "thuong")], ("tieu_cuc", "ra_mat_2"): [(0, "thuong"), (50, "giat_minh"), (64, "thuong")], ("tieu_cuc", "ra_mat_3"): [(0, "thuong"), (18, "nham"), (32, "cuoi"), (46, "thuong")],
}


def main(ra, ma, cac_ten, so=12, goc="-1.6,-6,1.7", ngang="1.75"):
    """cac_ten: một clip, hoặc nhiều clip cách nhau dấu phẩy (mỗi clip một hàng)."""
    so, cac_ten = int(so), cac_ten.split(",")
    xoa_canh()
    den_nang()
    may = may_quay()
    may.data.type, may.data.ortho_scale = "ORTHO", float(ngang)
    nv = NhanVatNu(ma)
    thanh_vat("san", Khoi().them(hop(20, 20, 0.1), "#d9c08c"), [vat_lieu("san", kieu="toon")], vien=0).location = (0, 0, -0.05)
    ghe = thanh_vat("ghe", ghe_dau(), [vat_lieu("san")])
    ghe.location = (0, dt.LUI_GHE, 0)
    for m in bpy.data.materials:
        m.use_backface_culling = m.use_backface_culling_shadow = True
    ngam(may, tuple(map(float, goc.split(","))), (0, 0, 0.72))
    rieng = xuat_nu.tat_ca(ma)
    with tempfile.TemporaryDirectory() as tam:
        tep = []
        for ten in cac_ten:
            ten, _, doan = ten.partition("@")
            trong = ten.removeprefix("chung:")
            chung = ten.startswith("chung:")
            M = dt.lay_mau({**dt.CLIP_CHUNG, **xuat_nu.xx.CLIP}[trong]("chung")) if chung else dn.lay_mau(rieng[ten](), ma, ten)
            ghe.hide_render = trong not in NGOI
            if "do_R" in nv.vat:
                nv.vat["do_R"].hide_render = trong in AN_DO_R
            a, b = map(int, doan.split("-")) if doan else (0, len(M) - 1)
            for f in np.linspace(a, b, so).round().astype(int):
                nv.dat(M[f][0], M[f][1])
                nv.net_mat([x for t, x in MAT.get((ma, trong), MAT_CHUNG.get(trong, [(0, "thuong")])) if f >= t][-1])
                tep.append(f"{tam}/{len(tep)}.png")
                render(tep[-1], 340, 370, 8)
        subprocess.run(["magick", "montage", *tep, "-tile", f"{so if len(cac_ten) > 1 else min(6, so)}x", "-geometry", "+2+2", ra], check=True)
    print("BANG", ra)


main(*sys.argv[sys.argv.index("--") + 1 :])
