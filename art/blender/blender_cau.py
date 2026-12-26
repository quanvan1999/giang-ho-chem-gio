"""Cầu nối numpy -> Blender: vật liệu, lưới, bộ xương, đặt tư thế, render."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

from khoi import MUC, tuyen_tinh
from xuong import DAU, DUOI, XUONG

DAY_VIEN = 0.0105  # mét


def xoa_canh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.render.fps = 24
    s.eevee.taa_render_samples = 24
    s.world = bpy.data.worlds.new("troi")
    s.world.color = (0, 0, 0)
    return s


def vat_lieu(ten, mau="#ffffff", kieu="toon"):
    """toon: hai nấc sáng tối · phang: không ăn sáng · vien: mực, bỏ mặt lưng · pbr: để xuất GLB."""
    m = bpy.data.materials.get(ten)
    if m:
        return m
    m = bpy.data.materials.new(ten)
    m["kieu"], m["mau"] = kieu, mau
    m.use_backface_culling = m.use_backface_culling_shadow = kieu == "vien"
    dung_nut(m)
    return m


HUONG_NANG = (-0.42, -1.0, 0.95)


def dung_nut(m, xuat=False):
    nt, kieu, mau = m.node_tree, m["kieu"], tuyen_tinh(m["mau"])
    nt.nodes.clear()
    N = lambda t, **k: [n := nt.nodes.new(t)] + [setattr(n, a, b) for a, b in k.items()]
    L = nt.links.new
    ra = N("ShaderNodeOutputMaterial")[0]
    m.diffuse_color = mau
    if xuat:
        b = N("ShaderNodeBsdfPrincipled")[0]
        b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = 1.0, 0.0
        b.inputs["Base Color"].default_value = mau
        L(b.outputs[0], ra.inputs[0])
        if kieu != "vien":  # màu nằm ở COLOR_0, hệ số nằm ở vật liệu
            a = N("ShaderNodeVertexColor", layer_name="mau")[0]
            x = N("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")[0]
            x.inputs[0].default_value = 1.0
            x.inputs[7].default_value = mau
            L(a.outputs[0], x.inputs[6])
            L(x.outputs[2], b.inputs["Base Color"])
        return
    e = N("ShaderNodeEmission")[0]
    L(e.outputs[0], ra.inputs[0])
    if kieu == "vien":
        e.inputs[0].default_value = mau
        return
    a = N("ShaderNodeVertexColor", layer_name="mau")[0]
    x = N("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")[0]
    x.inputs[0].default_value = 1.0
    x.inputs[7].default_value = mau
    L(a.outputs[0], x.inputs[6])
    if kieu == "phang":
        L(x.outputs[2], e.inputs[0])
        return
    if kieu == "mat":  # da mặt: chỉ xét góc với nắng, bỏ qua bóng đổ để nón, nồi không làm lem nét mặt
        d = N("ShaderNodeNewGeometry")[0]
        s = N("ShaderNodeVectorMath", operation="DOT_PRODUCT")[0]
        s.inputs[1].default_value = Vector(HUONG_NANG).normalized()
        noi = (d.outputs["Normal"], s.outputs["Value"])
    else:
        d = N("ShaderNodeBsdfDiffuse")[0]
        s = N("ShaderNodeShaderToRGB")[0]
        noi = (d.outputs[0], s.outputs[0])
    r = N("ShaderNodeMapRange")[0]  # nấc cứng, mép hơi mềm để khử răng cưa
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.20, 0.235
    t = N("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")[0]
    t.inputs[0].default_value = 1.0
    t.inputs[7].default_value = (0.50, 0.42, 0.47, 1)
    y = N("ShaderNodeMix", data_type="RGBA")[0]
    L(noi[0], s.inputs[0])
    L(noi[1], r.inputs["Value"])
    L(r.outputs[0], y.inputs[0])
    L(x.outputs[2], t.inputs[6])
    L(t.outputs[2], y.inputs[6])
    L(x.outputs[2], y.inputs[7])
    L(y.outputs[2], e.inputs[0])


def phap_tuyen_dinh(V, F):
    """Pháp tuyến đỉnh và hệ số để vỏ cách đều mặt ngay cả ở góc vuông."""
    N = np.zeros_like(V)
    fn = []
    for f in F:
        p = V[list(f)]
        n = np.zeros(3)
        for i in range(len(p)):  # Newell
            a, b = p[i], p[(i + 1) % len(p)]
            n += np.cross(a, b)
        l = np.linalg.norm(n)
        fn.append(n / l if l > 1e-12 else n)
        for i in f:
            N[i] += n
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    cos = np.ones(len(V))
    for f, n in zip(F, fn):
        for i in f:
            cos[i] = min(cos[i], float(N[i] @ n))
    return N, 1 / np.clip(cos, 0.6, 1)


def thanh_vat(ten, k, vl, cha=None, vien=DAY_VIEN, bo_suu_tap=None, vl_vien="vien", bong=True):
    """Khoi -> object. vl: danh sách vật liệu. Vỏ mực lật mặt được dựng thẳng vào lưới, vật liệu cuối cùng."""
    V = np.array(k.V, float)
    F, C, tron, chi_so = list(k.F), list(k.C), list(k.tron), list(k.vl)
    W = list(k.W)
    if vien:
        day = np.array(k.day)
        co = [i for i, f in enumerate(k.F) if min(day[list(f)]) > 0]
        if co:
            dung = sorted({v for i in co for v in k.F[i]})
            moi = {v: len(V) + j for j, v in enumerate(dung)}
            N, he = phap_tuyen_dinh(V, [k.F[i] for i in co])
            V = np.vstack([V, V[dung] + N[dung] * (vien * day[dung] * he[dung])[:, None]])
            W += [W[v] for v in dung]
            for i in co:
                F.append(tuple(moi[v] for v in reversed(k.F[i])))
                C.append("#ffffff")
                tron.append(True)
                chi_so.append(len(vl))
    me = bpy.data.meshes.new(ten)
    me.from_pydata(V.tolist(), [], F)
    for m in vl:
        me.materials.append(m)
    if vien:
        me.materials.append(vat_lieu(vl_vien, MUC, "vien"))
    me.polygons.foreach_set("material_index", chi_so)
    me.polygons.foreach_set("use_smooth", tron)
    bo_mau = {h: tuyen_tinh(h) for h in set(C)}
    mau = np.concatenate([np.tile(bo_mau[c], len(f)) for c, f in zip(C, F)])
    if hasattr(k, "mau_dinh"):  # mặt chuyển sắc: màu riêng từng góc
        o = 0
        for i, f in enumerate(F):
            for j in range(len(f)):
                if i in k.mau_dinh:
                    mau[(o + j) * 4 : (o + j) * 4 + 4] = tuyen_tinh(k.mau_dinh[i][j])
            o += len(f)
    at = me.color_attributes.new("mau", "FLOAT_COLOR", "CORNER")
    at.data.foreach_set("color", mau)
    me.color_attributes.active_color = at
    me.update()
    ob = bpy.data.objects.new(ten, me)
    ob.visible_shadow = bong
    (bo_suu_tap or bpy.context.scene.collection).objects.link(ob)
    if cha is not None:
        ob.parent = cha
        md = ob.modifiers.new("xuong", "ARMATURE")
        md.object = cha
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


def dung_xuong(ten, bo_suu_tap=None):
    ar = bpy.data.armatures.new(ten)
    ob = bpy.data.objects.new(ten, ar)
    (bo_suu_tap or bpy.context.scene.collection).objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for b, (cha, a, z) in XUONG.items():
        e = ar.edit_bones.new(b)
        e.head, e.tail, e.roll = a, z, 0
        if cha:
            e.parent = ar.edit_bones[cha]
    bpy.ops.object.mode_set(mode="OBJECT")
    for p in ob.pose.bones:
        p.rotation_mode = "QUATERNION"
    return ob


class NhanVat:
    def __init__(self, ma, bo_suu_tap=None):
        from nhan_vat import PHAI, dung_nhan_vat

        self.ma, self.c = ma, PHAI[ma]
        self.xuong = dung_xuong(f"xuong_{ma}", bo_suu_tap)
        vl = [vat_lieu("mau_phang", kieu="toon"), vat_lieu(f"dai_lung_{ma}", self.c["dai"], "toon"), vat_lieu("da_mat", kieu="mat")]
        self.vat = {}
        for x, k in dung_nhan_vat(ma).items():
            mat = x.startswith("mat_")
            self.vat[x] = thanh_vat(f"{x}_{ma}", k, vl if x == "than" else vl[2:] if mat else vl[:1], self.xuong, 0 if mat else DAY_VIEN, bo_suu_tap, bong=not mat)
        self.goc_nghi = {b: np.array(self.xuong.data.bones[b].matrix_local.to_3x3()) for b in XUONG}
        self.q = {}
        self.net_mat("thuong")

    def net_mat(self, kieu, khung=None):
        for x, o in self.vat.items():
            if x.startswith("mat_"):
                an = x != f"mat_{kieu}"
                o.hide_render = o.hide_viewport = an
                if khung is not None:  # luôn ghi khoá cho mọi lớp mặt, kể cả lớp không đổi
                    o.keyframe_insert("hide_render", frame=khung)

    def dat(self, L, lech, vi_tri=(0, 0, 0), yaw=0.0, khung=None, goc=True):
        """Đặt tư thế đã giải lên xương; có khung thì ghi khoá."""
        if goc:
            self.xuong.location = vi_tri
            self.xuong.rotation_euler = (0, 0, math.radians(yaw))
            if khung is not None:
                self.xuong.keyframe_insert("location", frame=khung)
                self.xuong.keyframe_insert("rotation_euler", frame=khung)
        for b, l in L.items():
            pb, Rn = self.xuong.pose.bones[b], self.goc_nghi[b]
            co = np.linalg.norm(l, axis=0)
            q = Matrix((Rn.T @ (l / co) @ Rn).tolist()).to_quaternion()
            if b in self.q and self.q[b].dot(q) < 0:
                q.negate()
            self.q[b] = q
            pb.rotation_quaternion = q
            pb.location = Vector(Rn.T @ np.asarray(lech[b], float))
            S = np.abs(Rn.T @ np.diag(co) @ Rn)
            pb.scale = Vector(np.diag(S))
            if khung is not None:
                pb.keyframe_insert("rotation_quaternion", frame=khung)
                if b in ("goc", "hong", "dau", "mu", "lung", "lung2"):
                    pb.keyframe_insert("location", frame=khung)
                if b in ("goc", "than", "dau", "vay"):
                    pb.keyframe_insert("scale", frame=khung)


def den_nang(huong=HUONG_NANG):
    d = bpy.data.lights.new("nang", "SUN")
    d.energy, d.angle = math.pi, 0.0
    d.use_shadow = True
    ob = bpy.data.objects.new("nang", d)
    ob.rotation_euler = Vector(huong).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def may_quay(ten="may"):
    c = bpy.data.cameras.new(ten)
    c.clip_start, c.clip_end = 0.05, 400
    ob = bpy.data.objects.new(ten, c)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.scene.camera = ob
    ob.rotation_mode = "QUATERNION"
    return ob


def ngam(may, tu, den, tieu_cu=50, nghieng=0.0, khung=None):
    may.location = tu
    q = (Vector(den) - Vector(tu)).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(nghieng))
    if khung is not None and may.rotation_quaternion.dot(q) < 0:
        q.negate()
    may.rotation_quaternion = q
    may.data.lens = tieu_cu
    if khung is not None:
        may.keyframe_insert("location", frame=khung)
        may.keyframe_insert("rotation_quaternion", frame=khung)
        may.data.keyframe_insert("lens", frame=khung)


def render(duong_dan, rong, cao, mau=24):
    r = bpy.context.scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = rong, cao, 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    bpy.context.scene.eevee.taa_render_samples = mau
    r.filepath = str(duong_dan)
    bpy.ops.render.render(write_still=True)
