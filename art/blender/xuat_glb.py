"""Xuất GLB cho web. Chạy: Blender -b --python-exit-code 1 -P xuat_glb.py [-- tên ...]"""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY))

import bpy

import dong_tac as dt
import ne_do
import nhan_vat as nvm
import xo_xat as xx
from blender_cau import NhanVat, dung_nut, dung_xuong, thanh_vat, vat_lieu, xoa_canh

RA = DAY / "glb"


def ghi_clip(nv, ten, clip):
    """Nướng clip thành một action rồi đẩy lên một rãnh NLA cùng tên."""
    arm = nv.xuong
    arm.animation_data_create()
    act = bpy.data.actions.new(ten)
    arm.animation_data.action = act
    nv.q = {}
    for f, (L, lech, *_) in enumerate(dt.lay_mau(clip)):
        nv.dat(L, lech, khung=f, goc=False)
    slot = arm.animation_data.action_slot
    arm.animation_data.action = None
    tr = arm.animation_data.nla_tracks.new()
    tr.name = ten
    st = tr.strips.new(ten, 0, act)
    st.action_slot = slot
    st.name = ten
    tr.mute = True
    for p in arm.pose.bones:
        p.matrix_basis.identity()


def xuat(tep, vat, anh_dong=True):
    for m in bpy.data.materials:
        if "kieu" in m:
            dung_nut(m, xuat=True)
    for o in bpy.context.scene.objects:
        o.hide_viewport = o.hide_render = False
        o.select_set(o in vat)
    RA.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(RA / tep), export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
        export_vertex_color="MATERIAL", export_animations=anh_dong, export_animation_mode="NLA_TRACKS", export_anim_slide_to_zero=True,
        export_optimize_animation_size=True, export_morph=False, export_tangents=False, export_texcoords=False, export_extras=False,
    )
    print("GLB", tep, round((RA / tep).stat().st_size / 1024), "KB")


class XuongTran(NhanVat):
    """Bộ xương không thân, để chứa clip dùng chung."""

    def __init__(self):
        import numpy as np

        from xuong import XUONG

        self.xuong, self.vat, self.q = dung_xuong("xuong_chung"), {}, {}
        self.goc_nghi = {b: np.array(self.xuong.data.bones[b].matrix_local.to_3x3()) for b in XUONG}


def main(chon):
    for ma, c in nvm.PHAI.items():
        if chon and c["tep"] not in chon:
            continue
        s = xoa_canh()
        s.frame_start, s.frame_end = 0, 200
        nv = NhanVat(ma)
        nv.xuong.name = "khung"
        for x, o in nv.vat.items():
            o.name = x
        vat_lieu(f"dai_lung_{ma}").name = "dai_lung"
        for ten, ham in ne_do.rieng_nam(ma).items():
            ghi_clip(nv, ten, ham())
        xuat(c["tep"] + ".glb", [nv.xuong, *nv.vat.values()])
    if not chon or "dong-tac" in chon:
        s = xoa_canh()
        s.frame_start, s.frame_end = 0, 200
        nv = XuongTran()
        nv.xuong.name = "khung"
        for ten, ham in {**dt.CLIP_CHUNG, **xx.CLIP}.items():
            ghi_clip(nv, ten, ham("chung"))
        xuat("dong-tac.glb", [nv.xuong])
    if not chon or "dao-cu" in chon:
        xoa_canh()
        vl = [vat_lieu("mau_phang")]
        xuat("dao-cu.glb", [thanh_vat("sung", nvm.sung(), vl), thanh_vat("kiem", nvm.kiem(), vl)], False)
    if not chon or "san-khau" in chon:
        from canh import dung_san_khau

        xoa_canh()
        xuat("san-khau.glb", list(dung_san_khau().values()), False)
    print("STAGE_DONE xuat_glb")


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
