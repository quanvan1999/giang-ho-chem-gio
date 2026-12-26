"""Xuất năm glb nữ hiệp. Chạy: Blender -b --python-exit-code 1 -P xuat_nu.py -- [phái ...]

Chỉ ghi glb/<phái>-nu.glb, không đụng file nam, dong-tac, san-khau, dao-cu.
"""
import functools
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy

import dong_tac as dt
import dong_tac_nu as dn
import ne_do
import nhan_vat
import nu
import xo_xat as xx

dn.nap()
nu.dung_nu = functools.cache(nu.dung_nu)
nhan_vat.dung_nhan_vat = nu.dung_nu  # để xo_xat đỡ người bằng thân nữ, chỉ trong tiến trình này


def tat_ca(ma):
    """{tên: hàm không tham số trả về clip} của mọi clip trong file nữ."""
    ra = {k: (lambda k=k: dn.cac_clip(ma)[k]) for k in ("dung_tho", "ngoi_tho", "ngoi_xuong", "ra_mat", "ra_mat_2", "ra_mat_3")}
    ra |= {"trung_dan": lambda: dn.c_trung_dan(ma), "dau_kiem_thua": lambda: dn.c_dau_kiem_thua(ma), "khinh_cong_nu": lambda: dn.c_khinh_cong_nu(ma)}
    return ne_do.them_ne("nu", ma, ra | {k: (lambda k=k: xx.CLIP[k](ma)) for k in xx.RIENG[ma]})


def ghi_clip(nv, ten, mau):
    """Như xuat_glb.ghi_clip nhưng nhận mẫu đã tính, và ghi cả độ dời của vat_R (gậy trượt trong tay) và dai (nằm sấp)."""
    arm = nv.xuong
    arm.animation_data_create()
    act = bpy.data.actions.new(ten)
    arm.animation_data.action = act
    nv.q = {}
    for f, (L, lech, *_) in enumerate(mau):
        nv.dat(L, lech, khung=f, goc=False)
        for b in ("dai", "vat_R"):
            arm.pose.bones[b].keyframe_insert("location", frame=f)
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


def main(chon):
    from blender_cau import vat_lieu, xoa_canh
    from cau_nu import NhanVatNu
    import xuat_glb

    ds = [ma for ma, c in nu.PHAI_NU.items() if not chon or c["tep"] in chon or ma in chon]
    la = set(chon) - set(nu.PHAI_NU) - {c["tep"] for c in nu.PHAI_NU.values()}
    if la:
        sys.exit(f"STAGE_FAILED xuat_nu: không có phái {la}")
    for ma in ds:
        c = nu.PHAI_NU[ma]
        s = xoa_canh()
        s.frame_start, s.frame_end = 0, 200
        nv = NhanVatNu(ma)
        nv.xuong.name = "khung"
        for x, o in nv.vat.items():
            o.name = x
        vat_lieu(f"dai_lung_{ma}").name = "dai_lung"
        for ten, ham in tat_ca(ma).items():
            ghi_clip(nv, ten, dn.lay_mau(ham(), ma, ten))
        xuat_glb.xuat(c["tep"] + ".glb", [nv.xuong, *nv.vat.values()])
    print("STAGE_DONE xuat_nu")


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
