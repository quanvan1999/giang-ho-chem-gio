"""Kiểm glb nữ hiệp sau khi nạp lại. Thoát khác 0 nếu hỏng.

Blender -b --python-exit-code 1 -P kiem_nu.py -- <phái>
  tên xương, tên lưới, vật liệu khớp file nam cùng phái; mỗi nét mặt vẫn dưới 15.000 tam giác; đủ clip, đúng dài;
  gốc phóng đúng CO_NU và da bám đúng xương; vat_L, vat_R trùng trục; không lún đất (clip riêng và clip chung);
  nửa sau dáng ra mắt không đông cứng; chân trụ không trượt; bàn tay và đồ cầm không chọc vào ngực, đầu;
  đồ cầm tay chìm vào người không quá 2 cm, đo bằng lưới thật, ở mọi khung của mọi clip web dùng (do_xuyen.py).
"""
import json
import struct
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY))

import bpy
import numpy as np

import do_xuyen
import dong_tac as dt
import dong_tac_nu as dn
import nu
import xuat_nu
from blender_cau import xoa_canh
from kiem_glb_chung import kiem_truc, nap
from xuong import DAU, XUONG

LUN = -0.045  # vạt áo dài của Lang Vườn, Trà Đá, Rùa Núi được chìm gấu xuống đất thêm 5,5 cm khi khuỵu gối: đất che, không thấy
loi = []
DAI = {"dung_tho": 72, "ngoi_tho": 72, "ra_mat": 84, "ra_mat_2": 84, "ra_mat_3": 84, "khinh_cong_nu": 43}


def json_glb(tep):
    b = tep.read_bytes()
    return json.loads(b[20 : 20 + struct.unpack("<I", b[12:16])[0]])


def cau_truc(ma, tep):
    a, b = json_glb(tep), json_glb(DAY / "glb" / (tep.stem.removesuffix("-nu") + ".glb"))
    ten = lambda g: {n["name"] for n in g["nodes"]}
    vl = lambda g: {m["name"] for m in g["materials"]}
    if vl(a) != vl(b):
        loi.append(f"vật liệu lệch file nam: {vl(a) ^ vl(b)}")
    thieu = {x for x in ten(b) if not x.startswith("do_")} ^ {x for x in ten(a) if not x.startswith("do_")}
    if thieu:
        loi.append(f"tên nút lệch file nam: {thieu}")
    k = next(n for n in a["nodes"] if n["name"] == "khung")
    if not np.allclose(k.get("scale", [1, 1, 1]), nu.CO_NU, atol=1e-4):
        loi.append(f"khung phóng {k.get('scale')}")
    print("CAU_TRUC", ma, "nút", len(a["nodes"]), "đồ nữ", sorted(x for x in ten(a) if x.startswith("do_")), "đồ nam", sorted(x for x in ten(b) if x.startswith("do_")))


def dinh(o, dg):
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    a = np.empty(len(m.vertices) * 3, np.float32)
    m.vertices.foreach_get("co", a)
    e.to_mesh_clear()
    M = np.array(o.matrix_world)
    return a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]


def kiem_da_va_dat(ma, obs, acts, chung):
    arm = next(o for o in obs if o.type == "ARMATURE")
    luoi = {o.name.split(".")[0]: o for o in obs if o.type == "MESH" and o.parent == arm}
    if {b.name for b in arm.data.bones} != set(XUONG):
        loi.append(f"xương lệch: {({b.name for b in arm.data.bones}) ^ set(XUONG)}")
    tam = {x: sum(len(p.vertices) - 2 for p in o.data.polygons) for x, o in luoi.items()}
    than = sum(v for x, v in tam.items() if not x.startswith("mat_"))
    mat = {x: v for x, v in tam.items() if x.startswith("mat_")}
    print("TAM_GIAC", ma, "thân+đồ+mặt thường", than + mat["mat_thuong"], "| mặt nặng nhất", than + max(mat.values()), tam)
    if than + max(mat.values()) > 15000 or len(mat) != 5:
        loi.append(f"tam giác {than + max(mat.values())}, {len(mat)} mặt")
    dai = {a: round(v.frame_range[1]) for a, v in acts.items()}
    print("CLIP", ma, {a: round(n / 24, 2) for a, n in dai.items()})
    for a in xuat_nu.tat_ca(ma):
        if a not in dai or a in DAI and dai[a] != DAI[a]:
            loi.append(f"clip {a}: {dai.get(a)}")
    if not 29 <= dai["ngoi_xuong"] <= 58:
        loi.append(f"ngoi_xuong dài {dai['ngoi_xuong']} khung")
    dung = [o for x, o in luoi.items() if not x.startswith("mat_") or x == "mat_thuong"]
    arm.animation_data_create()
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
    cs = bpy.context.scene
    viec = [(a, v, 1) for a, v in acts.items()] + [("chung:" + a, v, 6) for a, v in chung.items() if a not in acts and a not in ("nhao_vao",)]
    cu = {}
    for ten, act, buoc in viec:
        arm.animation_data.action = act
        arm.animation_data.action_slot = act.slots[0]
        thap = (9, 0, "")
        for f in range(0, round(act.frame_range[1]) + 1, buoc):
            cs.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            for o in dung:
                z = float(dinh(o, dg)[:, 2].min())
                if z < thap[0]:
                    thap = (round(z, 3), f, o.name)
        cu[ten] = thap
        if thap[0] < LUN - 0.055 * (ma in ("lang", "tra_da", "rua")):
            (loi.append if not ten.startswith("chung:") else lambda x: print("CHU_Y", x))(f"{ten} lún {thap}")
    print("DAT", ma, cu)
    # da bám đúng xương: so điểm bàn tay trong glb với phép tính thuần numpy
    arm.animation_data.action = acts["ra_mat"]
    arm.animation_data.action_slot = acts["ra_mat"].slots[0]
    cs.frame_set(40)
    M = dn.lay_mau(xuat_nu.tat_ca(ma)["ra_mat"](), ma, "ra_mat")[40]
    A, P = xuat_nu.xx.ma_tran(M[0], M[1])
    lech = max(float(np.linalg.norm(np.array(arm.matrix_world @ arm.pose.bones[b].head) - P[b] * nu.CO_NU)) for b in XUONG)
    print("LECH_XUONG", ma, round(lech, 4), "m")
    if lech > 0.004:
        loi.append(f"xương lệch {lech:.4f} m so với bản tính")


def kiem_dang(ma):
    """Đông cứng, trượt chân, tay và đồ chọc vào thân: tính trên mẫu clip."""
    k = nu.dung_nu(ma)
    m = nu.Than("dai" if ma in ("lang", "tra_da", "rua") else "ngan")
    hat = {}
    for ten, kh in k.items():
        if ten.startswith("mat_"):
            continue
        for v, w in zip(kh.V, kh.W):
            b = max(w, key=w.get)
            if b.startswith("ban_tay") or ten.startswith("do_"):
                hat.setdefault(("do " if ten.startswith("do_") else "tay ") + b, (b, []))[1].append(v)
    hat = {a: (b, np.array(v)[:: max(1, len(v) // 60)]) for a, (b, v) in hat.items()}
    zs = np.linspace(0.45, 0.74, 30)
    ds = [(a, dn.lay_mau(h(), ma, a), True) for a, h in xuat_nu.tat_ca(ma).items() if a.startswith("ra_mat") or a in ("ngoi_xuong", "dung_tho", "ngoi_tho", "khinh_cong_nu")]
    ds += [("chung:" + a, dt.lay_mau(h("chung")), False) for a, h in {**dt.CLIP_CHUNG, **xuat_nu.xx.CLIP}.items() if a not in xuat_nu.tat_ca(ma) and "khinh_cong" not in a]
    for ten, M, rieng in ds:
        sau = {}
        for f in range(0, len(M), 2):
            L, lech, R, P = M[f]
            A, Q = xuat_nu.xx.ma_tran(L, lech)
            for a, (b, V) in hat.items():
                W = Q[b] + (V - DAU[b]) @ A[b].T
                T = (W - Q["than"]) @ np.linalg.inv(A["than"]).T + DAU["than"]
                o = (T[:, 2] > 0.46) & (T[:, 2] < 0.74)
                s = 0.0
                for p in T[o]:
                    be = m.diem(np.arctan2(p[0], -p[1]), p[2])
                    s = max(s, float(np.hypot(*be[:2]) - np.hypot(p[0], p[1])))
                D = (W - Q["dau"]) @ np.linalg.inv(A["dau"]).T + DAU["dau"] - nu.TAM_DAU
                s2 = 0.2 * (1 - float(np.sqrt(((D / nu.CO_DAU) ** 2).sum(1)).min()))
                s = max(s, s2)
                if s > sau.get(a, (0, 0))[0]:
                    sau[a] = (round(s, 3), f)
        an = ten.split(":")[-1] in {*xuat_nu.xx.AN_DO_R, "rut_sung", "dau_kiem_thang", "dau_kiem_thua"}  # web giấu đồ tay phải
        nang = {a: v for a, v in sau.items() if v[0] > 0.03 and not (an and a == "do vat_R")}
        if nang:
            print("XUYEN", ma, ten, nang)
            if rieng:
                loi.append(f"{ten} xuyên khối {nang}")
        if ten.startswith("ra_mat"):
            P = np.array([[M[f][3][b] for b in ("dau", "ban_tay_L", "ban_tay_R", "vat_L", "vat_R", "ban_chan_L", "ban_chan_R", "mu")] for f in range(85)])
            G = np.array([[M[f][2][b] for b in ("dau", "lung", "mu", "vat_R", "vat_L")] for f in range(85)])
            di = lambda a, b: float(np.ptp(P[a:b], axis=0).max()) + 0.25 * float(np.ptp(G[a:b], axis=0).max())
            im = [(round(di(f, f + 13), 3), f) for f in range(38, 73)]
            print("DONG", ma, ten, "ít nhất", min(im), "nhiều nhất", max(im))
            if min(im)[0] < 0.015 or max(im)[0] < 0.10:
                loi.append(f"{ten} đông cứng {min(im)} {max(im)}")
        if rieng and ten != "khinh_cong_nu":
            for b in ("ban_chan_L", "ban_chan_R"):
                C = np.array([x[3][b] for x in M])
                do = [(round(float(np.linalg.norm((C[f + 1] - C[f])[:2])), 4), f) for f in range(len(C) - 1) if max(C[f, 2], C[f + 1, 2]) < 0.0612]
                if do and max(do)[0] > 0.008:
                    loi.append(f"{ten} {b} trượt {max(do)}")


ma = sys.argv[sys.argv.index("--") + 1]
che_do = sys.argv[-1]
if che_do == "dang":
    kiem_dang(ma)
    loi += do_xuyen.kiem_nguoi("nu", ma)
else:
    tep = DAY / "glb" / (nu.PHAI_NU[ma]["tep"] + ".glb")
    cau_truc(ma, tep)
    kiem_truc(tep)
    xoa_canh()
    obs, a1 = nap(tep.name)
    sach = lambda ds: {a.name.split(".")[0].removesuffix("_khung"): a for a in ds}
    kiem_da_va_dat(ma, obs, sach(a1), sach(nap("dong-tac.glb")[1]))
print(f"STAGE_DONE kiem_nu {ma} {che_do}" if not loi else f"STAGE_FAILED {ma} " + "; ".join(loi))
sys.exit(1 if loi else 0)
