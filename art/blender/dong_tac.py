"""Diễn xuất: bảng khoá theo kênh, dáng cầm đồ từng phái, và các clip. Thuần numpy, 24 hình/giây.

Mọi clip giữ gốc tại chỗ: gốc nằm giữa hai bàn chân, mặt quay -Y. Clip ngồi: chân ở gốc, mông trên ghế đẩu phía sau (+Y).
"""
import math

import numpy as np

from khoi import bam, muot
from xuong import DUNG, DuAm, giai, tu_the

FPS = 24
LUI_GHE = 0.155   # tâm ghế nằm sau gốc nhân vật bấy nhiêu mét
HA_HONG = -0.085  # hông hạ xuống khi ngồi ghế cao 0,205 m


def _nay(t, c=1.9):
    t = t**1.25  # khung đầu còn trễ một chút: có gia tốc, không bật tức thì
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


DA_TOC = {
    "em": lambda t: t * t * (3 - 2 * t),
    "vao": lambda t: t**2.2,
    "ra": lambda t: 1 - (1 - t**1.3) ** 2.6,
    "nay": _nay,
    "nay2": lambda t: _nay(t, 3.2),
    "thang": lambda t: t,
    "giu": lambda t: 0.0 if t < 1 else 1.0,
}


class Dien:
    """Bảng khoá: mỗi kênh có dãy khoá riêng, nên tay, đầu, đồ vật chạy lệch nhịp nhau được."""

    def __init__(self, goc):
        self.goc = dict(goc)
        self.kenh = {}
        self.them_vao = []
        self.dai = 0.0

    def k(self, t, da="em", **gt):
        """Khoá ở khung t. da: đường cong từ khoá trước tới khoá này."""
        for a, v in gt.items():
            if a not in DUNG:
                raise KeyError(a)
            ds = self.kenh.setdefault(a, [(0.0, tuple(self.goc[a]), "em")])
            if t < ds[-1][0]:
                raise ValueError(f"khoá lùi thời gian: {a} ở {t}")
            ds.append((float(t), tuple(map(float, v)), da))
        self.dai = max(self.dai, t)
        return self

    def dang(self, t, da="em", tre=None, **gt):
        """Cả dáng, có trễ theo kênh: tre={'dau': 2, 'tayL': 1}."""
        for a, v in gt.items():
            self.k(t + (tre or {}).get(a, 0), da, **{a: v})
        return self

    def cong_them(self, ham):
        """ham(t, tư_thế) sửa tư thế tại chỗ: hơi thở, run rẩy..."""
        self.them_vao.append(ham)
        return self

    def lay(self, t):
        p = dict(self.goc)
        for a, ds in self.kenh.items():
            if t >= ds[-1][0]:
                p[a] = ds[-1][1]
                continue
            for i in range(1, len(ds)):
                if t < ds[i][0]:
                    t0, v0, _ = ds[i - 1]
                    t1, v1, da = ds[i]
                    e = DA_TOC[da]((t - t0) / max(t1 - t0, 1e-6))
                    p[a] = tuple(x + (y - x) * e for x, y in zip(v0, v1))
                    break
        for h in self.them_vao:
            h(t, p)
        return p


def cong(p, kenh, *d):
    p[kenh] = tuple(a + b for a, b in zip(p[kenh], d))


# ---------- dáng nghỉ ----------

CAM = {  # tay cầm đồ khi đứng, riêng từng phái
    "chung": dict(tayR=(-0.255, -0.12, 0.455), tayL=(0.255, -0.13, 0.475)),
    "rua": dict(tayR=(-0.265, -0.150, 0.485), tayL=(0.255, -0.03, 0.455), than=(3, 0, 0)),
    "dong_nat": dict(tayL=(0.345, -0.17, 0.665), tayR=(-0.255, -0.02, 0.45), than=(-2, 0, 0)),
    "lang": dict(tayR=(-0.205, -0.20, 0.590), tayL=(0.200, -0.17, 0.53), vatR=(0, -8, 0), than=(6, 0, 0), dau=(-3, 0, 0)),
    "tra_da": dict(tayR=(-0.290, -0.10, 0.475), tayL=(0.185, -0.235, 0.585), vatL=(8, 14, -8), than=(-3, 0, 0), dau=(0, 0, 0)),
    "tieu_cuc": dict(tayR=(-0.190, -0.225, 0.575), tayL=(0.255, -0.02, 0.45), vatR=(-24, 0, 14), than=(7, 0, 0), dau=(-4, 0, 0)),
}
NGOI = dict(hong=(0, LUI_GHE, HA_HONG), chanL=(0.115, -0.01, 0.06), chanR=(-0.115, -0.01, 0.06), goiL=(0.35, -1, 0.35), goiR=(-0.35, -1, 0.35),
            mui_chanL=(0, 0, 16), mui_chanR=(0, 0, -16))
_g = -HA_HONG  # hông hạ bao nhiêu thì đích tay (theo ngực) nâng bấy nhiêu
CAM_NGOI = {
    "chung": dict(tayR=(-0.252, -0.170, 0.462 + _g), tayL=(0.185, -0.185, 0.365 + _g), than=(3, 0, 0)),
    "rua": dict(tayR=(-0.258, -0.175, 0.455 + _g), tayL=(0.155, -0.185, 0.345 + _g), vatR=(0, 0, 0), than=(5, 0, 0)),
    "dong_nat": dict(tayL=(0.315, -0.17, 0.640 + _g), tayR=(-0.155, -0.185, 0.345 + _g), than=(4, 0, 0)),
    "lang": dict(tayR=(-0.165, -0.225, 0.405 + _g), tayL=(0.150, -0.195, 0.360 + _g), vatR=(16, -8, 0), than=(5, 0, 0), dau=(-2, 0, 0)),
    "tra_da": dict(tayR=(-0.300, -0.12, 0.520 + _g), tayL=(0.165, -0.235, 0.480 + _g), vatL=(6, 12, -6), than=(-2, 0, 0)),
    "tieu_cuc": dict(tayR=(-0.165, -0.225, 0.385 + _g), tayL=(0.155, -0.185, 0.345 + _g), vatR=(8, 0, 10), than=(8, 0, 0), dau=(-5, 0, 0)),
}


def dung_nghi(ma):
    return tu_the(**CAM[ma])


def ngoi_nghi(ma):
    return tu_the(**{**NGOI, **CAM_NGOI[ma]})


def tho(ky=72, sau=1.0, pha_=0.0):
    """Hơi thở lặp kín sau ky khung."""

    def h(t, p):
        a = 2 * math.pi * (t / ky + pha_)
        s, s2 = math.sin(a), math.sin(a - 0.7)
        cong(p, "co_than", 0.012 * sau * s, 0.016 * sau * s, 0.010 * sau * s)
        cong(p, "than", -0.9 * sau * s, 0, 0)
        cong(p, "dau", 0.9 * sau * s2, 0.8 * sau * math.sin(a / 1 + 1.0), 0)
        cong(p, "tayL", 0.002 * s, 0, 0.004 * sau * s2)
        cong(p, "tayR", -0.002 * s, 0, 0.004 * sau * s2)

    return h


def run(t, p, cuong, kenh=("than", "dau")):
    """Run rẩy tần số cao, tất định theo khung."""
    for i, a in enumerate(kenh):
        cong(p, a, cuong * (bam("r", a, int(t)) - 0.5) * 2, cuong * (bam("s", a, int(t)) - 0.5) * 2, cuong * 0.6 * (bam("u", a, int(t)) - 0.5) * 2)


# ---------- bước chân không trượt ----------

class Buoc:
    """Kế hoạch đặt chân theo quãng đường. Chân chạm đất đứng yên trong thế giới, bất kể nhanh chậm.

    duong(s) -> (x, y, yaw) trên quãng [0, S]. q chạy từ -buoc tới S + buoc; hai đầu là đứng chụm chân.
    """

    def __init__(self, duong, S, buoc, cham=0.5, nang=0.07, ngang=0.10, cao=None, truoc="L"):
        self.duong, self.S = duong, S
        self.n = max(1, round(S / buoc))
        self.b = S / self.n
        self.cham, self.nang, self.ngang = cham, nang, ngang
        self.cao = cao or (lambda x, y: 0.0)
        self.truoc = truoc
        self.q0, self.q1 = -self.b, S + self.b

    def s(self, q):
        """Quãng đường của thân: vào và ra êm."""
        b, S = self.b, self.S
        f = lambda x: (x + b) ** 3 * (3 * b - x) / (16 * b**3) if abs(x) < b else max(x, 0.0)  # tích phân của smoothstep
        return min(S, max(0.0, f(q) if q < S / 2 else S - f(S - q)))

    def _dat(self, q_dat, dau):
        nua = self.cham * self.b  # nửa quãng chạm đất; lần chạm nào vắt qua hai đầu thì chính là thế đứng chụm chân
        s = 0.0 if q_dat - nua <= self.q0 else self.S if q_dat + nua >= self.q1 else self.s(q_dat)
        x, y, yaw = self.duong(s)
        a = math.radians(yaw)
        P = np.array([x + dau * self.ngang * math.cos(a), y + dau * self.ngang * math.sin(a), 0.0])
        P[2] = self.cao(P[0], P[1])
        return P, yaw + dau * 12

    def chan(self, q, ben):
        """(vị trí cổ chân thế giới, yaw, chúi mũi chân, đang chạm đất?)."""
        dau = 1 if ben == "L" else -1
        lech = 0.0 if ben == self.truoc else 0.5
        T = 2 * self.b
        # u nguyên là lúc chân vừa chạm đất
        u = (q / T) + lech
        k = math.floor(u)
        f = u - k
        giua = lambda j: (j - lech + self.cham / 2) * T
        if f < self.cham:
            P, yaw = self._dat(giua(k), dau)
            g = f / self.cham
            chui = 26 * max(0.0, (g - 0.72) / 0.28) ** 1.5 * self._song(q)
            return P + [0, 0, 0.06 + 0.055 * math.sin(math.radians(chui))], yaw, chui, True
        roi, toi = max((k - lech + self.cham) * T, self.q0), min((k + 1 - lech) * T, self.q1)
        g = min(1.0, max(0.0, (q - roi) / (toi - roi)))
        A, ya = self._dat(giua(k), dau)
        B, yb = self._dat(giua(k + 1), dau)
        e = g * g * (3 - 2 * g)
        dy = (yb - ya + 180) % 360 - 180
        di = min(1.0, float(np.linalg.norm((B - A)[:2])) / (self.b * 1.2))
        P = A + (B - A) * e
        nh = self.nang * math.sin(math.pi * g) ** 0.9 * di
        chui = (26 * (1 - g) ** 2 - 16 * math.sin(math.pi * g) * g) * di * self._song(q)
        return P + [0, 0, 0.06 + nh + 0.055 * math.sin(math.radians(max(chui, 0)))], ya + dy * e, chui, False

    def _song(self, q):
        return float(muot(self.q0, self.q0 + self.b, q) * muot(self.q1, self.q1 - self.b, q))

    def ap(self, p, q, lac=6.0, nhun=0.022, chay=False, vung=0.10, them_yaw=0.0):
        """Ghép vào tư thế p; trả về (vị trí gốc, yaw)."""
        s = self.s(q)
        x, y, yaw = self.duong(s)
        yaw += them_yaw
        a = math.radians(yaw)
        W = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        z = self.cao(x, y)
        goc = np.array([x, y, 0.0])
        for b in "LR":
            P, yc, chui, _ = self.chan(q, b)
            p["chan" + b] = tuple(W.T @ (P - goc))
            p["mui_chan" + b] = (chui, 0, (yc - yaw + 180) % 360 - 180)
            p["goi" + b] = (0.18 if b == "L" else -0.18, -1, 0)
        song = self._song(q)
        T = 2 * self.b
        ph = 2 * math.pi * (q / T + (0 if self.truoc == "L" else 0.5) - self.cham / 2)  # 0 = giữa lúc trụ chân trái
        nhip = -0.012 - nhun * (0.5 + 0.5 * math.cos(2 * ph)) if chay else -0.030 + nhun * 0.5 * math.cos(2 * ph)
        cong(p, "hong", 0.018 * math.cos(ph) * song, 0, z + nhip * song)
        cong(p, "xoay_hong", 0, lac * math.cos(ph) * song, -5 * math.sin(ph) * song)
        cong(p, "than", 0, -0.55 * lac * math.cos(ph) * song, 8 * math.sin(ph) * song)
        cong(p, "dau", 1.2 * math.sin(2 * ph) * song, -0.55 * lac * math.cos(ph - 0.35) * song, -3 * math.sin(ph) * song)
        cong(p, "tayL", 0, vung * math.sin(ph) * song, 0.02 * abs(math.sin(ph)) * song)
        cong(p, "tayR", 0, -vung * math.sin(ph) * song, 0.02 * abs(math.sin(ph)) * song)
        return goc, yaw


# ---------- clip dùng chung ----------

def c_dung_tho(ma="chung"):
    return Dien(dung_nghi(ma)).cong_them(tho(72)), 72, True


def c_ngoi_tho(ma="chung"):
    return Dien(ngoi_nghi(ma)).cong_them(tho(72, 0.9)), 72, True


BUOC_DI, KY_DI = 0.30, 18  # mét mỗi bước, khung mỗi vòng hai bước


def c_di_bo(ma="chung"):
    """Lạch bạch tại chỗ: gốc đứng yên, mặt đất trượt lùi 0,60 m mỗi vòng 0,75 giây."""
    b = Buoc(lambda s: (0.0, -s, 0.0), 40 * BUOC_DI, BUOC_DI, cham=0.56, nang=0.060)
    d = Dien(dung_nghi(ma))

    def h(t, p):
        q = 10 * 2 * BUOC_DI + 2 * BUOC_DI * t / KY_DI
        cong(p, "than", 4, 0, 0)
        b.ap(p, q, lac=8.5, nhun=0.026, vung=0.07)

    return d.cong_them(h), KY_DI, True


def c_ngoi_xuong(ma="chung"):
    """Mỗi phái ngồi xuống một kiểu. 'chung' là bản trung tính."""
    dg, ng = dung_nghi(ma), ngoi_nghi(ma)
    d = Dien(dg)
    H = lambda t: (0, LUI_GHE * t, HA_HONG * t)  # hông đi được bao nhiêu phần đường xuống ghế
    chan = {a: ng[a] for a in ("goiL", "goiR", "mui_chanL", "mui_chanR")}
    if ma == "rua":  # chậm mà chắc: ngoái nhìn ghế, hạ rất từ tốn, khựng, rồi rơi nốt đoạn cuối
        d.k(10, dau=(6, 0, 38), than=(4, 0, 12)).k(18, dau=(8, 0, 38), than=(4, 0, 12))
        d.k(28, dau=(0, 0, 0), than=(16, 0, 0))
        d.k(8, "em", hong=(0, 0, -0.012)).k(38, "em", hong=H(0.62), **chan).k(45, "em", hong=H(0.58)).k(49, "vao", hong=(0, LUI_GHE, HA_HONG - 0.010), than=(12, 0, 0))
        d.k(56, "nay", hong=ng["hong"], than=(-3, 0, 0)).k(68, than=ng["than"])
        d.k(20, tayR=(-0.315, -0.140, 0.475)).k(45, tayR=(-0.315, -0.140, 0.475)).k(56, tayR=ng["tayR"]).k(30, tayL=(0.24, -0.10, 0.44)).k(52, tayL=ng["tayL"])
        # đầu thụt vào mai lúc chạm ghế rồi thò ra
        d.k(48, nhac_dau=(0, 0, 0)).k(52, "ra", nhac_dau=(0, 0.045, -0.115), dau=(4, 0, 0)).k(60, nhac_dau=(0, 0.045, -0.110)).k(68, "nay", nhac_dau=(0, 0, 0.0), dau=(-3, 0, 0)).k(76, dau=ng["dau"])
        return d, 78, False
    if ma == "dong_nat":  # thả phịch, nảy mông, nồi sụp che mắt, đẩy nồi lên
        d.k(5, "ra", hong=(0, -0.01, 0.0), than=(-7, 0, 0), chanL=dg["chanL"])
        d.k(12, "vao", hong=(0, LUI_GHE, HA_HONG - 0.012), than=(14, 0, 0), **chan)
        d.k(16, "ra", hong=(0, LUI_GHE, HA_HONG + 0.060), than=(-4, 0, 0)).k(20, "vao", hong=(0, LUI_GHE, HA_HONG - 0.006), than=(9, 0, 0)).k(25, "nay", hong=ng["hong"], than=ng["than"])
        d.k(5, tayL=(0.36, -0.08, 0.76)).k(12, tayL=(0.35, -0.10, 0.70)).k(16, "ra", tayL=(0.35, -0.20, 0.80)).k(24, "em", tayL=ng["tayL"])
        d.k(10, nhac_mu=(0, 0, 0)).k(13, nhac_mu=(0, 0, 0.02)).k(17, "ra", nhac_mu=(0, 0, 0.085), mu=(-6, 0, 0)).k(21, "vao", nhac_mu=(0, -0.030, -0.040), mu=(20, 0, 0))
        d.k(31, nhac_mu=(0, -0.030, -0.040), mu=(20, 0, 0))
        d.k(14, tayR=(-0.30, -0.08, 0.60)).k(24, tayR=(-0.22, -0.18, 0.62)).k(31, "em", tayR=(-0.235, -0.255, 0.945)).k(35, tayR=(-0.235, -0.255, 0.930))
        d.k(39, "ra", nhac_mu=(0, 0, 0.0), mu=(-4, 0, 0), tayR=(-0.245, -0.235, 1.000)).k(45, "em", mu=(0, 0, 0)).k(43, tayR=(-0.245, -0.235, 0.995)).k(56, tayR=ng["tayR"])
        d.k(21, dau=(8, 0, 0)).k(31, dau=(-9, 0, 0)).k(39, dau=(-6, 0, 0)).k(50, dau=ng["dau"])
        return d, 58, False
    if ma == "lang":  # cụ ngồi: vịn gối, hạ run run, vuốt râu
        d.k(9, than=(15, 0, 0), dau=(-10, 0, 0), tayL=(0.165, -0.17, 0.44), tayR=(-0.185, -0.20, 0.49), vatR=(16, -14, 0))
        d.k(9, hong=(0, 0.02, -0.02)).k(36, "em", hong=H(0.90), than=(18, 0, 0), **chan).k(40, "vao", hong=(0, LUI_GHE, HA_HONG - 0.006)).k(46, "nay", hong=ng["hong"])
        d.k(38, than=(18, 0, 0), dau=(-12, 0, 0)).k(52, than=(-1, 0, 0), dau=(4, 0, 0)).k(62, than=ng["than"], dau=ng["dau"])
        d.k(38, tayR=(-0.185, -0.225, 0.56)).k(52, tayR=ng["tayR"], vatR=ng["vatR"])
        d.k(40, tayL=(0.150, -0.18, 0.47)).k(52, "em", tayL=(0.045, -0.262, 0.690)).k(64, "em", tayL=(0.035, -0.268, 0.560)).k(74, tayL=ng["tayL"])
        d.cong_them(lambda t, p: run(t, p, 1.1 * float(muot(10, 18, t) * muot(40, 34, t)), ("than", "dau")))
        return d, 76, False
    if ma == "tra_da":  # gọn và điệu: quạt hất vạt áo, ngồi nhẹ như không
        d.k(6, "ra", than=(-5, 0, 14), tayL=(0.30, -0.16, 0.70), vatL=(0, 40, -20), dau=(-3, 0, -8))
        d.k(13, "em", tayL=(0.02, -0.27, 0.50), vatL=(20, -50, 20), than=(6, 0, -12), dau=(2, 0, 6))
        d.k(5, hong=(0, 0, 0.0)).k(8, hong=(0, 0.01, 0.006)).k(22, "ra", hong=ng["hong"], **chan)
        d.k(19, "ra", tayL=(0.30, -0.18, 0.66), vatL=(0, 48, -24)).k(22, than=(-5, 0, 0), dau=(-4, 0, 0)).k(31, "nay", tayL=ng["tayL"], vatL=ng["vatL"], than=ng["than"], dau=ng["dau"])
        d.k(5, tayR=(-0.32, -0.05, 0.66)).k(22, tayR=(-0.31, -0.12, 0.62)).k(30, tayR=ng["tayR"])
        return d, 36, False
    if ma == "tieu_cuc":  # thùng nặng kéo ngửa ra sau, quờ tay, bật lại
        d.k(5, "ra", hong=(0, 0, 0.004), than=(2, 0, 0)).k(12, "vao", hong=(0, LUI_GHE, HA_HONG - 0.016), than=(4, 0, 0), **chan)
        d.k(16, "nay", hong=ng["hong"]).k(20, "ra", than=(-24, 0, 0), dau=(16, 0, 0), chanL=(0.13, -0.10, 0.17), chanR=(-0.13, -0.08, 0.15), mui_chanL=(-35, 0, 16), mui_chanR=(-32, 0, -16))
        d.k(12, tayL=(0.27, -0.05, 0.52), tayR=(-0.27, -0.05, 0.52)).k(20, "ra", tayL=(0.33, -0.18, 0.83), tayR=(-0.33, -0.18, 0.83), vatR=(10, -30, 0))
        d.k(25, than=(-25, 0, 0), tayL=(0.33, -0.12, 0.90), tayR=(-0.35, -0.16, 0.76)).k(29, than=(-23, 0, 0), tayL=(0.35, -0.16, 0.76), tayR=(-0.33, -0.12, 0.90))
        d.k(36, "vao", than=(18, 0, 0), dau=(-6, 0, 0), chanL=ng["chanL"], chanR=ng["chanR"], mui_chanL=ng["mui_chanL"], mui_chanR=ng["mui_chanR"])
        d.k(38, tayL=(0.20, -0.24, 0.52), tayR=(-0.20, -0.24, 0.52), vatR=ng["vatR"]).k(46, "nay", than=ng["than"], dau=ng["dau"], tayL=ng["tayL"], tayR=ng["tayR"])
        return d, 52, False
    d.k(6, "ra", than=(10, 0, 0), hong=(0, 0, -0.005), dau=(-4, 0, 0)).k(16, "vao", hong=(0, LUI_GHE, HA_HONG - 0.010), than=(16, 0, 0), **chan)
    d.k(22, "nay", hong=ng["hong"]).k(20, tayL=ng["tayL"], tayR=ng["tayR"]).k(26, than=(-1, 0, 0), dau=(3, 0, 0)).k(34, than=ng["than"], dau=ng["dau"])
    return d, 36, False


def c_ra_mat(ma):
    """Dáng ra mắt riêng từng phái: lấy đà, vào dáng, giữ có hơi thở."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    N = 84
    if ma == "rua":  # Đứng tấn: xoay gậy, giậm chân, chưởng ra trước
        d.k(10, "em", hong=(0, 0.02, -0.055), than=(14, 0, 16), dau=(4, 0, -8), tayR=(-0.315, -0.17, 0.50), tayL=(0.18, -0.16, 0.50))
        d.k(16, "ra", hong=(0, 0, 0.015), than=(-10, 0, -10), tayR=(-0.335, -0.13, 0.93), vatR=(-16, -4, 0), tayL=(0.32, 0.0, 0.66))
        d.k(12, chanR=dg["chanR"]).k(17, "ra", chanR=(-0.19, -0.10, 0.21), mui_chanR=(-12, 0, -20)).k(21, "vao", chanR=(-0.215, 0.01, 0.06), mui_chanR=(0, 0, -32))
        d.k(18, vatR=(-16, -4, 0)).k(20, tayR=(-0.330, -0.215, 0.76)).k(24, "ra", vatR=(0, -46, 0), tayR=(-0.300, -0.225, 0.600))
        d.k(17, chanL=dg["chanL"]).k(20, chanL=(0.16, -0.03, 0.10)).k(22, "vao", chanL=(0.215, -0.02, 0.06), mui_chanL=(0, 0, 32), goiL=(0.9, -1, 0), goiR=(-0.9, -1, 0))
        d.k(21, "vao", hong=(0, 0.01, -0.108), than=(8, 0, 8)).k(27, "nay", hong=(0, 0.01, -0.088), than=(1, 0, -6))
        d.k(20, tayL=(0.20, 0.02, 0.60)).k(26, "nay", tayL=(0.165, -0.285, 0.690), khuyuL=(1, 0.2, -0.7)).k(24, dau=(8, 0, 6)).k(31, "nay", dau=(-3, 4, 4))
        # mai tuột lệch ở khung 52, liếc ra sau, rồi xốc lại ở khung 70
        d.k(46, lung=(0, 0, 0), nhac_lung=(0, 0, 0), dau=(-3, 4, 4), hong=(0, 0.01, -0.088), than=(1, 0, -6)).k(52, "vao", lung=(4, 34, 0), nhac_lung=(0.075, 0.02, -0.135), hong=(0, 0.01, -0.100), than=(1, 6, -6)).k(55, "nay", hong=(0, 0.01, -0.094), than=(1, 4, -6))
        d.k(55, dau=(-3, 4, 4)).k(61, "em", dau=(4, 6, 30)).k(66, dau=(4, 6, 30)).k(65, hong=(0, 0.01, -0.094), than=(1, 4, -6), lung=(4, 34, 0), nhac_lung=(0.075, 0.02, -0.135)).k(68, "em", hong=(0, 0.01, -0.122), than=(9, 0, -6)).k(71, "vao", hong=(0, 0.01, -0.062), than=(-4, 0, -6), lung=(0, -8, 0), nhac_lung=(0, 0, 0.040))
        d.k(68, chanL=(0.215, -0.02, 0.06), chanR=(-0.215, 0.01, 0.06)).k(70.5, "ra", chanL=(0.215, -0.02, 0.115), chanR=(-0.215, 0.01, 0.115)).k(73, "vao", chanL=(0.215, -0.02, 0.06), chanR=(-0.215, 0.01, 0.06))  # nhảy xốc mai
        d.k(75, "em", hong=(0, 0.01, -0.092), than=(2, 0, -6), lung=(0, 0, 0), nhac_lung=(0, 0, 0)).k(75, "em", dau=(-3, 4, 4))
    elif ma == "dong_nat":  # Gõ nồi khai trận
        d.k(9, "em", hong=(0, 0, -0.04), than=(10, 0, -14), tayR=(-0.24, -0.12, 0.50)).k(17, "ra", hong=(0, 0, 0.004), than=(-8, -4, 6), tayR=(-0.33, -0.10, 0.98), tayL=(0.360, -0.19, 0.74))
        for i, t in enumerate((22, 30)):
            d.k(t, "vao", tayR=(-0.262, -0.105, 1.035), dau=(2, 5, 0), nhac_mu=(0, 0, -0.012), mu=(0, 5, 0)).k(t + 5, "ra", tayR=(-0.335, -0.10, 0.985), dau=(-3, -2, 0), nhac_mu=(0, 0, 0), mu=(0, 0, 0))
        d.k(35, than=(-8, -4, 6)).k(43, "nay", than=(-6, 3, -10), tayR=(-0.30, -0.10, 0.56), khuyuR=(-1, 0.6, 0.1), tayL=(0.350, -0.21, 0.82), dau=(-5, -5, 8))
        d.k(17, chanL=dg["chanL"], mui_chanL=dg["mui_chanL"]).k(19, chanL=(0.14, -0.03, 0.11)).k(21, "vao", chanL=(0.17, -0.04, 0.06), mui_chanL=(0, 0, 26))
        # nồi sụp xuống che mắt ở khung 53, đứng im, rồi lấy tay đẩy lên ở khung 68
        d.k(49, nhac_mu=(0, 0, 0), mu=(0, 0, 0), dau=(-5, -5, 8)).k(53, "vao", nhac_mu=(0, -0.030, -0.040), mu=(21, 0, 0), dau=(3, -3, 8)).k(56, "nay", dau=(-3, -3, 8))
        d.k(57, tayR=(-0.30, -0.10, 0.56)).k(64, "em", tayR=(-0.235, -0.235, 0.955)).k(65, nhac_mu=(0, -0.030, -0.040), mu=(21, 0, 0), dau=(-3, -3, 8)).k(68, "ra", nhac_mu=(0, 0.012, 0.010), mu=(-9, 0, 0), dau=(-9, -3, 8), tayR=(-0.240, -0.225, 1.030)).k(72, "em", nhac_mu=(0, 0, 0), mu=(0, 0, 0), dau=(-5, -5, 8)).k(70, tayR=(-0.240, -0.225, 1.030)).k(78, "em", tayR=(-0.30, -0.10, 0.56))
    elif ma == "lang":  # Giơ kim chỉ trời
        d.k(12, "em", hong=(0, 0.01, -0.035), than=(18, 0, 10), dau=(-6, 0, -6), tayR=(-0.10, -0.24, 0.50), vatR=(0, 30, 0))
        d.k(22, "ra", hong=(0, 0, 0.010), than=(-9, -4, -8), tayR=(-0.285, -0.12, 1.000), vatR=(0, -10, 0)).k(26, "nay", dau=(-13, -6, -12))
        d.k(14, tayL=(0.16, -0.18, 0.56)).k(30, "em", tayL=(0.050, -0.262, 0.690)).k(44, "em", tayL=(0.045, -0.268, 0.560))
        d.cong_them(lambda t, p: run(t, p, 0.8 * float(muot(24, 30, t) * muot(50, 46, t)), ("vatR",)))
        def tranh_kinh(t, p):  # hạ kim thì vòng tay ra ngoài, khỏi quệt gọng kính
            h = float(muot(44, 48, t) * muot(53, 49, t))
            cong(p, "tayR", -0.035 * h, -0.045 * h, 0)

        d.cong_them(tranh_kinh)
        # hạ kim xuống ngắm nghía, chọc nhầm tay mình ở khung 57, nảy người, rồi giơ kim lại như chưa có gì
        d.k(44, tayR=(-0.285, -0.12, 1.000), vatR=(0, -10, 0), dau=(-13, -6, -12), than=(-9, -4, -8), hong=(0, 0, 0.010)).k(53, "em", tayR=(-0.165, -0.265, 0.600), vatR=(0, 78, 0), dau=(12, 0, 4), than=(3, 0, 0), hong=(0, 0, -0.012))
        d.k(55, tayR=(-0.175, -0.260, 0.600), vatR=(0, 78, 0)).k(57, "vao", tayR=(-0.105, -0.275, 0.585)).k(57, dau=(12, 0, 4), than=(3, 0, 0), hong=(0, 0, -0.012), tayL=(0.045, -0.268, 0.560), nhac_dau=(0, 0, 0))
        d.k(59, "ra", hong=(0, 0, 0.034), than=(-9, 0, 6), dau=(-8, 0, 0), nhac_dau=(0, 0, 0.030), tayL=(0.320, -0.160, 0.720), tayR=(-0.255, -0.190, 0.600)).k(63, "vao", hong=(0, 0, -0.020), nhac_dau=(0, 0, 0)).k(66, "em", hong=(0, 0, 0)).k(67, than=(-4, 0, 4), dau=(3, 0, 16), tayL=(0.310, -0.170, 0.690), tayR=(-0.255, -0.190, 0.600), vatR=(0, 30, 0))
        d.k(77, "em", tayR=(-0.285, -0.12, 1.000), vatR=(0, -10, 0), dau=(-13, -6, -12), than=(-9, -4, -8)).k(78, "em", tayL=(0.150, -0.235, 0.600))
    elif ma == "tra_da":  # Rót trà từ trên cao: quạt chống hông, ấm đưa lên quá đầu, mắt nhìn theo dòng trà
        d.k(9, "em", than=(8, 0, 18), tayL=(0.12, -0.25, 0.46), vatL=(15, -30, 20), tayR=(-0.22, -0.18, 0.44), dau=(6, 0, -10), hong=(0, 0, -0.035))
        d.k(18, "ra", than=(-7, 0, -14), tayL=(0.34, -0.12, 0.72), vatL=(0, 60, -20), tayR=(-0.325, -0.12, 0.80), hong=(0, 0, 0.006))
        d.k(28, "nay", tayL=(0.300, -0.175, 0.560), vatL=(6, 26, -14), than=(-5, 0, -18)).k(24, dau=(-10, 0, -14)).k(36, "em", dau=(-7, 5, -20))
        d.k(26, tayR=(-0.350, -0.130, 0.905)).k(34, "ra", vatR=(38, 0, 8), tayR=(-0.350, -0.135, 0.920)).k(60, vatR=(38, 0, 8)).k(66, "ra", vatR=(4, 0, 0)).k(66, dau=(-4, 0, 8))
        d.k(9, chanR=dg["chanR"]).k(15, chanR=(-0.13, -0.08, 0.12)).k(20, "vao", chanR=(-0.075, -0.115, 0.06), mui_chanR=(0, 0, 8))
        # trà nóng rớt trúng chân ở khung 50: rụt chân, giũ ba cái, tay vẫn rót, mặt vẫn tỉnh
        d.k(50, chanR=(-0.075, -0.115, 0.06), mui_chanR=(0, 0, 8), hong=(0, 0, 0.006), nhac_dau=(0, 0, 0)).k(52, "ra", chanR=(-0.095, -0.140, 0.225), mui_chanR=(-34, 0, -6), hong=(0.032, 0.005, 0.016), nhac_dau=(0, 0, 0.022)).k(56, "em", nhac_dau=(0, 0, 0))
        for i, t in enumerate((54, 56, 58, 60, 62)):
            d.k(t, chanR=(-0.095 - 0.040 * (i % 2), -0.150, 0.205), mui_chanR=(-26, 0, -6 - 22 * (i % 2)))
        d.k(62, hong=(0.032, 0.005, 0.006)).k(68, "vao", chanR=(-0.120, -0.040, 0.06), mui_chanR=(0, 0, -10), hong=(0, 0, 0))
    else:  # Ký nhận tại đây: chìa biên nhận ra trước
        d.k(9, "em", hong=(0, 0.02, -0.05), than=(20, 0, 12), tayR=(-0.24, -0.17, 0.47), vatR=(10, 0, 14), tayL=(0.24, 0.02, 0.46), dau=(-10, 0, 0))
        d.k(17, "vao", chanL=(0.13, -0.14, 0.14), hong=(0, -0.05, -0.02)).k(21, "vao", chanL=(0.135, -0.17, 0.06), hong=(0, -0.075, -0.070), than=(17, 0, -14)).k(28, "nay", hong=(0, -0.075, -0.055), than=(10, 0, -16))
        d.k(24, "nay", tayR=(-0.170, -0.300, 0.795), vatR=(0, 0, 4), khuyuR=(-1, 0, -0.5)).k(25, dau=(-2, 0, 14)).k(30, "em", dau=(-6, 0, 8))
        d.k(26, "nay", tayL=(0.250, -0.045, 0.500), khuyuL=(1, 0.8, 0.1))
        # không ai ký: giũ tờ giấy hai cái, thùng hàng kéo ngửa ra sau ở khung 65, chới với rồi đứng lại
        d.k(44, tayR=(-0.170, -0.300, 0.795), vatR=(0, 0, 4))
        for t in (47, 52):
            d.k(t, "em", tayR=(-0.185, -0.235, 0.740), vatR=(-16, 0, 4)).k(t + 2, "vao", tayR=(-0.165, -0.310, 0.800), vatR=(10, 0, 4))
        d.k(58, hong=(0, -0.075, -0.055), than=(10, 0, -16), dau=(-6, 0, 8), lung=(0, 0, 0), tayL=(0.250, -0.045, 0.500), tayR=(-0.165, -0.310, 0.800), vatR=(10, 0, 4))
        d.k(65, "vao", hong=(0, -0.030, -0.052), than=(-20, 0, -8), lung=(-5, 0, 0), dau=(4, 0, 4), tayL=(0.370, -0.140, 0.880), tayR=(-0.350, -0.170, 0.880)).k(68, hong=(0, -0.028, -0.052), than=(-21, 0, -8)).k(76, "nay", hong=(0, -0.070, -0.058), than=(12, 0, -16), lung=(0, 0, 0), dau=(-7, 0, 8), tayL=(0.250, -0.045, 0.500), tayR=(-0.170, -0.300, 0.795), vatR=(0, 0, 4))
    d.cong_them(tho(52, 1.8))
    return d, N, False


def c_ra_mat_2(ma):
    dg = dung_nghi(ma)
    d = Dien(dg)
    if ma == "rua":  # Đứng tấn ngủ gật: vào tấn rất oai, rồi gục dần, giật mình tỉnh, lại gục
        d.k(8, "em", hong=(0, 0, -0.035), than=(8, 0, 0)).k(13, "ra", hong=(0, 0, 0.055), chanL=(0.16, 0, 0.16), chanR=(-0.16, 0, 0.16), tayL=(0.32, -0.08, 0.72), tayR=(-0.33, -0.10, 0.66))
        d.k(18, "vao", hong=(0, 0.01, -0.105), chanL=(0.205, 0, 0.06), chanR=(-0.205, 0, 0.06), mui_chanL=(0, 0, 30), mui_chanR=(0, 0, -30), goiL=(0.9, -1, 0), goiR=(-0.9, -1, 0), than=(9, 0, 0))
        d.k(25, "nay", hong=(0, 0.01, -0.085), than=(0, 0, 0), tayR=(-0.325, -0.150, 0.535), vatR=(0, -6, 0), tayL=(0.215, -0.200, 0.500), dau=(-5, 0, 0))
        d.k(30, dau=(-5, 0, 0)).k(47, "vao", dau=(27, -7, 0), than=(12, 0, 0), hong=(0, 0.01, -0.100)).k(51, "ra", dau=(-9, 0, 6), than=(-4, 0, 0), hong=(0, 0.01, -0.080), nhac_dau=(0, 0, 0.012)).k(56, nhac_dau=(0, 0, 0)).k(57, dau=(-3, 0, 5))
        d.k(76, "vao", dau=(29, -9, 0), than=(13, 0, 0), hong=(0, 0.01, -0.104)).k(80, "ra", dau=(25, -8, 0)).k(84, dau=(28, -9, 0))
    elif ma == "dong_nat":  # Gánh cả giang hồ: è cổ nhấc đòn lên vai, loạng choạng, rồi ưỡn ngực
        d.k(10, "em", hong=(0, 0.02, -0.095), than=(24, 0, 6), dau=(-8, 0, 10), tayL=(0.33, -0.24, 0.50), tayR=(-0.10, -0.26, 0.46)).k(16, than=(26, 0, 6))
        d.k(25, "ra", hong=(0, 0, -0.020), than=(5, 5, 0), tayL=(0.300, -0.170, 0.850), tayR=(-0.30, -0.12, 0.66), dau=(-4, 6, 6))
        d.k(26, chanR=dg["chanR"]).k(30, chanR=(-0.17, -0.05, 0.13)).k(34, "vao", chanR=(-0.205, -0.03, 0.06), mui_chanR=(0, 0, -24))
        d.k(34, "em", hong=(-0.045, 0, -0.050), than=(4, -9, 0), dau=(-4, -8, -4)).k(36, chanL=dg["chanL"]).k(40, chanL=(0.17, -0.05, 0.12)).k(44, "vao", chanL=(0.185, -0.04, 0.06), mui_chanL=(0, 0, 24)).k(44, "em", hong=(0.040, 0, -0.050), than=(4, 8, 0), dau=(-4, 8, 4))
        d.k(44, tayL=(0.300, -0.170, 0.850)).k(54, "em", tayL=(0.335, -0.215, 0.845))
        d.k(56, "nay", hong=(0, 0, -0.012), than=(-9, 0, -8), dau=(-9, 0, 8)).k(54, "nay", tayR=(-0.250, -0.075, 0.490), khuyuR=(-1, 0.6, 0.1))
        # vừa ưỡn ngực xong thì khuỵu gối ở khung 65, run run đứng lên lại
        d.k(61, hong=(0, 0, -0.012), than=(-9, 0, -8), dau=(-9, 0, 8)).k(65, "vao", hong=(0, 0.02, -0.120), than=(13, 0, -4), dau=(-6, 0, 6)).k(68, "ra", hong=(0, 0.02, -0.108)).k(70, than=(13, 0, -4), dau=(-6, 0, 6)).k(69, hong=(0, 0.02, -0.108)).k(80, "em", hong=(0, 0, -0.016), than=(-7, 0, -8), dau=(-8, 0, 8))
        d.cong_them(lambda t, p: run(t, p, 1.6 * float(muot(12, 20, t) * muot(52, 44, t) + muot(66, 69, t) * muot(82, 76, t)), ("than", "dau")))
    elif ma == "lang":  # Bắt mạch gió: đưa tay ra không trung, nghiêng tai, gật gù ra bệnh
        d.k(12, "em", than=(10, 0, -10), dau=(0, 0, -8), tayL=(0.14, -0.23, 0.50), hong=(0, 0, -0.02))
        d.k(26, "em", than=(3, 0, 14), hong=(0, 0, 0), tayL=(0.300, -0.225, 0.760), khuyuL=(1, 0.3, -0.8), tayR=(-0.215, -0.13, 0.500), vatR=(0, -20, 0)).k(24, dau=(0, 0, 10)).k(36, "em", dau=(4, 11, 20))
        d.k(48, dau=(4, 11, 20)).k(53, "em", dau=(13, 11, 20)).k(58, "em", dau=(3, 11, 20)).k(63, "em", dau=(13, 11, 20)).k(70, "em", dau=(4, 9, 18))
        d.cong_them(lambda t, p: cong(p, "tayL", 0.012 * math.sin(t * 0.21) * float(muot(26, 36, t)), 0, 0.026 * math.sin(t * 0.21 + 1) * float(muot(26, 36, t))))
    elif ma == "tra_da":  # Quạt che nửa mặt: phẩy một vòng, che, ló mắt ra liếc
        d.k(9, "em", than=(5, 0, 20), tayL=(0.10, -0.25, 0.46), vatL=(15, -30, 20), dau=(4, 0, -12), hong=(0, 0, -0.03))
        d.k(18, "ra", than=(-6, 0, -16), tayL=(0.33, -0.10, 0.80), vatL=(0, 60, -20), hong=(0, 0, 0.006), tayR=(-0.30, -0.05, 0.56))
        d.k(28, "nay", tayL=(0.110, -0.268, 0.772), vatL=(4, -10, 4), than=(-4, 0, -24)).k(24, dau=(2, 0, 24)).k(34, "em", dau=(4, 6, 20)).k(32, tayR=(-0.285, 0.02, 0.500))
        d.k(48, dau=(4, 6, 20)).k(56, "em", dau=(2, 9, 6)).k(48, tayL=(0.110, -0.268, 0.772)).k(56, "em", tayL=(0.135, -0.262, 0.728))
        d.k(9, chanR=dg["chanR"]).k(15, chanR=(-0.13, -0.08, 0.12)).k(20, "vao", chanR=(-0.075, -0.115, 0.06), mui_chanR=(0, 0, 8))
        d.cong_them(lambda t, p: cong(p, "vatL", 0, 15 * math.sin((t - 58) * 1.05) * float(muot(58, 61, t) * muot(78, 73, t)), 0))  # phẩy quạt lia lịa trước mặt
    else:  # Chạy mà không tới: guồng chân tại chỗ, đuối dần, chống gối thở dốc
        b = Buoc(lambda s: (0.0, -s, 0.0), 60 * 0.40, 0.40, cham=0.36, nang=0.12)
        d.k(5, "em", hong=(0, 0.02, -0.05), than=(6, 0, 0)).k(9, "ra", hong=(0, 0, 0), than=(19, 0, 0), dau=(-14, 0, 0), tayL=(0.25, -0.10, 0.56), tayR=(-0.25, -0.12, 0.58))
        d.k(44, than=(19, 0, 0), dau=(-14, 0, 0)).k(56, "em", than=(6, 0, 0), dau=(-20, 0, 0)).k(50, tayL=(0.25, -0.10, 0.56), tayR=(-0.25, -0.12, 0.58))
        d.k(56, chanL=dg["chanL"], chanR=dg["chanR"]).k(68, "em", than=(27, 0, 0), dau=(-19, 0, 6), hong=(0, 0.045, -0.062), tayL=(0.165, -0.190, 0.400), tayR=(-0.185, -0.225, 0.420), vatR=(48, 0, 14), goiL=(0.5, -1, 0), goiR=(-0.5, -1, 0))

        def chay(t, p):
            e = float(muot(6, 11, t) * muot(56, 48, t))
            if e > 0:
                u = t - 6 - 0.22 * max(0.0, t - 34) ** 2 / 10  # guồng chân chậm dần
                p2 = {**p}
                b.ap(p2, 10 * 2 * 0.40 + 0.80 * u / 10, lac=6, nhun=0.050, chay=True, vung=0.17)
                for a in p:
                    p[a] = tuple(x + (y - x) * e for x, y in zip(p[a], p2[a]))
            tho_doc = float(muot(62, 70, t)) * math.sin((t - 62) * 2 * math.pi / 11)
            cong(p, "than", -3.5 * tho_doc, 0, 0)
            cong(p, "dau", 4 * tho_doc, 0, 0)
            cong(p, "co_than", 0.022 * tho_doc, 0.03 * tho_doc, 0)

        d.cong_them(chay)
        return d, 84, False
    d.cong_them(tho(52, 1.8))
    return d, 84, False


def c_ra_mat_3(ma):
    dg = dung_nghi(ma)
    d = Dien(dg)
    if ma == "rua":  # Chống gậy ngắm mây: dựa người vào gậy, đầu trôi theo đám mây
        d.k(8, "em", hong=(0, 0, -0.02), tayR=(-0.29, -0.15, 0.62), than=(5, 0, -8)).k(14, "vao", tayR=(-0.325, -0.135, 0.505), vatR=(0, -10, 0)).k(18, "nay", than=(-2, 0, -6))
        d.k(30, "em", hong=(-0.030, 0, -0.016), than=(-4, -7, -4), tayL=(0.245, -0.035, 0.475), khuyuL=(1, 0.6, 0.1))
        d.k(16, chanL=dg["chanL"]).k(22, chanL=(0.04, -0.12, 0.13), mui_chanL=(20, 0, 0)).k(28, "vao", chanL=(-0.010, -0.135, 0.085), mui_chanL=(38, 0, -10), goiL=(0.8, -1, 0))
        d.k(20, dau=(0, 0, 0)).k(34, "em", dau=(-17, 0, 26)).k(74, "em", dau=(-19, -6, -20)).k(84, dau=(-18, -6, -21))

        def truot(t, p):  # gậy trượt ở khung 55: hụt người sang bên, chống lại được, mắt vẫn nhìn mây
            e = float(muot(51, 55, t) ** 1.6 * muot(68, 58, t))
            cong(p, "hong", -0.055 * e, 0, -0.050 * e)
            cong(p, "than", 6 * e, -13 * e, 0)
            cong(p, "dau", 0, 12 * e, 0)
            cong(p, "tayL", 0.09 * e, -0.06 * e, 0.24 * e)
            cong(p, "vatR", 0, -10 * e, 0)

        d.cong_them(truot)
    elif ma == "dong_nat":  # Soi hàng dưới nắng: nâng đĩa cân lên, đẩy nồi, nheo mắt, gật
        d.k(9, "em", than=(12, 0, 8), dau=(10, 0, 12), tayL=(0.28, -0.22, 0.52), hong=(0, 0, -0.03))
        d.k(22, "ra", than=(-8, 0, 12), hong=(0, 0, 0.004), tayL=(0.318, -0.222, 0.862), dau=(-10, 0, 20))
        d.k(24, tayR=(-0.235, -0.215, 0.70)).k(31, "em", tayR=(-0.240, -0.235, 0.985)).k(36, "ra", tayR=(-0.245, -0.225, 1.020), mu=(-13, 0, 0), nhac_mu=(0, 0.02, 0.012))
        d.k(40, dau=(-10, 0, 20)).k(48, "em", dau=(-13, -7, 28), than=(-3, 5, 18)).k(60, dau=(-13, -7, 28)).k(65, "em", dau=(-4, -5, 26)).k(70, "nay", dau=(-12, -5, 26))
        d.k(12, chanR=dg["chanR"]).k(18, "vao", chanR=(-0.150, 0.03, 0.06), mui_chanR=(0, 0, -30))
    elif ma == "lang":  # Uống nhầm thuốc: tu một hơi, khựng, nấc hai cái, lảo đảo
        d.k(8, "em", tayL=(0.26, -0.20, 0.52), than=(4, 0, 8)).k(16, "ra", tayL=(0.055, -0.268, 0.792), khuyuL=(1, 0.1, 0.1), than=(-10, 0, 0), dau=(-15, 0, 0)).k(28, tayL=(0.055, -0.268, 0.806), than=(-12, 0, 0), dau=(-18, 0, 0))
        d.k(35, "em", tayL=(0.215, -0.22, 0.600), than=(2, 0, 0), dau=(4, 0, 0)).k(41, than=(2, 0, 0), dau=(4, 0, 0))
        for t in (43, 55):  # nấc
            d.k(t, co_than=(1, 1, 1), nhac_dau=(0, 0, 0), hong=(0, 0, 0)).k(t + 2, "ra", co_than=(0.95, 0.95, 1.06), nhac_dau=(0, 0, 0.035), hong=(0, 0, 0.022)).k(t + 6, "em", co_than=(1.03, 1.03, 0.98), nhac_dau=(0, 0, -0.008), hong=(0, 0, -0.018)).k(t + 9, co_than=(1, 1, 1), nhac_dau=(0, 0, 0), hong=(0, 0, 0))
        d.k(62, tayL=(0.215, -0.22, 0.600), tayR=dg["tayR"]).k(72, "em", tayL=(0.320, -0.10, 0.60), tayR=(-0.320, -0.12, 0.62), vatR=(0, -25, 0))

        def lao(t, p):
            e = float(muot(62, 74, t))
            a = (t - 62) * 2 * math.pi / 30
            cong(p, "than", 3 * e * math.cos(a), 8 * e * math.sin(a), 0)
            cong(p, "dau", 5 * e * math.cos(a - 0.7), 10 * e * math.sin(a - 0.7), 0)
            cong(p, "hong", 0.020 * e * math.sin(a), 0, -0.012 * e)

        d.cong_them(lao)
        return d, 84, False
    elif ma == "tra_da":  # Ngồi xổm nghe ngóng: thụp xuống, nghiêng tai trái, rồi tai phải
        d.k(5, "ra", hong=(0, 0, 0.012), than=(-4, 0, 0))
        d.k(13, "vao", hong=(0, 0.045, -0.168), than=(20, 0, 0), chanL=(0.135, -0.01, 0.06), chanR=(-0.135, -0.01, 0.06), goiL=(0.9, -1, 0), goiR=(-0.9, -1, 0), mui_chanL=(0, 0, 28), mui_chanR=(0, 0, -28), dau=(-6, 0, 0))
        d.k(19, "nay", hong=(0, 0.045, -0.152), than=(14, 0, 0)).k(16, tayR=(-0.305, -0.10, 0.62)).k(24, "em", tayR=(-0.300, -0.14, 0.60))
        d.k(16, tayL=(0.30, -0.18, 0.62), vatL=(0, 30, 0)).k(27, "nay", tayL=(0.290, -0.115, 0.870), vatL=(10, 26, 30), khuyuL=(1, 0.3, -0.4)).k(20, dau=(-4, 0, 0)).k(29, "em", dau=(0, 13, 24), than=(14, 5, 8))
        d.k(48, dau=(0, 13, 24), than=(14, 5, 8)).k(54, "em", dau=(-8, 0, 0)).k(62, "em", dau=(2, -13, -28), than=(15, -5, -10)).k(84, dau=(2, -13, -28))

        def te_chan(t, p):  # ngồi lâu tê chân: chao qua chao lại
            e = float(muot(62, 67, t) * muot(84, 76, t))
            a = (t - 62) * 2 * math.pi / 12
            cong(p, "hong", 0.026 * e * math.sin(a), 0, 0)
            cong(p, "than", 0, 7 * e * math.sin(a - 0.5), 0)

        d.cong_them(te_chan)
    else:  # Ôm hàng bỏ trốn: liếc hai bên, ôm chặt dây thùng, rón rén, đứng hình một chân
        d.k(7, "ra", dau=(0, 0, 34)).k(13, dau=(0, 0, 34)).k(19, "ra", dau=(0, 0, -34)).k(25, dau=(0, 0, -34))
        d.k(16, tayL=dg["tayL"]).k(27, "nay", tayL=(0.105, -0.245, 0.600), tayR=(-0.115, -0.245, 0.630), khuyuL=(1, -0.1, -0.5), khuyuR=(-1, -0.1, -0.5), vatR=(-14, 0, 24)).k(25, hong=(0, 0, 0)).k(30, "em", hong=(0, 0.02, -0.052), than=(16, 0, -26), dau=(-10, 0, 0), nhac_dau=(0, 0, -0.022))
        for i, (a, x) in enumerate((("L", 0.12), ("R", -0.12), ("L", 0.12))):  # rón rén
            t = 32 + 11 * i
            c, m = "chan" + a, "mui_chan" + a
            d.k(t, **{c: (x, 0.0, 0.06), m: (0, 0, -20)}).k(t + 5, "ra", **{c: (x * 0.8, -0.10, 0.215), m: (-14, 0, -20)}, hong=(-x * 0.35, 0.01, -0.030))
            if i < 2:
                d.k(t + 9, "vao", **{c: (x, 0.0, 0.06), m: (0, 0, -20)}, hong=(0, 0.02, -0.060))
        d.k(62, dau=(-10, 0, 0)).k(66, "nay", dau=(-8, 0, 26)).k(84, dau=(-8, 0, 26))

        def chong_chenh(t, p):  # đứng một chân: thùng nặng nên chao tắt dần
            e = float(muot(62, 66, t)) * math.exp(-max(0.0, t - 66) / 16)
            a = (t - 62) * 2 * math.pi / 13
            cong(p, "than", 0, 11 * e * math.sin(a), 0)
            cong(p, "dau", 0, -8 * e * math.sin(a - 0.4), 0)
            cong(p, "hong", 0.022 * e * math.sin(a), 0, 0)
            cong(p, "chanL", 0.03 * e * math.sin(a), 0, 0.02 * e * math.cos(a))

        d.cong_them(chong_chenh)
    d.cong_them(tho(52, 1.8))
    return d, 84, False


def c_tau_hoa(ma="chung"):
    """Từ ngồi: run, phồng lên, nén lại, BÙM ở khung 50 (đổi mặt lem_muoi), bật lên, rơi phịch, lảo đảo."""
    ng = ngoi_nghi(ma)
    d = Dien(ng)
    d.k(12, than=(10, 0, 0), dau=(6, 0, 0)).k(40, "vao", co_than=(1.42, 1.48, 1.14), than=(-9, 0, 0), dau=(-16, 0, 0), co_dau=(1.08, 1.08, 1.03), hong=(0, LUI_GHE, HA_HONG + 0.05), vay=(1.30, 1.30, 1.0))
    d.k(14, tayL=(0.24, -0.20, 0.55), tayR=(-0.24, -0.20, 0.55)).k(40, tayL=(0.36, -0.08, 0.60), tayR=(-0.36, -0.08, 0.60))
    d.k(46, "em", co_than=(1.30, 1.34, 0.88), hong=(0, LUI_GHE, HA_HONG - 0.015), dau=(12, 0, 0), co_dau=(1.08, 1.08, 0.94), nhac_dau=(0, 0, -0.05), vay=(1.2, 1.2, 0.95))
    d.k(50, "giu", co_than=(1.30, 1.34, 0.88))
    d.k(53, "ra", co_than=(0.92, 0.92, 1.10), co_dau=(1.0, 1.0, 1.06), nhac_dau=(0, 0, 0.02), vay=(1, 1, 1), hong=(0, LUI_GHE - 0.02, 0.24), than=(-12, 0, 0), dau=(-10, 0, 0),
        tayL=(0.44, -0.02, 0.95), tayR=(-0.44, -0.02, 0.95), chanL=(0.27, -0.06, 0.30), chanR=(-0.27, -0.06, 0.30), mui_chanL=(-30, 0, 30), mui_chanR=(-30, 0, -30))
    d.k(58, "ra", hong=(0, LUI_GHE - 0.01, 0.30), co_than=(1, 1, 1), co_dau=(1, 1, 1), nhac_dau=(0, 0, 0))
    d.k(65, "vao", hong=(0, LUI_GHE, HA_HONG - 0.014), than=(16, 0, 0), chanL=ng["chanL"], chanR=ng["chanR"], mui_chanL=ng["mui_chanL"], mui_chanR=ng["mui_chanR"])
    d.k(66, tayL=(0.30, -0.10, 0.80), tayR=(-0.30, -0.10, 0.80)).k(72, "nay", hong=ng["hong"], than=(9, 0, 0)).k(74, tayL=(0.215, -0.10, 0.44), tayR=(-0.215, -0.10, 0.44)).k(67, dau=(18, 0, 0)).k(75, dau=(8, 8, 0))

    def h(t, p):
        run(t, p, 3.2 * float(muot(12, 40, t)) * (t < 50), ("than", "dau"))
        lao = float(muot(68, 78, t)) * float(muot(120, 96, t) * 0.7 + 0.3)
        cong(p, "than", 0, 7 * lao * math.sin((t - 68) * 0.27), 0)
        cong(p, "dau", 4 * lao * math.cos((t - 68) * 0.27), 11 * lao * math.sin((t - 68) * 0.27 - 0.8), 0)

    return d.cong_them(h), 108, False


def c_ra_chieu(ma="chung"):
    """Ngồi, tay phải vung lên rồi đập lá bài xuống bàn, thu về."""
    ng = ngoi_nghi(ma)
    d = Dien(ng)
    g = _g
    d.k(6, "em", than=(-7, 0, -12), dau=(-4, 0, 6), tayR=(-0.30, -0.10, 0.98), hong=(0, LUI_GHE, HA_HONG + 0.012))
    d.k(10, "vao", than=(17, 0, 10), tayR=(-0.10, -0.310, 0.480 + g), hong=(0, LUI_GHE, HA_HONG)).k(11, dau=(8, 0, -4)).k(15, than=(17, 0, 10), tayR=(-0.10, -0.310, 0.480 + g)).k(17, "nay", dau=(-6, 0, 0))
    return d.k(26, "em", than=ng["than"], tayR=ng["tayR"], dau=ng["dau"]), 28, False


def c_giat_minh(ma="chung"):
    ng = ngoi_nghi(ma)
    d = Dien(ng)
    d.k(2, "ra", than=(8, 0, 0), hong=(0, LUI_GHE, HA_HONG - 0.008), nhac_dau=(0, 0, -0.03))
    d.k(5, "ra", hong=(0, LUI_GHE + 0.012, HA_HONG + 0.055), than=(-17, 0, 0), dau=(-7, 0, 0), nhac_dau=(0, 0, 0.018), tayL=(0.31, -0.20, 0.86), tayR=(-0.31, -0.20, 0.86),
        chanL=(0.14, -0.05, 0.12), chanR=(-0.14, -0.05, 0.12), mui_chanL=(-20, 0, 20), mui_chanR=(-20, 0, -20))
    d.k(10, "vao", hong=(0, LUI_GHE + 0.012, HA_HONG - 0.006), chanL=ng["chanL"], chanR=ng["chanR"], mui_chanL=ng["mui_chanL"], mui_chanR=ng["mui_chanR"]).k(14, "nay", hong=ng["hong"])
    d.k(18, than=(-14, 0, 0), tayL=(0.29, -0.20, 0.82), tayR=(-0.29, -0.20, 0.82), dau=(-3, 0, 0))
    d.cong_them(lambda t, p: run(t, p, 1.2 * float(muot(5, 7, t) * muot(26, 18, t)), ("than", "dau")))
    return d.k(32, "em", than=ng["than"], dau=ng["dau"], nhac_dau=(0, 0, 0), tayL=ng["tayL"], tayR=ng["tayR"]), 34, False


def c_cuoi(ma="chung"):
    """Cười rung vai, ngửa đầu, lặp kín."""
    ng = ngoi_nghi(ma)
    ng = {**ng, "tayL": (0.150, -0.195, 0.52 + 0.02), "than": (-7, 0, 0), "dau": (-9, 0, 0)}

    def h(t, p):
        a = 2 * math.pi * t / 8
        s = 0.5 - 0.5 * math.cos(a)
        w = math.sin(2 * math.pi * t / 48)
        cong(p, "hong", 0, 0, 0.007 * s)
        cong(p, "than", 5.0 * s + 4 * w, 0, 0)
        cong(p, "dau", -5.0 * s + 3 * w, 4 * w, 0)
        cong(p, "tayL", 0, 0, 0.018 * s)
        cong(p, "tayR", 0, 0, 0.010 * s)

    return Dien(ng).cong_them(h), 48, True


def c_mo_hoi(ma="chung"):
    """Toát mồ hôi: ngồi co, liếc trái phải, nhịp chân, lặp kín."""
    ng = ngoi_nghi(ma)
    ng = {**ng, "than": (9, 0, 0), "nhac_dau": (0, 0, -0.030), "tayL": (0.130, -0.200, 0.44), }

    def h(t, p):
        a = 2 * math.pi * t / 48
        liec = math.tanh(3.5 * math.sin(a)) * 17
        cong(p, "dau", 3, 0, liec)
        cong(p, "than", 0.8 * math.sin(6 * a), 0, liec * 0.12)
        n = max(0, math.sin(6 * a))
        cong(p, "chanL", 0, 0, 0.010 * n)
        cong(p, "mui_chanL", -9 * n, 0, 0)

    return Dien(ng).cong_them(h), 48, True


def c_rut_sung(ma="chung"):
    """Đứng: thò tay ra sau lưng, rút, chĩa, bắn ở khung 26, giật lùi, thổi khói."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(8, than=(4, 0, -20), tayR=(-0.25, 0.10, 0.47), dau=(0, 0, 12)).k(12, than=(4, 0, -20), tayR=(-0.25, 0.11, 0.46))
    d.k(18, "ra", than=(0, 0, 10), tayR=(-0.150, -0.305, 0.760), khuyuR=(-1, 0, -0.4), vatR=(0, 0, 0), dau=(0, 0, -6)).k(26, than=(0, 0, 10), tayR=(-0.150, -0.305, 0.760), vatR=(0, 0, 0), dau=(0, 0, -6), hong=dg["hong"])
    d.k(28, "ra", tayR=(-0.175, -0.235, 0.850), vatR=(-28, 0, 0), than=(-11, 0, 16), dau=(-7, 0, -8), hong=(0, 0.02, -0.02)).k(36, "em", tayR=(-0.155, -0.290, 0.770), vatR=(0, 0, 0), than=(0, 0, 8), hong=dg["hong"], dau=(0, 0, -4))
    d.k(46, "em", tayR=(-0.090, -0.265, 0.800), vatR=(-62, 0, -10), dau=(9, 0, -8), than=(2, 0, 0)).k(56, tayR=(-0.090, -0.265, 0.800), vatR=(-62, 0, -10), dau=(9, 0, -8))
    return d.k(66, tayR=dg["tayR"], vatR=dg["vatR"], dau=dg["dau"], than=dg["than"]), 66, False


# Nằm xuống thì phụ kiện sau lưng phải nằm TRÊN đất: nâng gốc bấy nhiêu mét khi ngã ngửa, khi đổ sấp
KE_NGUA = {"chung": 0.19, "rua": 0.391, "dong_nat": 0.22, "lang": 0.34, "tra_da": 0.17, "tieu_cuc": 0.51}
KE_SAP = {"chung": 0.20, "rua": 0.20, "dong_nat": 0.235, "lang": 0.235, "tra_da": 0.205, "tieu_cuc": 0.210}


def lac_mai(t, p, t0):
    """Rùa nằm ngửa trên mai: lắc trái phải tắt dần, chân tay quờ chậm chậm, mặt không đổi."""
    e = float(muot(t0, t0 + 3, t))
    if e <= 0:
        return
    h = t - t0
    tat = 0.45 + 0.55 * math.exp(-h / 40)
    goc = 21 * tat * math.sin(h * 2 * math.pi / 26) * e
    cong(p, "xoay_goc", 5 * tat * math.sin(h * 2 * math.pi / 26 + 1.2) * e, goc, 0)
    cong(p, "dau", 0, 0, -0.7 * goc)
    cong(p, "nhac_goc", 0, 0, 0.05 * abs(math.sin(math.radians(goc))))  # vành mai nghiêng thì tâm nhấc lên
    for i, b in enumerate("LR"):
        s = 1 if b == "L" else -1
        q = h * 2 * math.pi / 22 + math.pi * i
        z = p["nhac_goc"][2]
        dich = (s * 0.13 + math.sin(math.radians(goc)) * 0.22, 0.24 + 0.05 * math.cos(q), z + 0.235 + 0.045 * math.sin(q))  # hai chân chổng lên trời
        p["chan" + b] = tuple(x + (y - x) * e for x, y in zip(p["chan" + b], dich))
        p["mui_chan" + b] = tuple(x * (1 - e) + y * e for x, y in zip(p["mui_chan" + b], (-80 + 12 * math.sin(q), 0, s * 10)))
        cong(p, "tay" + b, 0, -0.06 * e * (1 + math.sin(q + 1.0)), 0.03 * e * math.sin(q))


def nam_xuong(d, t0, t1, goc, ke, ma):
    """Đổ người như khúc gỗ quanh gót rồi nằm trên phụ kiện. Bàn chân đi theo thân thay vì ở lại dưới đất."""

    def h(t, p):
        a = p["xoay_goc"][0]
        e = min(1.0, max(0.0, abs(a / goc))) ** 1.6
        p["nhac_goc"] = (0, 0, ke * e)
        if goc > 0:  # râu, vạt áo nằm rạp trên đất chứ không thõng xuyên đất
            g = min(1.0, 2.5 * e)
            p["gio"] = (0, -1.0 * g, 1.5 * g)
        for b, s in (("L", 1), ("R", -1)):
            x, y, z = p["chan" + b]
            r = math.radians(a)
            p["chan" + b] = (x, y * math.cos(r) - z * math.sin(r), max(0.06, y * math.sin(r) + z * math.cos(r) + ke * e))
            g = p["mui_chan" + b]
            p["mui_chan" + b] = (g[0] + a, g[1], g[2] * (1 - e))
            k = p["goi" + b]
            p["goi" + b] = (k[0], k[1] * math.cos(r) - k[2] * math.sin(r), k[1] * math.sin(r) + k[2] * math.cos(r))

    return d.cong_them(h)


def c_trung_dan(ma="chung"):
    """Đang múa quyền thì trúng ở khung 26: khựng, nhìn xuống, ngã ngửa cứng đơ, lưng chạm đất ở khung 72."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(7, than=(0, 0, 25), tayL=(0.14, -0.30, 0.78), tayR=(-0.30, 0.0, 0.60), hong=(0, 0, -0.05)).k(14, "nay", than=(0, 0, -25), tayR=(-0.14, -0.30, 0.78), tayL=(0.32, 0.0, 0.64)).k(21, "nay", than=(0, 0, 20), tayL=(0.30, -0.12, 1.0), tayR=(-0.24, -0.20, 0.52))
    d.k(26, than=(0, 0, 20), hong=(0, 0, -0.05), dau=(0, 0, 0)).k(28, "ra", than=(-15, 0, 0), hong=(0, 0.02, -0.02), dau=(10, 0, 0), tayL=(0.33, -0.18, 0.74), tayR=(-0.33, -0.18, 0.74)).k(33, than=(-3, 0, 0))
    d.k(38, dau=(-4, 0, 0)).k(43, dau=(22, 0, 0)).k(52, dau=(22, 0, 0)).k(57, dau=(-6, 0, 0))
    d.k(56, xoay_goc=(0, 0, 0)).k(60, xoay_goc=(4, 0, 0)).k(72, "vao", xoay_goc=(-86, 0, 0), hong=(0, 0.0, -0.012), dau=(4, 0, 0), than=(0, 0, 0)).k(75, "ra", xoay_goc=(-80, 0, 0)).k(78, "vao", xoay_goc=(-86, 0, 0))
    d.k(60, tayL=(0.33, -0.10, 0.74), tayR=(-0.33, -0.10, 0.74)).k(74, tayL=(0.42, -0.04, 0.78), tayR=(-0.42, -0.04, 0.78))
    nam_xuong(d, 60, 72, -86, KE_NGUA[ma], ma)
    if ma == "rua":
        d.k(74, tayR=(-0.42, -0.20, 0.78))
        d.k(76, dau=(4, 0, 0)).k(84, dau=(16, 0, 0))
        d.cong_them(lambda t, p: lac_mai(t, p, 73))
        return d, 114, False
    return d, 90, False


def c_dau_kiem(ma="chung", thang=True):
    """Lướt qua nhau (web dời gốc trong khung 30-36), im lặng, một người tra kiếm, một người đổ."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(12, "em", hong=(0, 0.03, -0.075), than=(16, 0, -28), tayR=(-0.24, 0.03, 0.55), vatR=(100, 0, 0), dau=(-8, 0, 24), chanL=(0.12, -0.12, 0.06), chanR=(-0.14, 0.11, 0.06), tayL=(0.10, -0.24, 0.60))
    d.k(30, hong=(0, 0.03, -0.080), than=(17, 0, -30))
    d.k(34, "vao", than=(20, 0, 26), tayR=(-0.24, -0.27, 0.80), vatR=(70, 0, 70), hong=(0, -0.05, -0.085), dau=(-10, 0, -20), tayL=(0.30, 0.10, 0.56))
    d.k(38, "ra", than=(18, 0, 34), tayR=(-0.05, -0.31, 0.74), vatR=(80, 0, 110))
    d.k(62, than=(17, 0, 33), tayR=(-0.05, -0.31, 0.74), hong=(0, -0.05, -0.083))
    if thang:
        d.k(76, "em", than=(0, 0, 0), hong=dg["hong"], dau=(2, 0, 0), tayR=(-0.27, -0.13, 0.545), vatR=(136, 0, 0), tayL=(0.12, -0.24, 0.55), chanL=dg["chanL"], chanR=dg["chanR"]).k(90, dau=(8, 0, 10))
        return d, 100, False
    d.k(70, dau=(-10, 0, 0), than=(6, 0, 10)).k(76, tayL=(0.10, -0.24, 0.50), tayR=(-0.10, -0.26, 0.48), vatR=(100, 0, 40), hong=(0, 0, -0.02))
    d.k(80, chanL=(0.10, 0, 0.06), chanR=(-0.10, 0, 0.06))
    if ma == "rua":  # nặng mai nên đổ ngửa ra sau, nằm lắc lư
        d.k(78, xoay_goc=(0, 0, 0), dau=(4, 0, 0)).k(83, xoay_goc=(5, 0, 0)).k(93, "vao", xoay_goc=(-86, 0, 0), than=(0, 0, 0), dau=(6, 0, 0)).k(96, "ra", xoay_goc=(-80, 0, 0)).k(99, "vao", xoay_goc=(-86, 0, 0))
        d.k(94, tayL=(0.42, -0.04, 0.78), tayR=(-0.42, -0.04, 0.78), vatR=(20, -70, 0))
        nam_xuong(d, 83, 93, -86, KE_NGUA[ma], ma)
        d.cong_them(lambda t, p: lac_mai(t, p, 94))
        return d, 134, False
    d.k(78, xoay_goc=(0, 0, 0), dau=(4, 0, 0)).k(82, xoay_goc=(-5, 0, 0)).k(93, "vao", xoay_goc=(85, 0, 0), than=(0, 0, 0), dau=(-30, 0, 24)).k(96, "ra", xoay_goc=(80, 0, 0)).k(99, "vao", xoay_goc=(85, 0, 0))
    d.k(94, tayL=(0.38, 0.02, 0.88), tayR=(-0.38, 0.02, 0.88), vatR=(90, 0, 30))
    nam_xuong(d, 82, 93, 85, KE_SAP[ma], ma)
    if ma == "lang":  # áo dài chấm gót: chùng gối bao nhiêu thì vạt dồn lại bấy nhiêu
        d.cong_them(lambda t, p: cong(p, "vay", 0, 0, -3.2 * max(0.0, -p["hong"][2] - 0.015) if t < 82 else 0))
    return d, 110, False


def c_khinh_cong(ma="chung"):
    """Nam: chùng sâu, giậm bật, lao như viên đạn tay đấm trước, đáp nặng xuống tấn. Web dời gốc theo cung bay.

    0-6 lấy đà, 6-11 bật, 11-27.6 lướt, 27.6-35 thu người, 35 chạm đất, 35-43 nhún rồi đứng.
    """
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(4, "ra", hong=(0, 0.035, -0.150), than=(38, 0, 0), dau=(-26, 0, 0), tayL=(0.29, 0.10, 0.52), tayR=(-0.29, 0.10, 0.52)).k(6, hong=(0, 0.035, -0.158), than=(40, 0, 0))
    d.k(3, chanL=dg["chanL"], chanR=(-0.11, -0.03, 0.12)).k(5, "vao", chanR=(-0.135, -0.02, 0.06)).k(5, goiL=(0.7, -1, 0), goiR=(-0.7, -1, 0))  # giậm chân phải
    d.k(9, "vao", hong=(0, -0.03, 0.055), xoay_hong=(8, 0, 0), than=(16, 0, 0), dau=(-20, 0, 0)).k(7, chanL=dg["chanL"], chanR=(-0.135, -0.02, 0.06), mui_chanL=dg["mui_chanL"], mui_chanR=(0, 0, -14)).k(9, chanL=(0.115, 0.02, 0.105), chanR=(-0.115, 0.02, 0.105), mui_chanL=(48, 0, 8), mui_chanR=(48, 0, -8))
    d.k(10, tayR=(-0.22, -0.06, 0.60)).k(13, "nay", tayR=(-0.235, -0.150, 0.985), khuyuR=(-1, 0.1, -0.2)).k(12, "ra", tayL=(0.235, 0.050, 0.500), khuyuL=(1, 1, 0))
    d.k(14, "ra", hong=(0, -0.02, 0.100), xoay_hong=(42, 0, 0), than=(36, 0, -8), dau=(-56, 0, 6), chanL=(0.095, 0.270, 0.330), mui_chanL=(78, 0, 0), chanR=(-0.115, 0.090, 0.225), mui_chanR=(58, 0, 0), goiL=(0.2, -1, -0.4), goiR=(-0.4, -1, -0.2))
    d.k(27, xoay_hong=(38, 0, 0), than=(34, 0, -5), dau=(-52, 0, 4), tayR=(-0.235, -0.150, 0.985), tayL=(0.235, 0.050, 0.500), chanL=(0.095, 0.265, 0.320), chanR=(-0.115, 0.085, 0.220), hong=(0, -0.02, 0.095))
    d.k(33, "em", xoay_hong=(-6, 0, 0), than=(4, 0, 0), dau=(-6, 0, 0), hong=(0, 0.03, 0.030), chanL=(0.145, -0.035, 0.085), chanR=(-0.145, -0.035, 0.085), mui_chanL=(-14, 0, 20), mui_chanR=(-14, 0, -20), goiL=(0.8, -1, 0), goiR=(-0.8, -1, 0), tayL=(0.33, -0.04, 0.82), tayR=(-0.33, -0.04, 0.82))
    d.k(35, "vao", hong=(0, 0.02, -0.020), chanL=(0.165, -0.02, 0.06), chanR=(-0.165, -0.02, 0.06), mui_chanL=(0, 0, 24), mui_chanR=(0, 0, -24))
    d.k(37.5, "ra", hong=(0, 0.035, -0.158), xoay_hong=(0, 0, 0), than=(30, 0, 0), dau=(-16, 0, 0), tayL=(0.27, -0.19, 0.64 if ma == "dong_nat" else 0.50), tayR=(-0.27, -0.19, 0.50)).k(39, hong=(0, 0.035, -0.150), than=(27, 0, 0))
    d.k(43, "em", hong=dg["hong"], than=dg["than"], dau=dg["dau"], tayL=dg["tayL"], tayR=dg["tayR"], khuyuL=dg["khuyuL"], khuyuR=dg["khuyuR"])
    # chân thu về dáng đứng: nhấc nhẹ từng chân
    d.k(38, chanL=(0.165, -0.02, 0.06), chanR=(-0.165, -0.02, 0.06)).k(40, chanL=(0.13, -0.01, 0.085)).k(42, chanL=dg["chanL"], mui_chanL=dg["mui_chanL"]).k(41, chanR=(-0.13, -0.01, 0.085)).k(43, chanR=dg["chanR"], mui_chanR=dg["mui_chanR"], goiL=dg["goiL"], goiR=dg["goiR"])
    if ma == "rua":  # gậy chĩa thẳng hướng bay như ngọn giáo
        d.k(4, "ra", vatR=(78, 0, 0)).k(9, vatR=(78, 0, 0)).k(14, "ra", vatR=(86, 0, 0)).k(27, vatR=(86, 0, 0)).k(36, "em", vatR=(76, 0, 0)).k(39, vatR=(76, 0, 0)).k(43, "em", vatR=(0, 0, 0))
    elif ma == "dong_nat":  # đòn cân chúi đầu lên khi chùng xuống cho khỏi quệt đất
        d.k(4, "ra", vatL=(0, -24, 0)).k(9, vatL=(0, -24, 0)).k(14, vatL=(0, 0, 0)).k(33, vatL=(0, 0, 0)).k(37, "ra", vatL=(0, -30, 0)).k(39, vatL=(0, -30, 0)).k(43, "em", vatL=(0, 0, 0))
    elif ma == "lang":  # vạt áo dài dồn lại khi chùng gối
        d.k(4, "ra", vay=(1.09, 1.09, 0.84)).k(7, vay=(1.09, 1.09, 0.84)).k(11, vay=(1, 1, 1)).k(35, vay=(1, 1, 1)).k(37.5, "ra", vay=(1.09, 1.09, 0.84)).k(39, vay=(1.09, 1.09, 0.84)).k(43, vay=(1, 1, 1))
    d.k(7, gio=(0, 0, 0)).k(12, gio=(0, 1.5, -0.2)).k(27, gio=(0, 1.5, 0.1)).k(33, gio=(0, 0.3, 1.1)).k(35, gio=(0, 0, 0.8)).k(36.5, gio=(0, 0, 0))
    d.cong_them(lambda t, p: cong(p, "xoay_hong", 0, 2.5 * math.sin(t * 0.55) * float(muot(12, 16, t) * muot(28, 24, t)), 0))
    return d, 43, False


def c_khinh_cong_nu(ma="chung"):
    """Nữ: nhún mũi chân, lướt lưng ưỡn, một tay vòng cao một tay thả sau, xoay nửa vòng, đáp mũi chân. Cùng mốc với bản nam."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(5, "em", hong=(0, 0.01, -0.062), than=(9, 0, 8), dau=(4, 0, -6), tayL=(0.17, -0.17, 0.44), tayR=(-0.17, -0.18, 0.44)).k(4, chanR=dg["chanR"], chanL=dg["chanL"]).k(6, chanR=(-0.035, 0.05, 0.085), mui_chanR=(34, 0, -4), chanL=(0.045, 0, 0.06), mui_chanL=(0, 0, 4))
    d.k(10, "em", hong=(0, -0.005, 0.045), than=(-6, 0, -6), chanL=(0.030, 0.015, 0.110), mui_chanL=(58, 0, 0))
    d.k(7, tayR=(-0.19, -0.20, 0.47)).k(16, "em", tayR=(-0.330, -0.030, 0.975), khuyuR=(-1, 0.2, -0.1)).k(27, "em", tayR=(-0.320, 0.010, 0.990))
    d.k(7, tayL=(0.18, -0.16, 0.46)).k(17, "em", tayL=(0.310, 0.225, 0.640), khuyuL=(1, 0.2, -0.2)).k(27, "em", tayL=(0.320, 0.215, 0.700))
    d.k(16, "em", hong=(0, -0.01, 0.070), xoay_hong=(26, 0, 0), than=(-22, 0, -8), dau=(-9, 11, 6), chanL=(0.040, 0.215, 0.215), mui_chanL=(82, 0, 0), chanR=(-0.010, 0.190, 0.200), mui_chanR=(84, 0, 0), goiL=(0.1, -1, -0.3), goiR=(-0.1, -1, -0.3))
    d.k(27, "em", hong=(0, -0.01, 0.065), xoay_hong=(20, 0, 0), than=(-19, 0, 6), dau=(-7, 11, -4), chanL=(0.035, 0.185, 0.195), chanR=(-0.005, 0.160, 0.180))
    d.k(35, "em", hong=(0, 0, 0.012), xoay_hong=(0, 0, 0), than=(-4, 0, 0), dau=(-2, 0, 0), chanL=(0.050, 0.030, 0.150), mui_chanL=(50, 0, 6), chanR=(-0.030, -0.010, 0.100), mui_chanR=(48, 0, 0))
    d.k(39, "em", hong=(0, 0.005, -0.040), than=(7, 0, 0), dau=(5, 0, 0), chanR=(-0.045, -0.005, 0.068), mui_chanR=(10, 0, -6), chanL=(0.060, 0.030, 0.085), mui_chanL=(26, 0, 8))
    d.k(31, tayR=(-0.300, -0.090, 0.930), tayL=(0.325, 0.080, 0.640)).k(43, "em", tayR=dg["tayR"], tayL=dg["tayL"], khuyuR=dg["khuyuR"], khuyuL=dg["khuyuL"], hong=dg["hong"], than=dg["than"], dau=dg["dau"], chanL=dg["chanL"], chanR=dg["chanR"], mui_chanL=dg["mui_chanL"], mui_chanR=dg["mui_chanR"], goiL=dg["goiL"], goiR=dg["goiR"])
    d.k(8, gio=(0, 0, 0)).k(15, gio=(0, 0.9, -0.3)).k(27, gio=(0, 0.8, 0.1)).k(34, gio=(0, 0.1, 0.55)).k(38, gio=(0, 0, 0))

    def xoay(t, p):  # nửa vòng: từ nghiêng trái sang nghiêng phải rồi về thẳng trước khi chạm đất
        y = float(np.interp(t, [0, 6], [0, 0])) - 88 * float(muot(6, 14, t)) + 176 * float(muot(14, 27, t)) - 88 * float(muot(27, 35, t))
        Q = np.array([[math.cos(math.radians(y)), -math.sin(math.radians(y)), 0], [math.sin(math.radians(y)), math.cos(math.radians(y)), 0], [0, 0, 1]])
        p["xoay_goc"] = (0, 0, y)
        for b in "LR":
            p["chan" + b], p["goi" + b] = tuple(Q @ np.array(p["chan" + b])), tuple(Q @ np.array(p["goi" + b]))
            cong(p, "mui_chan" + b, 0, 0, y)
            cong(p, "vat" + b, 0, 0, y)

    return d.cong_them(xoay), 43, False


def c_nhao_vao(ma="chung"):
    """Đứng: thụp lấy đà, bật người nhào tới, tay chân xoè. Web dời gốc từ khung 8."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(8, "em", hong=(0, 0.05, -0.115), than=(32, 0, 0), dau=(-22, 0, 0), tayL=(0.27, 0.13, 0.60), tayR=(-0.27, 0.13, 0.60))
    d.k(13, "ra", hong=(0, -0.05, 0.10), than=(42, 0, 0), dau=(-34, 0, 0), tayL=(0.24, -0.22, 0.96), tayR=(-0.24, -0.22, 0.96), chanL=(0.13, 0.20, 0.26), chanR=(-0.13, 0.26, 0.20), mui_chanL=(60, 0, 10), mui_chanR=(60, 0, -10), goiL=(0.5, -1, 0), goiR=(-0.5, -1, 0))
    d.k(20, "em", hong=(0, -0.08, 0.13), than=(52, 0, 0), chanL=(0.15, 0.27, 0.40), chanR=(-0.15, 0.30, 0.34))
    d.cong_them(lambda t, p: (cong(p, "chanL", 0, 0, 0.05 * math.sin(t * 1.3) * float(muot(13, 16, t))), cong(p, "chanR", 0, 0, -0.05 * math.sin(t * 1.3) * float(muot(13, 16, t)))))
    return d, 28, False


CLIP_CHUNG = {
    "dung_tho": c_dung_tho, "ngoi_xuong": c_ngoi_xuong, "ngoi_tho": c_ngoi_tho, "di_bo": c_di_bo, "tau_hoa": c_tau_hoa, "ra_chieu": c_ra_chieu, "giat_minh": c_giat_minh,
    "cuoi": c_cuoi, "mo_hoi": c_mo_hoi, "rut_sung": c_rut_sung, "trung_dan": c_trung_dan,
    "dau_kiem_thang": lambda ma="chung": c_dau_kiem(ma, True), "dau_kiem_thua": lambda ma="chung": c_dau_kiem(ma, False), "nhao_vao": c_nhao_vao,
    "khinh_cong": c_khinh_cong, "khinh_cong_nu": c_khinh_cong_nu,
}


def lay_mau(clip):
    """Clip -> danh sách (L, lệch) theo khung, đã có dư âm. Clip lặp được chạy mồi để đầu đuôi khớp nhau."""
    d, n, lap = clip
    lx = DuAm()
    ra = []
    bat_dau = -(2 * n if n > 40 else 6 * n) if lap else -12
    for f in range(bat_dau, n + 1):
        t = (f % n) if lap else max(0, f)
        p = d.lay(t)
        R, P, L, lech = lx.ap(giai(p), (0, 0, 0), 0.0, 1 / FPS)
        for b, Q in d.day_lac(t).items() if hasattr(d, "day_lac") else ():  # đồ treo dưới dây tựa vào người, không xuyên qua (ne_do.py)
            L["lac_" + b], R["lac_" + b] = R["vat_" + b].T @ Q @ R["vat_" + b] @ L["lac_" + b], Q @ R["lac_" + b]
        if f >= 0:
            ra.append((L, lech, R, P))
    return ra
