"""Bộ xương chung của năm phái: khớp, giải tư thế (IK tay chân), lò xo dư âm. Thuần numpy.

Tư thế là dict các kênh số trong hệ trục của nhân vật (mặt quay về -Y, tay trái ở +X). Mọi phép quay là "độ lệch so với
dáng gốc" theo trục nhân vật, nên cùng một tư thế áp được cho cả năm phái.
"""
import math

import numpy as np

from khoi import don_vi, quay, quay_giua

# tên: (cha, đầu xương, đuôi xương)
XUONG = {
    "goc": (None, (0, 0, 0), (0, 0, 0.1)),
    "hong": ("goc", (0, 0, 0.36), (0, 0, 0.44)),
    "vay": ("hong", (0, 0, 0.42), (0, 0, 0.26)),
    "dai": ("hong", (0, -0.16, 0.43), (0, -0.16, 0.28)),
    "than": ("hong", (0, 0, 0.44), (0, 0, 0.74)),
    "lung": ("than", (0, 0.15, 0.55), (0, 0.15, 0.80)),
    "lung2": ("lung", (0, 0.35, 0.90), (0, 0.35, 1.06)),
    "dau": ("than", (0, 0, 0.80), (0, 0, 1.25)),
    "mu": ("dau", (0, 0, 1.12), (0, 0, 1.36)),
    "rau": ("dau", (0, -0.20, 0.93), (0, -0.24, 0.76)),
    "rau2": ("rau", (0, -0.24, 0.76), (0, -0.24, 0.56)),
}
for _b, _s in (("L", 1), ("R", -1)):
    XUONG |= {
        f"tay_tren_{_b}": ("than", (_s * 0.150, 0, 0.725), (_s * 0.315, 0, 0.725)),
        f"tay_duoi_{_b}": (f"tay_tren_{_b}", (_s * 0.315, 0, 0.725), (_s * 0.470, 0, 0.725)),
        f"tay_ao_{_b}": (f"tay_duoi_{_b}", (_s * 0.40, 0, 0.725), (_s * 0.415, 0, 0.60)),
        f"ban_tay_{_b}": (f"tay_duoi_{_b}", (_s * 0.470, 0, 0.725), (_s * 0.540, 0, 0.725)),
        f"vat_{_b}": (f"ban_tay_{_b}", (_s * 0.515, 0, 0.725), (_s * 0.515, 0, 0.825)),
        f"lac_{_b}": (f"vat_{_b}", (_s * 0.515, 0, 0.725), (_s * 0.515, 0, 0.525)),
        f"dui_{_b}": ("hong", (_s * 0.085, 0, 0.36), (_s * 0.085, 0, 0.205)),
        f"ong_{_b}": (f"dui_{_b}", (_s * 0.085, 0, 0.205), (_s * 0.085, 0, 0.06)),
        f"ban_chan_{_b}": (f"ong_{_b}", (_s * 0.085, 0, 0.06), (_s * 0.085, -0.10, 0.03)),
    }
DAU = {b: np.array(v[1], float) for b, v in XUONG.items()}
DUOI = {b: np.array(v[2], float) for b, v in XUONG.items()}
TAY1, TAY2, CHAN1, CHAN2 = 0.165, 0.155, 0.155, 0.145  # chiều dài mỗi đốt

# Tư thế đứng nghỉ. Kênh nào không nhắc tới thì lấy ở đây.
DUNG = {
    "co_goc": (1, 1, 1), "xoay_goc": (0, 0, 0), "nhac_goc": (0, 0, 0),
    "gio": (0, 0, 0),  # gió thổi vào các xương lò xo (tóc râu, tay áo, vạt, đồ đeo), theo trục nhân vật
    "de": (0,),  # 0..1: đồ đeo sau lưng đang bị đè xuống đất nên hết đung đưa
    "hong": (0, 0, -0.012), "xoay_hong": (0, 0, 0),
    "than": (0, 0, 0), "co_than": (1, 1, 1),
    "dau": (0, 0, 0), "nhac_dau": (0, 0, 0), "co_dau": (1, 1, 1),
    "vay": (1, 1, 1), "mu": (0, 0, 0), "nhac_mu": (0, 0, 0),
    "lung": (0, 0, 0), "nhac_lung": (0, 0, 0), "nhac_lung2": (0, 0, 0),
    "tayL": (0.245, -0.05, 0.435), "tayR": (-0.245, -0.05, 0.435),
    "khuyuL": (1, 0.5, -0.6), "khuyuR": (-1, 0.5, -0.6),
    "vatL": (0, 0, 0), "vatR": (0, 0, 0),
    "chanL": (0.10, 0, 0.06), "chanR": (-0.10, 0, 0.06),
    "goiL": (0.3, -1, 0), "goiR": (-0.3, -1, 0),
    "mui_chanL": (0, 0, 12), "mui_chanR": (0, 0, -12),
}


def tu_the(**k):
    la = set(k) - set(DUNG)
    if la:
        raise KeyError(f"kênh lạ: {la}")
    return {**DUNG, **{a: tuple(map(float, b)) for a, b in k.items()}}


def hai_dot(a, dich_den, goi_y, l1, l2):
    """Khớp giữa của chuỗi hai đốt từ a tới đích, gập về phía goi_y. Trả về (khớp giữa, đầu mút thật)."""
    d = dich_den - a
    D = float(np.linalg.norm(d))
    L = min(max(D, abs(l1 - l2) + 1e-4), (l1 + l2) * 0.999)
    u = d / max(D, 1e-9)
    n = goi_y - (goi_y @ u) * u
    n = don_vi(n) if np.linalg.norm(n) > 1e-6 else don_vi(np.cross(u, [1, 0, 0]))
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    return a + u * x + n * math.sqrt(max(l1 * l1 - x * x, 0)), a + u * L


def khung_tay(d, s):
    """Khung quay của cánh tay: trục dọc theo d, đáy tay áo rủ xuống và hơi về sau."""
    x = don_vi(d) * s
    ru = np.array([0, 0.55, -1.0])
    z = -(ru - (ru @ x) * x)
    z = don_vi(z)
    return np.c_[x, np.cross(z, x), z]


def giai(p):
    """Tư thế -> (R, P, L, lech): quay tuyệt đối, vị trí khớp (chưa co giãn), quay cục bộ có co giãn, dời cục bộ."""
    R, P, L, lech = {}, {}, {}, {}

    def dat(b, E=None, tuyet_doi=None, off=(0, 0, 0), co=None):
        cha = XUONG[b][0]
        Rc = R[cha] if cha else np.eye(3)
        off = np.asarray(off, float)
        P[b] = P[cha] + Rc @ (DAU[b] - DAU[cha] + off) if cha else DAU[b] + off
        l = Rc.T @ tuyet_doi if tuyet_doi is not None else np.eye(3) if E is None else E
        R[b] = Rc @ l
        L[b] = l if co is None else l @ np.diag(co)
        lech[b] = off

    dat("goc", quay(*p["xoay_goc"]), off=p["nhac_goc"], co=p["co_goc"])
    dat("hong", quay(*p["xoay_hong"]), off=p["hong"])
    dat("vay", co=p["vay"])
    dat("dai")
    dat("than", quay(*p["than"]), co=p["co_than"])
    dat("lung", quay(*p["lung"]), off=p["nhac_lung"])
    dat("lung2", off=p["nhac_lung2"])
    dat("dau", quay(*p["dau"]), off=p["nhac_dau"], co=p["co_dau"])
    dat("mu", quay(*p["mu"]), off=p["nhac_mu"])
    dat("rau")
    dat("rau2")
    for b, s in (("L", 1), ("R", -1)):
        vai = P["than"] + R["than"] @ (DAU[f"tay_tren_{b}"] - DAU["than"])
        co_tay = P["than"] + R["than"] @ (np.array(p["tay" + b]) - DAU["than"])
        khuyu, mut = hai_dot(vai, co_tay, R["than"] @ np.array(p["khuyu" + b]), TAY1, TAY2)
        dat(f"tay_tren_{b}", tuyet_doi=khung_tay(khuyu - vai, s))
        dat(f"tay_duoi_{b}", tuyet_doi=khung_tay(mut - khuyu, s))
        dat(f"tay_ao_{b}")
        dat(f"ban_tay_{b}")
        dat(f"vat_{b}", tuyet_doi=quay(*p["vat" + b]))
        dat(f"lac_{b}")
        hang = P["hong"] + R["hong"] @ (DAU[f"dui_{b}"] - DAU["hong"])
        goi, mc = hai_dot(hang, np.array(p["chan" + b]), np.array(p["goi" + b]), CHAN1, CHAN2)
        dat(f"dui_{b}", tuyet_doi=quay_giua([0, 0, -1], goi - hang))
        dat(f"ong_{b}", tuyet_doi=quay_giua([0, 0, -1], mc - goi))
        dat(f"ban_chan_{b}", tuyet_doi=quay(*p["mui_chan" + b]))
    lech["gio"], lech["de"] = np.array(p["gio"], float), float(p["de"][0])
    return R, P, L, lech


# Lò xo dư âm: (tần số Hz, cản, trọng lực kéo mút xuống, góc lệch tối đa độ)
LO_XO = {
    "vay": (3.2, 0.42, 0.0, 14), "dai": (2.2, 0.28, 1.0, 55),
    "tay_ao_L": (2.4, 0.32, 0.9, 50), "tay_ao_R": (2.4, 0.32, 0.9, 50),
    "rau": (2.4, 0.34, 0.5, 38), "rau2": (1.8, 0.28, 0.8, 50),
    "lac_L": (1.6, 0.26, 1.0, 30), "lac_R": (1.6, 0.26, 1.0, 30),
    "mu": (4.0, 0.25, 0.0, 12), "lung": (3.0, 0.28, 0.0, 9),
    "lung2": (2.4, 0.18, 0.0, 12),
}


class DuAm:
    """Mút của xương lò xo đuổi theo vị trí cứng của nó. Cùng lối với 'spring bone' chạy được thời gian thực trên web."""

    def __init__(self, bo_lo_xo=None, he_so=None):
        self.lx = {**LO_XO, **(bo_lo_xo or {})}
        self.he_so = he_so or {}
        self.x, self.v = {}, {}

    def buoc(self, R, P, L, vi_tri, goc_yaw, dt, buoc_nho=6):
        """Sửa R, P, L tại chỗ theo thứ tự cha trước con."""
        W, Wt = quay(0, 0, goc_yaw), quay(0, 0, goc_yaw).T
        vi_tri = np.asarray(vi_tri, float)
        for b, (cha, *_ ) in XUONG.items():
            if cha:  # cha có thể vừa bị lò xo đẩy: tính lại con
                Rb = R[cha] @ self._l0[b]
                P[b] = P[cha] + R[cha] @ (DAU[b] - DAU[cha] + self._off[b])
                R[b] = Rb
            if b not in self.lx:
                continue
            hz, can, g, toi_da = self.lx[b]
            if b in ("lung", "lung2"):
                toi_da *= 1 - 0.97 * self.de
            d = DUOI[b] - DAU[b]
            dai = np.linalg.norm(d)
            huong = R[b] @ d
            if g:
                huong = don_vi(huong * (1 - 0.75 * g) + np.array([0, 0, -dai]) * 0.75 * g) * dai
            if self.gio.any():
                huong = don_vi(huong / dai + self.gio * (1.0 if g else 0.35)) * dai
            goc = vi_tri + W @ P[b]
            dich_den = goc + W @ huong
            if b not in self.x:
                self.x[b], self.v[b] = dich_den.copy(), np.zeros(3)
                self.truoc = getattr(self, "truoc", {})
                self.truoc[b] = dich_den.copy()
            w = 2 * math.pi * hz
            cu, h = self.truoc[b], dt / buoc_nho
            for i in range(buoc_nho):
                t = cu + (dich_den - cu) * (i + 1) / buoc_nho
                a = w * w * (t - self.x[b]) - 2 * can * w * self.v[b]
                self.v[b] = self.v[b] + a * h
                self.x[b] = self.x[b] + self.v[b] * h
            self.truoc[b] = dich_den.copy()
            thuc = Wt @ (self.x[b] - goc)
            chuan = R[b] @ d
            Q = quay_giua(chuan, thuc)
            goc_lech = math.degrees(math.acos(min(1, max(-1, (np.trace(Q) - 1) / 2))))
            if goc_lech > 1e-6:  # ép mềm về góc tối đa
                m = toi_da * math.tanh(goc_lech / toi_da) / goc_lech
                truc = don_vi(np.cross(chuan, thuc))
                huong2 = don_vi(chuan) * math.cos(math.radians(goc_lech * m)) + np.cross(truc, don_vi(chuan)) * math.sin(math.radians(goc_lech * m))
                Q = quay_giua(chuan, huong2)
            R[b] = Q @ R[b]
            co = np.linalg.norm(L[b], axis=0)
            L[b] = (R[cha].T @ R[b]) @ np.diag(co)
        return R, P, L

    def ap(self, giai_xong, vi_tri, goc_yaw, dt):
        R, P, L, lech = giai_xong
        self._l0 = {b: (R[XUONG[b][0]].T @ R[b] if XUONG[b][0] else R[b]) for b in XUONG}
        self._off, self.gio, self.de = lech, lech["gio"], lech["de"]
        R, P, L = dict(R), dict(P), dict(L)
        self.buoc(R, P, L, vi_tri, goc_yaw, dt)
        return R, P, L, lech
