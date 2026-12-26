"""Đạo diễn chuyen-canh.mp4: đường đi, nhịp, máy quay. Phần tính toán thuần numpy; nướng khoá thì cần Blender."""
import math

import numpy as np

import dong_tac as dt
import san_khau as sk
from khoi import cong as duong_cong, muot
from xuong import DuAm, giai

N = 288  # khung, 24 hình/giây = 12 giây
CHAN_GHE = sk.GHE_R - dt.LUI_GHE  # bán kính chỗ đặt chân khi ngồi


def cho_ngoi(ma):
    g = sk.ghe(ma)
    return g / np.linalg.norm(g) * CHAN_GHE


def quanh_ghe(ma, chieu, noi=0.0):
    """Lối vào ghế: lách qua khe giữa hai ghế rồi đi ngang, mặt hướng bàn, sau cùng lùi nửa bước tới trước ghế.

    noi: người đeo thùng, cầm ấm thì đi xa mép bàn thêm một chút.
    chieu: +1 tới từ phía góc lớn hơn, -1 từ phía góc nhỏ hơn.
    """
    ra = []
    for lech, r in ((38, 1.62), (37, 1.28), (32, 1.00), (22, 0.870), (13, 0.842), (4, 0.848)):
        g = math.radians(sk.GOC_GHE[ma] + chieu * lech)
        r += noi * (r < 0.95)
        ra.append((r * math.cos(g), r * math.sin(g)))
    return ra


# Ai cũng bay hai nhịp: bật khỏi sân, điểm nhẹ chân ở `diem`, rồi đáp xuống ngay trước ghế mình (Tiêu Cục thì quá đà).
# khung: ra_mat bắt đầu dáng ra mắt; di lấy đà; cham điểm chân; toi chân chạm đất ở ghế.
# tru: số khung chân còn chạm đất ở điểm giữa. vao: khung của clip ngoi_xuong ứng với lúc chạm đất. cao: đỉnh hai nhịp bay (mét).
NHIP = {
    "rua": dict(ra_mat=2, di=186, cham=215, toi=243, diem=(-1.42, -1.62), tru=6, vao=46, cao=(0.78, 0.98)),
    "dong_nat": dict(ra_mat=30, di=90, cham=115, toi=139, diem=(-3.45, -1.15), tru=4, vao=7, cao=(0.62, 1.28)),
    "lang": dict(ra_mat=34, di=106, cham=134, toi=160, diem=(-0.20, 2.68), tru=4, vao=30, cao=(1.10, 0.74)),
    "tra_da": dict(ra_mat=26, di=74, cham=99, toi=122, diem=(-2.20, 1.95), tru=4, vao=9, cao=(1.05, 0.74)),
    "tieu_cuc": dict(ra_mat=38, di=132, cham=158, toi=224, diem=(-0.45, -2.00), tru=4, vao=3, cao=(0.66, 0.84)),
}
# Tiêu Cục bay lố ghế: chạm đất, trượt đi, đứng hình, quay mặt nhìn máy, rồi lùi về
LO = dict(dap=182, cho=(1.62, -1.25), truot=(0.40, 0.14), het_truot=191, lui=199)
PHICH = NHIP["rua"]["toi"] + 3  # khung Rùa chạm ghế
YAW_DAU = {"rua": 14, "dong_nat": 8, "tra_da": 2, "lang": -4, "tieu_cuc": -10}


def gan(a, b):
    """Góc a cộng trừ trọn vòng cho gần b nhất."""
    return a + 360 * round((b - a) / 360)


def tron(p, q, w):
    return {a: tuple(x + (y - x) * w for x, y in zip(p[a], q[a])) for a in p}


def cung(A, B, u, h, ham):
    """Cung bay: vọt lên trước rồi mới lao đi; ngang hãm dần về cuối để rơi gần thẳng đứng, không quệt ghế."""
    u = min(1.0, max(0.0, u))
    s = 1 - (1 - u**1.22) ** ham
    P = A + (B - A) * s
    P[2] = A[2] + (B[2] - A[2]) * u + h * (1 - abs(2 * u - 1) ** 2.4)
    return P


class DuongLui:
    """Tiêu Cục lùi từ chỗ trượt tới về ghế: đi giật lùi, xoay mình dần cho mặt hướng bàn trước khi lách vào khe."""

    def __init__(self, A, yaw0):
        P = duong_cong([A, (1.55, -1.42), *quanh_ghe("tieu_cuc", -1, 0.035), cho_ngoi("tieu_cuc")], 24)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        self.S, self.P = float(self.s[-1]), P
        self.y0, self.y1 = yaw0, gan(sk.huong_vao_ban("tieu_cuc"), yaw0 - 120)

    def __call__(self, s):
        e = float(muot(0.05, self.S - 0.40, s))
        return float(np.interp(s, self.s, self.P[:, 0])), float(np.interp(s, self.s, self.P[:, 1])), self.y0 + (self.y1 - self.y0) * e


def ve_dung(d, t, dg):
    """Thu dáng về tư thế đứng: nhấc từng chân một, không lê chân."""
    ht = d.lay(t)
    for a in d.kenh:
        if d.kenh[a][-1][0] > t:
            d.kenh[a] = [q for q in d.kenh[a] if q[0] <= t]
        if d.kenh[a][-1][0] < t:
            d.kenh[a].append((t, d.kenh[a][-1][1], "em"))
    for i, b in enumerate("RL"):
        c, m = "chan" + b, "mui_chan" + b
        t0 = t + 1 + 5 * i
        if np.linalg.norm(np.subtract(ht[c], dg[c])) > 0.01:
            giua = tuple((np.array(ht[c]) + dg[c]) / 2 + [0, 0, 0.05])
            d.k(t0, **{c: ht[c], m: ht[m]}).k(t0 + 3, "em", **{c: giua}).k(t0 + 6, "em", **{c: dg[c], m: dg[m]})
    d.k(t + 12, "em", **{a: dg[a] for a in dg if a not in ("chanL", "chanR", "mui_chanL", "mui_chanR")})


class Vai:
    """Một diễn viên trong phim: khung -> (tư thế, vị trí, yaw, chân nào đang chạm đất)."""

    def __init__(self, ma):
        self.ma, self.n = ma, NHIP[ma]
        self.dg = dt.dung_nghi(ma)
        self.ra_mat, _, _ = dt.c_ra_mat(ma)
        ve_dung(self.ra_mat, self.n["di"] - self.n["ra_mat"] - 12, self.dg)
        self.kc, _, _ = dt.c_khinh_cong(ma)
        self.lo = ma == "tieu_cuc"
        self.A = np.array([*sk.RA_MAT[ma], 0.030 * float(np.hypot(*np.subtract(sk.RA_MAT[ma], sk.SAN)) < sk.SAN_R)])
        self.D = np.array([*self.n["diem"], 0.0])
        self.B = np.array([*(LO["cho"] if self.lo else cho_ngoi(ma)), 0.0])
        self.dap = LO["dap"] if self.lo else self.n["toi"]
        huong = lambda P, Q: math.degrees(math.atan2(Q[0] - P[0], -(Q[1] - P[1])))
        self.y0 = YAW_DAU[ma]
        self.y1 = gan(huong(self.A, self.D), self.y0)
        self.y2 = gan(huong(self.D, self.B), self.y1)
        self.y3 = self.y2 if self.lo else gan(sk.huong_vao_ban(ma), self.y2)
        self.ngoi, self.n_ngoi, _ = dt.c_ngoi_xuong(ma)
        self.tho = dt.tho(72, 0.9)
        self.ngoi.cong_them(lambda t, p: self.tho(t, p) if t > self.n_ngoi else None)
        if self.lo:
            self.C = self.B + [*LO["truot"], 0.0]
            self.y4 = self.y2 - 48  # vừa trượt vừa xoay người ra phía máy
            self.lui = DuongLui(self.C[:2], self.y4)
            self.buoc = dt.Buoc(self.lui, self.lui.S, 0.26, cham=0.50, nang=0.055, truoc="R")

    def bay(self, f):
        """Hai nhịp khinh công. Trả về (tư thế, vị trí, yaw)."""
        n, kc = self.n, self.kc
        di, cham, tru, dap = n["di"], n["cham"], n["tru"], self.dap
        roi1, roi2 = di + 8, cham + tru  # khung rời đất
        # vị trí
        if f < cham:
            goc = cung(self.A, self.D, (f - roi1) / (cham - roi1), n["cao"][0], 1.12)
        else:
            goc = cung(self.D, self.B, (f - roi2) / (dap - roi2), n["cao"][1], 1.12 if self.lo else 1.6)
        # hướng: nhún xong mới xoay, chỉ xoay khi đang ở trên không
        yaw = self.y0 + (self.y1 - self.y0) * float(muot(roi1 - 0.5, roi1 + 10, f)) + (self.y2 - self.y1) * float(muot(cham - 9, cham - 1, f))
        yaw += (self.y3 - self.y2) * float(muot(roi2 + 4, dap - 2, f))
        # tư thế
        if f < cham:
            p = kc.lay(f - di if f < di + 14 else float(np.interp(f, [di + 14, cham - 4], [14, 27])))
            return tron(p, kc.lay(9), float(muot(cham - 6, cham, f))), goc, yaw
        h = f - cham
        nhun = 3.6 if self.ma == "rua" else 2.5
        if h <= tru:  # điểm chân: đáp bằng mũi chân, nhún, bật lại
            return kc.lay(9 - nhun * math.sin(math.pi * h / tru)), goc, yaw
        cuoi = dap if self.lo else dap - 2
        p = kc.lay(9 + f - roi2 if f < roi2 + 5 else float(np.interp(f, [roi2 + 5, dap - 8, cuoi], [14, 27, 35 if self.lo else 33])))
        if not self.lo:
            p = tron(p, self.ngoi.lay(n["vao"]), float(muot(dap - 5, dap, f)))
        return p, goc, yaw

    def __call__(self, f):
        n = self.n
        dung = lambda p, z: (p["chanL"][2] < 0.0605 and z, p["chanR"][2] < 0.0605 and z)
        if f < n["di"]:
            p = self.ra_mat.lay(max(0.0, f - n["ra_mat"]))
            return p, self.A, self.y0, dung(p, True)
        if f < self.dap:
            p, goc, yaw = self.bay(f)
            return p, goc, yaw, dung(p, f <= n["di"] + 8 or n["cham"] <= f <= n["cham"] + n["tru"])
        if f < n["toi"]:  # chỉ Tiêu Cục: trượt quá ghế rồi lùi về
            if f < LO["lui"]:
                u = min(1.0, (f - self.dap) / (LO["het_truot"] - self.dap))
                goc = self.B + (self.C - self.B) * (1 - (1 - u) ** 2.2)
                p = self.kc.lay(min(43.0, 35 + (f - self.dap) * 0.62))
                dt.cong(p, "than", -16 * math.sin(math.pi * u), 0, 0)  # ngả ra sau mà phanh
                self.lieu(p, f)
                return p, goc, self.y2 + (self.y4 - self.y2) * float(muot(0.1, 1.0, u)), dung(p, u >= 1)
            p = dict(self.dg)
            b = self.buoc
            t = (f - LO["lui"]) / (n["toi"] - LO["lui"])
            r = 0.14
            v = 1 / (1 - r)
            s = v * t * t / (2 * r) if t < r else v * (t - r / 2) if t < 1 - r else 1 - v * (1 - t) ** 2 / (2 * r)
            q = b.q0 + (b.q1 - b.q0) * s
            goc, yaw = b.ap(p, q, lac=7, nhun=0.022, vung=0.05)
            self.lieu(p, f)
            e = float(muot(LO["lui"], LO["lui"] + 6, f) * muot(n["toi"], n["toi"] - 7, f))
            dt.cong(p, "than", 7 * e, 0, 0)
            for k, d in (("tayL", 1), ("tayR", -1)):
                dt.cong(p, k, -d * 0.04 * e, 0.03 * e, 0.10 * e)
            return p, goc, yaw, tuple(b.chan(q, x)[3] for x in "LR")
        p = self.ngoi.lay(f - n["toi"] + n["vao"])
        if self.ma != "rua":
            self.nay_theo(p, f - PHICH)
        P = np.array([*cho_ngoi(self.ma), 0.0])
        return p, P, self.lui.y1 if self.lo else self.y3, dung(p, True)

    def lieu(self, p, f):
        """Quay mặt nhìn thẳng vào máy một nhịp, coi như không có gì xảy ra."""
        e = float(muot(LO["het_truot"] - 5, LO["het_truot"] + 1, f) * muot(LO["lui"] + 9, LO["lui"] + 1, f))
        dt.cong(p, "dau", 3 * math.sin(math.pi * e) - 13 * e, 0, -46 * e)
        dt.cong(p, "than", 0, 0, -18 * e)

    def nay_theo(self, p, h):
        """Rùa ngồi phịch: cả bàn nảy lên một cái, rồi từng người ngoảnh sang nhìn, mặt không đổi."""
        if h <= 0:
            return
        tre, ngoanh, ngua = {"tieu_cuc": (7, 50, -4), "dong_nat": (9, -50, -4), "lang": (15, 17, 3), "tra_da": (12, -17, 2)}[self.ma]
        nay = 0.044 * math.sin(math.pi * min(1.0, h / 6)) + 0.007 * math.sin(math.pi * min(1.0, max(0.0, (h - 6) / 4)))
        dt.cong(p, "hong", 0, 0, nay)
        for b in ("tayL", "tayR"):
            dt.cong(p, b, 0, 0, nay * 0.7)
        e = float(muot(tre, tre + 9, h))
        chui = math.sin(math.pi * e) * 5  # đầu đi vòng cung chứ không quay phẳng
        dt.cong(p, "dau", ngua * e + chui, 0, 0.72 * ngoanh * e)
        dt.cong(p, "than", 0, 0, 0.28 * ngoanh * float(muot(tre + 2, tre + 13, h)))

    def mat(self, f):
        n = self.n
        chop = {"rua": (44, 112, 276), "dong_nat": (14, 80, 198, 265), "lang": (26, 98, 200, 271), "tra_da": (16, 70, 170, 236, 268), "tieu_cuc": (12, 72, 212, 268)}[self.ma]
        if any(c <= f < c + 4 for c in chop):
            return "nham"
        t = f - n["toi"] + n["vao"]
        if self.ma == "tieu_cuc" and 17 <= t < 37:
            return "giat_minh"
        if self.ma == "rua" and 48 <= t < 66:
            return "nham"
        return "thuong"


def dien_het():
    """Chạy cả phim: {phái: [(L, lệch, vị trí, yaw, nét mặt, chạm, R, P) ...]} có dư âm."""
    ra = {}
    for ma in sk.GOC_GHE:
        v, lx, ds = Vai(ma), DuAm(), []
        for f in range(-24, N):
            p, goc, yaw, cham = v(max(f, 0))
            R, P, L, lech = lx.ap(giai(p), goc, yaw, 1 / 24)
            if f >= 0:
                ds.append((L, lech, goc, yaw, v.mat(f), cham, R, P))
        ra[ma] = ds
    return ra


# ---------- máy quay ----------

MAY = [  # khung, vị trí, điểm ngắm, tiêu cự
    (0, (-5.30, -4.70, 0.80), (-5.72, -0.50, 0.76), 46),
    (40, (-5.42, -4.30, 0.76), (-5.75, -0.50, 0.71), 46),
    (78, (-4.30, -4.60, 0.98), (-4.25, 0.0, 0.82), 36),
    (104, (-3.00, -5.20, 1.40), (-2.80, 0.0, 0.84), 31),
    (130, (-1.20, -5.60, 1.90), (-0.95, 0.0, 0.80), 30),
    (160, (0.10, -5.60, 2.15), (0.20, 0.0, 0.74), 30),
    (192, (0.45, -5.50, 2.25), (0.50, 0.0, 0.66), 30),
    (214, (0.15, -5.20, 2.45), (0.12, 0.0, 0.66), 30),
    (240, (0.04, -4.90, 2.62), (0.0, 0.0, 0.62), 31),
    (272, (0.03, -3.90, 2.70), (0.0, -0.04, 0.53), 33),
    (287, (0.03, -3.84, 2.70), (0.0, -0.04, 0.53), 33),
]


def may_quay(f):
    """Hermite không đều, vận tốc liên tục, đứng yên ở hai đầu."""
    t = np.array([k[0] for k in MAY], float)
    X = np.array([[*k[1], *k[2], k[3]] for k in MAY], float)
    M = np.zeros_like(X)
    for i in range(1, len(t) - 1):
        a, b = (X[i] - X[i - 1]) / (t[i] - t[i - 1]), (X[i + 1] - X[i]) / (t[i + 1] - t[i])
        w = (t[i + 1] - t[i]) / (t[i + 1] - t[i - 1])
        M[i] = w * a + (1 - w) * b
    i = int(np.clip(np.searchsorted(t, f, "right") - 1, 0, len(t) - 2))
    h = t[i + 1] - t[i]
    u = min(1.0, max(0.0, (f - t[i]) / h))
    x = (2 * u**3 - 3 * u**2 + 1) * X[i] + (u**3 - 2 * u**2 + u) * h * M[i] + (-2 * u**3 + 3 * u**2) * X[i + 1] + (u**3 - u**2) * h * M[i + 1]
    rung = sum(c * math.exp(-(f - f0) / 2.4) * math.sin((f - f0) * 1.35) for f0, c in ((NHIP["rua"]["ra_mat"] + 21, 0.016), (PHICH, 0.030)) if f > f0)
    return x[:3] + [0, 0, rung], x[3:6] + [0, 0, rung], float(x[6])
