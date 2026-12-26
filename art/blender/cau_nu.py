"""Nữ hiệp trong Blender: như blender_cau.NhanVat nhưng lấy hình từ nu.py và phóng nút xương lên nu.CO_NU lần."""
import bpy
import numpy as np

import nu
from blender_cau import NhanVat, dung_xuong, phap_tuyen_dinh, vat_lieu
from khoi import MUC, muot, tuyen_tinh
from xuong import XUONG


def phap_tuyen_mat(V, F, vl):
    """Pháp tuyến đỉnh cho da: dẹt bớt theo chiều đứng để bóng chỉ đổ bên má và dưới cằm, không cắt ngang miệng."""
    N, _ = phap_tuyen_dinh(V, F)
    ra = np.zeros_like(V)
    for i in {v for f, m in zip(F, vl) if m == 2 for v in f}:
        q = V[i] - nu.TAM_DAU
        if q[2] < -0.202:  # cổ và gầm cằm
            continue
        d = np.array([q[0], q[1], 0.0])
        d /= max(np.linalg.norm(d), 1e-6)
        giu = 0.22 + 0.5 * float(muot(-0.17, -0.205, q[2]))
        n = d * (1 - giu) + N[i] * giu + np.array([0, 0, 0.12])
        ra[i] = n / np.linalg.norm(n)
    return ra


def luoi(ten, k, vl, cha, vien, bong=True):
    """Như blender_cau.thanh_vat, thêm: k.che bỏ bớt mặt khuất, pháp tuyến riêng cho da mặt."""
    V0 = np.array(k.V, float)
    day, che = np.array(k.day), getattr(k, "che", {})
    F, C, tron, chi_so, goc = [], [], [], [], []
    for i, f in enumerate(k.F):
        if che.get(i) != "vien":
            F.append(f), C.append(k.C[i]), tron.append(k.tron[i]), chi_so.append(k.vl[i]), goc.append(i)
    V, W, he_so_vien = V0, list(k.W), len(F)
    pn = phap_tuyen_mat(V0, k.F, k.vl)
    if vien:
        co = [i for i, f in enumerate(k.F) if min(day[list(f)]) > 0]
        N, he = phap_tuyen_dinh(V0, [k.F[i] for i in co])
        ve = [i for i in co if che.get(i) != "chinh"]
        dung = sorted({v for i in ve for v in k.F[i]})
        moi = {v: len(V0) + j for j, v in enumerate(dung)}
        V = np.vstack([V0, V0[dung] + N[dung] * (vien * day[dung] * he[dung])[:, None]])
        W += [W[v] for v in dung]
        pn = np.vstack([pn, np.zeros((len(dung), 3))])
        for i in ve:
            F.append(tuple(moi[v] for v in reversed(k.F[i])))
            C.append("#ffffff"), tron.append(True), chi_so.append(len(vl))
    dung = np.unique(np.concatenate([np.array(f) for f in F]))  # bỏ đỉnh thừa
    doi = np.full(len(V), -1)
    doi[dung] = np.arange(len(dung))
    V, W, pn, F = V[dung], [W[i] for i in dung], pn[dung], [tuple(int(doi[i]) for i in f) for f in F]
    me = bpy.data.meshes.new(ten)
    me.from_pydata(V.tolist(), [], F)
    for m in vl:
        me.materials.append(m)
    if vien:
        me.materials.append(vat_lieu("vien", MUC, "vien"))
    me.polygons.foreach_set("material_index", chi_so)
    me.polygons.foreach_set("use_smooth", tron)
    bo_mau = {h: tuyen_tinh(h) for h in set(C)}
    mau = np.concatenate([np.tile(bo_mau[c], len(f)) for c, f in zip(C, F)])
    md, o = getattr(k, "mau_dinh", {}), 0
    for i, f in enumerate(F):
        if i < he_so_vien and goc[i] in md:
            for j, h in enumerate(md[goc[i]]):
                mau[(o + j) * 4 : (o + j) * 4 + 4] = tuyen_tinh(h)
        o += len(f)
    at = me.color_attributes.new("mau", "FLOAT_COLOR", "CORNER")
    at.data.foreach_set("color", mau)
    me.color_attributes.active_color = at
    me.update()
    if pn.any():
        me.normals_split_custom_set_from_vertices(pn.tolist())
    ob = bpy.data.objects.new(ten, me)
    ob.visible_shadow = bong
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = cha
    ob.modifiers.new("xuong", "ARMATURE").object = cha
    nhom = {}
    for i, w in enumerate(W):
        for x, t in w.items():
            if t > 0.004:
                nhom.setdefault(x, {}).setdefault(round(t, 3), []).append(i)
    for x, theo in nhom.items():
        g = ob.vertex_groups.new(name=x)
        for t, ds in theo.items():
            g.add(ds, t, "REPLACE")
    return ob


class NhanVatNu(NhanVat):
    def __init__(self, ma):
        self.ma, self.c = ma, nu.PHAI_NU[ma]
        self.xuong = dung_xuong(f"xuong_{ma}_nu")
        self.xuong.scale = (nu.CO_NU,) * 3
        vl = [vat_lieu("mau_phang", kieu="toon"), vat_lieu(f"dai_lung_{ma}", self.c["dai"], "toon"), vat_lieu("da_mat", kieu="mat")]
        self.vat = {}
        for x, k in nu.dung_nu(ma).items():
            mat = x.startswith("mat_")
            if mat:
                k.vl = [2] * len(k.vl)  # để tính pháp tuyến kiểu da
            o = luoi(f"{x}_{ma}", k, vl if x == "than" else vl[2:] if mat else vl[:1], self.xuong, 0 if mat else nu.DAY_VIEN_NU, bong=not mat)
            if mat:
                o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
            self.vat[x] = o
        self.goc_nghi = {b: np.array(self.xuong.data.bones[b].matrix_local.to_3x3()) for b in XUONG}
        self.q = {}
        self.net_mat("thuong")
