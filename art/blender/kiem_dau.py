"""Xem cặp đấu kiếm từ GLB thật: hai phái đứng cách nhau 1,10 m, kiếm gắn vào vat_R y như web.
Blender -b --python-exit-code 1 -P kiem_dau.py -- <thư mục ra> <phái A> <phái B> <x,y,z máy> <bề ngang m> <khung,khung,...>
"""
import math
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY))

import bpy
from mathutils import Matrix

from blender_cau import den_nang, dung_nut, may_quay, ngam, render, thanh_vat, vat_lieu, xoa_canh
from khoi import Khoi, hop

a = sys.argv[sys.argv.index("--") + 1 :]
ra, phai, goc, ngang, khung = Path(a[0]), a[1:3], tuple(map(float, a[3].split(","))), float(a[4]), list(map(int, a[5].split(",")))
s = xoa_canh()
s.render.fps = 24
den_nang()
may = may_quay()
may.data.type, may.data.ortho_scale = "ORTHO", ngang
s.world.color = (0.75, 0.62, 0.40)


def nap(tep):
    cu = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(DAY / "glb" / tep))
    return [o for o in bpy.data.objects if o not in cu[0]], {x.name.split(".")[0].removesuffix("_khung"): x for x in bpy.data.actions if x not in cu[1]}


obs, chung = nap("dong-tac.glb")
for o in obs:
    o.hide_render = True
nguoi = []
for i, p in enumerate(phai):
    obs, cl = nap(p + ".glb")
    arm = next(o for o in obs if o.type == "ARMATURE")
    act = cl.get("dau_" + "ab"[i]) or chung["dau_" + "ab"[i]]
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
    arm.animation_data.action = act
    arm.animation_data.action_slot = act.slots[0]
    vo = bpy.data.objects.new("vo", None)
    s.collection.objects.link(vo)
    arm.parent = vo
    if i:
        vo.location, vo.rotation_euler = (0, -1.10, 0), (0, 0, math.pi)
    k, _ = nap("dao-cu.glb")
    for o in k:
        o.hide_render = not o.name.startswith("kiem")
    luoi = {o.name.split(".")[0]: o for o in obs if o.type == "MESH" and o.parent == arm}
    if "do_R" in luoi:
        luoi["do_R"].hide_render = True
    nguoi.append((arm, luoi, next(o for o in k if o.name.startswith("kiem"))))
for m in bpy.data.materials:
    g = m.name.split(".")[0]
    if g in ("mau_phang", "dai_lung", "da_mat", "vien") and m.users:
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        mix = next((n for n in m.node_tree.nodes if n.type == "MIX"), None)
        c = (mix.inputs[7].default_value if mix else bsdf.inputs["Base Color"].default_value)[:3] if bsdf else (1, 1, 1)
        h = lambda x: round(255 * (12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055))
        m["kieu"], m["mau"] = "vien" if g == "vien" else "mat" if g == "da_mat" else "toon", "#%02x%02x%02x" % tuple(h(x) for x in c)
        dung_nut(m)
        for n in m.node_tree.nodes:
            if n.type == "VERTEX_COLOR":
                n.layer_name = ""
        m.use_backface_culling = m.use_backface_culling_shadow = True
thanh_vat("san", Khoi().them(hop(20, 20, 0.1), "#d9c08c"), [vat_lieu("san", kieu="toon")], vien=0).location = (0, 0, -0.05)
ngam(may, (goc[0], goc[1] - 0.55, goc[2]), (0, -0.55, 0.62))
ra.mkdir(parents=True, exist_ok=True)
tep = []
for f in khung:
    s.frame_set(f)
    bpy.context.view_layer.update()
    for i, (arm, luoi, kiem) in enumerate(nguoi):
        for x, o in luoi.items():
            if x.startswith("mat_"):
                o.hide_render = x != ("mat_giat_minh" if i and f >= 68 else "mat_thuong")
        pb = arm.pose.bones["vat_R"]
        kiem.matrix_world = arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ Matrix.Translation(pb.bone.head_local)
        kiem.hide_render = not i and f >= 110
    tep.append(str(ra / f"_{f}.png"))
    render(ra / f"_{f}.png", 440, 300, 8)
hang = [["(", *tep[i : i + 6], "+append", ")"] for i in range(0, len(tep), 6)]
subprocess.run(["magick", *sum(hang, []), "-append", str(ra / f"dau_{phai[0]}_{phai[1]}.png")], check=True)
for t in tep:
    Path(t).unlink()
print("STAGE_DONE kiem_dau")
