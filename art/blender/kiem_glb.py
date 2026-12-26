"""Nạp lại GLB vào cảnh trống, kiểm cấu trúc, in bảng khung từng clip.
Blender -b --python-exit-code 1 -P kiem_glb.py -- <thư mục ra> <phái> [clip ...]      (clip có đầu "chung:" lấy từ dong-tac.glb)
"""
import json
import os
import struct
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY))

import bpy
from mathutils import Matrix, Quaternion

import dong_tac as dt
import xo_xat as xx
from blender_cau import den_nang, dung_nut, may_quay, ngam, render, thanh_vat, vat_lieu, xoa_canh
from khoi import Khoi, hop
from san_khau import GHE_CAO, ghe_dau
from xuong import XUONG

NGOI = {"phi_cuoc", "bi_da", "ban_tai_ban", "trung_dan_ngoi", "bat_chay", "ngoi_xuong", "ngoi_tho", "tau_hoa", "ra_chieu", "giat_minh", "cuoi", "mo_hoi"}
MAT = {"tau_hoa": ("lem_muoi", 50), "giat_minh": ("giat_minh", 3), "ra_mat_2": ("thuong", 0), "cuoi": ("cuoi", 0), "mo_hoi": ("giat_minh", 0), "trung_dan": ("giat_minh", 26), "nhao_vao": ("cuoi", 0), "bi_da": ("giat_minh", 0), "an_don": ("giat_minh", 0), "bi_ha": ("lem_muoi", 0), "trung_dan_ngoi": ("giat_minh", 0), "chay": ("giat_minh", 0), "bat_chay": ("giat_minh", 0), "dau_b": ("giat_minh", 68)}


def nap(tep):
    cu = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(DAY / "glb" / tep))
    return [o for o in bpy.data.objects if o not in cu[0]], [a for a in bpy.data.actions if a not in cu[1]]


def kiem_truc(tep):
    """Trong GLB, vat_L và vat_R lúc nghỉ phải trùng trục thế giới: nhờ vậy web gắn kiếm, súng vào bằng biến đổi đơn vị."""
    b = tep.read_bytes()
    N = json.loads(b[20 : 20 + struct.unpack("<I", b[12:16])[0]])["nodes"]
    cha = {c: i for i, n in enumerate(N) for c in n.get("children", [])}
    for i, n in enumerate(N):
        if n["name"] in ("vat_L", "vat_R"):
            q, k = Quaternion(), i
            while k is not None:
                x, y, z, w = N[k].get("rotation", (0, 0, 0, 1))
                q, k = Quaternion((w, x, y, z)) @ q, cha.get(k)
            assert q.angle < 1e-3 or abs(q.angle - 6.28318) < 1e-3, (n["name"], q)
    print("TRUC", tep.name, "vat_L, vat_R trùng trục thế giới: đạt")


def main(ra, phai, clips):
    s = xoa_canh()
    s.render.fps = 24
    den_nang()
    may = may_quay()
    may.data.type = "ORTHO"
    may.data.ortho_scale = float(os.environ.get("CO", "1.95"))  # CO=bề ngang khung nhìn, mét
    s.world.color = (0.75, 0.62, 0.40)
    obs, acts = nap(phai + ".glb")
    arm = next(o for o in obs if o.type == "ARMATURE")
    luoi = {o.name.split(".")[0]: o for o in obs if o.type == "MESH" and o.parent == arm}
    ten_xuong = {b.name for b in arm.data.bones}
    assert ten_xuong == set(XUONG), ten_xuong ^ set(XUONG)
    cl = {a.name.split(".")[0].removesuffix("_khung"): a for a in acts}
    _, a2 = nap("dong-tac.glb")
    chung = {a.name.split(".")[0].removesuffix("_khung"): a for a in a2}
    can = {*dt.CLIP_CHUNG, *xx.CLIP}
    assert set(chung) == can, set(chung) ^ can
    tam = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    vien = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons if o.data.materials[p.material_index].name.startswith("vien"))
    dem = {x: tam(o) for x, o in luoi.items()}
    tong = sum(v for x, v in dem.items() if not x.startswith("mat_")) + dem["mat_thuong"]
    assert tong < 15000, f"{phai}: {tong} tam giác, quá 15 nghìn"
    print("TAM_GIAC", phai, "thân+đồ+một mặt:", sum(v for x, v in dem.items() if not x.startswith("mat_")) + dem["mat_thuong"], "trong đó viền:", sum(vien(o) for o in luoi.values()), dem)
    print("VAT_LIEU", phai, sorted({m.name for o in luoi.values() for m in o.data.materials}))
    print("CLIP", phai, {a: tuple(round(x / 24, 2) for x in v.frame_range) for a, v in cl.items()})
    for m in bpy.data.materials:  # dựng lại toon để nhìn như thật
        g = m.name.split(".")[0]
        if g in ("mau_phang", "dai_lung", "da_mat", "vien") and m.users:
            goc = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            mix = next((n for n in m.node_tree.nodes if n.type == "MIX"), None)
            c = (mix.inputs[7].default_value if mix else goc.inputs["Base Color"].default_value)[:3] if goc else (1, 1, 1)
            h = lambda x: round(255 * (12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055))
            m["kieu"], m["mau"] = "vien" if g == "vien" else "mat" if g == "da_mat" else "toon", "#%02x%02x%02x" % tuple(h(x) for x in c)
            dung_nut(m)
            for n in m.node_tree.nodes:
                if n.type == "VERTEX_COLOR":
                    n.layer_name = ""
            m.use_backface_culling = m.use_backface_culling_shadow = True
    thanh_vat("san", Khoi().them(hop(20, 20, 0.1), "#d9c08c"), [vat_lieu("san", kieu="toon")], vien=0).location = (0, 0, -0.05)
    ghe = thanh_vat("ghe", ghe_dau(), [vat_lieu("san")])
    ghe.location = (0, dt.LUI_GHE, 0)
    cu_, _ = nap("dao-cu.glb")
    dao_cu = {o.name.split(".")[0]: o for o in cu_}
    kiem_truc(DAY / "glb" / (phai + ".glb"))
    cam = {"rut_sung": "sung", "ban_tai_ban": "sung", **dict.fromkeys(("rut_kiem", "dau_a", "dau_b"), "kiem"), "dau_kiem_thang": "kiem", "dau_kiem_thua": "kiem"}
    ngam(may, tuple(map(float, os.environ.get("GOC", "-3.2,-6.0,2.3").split(","))), (0, 0, 0.70))  # GOC=x,y,z để nhìn từ chỗ khác
    ra = Path(ra)
    ra.mkdir(parents=True, exist_ok=True)
    for c in clips:
        c, _, doan = c.partition("@")  # "clip@20-34" chỉ xem khung 20 tới 34
        nguon, ten = (chung, c[6:]) if c.startswith("chung:") else (cl, c)
        act = nguon[ten]
        arm.animation_data_create()
        for t in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(t)
        arm.animation_data.action = act
        arm.animation_data.action_slot = act.slots[0]
        n = act.frame_range[1]
        ghe.hide_render = ten not in NGOI
        khung, kieu = int(os.environ.get("KHUNG", "10")), MAT.get(ten, ("thuong", 0))
        tep = []
        a0, a1 = map(float, doan.split("-")) if doan else (0, 0)
        for i in range(khung):
            f = n * i / (khung - 1) if not doan else a0 + (a1 - a0) * i / (khung - 1)
            for x, o in luoi.items():
                if x.startswith("mat_"):
                    o.hide_render = x != "mat_" + (kieu[0] if f >= kieu[1] else "thuong")
            s.frame_set(int(f), subframe=f - int(f))
            for x, o in dao_cu.items():  # gắn y như web: con của vat_R, biến đổi đơn vị
                o.hide_render = cam.get(ten) != x
                pb = arm.pose.bones["vat_R"]
                o.matrix_world = arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ Matrix.Translation(pb.bone.head_local)
            if "do_R" in luoi:
                luoi["do_R"].hide_render = ten in cam
            p = ra / f"_{phai}_{c.replace(":", "-")}_{i}.png"
            render(p, 300, 300, 8)
            tep.append(str(p))
        subprocess.run(["magick", *tep, "+append", str(ra / f"{phai}__{c.replace(":", "-")}{"_" + doan if doan else ""}.png")], check=True)
        for p in tep:
            Path(p).unlink()
    print("STAGE_DONE kiem_glb", phai)


a = sys.argv[sys.argv.index("--") + 1 :]
main(a[0], a[1], a[2:])
