"""Bảng ảnh trước và sau từ GLB thật: mỗi việc một ô đôi, trái là glb cũ, phải là glb mới, cùng khung cùng góc máy.
Blender -b --python-exit-code 1 -P bang_ne.py -- <ảnh ra.png> <thư mục glb cũ> <thư mục glb mới> <việc> [việc ...]
việc:  rua-nui:tau_hoa:87            một người, khung 87 (thêm :x,y,z để đổi chỗ đặt máy)
       giao-nham+giao-nham-nu:56     hai người đang đấu kiếm, khung 56
Cột chữ ghi ở nhật ký chứ không vẽ lên ảnh.
"""
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
from mathutils import Matrix

import do_xuyen as dx
from blender_cau import den_nang, dung_nut, may_quay, ngam, render, thanh_vat, vat_lieu, xoa_canh
from khoi import Khoi, hop

a = sys.argv[sys.argv.index("--") + 1 :]
RA, NGUON, VIEC = a[0], a[1:3], a[3:]
O = int(os.environ.get("O", "360"))  # cạnh mỗi ô, điểm ảnh


def nap(tep):
    cu = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(tep))
    return [o for o in bpy.data.objects if o not in cu[0]], {x.name.split(".")[0].removesuffix("_khung"): x for x in bpy.data.actions if x not in cu[1]}


def to_mau():
    """Vật liệu glb -> hai nấc sáng tối như trên web."""
    for m in bpy.data.materials:
        g = m.name.split(".")[0]
        if g in ("mau_phang", "dai_lung", "da_mat", "vien") and m.users and "kieu" not in m:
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


def nguoi(tm, ten, clip, f, chung, dich=None):
    obs, cl = nap(Path(tm) / f"{ten}.glb")
    arm = next(o for o in obs if o.type == "ARMATURE")
    act = cl.get(clip) or chung[clip]
    arm.animation_data_create()
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
    arm.animation_data.action, arm.animation_data.action_slot = act, act.slots[0]
    if dich:
        vo = bpy.data.objects.new("vo", None)
        bpy.context.scene.collection.objects.link(vo)
        arm.parent, vo.location, vo.rotation_euler = vo, dich, (0, 0, math.pi)
    for o in obs:
        g = o.name.split(".")[0]
        if g.startswith("mat_"):
            o.hide_render = g != "mat_thuong"
        if g.startswith("do_"):
            o.hide_render = not dx.hien(clip, g[-1], f)
    if clip in dx.KIEM_HIEN and not dx.hien(clip, "R", f):
        ks, _ = nap(Path(tm) / "dao-cu.glb")
        for o in ks:
            o.hide_render = not o.name.startswith("kiem")
        return arm, next(o for o in ks if o.name.startswith("kiem"))
    return arm, None


tep = []
with tempfile.TemporaryDirectory() as tam:
    for v in VIEC:
        ten, *con = v.split(":")
        doi = ten.split("+")
        clip, con = ("dau", con) if len(doi) == 2 else (con[0], con[1:])
        f = int(con[0])
        goc = tuple(map(float, con[1].split(","))) if len(con) > 1 else (4.2, -2.2, 1.6) if len(doi) == 2 else (-2.6, -5.0, 1.9)
        for tm in NGUON:
            s = xoa_canh()
            s.render.fps = 24
            den_nang()
            may = may_quay()
            may.data.type, may.data.ortho_scale = "ORTHO", 2.1 if len(doi) == 2 else 1.7
            s.world.color = (0.75, 0.62, 0.40)
            chung = nap(Path(tm) / "dong-tac.glb")
            for o in chung[0]:
                o.hide_render = True
            ds = [nguoi(tm, doi[0], "dau_a", f, chung[1]), nguoi(tm, doi[1], "dau_b", f, chung[1], (0, -1.10, 0))] if len(doi) == 2 else [nguoi(tm, ten, clip, f, chung[1])]
            to_mau()
            thanh_vat("san", Khoi().them(hop(20, 20, 0.1), "#d9c08c"), [vat_lieu("san", kieu="toon")], vien=0).location = (0, 0, -0.05)
            y = -0.55 if len(doi) == 2 else 0.0
            ngam(may, (goc[0], goc[1] + y, goc[2]), (0, y, 0.78))
            s.frame_set(f)
            bpy.context.view_layer.update()
            for arm, kiem in ds:
                if kiem:
                    pb = arm.pose.bones["vat_R"]
                    kiem.matrix_world = arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ Matrix.Translation(pb.bone.head_local)
            tep.append(f"{tam}/{len(tep)}.png")
            render(tep[-1], O, O, 8)
        print("O", len(tep) // 2, v)
    subprocess.run(["magick", "montage", *tep, "-tile", "4x" if len(VIEC) > 1 else "2x", "-geometry", "+3+3", RA], check=True)
print("STAGE_DONE bang_ne", RA)
