"""Bảng ảnh mẫu tĩnh năm nữ hiệp: trước, chếch, nghiêng, sau, cận mặt. Bỏ mặt lưng ở MỌI vật liệu để giống web.

Blender -b --python-exit-code 1 -P bang_nu.py -- <thư mục ra> <tru|mat> <phái ...>
  tru: năm góc toàn thân và cận mặt · mat: đủ năm nét mặt
"""
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY))

import bpy

import dong_tac as dt
import dong_tac_nu
import nu
from blender_cau import den_nang, may_quay, ngam, xoa_canh
from cau_nu import NhanVatNu

dong_tac_nu.nap()
GOC = {"truoc": (0, -6, 1.0), "chech": (-3.0, -5.2, 1.25), "nghieng": (-6, 0, 1.0), "sau": (0.6, 6, 1.15)}


def render(tep, rong, cao, mau):
    """Như blender_cau.render nhưng giữ kênh trong suốt để ghép nền giấy."""
    r = bpy.context.scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = rong, cao, 100
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    bpy.context.scene.eevee.taa_render_samples = mau
    r.filepath = str(tep)
    bpy.ops.render.render(write_still=True)


def main(ra, che_do, ds):
    ra = Path(ra)
    ra.mkdir(parents=True, exist_ok=True)
    for ma in ds:
        s = xoa_canh()
        den_nang()
        may = may_quay()
        may.data.type = "ORTHO"
        s.render.film_transparent = True  # nền giấy ghép sau, khỏi lệ thuộc ánh sáng
        nv = NhanVatNu(ma)
        for m in bpy.data.materials:
            m.use_backface_culling = m.use_backface_culling_shadow = True
        L, lech, *_ = dt.lay_mau(dt.c_dung_tho(ma))[0]
        nv.dat(L, lech, goc=False)
        dem = {x: sum(len(p.vertices) - 2 for p in o.data.polygons) for x, o in nv.vat.items()}
        print("TAM_GIAC", ma, sum(v for x, v in dem.items() if not x.startswith("mat_")) + dem["mat_thuong"], dem)
        tep = []
        if che_do == "tru":
            for x, g in GOC.items():
                may.data.ortho_scale = 1.72
                ngam(may, g, (0, 0.02, 0.76))
                p = ra / f"_{ma}_{x}.png"
                render(p, 480, 760, 12)
                tep.append(str(p))
            for x, g in (("mat", (0, -6, 1.12)), ("mat2", (-3.2, -5, 1.2))):
                may.data.ortho_scale = 0.62
                ngam(may, g, (0, -0.05, 1.105))
                p = ra / f"_{ma}_{x}.png"
                render(p, 760, 760, 16)
                tep.append(str(p))
        else:
            may.data.ortho_scale = 0.56
            ngam(may, (-0.9, -6, 1.14), (0, -0.05, 1.10))
            for x in nu.NET_MAT:
                nv.net_mat(x)
                p = ra / f"_{ma}_{x}.png"
                render(p, 560, 560, 16)
                tep.append(str(p))
        subprocess.run(["magick", *tep, "-background", "#e8d6ac", "-alpha", "remove", "-alpha", "off", "+append", str(ra / f"{che_do}_{ma}.png")], check=True)
        for p in tep:
            Path(p).unlink()
    print("STAGE_DONE bang_nu")


a = sys.argv[sys.argv.index("--") + 1 :]
main(a[0], a[1], a[2:] or list(nu.PHAI_NU))
