"""Nướng phim vào Blender, rồi render khung hoặc lưu .blend.
Blender -b --python-exit-code 1 -P lam_phim.py -- <thư mục khung> <rộng> <cao> <đầu> <cuối> <bước> [mẫu]
Blender -b --python-exit-code 1 -P lam_phim.py -- luu <tệp .blend>
"""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY))

import bpy

import khoi

khoi.CHI_TIET = 2
import phim
import san_khau as sk
from khoi import bam
from blender_cau import NhanVat, den_nang, may_quay, ngam, render, thanh_vat, vat_lieu, xoa_canh
from canh import bo, dung_san_khau
from hieu_ung import bui_dat

BUI = [(23, (sk.RA_MAT["rua"][0], sk.RA_MAT["rua"][1], 0.03), 1.25)]  # khung, vị trí, cỡ
for _ma, _n in phim.NHIP.items():
    _nang = 1.35 if _ma == "rua" else 1.0
    BUI += [(_n["di"] + 8, (*sk.RA_MAT[_ma], 0.03 if _ma in ("rua", "dong_nat") else 0.0), 0.95 * _nang), (_n["cham"], (*_n["diem"], 0.0), 0.65 * _nang)]
    BUI += [(_n["toi"], (*phim.cho_ngoi(_ma), 0.0), 0.95 * _nang)] if _ma != "tieu_cuc" else [(phim.LO["dap"] + 1, (*phim.LO["cho"], 0.0), 1.2), (phim.LO["dap"] + 6, (*(phim.LO["cho"][i] + phim.LO["truot"][i] for i in (0, 1)), 0.0), 0.9)]


def dung_phim(khung=None):
    """khung: chỉ nướng các khung này (nhanh hơn khi xem thử)."""
    s = xoa_canh()
    s.frame_start, s.frame_end = 0, phim.N - 1
    den_nang()
    may = may_quay()
    sk_vat = dung_san_khau()
    c = bo("nhan_vat")
    nv = {ma: NhanVat(ma, c) for ma in sk.GOC_GHE}
    for m in nv.values():
        m.xuong.data.display_type = "STICK"
    d = phim.dien_het()
    khung = list(range(phim.N)) if khung is None else khung
    for ma, x in nv.items():
        truoc = None
        for f in khung:
            L, lech, goc, yaw, mat, *_ = d[ma][f]
            x.dat(L, lech, goc, yaw, khung=f)
            if mat != truoc:
                x.net_mat(mat, khung=f)
                truoc = mat
    for i, (f0, vt, co) in enumerate(BUI):
        o = thanh_vat(f"bui_{i}", bui_dat(f"bui{i}"), [vat_lieu("nen_giay", kieu="phang")], vien=0, bong=False)
        o.location = vt
        for f, k in ((f0 - 1, 0.0), (f0, 0.45), (f0 + 3, 1.0), (f0 + 7, 1.30), (f0 + 13, 1.45)):
            tan = {f0 + 7: 0.75, f0 + 13: 0.0}.get(f, 1.0)
            o.scale = (co * k * (1 if tan else 1), co * k, max(co * k * tan, 0.0001))
            o.keyframe_insert("scale", frame=f)
        for f, an in ((0, True), (f0, False), (f0 + 13, True)):
            o.hide_render = o.hide_viewport = an
            o.keyframe_insert("hide_render", frame=f)
    for ten, o in sk_vat.items():  # Rùa ngồi phịch: đồ trên bàn nảy lên
        if ten.startswith(("chen_", "bi_kip", "chong_bai", "dia_lac")):
            z, cao = o.location.z, 0.022 + 0.022 * bam("nay", ten)
            for h, dz in ((0, 0), (1, 0.6), (3, 1.0), (5, 0.6), (6, 0), (8, 0.22), (10, 0)):
                o.location.z = z + cao * dz
                o.keyframe_insert("location", index=2, frame=phim.PHICH + h)
    for f in khung:
        tu, den, tc = phim.may_quay(f)
        ngam(may, tu, den, tc, khung=f)
    return s, nv, sk_vat, d


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1 :]
    if a[0] == "luu":
        dung_phim()
        bpy.context.preferences.filepaths.save_version = 0  # chạy lại không đẻ ra canh.blend1
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(a[1]).resolve()), compress=True)
        print("STAGE_DONE luu", round(Path(a[1]).stat().st_size / 1e6, 1), "MB")
        sys.exit(0)
    ra, rong, cao, dau, cuoi, buoc = Path(a[0]), *map(int, a[1:6])
    ds = list(range(dau, cuoi, buoc))
    s, *_ = dung_phim(ds)
    ra.mkdir(parents=True, exist_ok=True)
    for f in ds:
        s.frame_set(f)
        render(ra / f"{f:04d}.png", rong, cao, int(a[6]) if len(a) > 6 else 16)
    print("STAGE_DONE lam_phim", dau, cuoi)
