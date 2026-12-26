"""Clip xô xát cho bốn kiểu chết: hội đồng, bắn súng, đấu kiếm. Thuần numpy, 24 hình/giây, gốc đứng yên.

Dáng nào cũng viết như đang ĐỨNG THẲNG, rồi ba kênh phụ lo phần cả thân:
  lat     quay cả người quanh tâm thân (độ): x = -90 nằm ngửa, +90 nằm sấp; quay cả chân lẫn đồ cầm tay
  tam     tâm thân dời khỏi chỗ đứng (x, y) bấy nhiêu mét
  cao     điểm thấp nhất của người cách mặt đất bao nhiêu (0 = đang chạm đất)
  dua     1 = độ cao thân do lưới quyết định như trên; 0 = giữ nguyên độ cao của dáng (đang ngồi ghế)
  neoL/R  (x, y, z, w) ghim cổ chân vào một chỗ trong sân, w là mức ghim 0..1
Độ cao thân được TÍNH từ lưới thật của từng phái, nên người đeo mai, đeo thùng nằm đè lên đồ chứ không lún hay lơ lửng.
"""
import functools
import math

import numpy as np

import dong_tac as dt
from dong_tac import LUI_GHE, cong, dung_nghi, ngoi_nghi, tho
from khoi import don_vi, muot, quay, quay_giua
from xuong import DAU, DUNG, XUONG, giai

TAM = np.array([0, 0, 0.60])  # tâm thân khi đứng
MEM = {"vay", "dai", "rau", "rau2", "tay_ao_L", "tay_ao_R", "lac_L", "lac_R", "vat_L", "vat_R"}  # vải và đồ cầm tay: không dùng để đỡ người


@functools.cache
def diem(ma):
    """{xương: đỉnh} của thân và đồ đeo, để biết người chạm đất ở đâu."""
    from nhan_vat import dung_nhan_vat

    k = dung_nhan_vat("tra_da" if ma == "chung" else ma)["than"]
    ra = {}
    for v, w in zip(k.V, k.W):
        b = max(w, key=w.get)
        if b not in MEM:
            ra.setdefault(b, []).append(v)
    return {b: np.array(v, float) for b, v in ra.items()}


@functools.cache
def diem_bien(ma):
    """Như `diem` nhưng chỉ giữ các đỉnh xa nhất theo 600 hướng: đủ để tìm điểm thấp nhất, nhanh gấp nhiều lần."""
    i = np.arange(600) + 0.5
    z, a = 1 - 2 * i / 600, i * math.pi * (1 + 5**0.5)
    h = np.c_[np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z]
    return {b: v[np.unique((v @ h.T).argmax(0))] for b, v in diem(ma).items()}


@functools.cache
def diem_do(ma):
    """{'L'/'R': (xương, đỉnh)} của đồ cầm tay."""
    from nhan_vat import dung_nhan_vat

    if ma == "chung":
        return {}
    return {x[-1]: (max(k.W[0], key=k.W[0].get), np.array(k.V, float)) for x, k in dung_nhan_vat(ma).items() if x.startswith("do_")}


def ma_tran(L, lech):
    """Quay-co giãn và vị trí của từng xương trong không gian nhân vật, đúng như Blender và web tính."""
    A, P = {}, {}
    for b, (cha, *_) in XUONG.items():
        if cha:
            P[b] = P[cha] + A[cha] @ (DAU[b] - DAU[cha] + lech[b])
            A[b] = A[cha] @ L[b]
        else:
            P[b], A[b] = DAU[b] + lech[b], L[b]
    return A, P


def thap_nhat(ma, L, lech):
    A, P = ma_tran(L, lech)
    return min(float((P[b] + (v - DAU[b]) @ A[b].T)[:, 2].min()) for b, v in diem_bien(ma).items())


def thap_do(ma, L, lech):
    """{tay: độ cao điểm thấp nhất của đồ cầm ở tay đó}."""
    A, P = ma_tran(L, lech)
    return {t: float((P[b] + (v - DAU[b]) @ A[b].T)[:, 2].min()) for t, (b, v) in diem_do(ma).items()}


def ne_dau(ma, L, lech):
    """{tay: véc tơ đẩy tay ra để đồ cầm không chọc vào đầu} (đầu coi là quả cầu 0,235 m)."""
    A, P = ma_tran(L, lech)
    tam, ra = P["dau"] + A["dau"] @ np.array([0, 0, 0.23]), {}
    for t, (b, v) in diem_do(ma).items():
        d = P[b] + (v - DAU[b]) @ A[b].T - tam
        r = np.linalg.norm(d, axis=1)
        i = int(r.argmin())
        if r[i] < 0.245:
            ra[t] = d[i] / max(r[i], 1e-6) * (0.245 - r[i])
    return ra


def goc_euler(R):
    return tuple(math.degrees(x) for x in (math.atan2(R[2, 1], R[2, 2]), math.asin(max(-1.0, min(1.0, -R[2, 0]))), math.atan2(R[1, 0], R[0, 0])))


class DienXa(dt.Dien):
    """Bảng khoá có thêm lat, tam, cao."""

    THEM = {"lat": (0, 0, 0), "tam": (0, 0), "cao": (0,), "dua": (1,), "neoL": (0, 0, 0, 0), "neoR": (0, 0, 0, 0)}

    def __init__(self, goc, ma, n, lap=False, an_do_R=False, tam=TAM):
        super().__init__({**goc, **self.THEM})
        self.ma, self.n, self.lap, self.nang, self.nhac_do = ma, n, lap, None, True
        self.vach_ao = 0.0  # áo dài chấm gót: khi khuỵu gối thì cả người nhích lên cho gấu áo khỏi lún, bàn tay cầm kiếm vẫn ở chỗ cũ
        self.truc = np.array(tam, float)  # điểm mà `lat` quay quanh
        self.an_do_R = an_do_R  # tay phải đang cầm súng, kiếm chứ không cầm đồ của phái

    def k(self, t, da="em", **gt):
        la = set(gt) - set(DUNG) - set(self.THEM)
        if la:
            raise KeyError(la)
        for a, v in gt.items():
            v = v if isinstance(v, (tuple, list)) else (v,)
            ds = self.kenh.setdefault(a, [(0.0, tuple(self.goc[a]), "em")])
            if t < ds[-1][0]:
                raise ValueError(f"khoá lùi thời gian: {a} ở {t}")
            ds.append((float(t), tuple(map(float, v)), da))
        return self

    def _xoay(self, t):
        p = super().lay(t)
        R = quay(*p["lat"])
        off = self.truc + [*p["tam"], 0] - R @ self.truc
        p["xoay_goc"], p["nhac_goc"] = p["lat"], tuple(off)
        for b in "LR":
            p["chan" + b] = tuple(off + R @ np.array(p["chan" + b]))
            p["goi" + b] = tuple(R @ np.array(p["goi" + b]))
            p["mui_chan" + b] = goc_euler(R @ quay(*p["mui_chan" + b]))
            p["vat" + b] = goc_euler(R @ quay(*p["vat" + b]))
        return p

    def lay(self, t):
        if self.nang is None:
            self.nang = []
            for f in range(self.n + 1):
                _, _, L, lech = giai(self._xoay(f))
                self.nang.append(-thap_nhat(self.ma, L, lech))
            nghi = self.nang[0]  # đế giày và nét viền ăn xuống đất chừng này ngay cả khi đứng yên
            nghi = min(nghi, 0.012)
            self.nang = [x - nghi for x in self.nang]
            for _ in range(4):  # đồ đeo sau lưng còn đung đưa theo lò xo: đo lại trên bản đã có dư âm rồi bù
                that = [thap_nhat(self.ma, m[0], m[1]) for m in dt.lay_mau((self, self.n, self.lap))]
                self.nang = [x - 0.8 * (z + nghi - q["cao"][0]) * q["dua"][0] for x, z, q in zip(self.nang, that, map(self._xoay, range(self.n + 1)))]
        p = self._xoay(t)
        z = float(np.interp(t, range(self.n + 1), self.nang))
        dua = p["dua"][0]
        z = z * dua + max(0.0, z) * (1 - dua) * self.vach_ao + p["cao"][0]
        cong(p, "nhac_goc", 0, 0, z)
        for b in "LR":
            cong(p, "chan" + b, 0, 0, z)
            if self.vach_ao and self.an_do_R and dua == 0:
                R, _, L, lech = giai(p)
                cong(p, "tay" + b, *(R["than"].T @ np.array([0, 0, -z])))
            *cho, w = p["neo" + b]
            p["chan" + b] = tuple(x + (y - x) * w for x, y in zip(p["chan" + b], cho))
        if self.nhac_do and diem_do(self.ma):  # đồ cầm tay sắp chọc xuống đất thì tay tự nhấc lên
            for _ in range(3):
                R, _, L, lech = giai(p)
                for t, v in ne_dau(self.ma, L, lech).items():
                    if t == "L" or not self.an_do_R:
                        cong(p, "tay" + t, *(R["than"].T @ v))
            R, _, L, lech = giai(p)
            for t, thap in thap_do(self.ma, L, lech).items():
                if thap < 0.004:
                    cong(p, "tay" + t, *(R["than"].T @ np.array([0, 0, 0.004 - thap])))
        return p


def vong(t0, t1, dinh):
    """Độ cao của một cú bay từ t0 tới t1, đỉnh `dinh` mét: rơi tự do."""
    return lambda t: dinh * 4 * max(0.0, (t - t0) / (t1 - t0) * (1 - (t - t0) / (t1 - t0))) if t0 < t < t1 else 0.0


def nham_cao(d, *cung):
    d.cong_them(lambda t, p: p.__setitem__("cao", (p["cao"][0] + sum(c(t) for c in cung),)))


THU = dt.tu_the(hong=(0, 0.0, -0.045), than=(9, 0, -14), dau=(-5, 0, 12), tayL=(0.165, -0.275, 0.735), tayR=(-0.175, -0.215, 0.650), khuyuL=(1, 0.2, -0.8), khuyuR=(-1, 0.2, -0.8),
                chanL=(0.115, -0.095, 0.06), chanR=(-0.125, 0.085, 0.06), mui_chanL=(0, 0, 14), mui_chanR=(0, 0, -34))
NAM = dict(than=(-2, 0, 0), dau=(6, 0, 0), tayL=(0.40, -0.03, 0.86), tayR=(-0.42, -0.03, 0.70), chanL=(0.150, -0.01, 0.075), chanR=(-0.165, -0.01, 0.075), mui_chanL=(-8, 0, 34), mui_chanR=(-8, 0, -38),
           hong=(0, 0, 0), xoay_hong=(0, 0, 0))


def cam_do(d, ma, *khoa):
    """Gậy Rùa Núi: khi lăn lộn thì nằm ngang theo trục lăn cho khỏi chọc xuống đất. khoa: (khung, có ngang không)."""
    if ma == "rua":
        for t, ngang in khoa:
            d.k(t, "em", vatR=(0, -84, 0) if ngang else (0, 0, 0))


def nghieng_gay(d, ma, tat=None):
    """Gậy Rùa Núi chúi ra trước và ra ngoài cho khỏi chọc qua mặt; `tat` = (khung bắt đầu, khung hết) trả về thẳng."""
    if ma == "rua":
        d.cong_them(lambda t, p: cong(p, "vatR", *(np.array([34.0, -16.0, 0]) * (1 - float(muot(*tat, t)) if tat else 1))))


# ---------- đợt A: hội đồng ----------

def c_phi_cuoc(ma="chung"):
    """Từ ghế chùng xuống, bật lên 0,25, đạp ngang chân phải, chạm mục tiêu 0,55, đáp 0,95, về thế thủ 1,4."""
    d = DienXa(ngoi_nghi(ma), ma, 34)
    d.k(4, "ra", hong=(0, 0.075, -0.150), than=(30, 0, -10), dau=(-18, 0, 6), tayL=(0.28, 0.08, 0.50), tayR=(-0.28, 0.08, 0.50), chanL=(0.115, -0.01, 0.06), chanR=(-0.115, -0.01, 0.06))
    d.k(6.5, "vao", hong=(0, -0.03, 0.045), than=(6, 0, 0), chanL=(0.10, 0.0, 0.085), chanR=(-0.10, 0.0, 0.085), mui_chanL=(38, 0, 6), mui_chanR=(38, 0, -6)).k(6.5, xoay_hong=(0, 0, 0))
    # co chân phải lên trong lúc xoay hông, rồi bật thẳng
    d.k(10, "em", hong=(0, -0.20, 0.02), xoay_hong=(0, 30, 66), than=(6, 8, 6), dau=(0, -26, -52), chanR=(-0.03, -0.35, 0.43), mui_chanR=(-80, 40, 0), goiR=(0.8, -0.6, 0.4), chanL=(0.03, -0.07, 0.17), mui_chanL=(44, 0, 74), goiL=(1, -0.5, 0.1))
    d.k(9, tayR=(-0.22, -0.20, 0.70), tayL=(0.24, -0.16, 0.66))
    d.k(13, "vao", hong=(0, -0.30, 0.02), xoay_hong=(0, 46, 82), than=(4, 14, 8), dau=(0, -42, -60), chanR=(-0.015, -0.645, 0.455), mui_chanR=(-88, 58, 0), chanL=(0.045, -0.115, 0.195)).k(13, tayR=(-0.395, 0.02, 0.60), tayL=(0.360, -0.02, 0.930))
    d.k(17, hong=(0, -0.29, 0.02), xoay_hong=(0, 45, 80), than=(4, 13, 8), dau=(0, -42, -60), chanR=(-0.015, -0.632, 0.450), mui_chanR=(-86, 56, 0), chanL=(0.045, -0.110, 0.190), tayR=(-0.390, 0.03, 0.61), tayL=(0.350, 0.0, 0.950))
    # dội ngược, thu người về, đáp xuống tấn
    d.k(22, "em", hong=(0, -0.05, 0.02), xoay_hong=(0, 6, 10), than=(8, 0, -8), dau=(-6, 0, 0), chanR=(-0.135, 0.08, 0.085), mui_chanR=(18, 0, -30), chanL=(0.125, -0.10, 0.085), mui_chanL=(14, 0, 14), goiR=(-0.7, -1, 0), goiL=(0.7, -1, 0))
    d.k(23, chanL=(0.125, -0.10, 0.06), chanR=(-0.135, 0.085, 0.06), mui_chanL=(0, 0, 16), mui_chanR=(0, 0, -34)).k(23, tayR=(-0.32, -0.04, 0.80), tayL=(0.32, -0.08, 0.84))
    d.k(25, "ra", hong=(0, 0.01, -0.140), xoay_hong=(0, 0, 0), than=(26, 0, -14), dau=(-14, 0, 8)).k(27, tayL=(0.21, -0.27, 0.62), tayR=(-0.23, -0.20, 0.56))
    d.k(34, "em", **{a: THU[a] for a in ("hong", "than", "dau", "tayL", "tayR", "chanL", "chanR", "mui_chanL", "mui_chanR", "khuyuL", "khuyuR")})
    nham_cao(d, vong(6.5, 23, 0.36))
    d.k(7, gio=(0, 0, 0)).k(11, gio=(0, 1.1, -0.1)).k(16, gio=(0, 0.8, 0)).k(21, gio=(0, 0, 0.7)).k(23.5, gio=(0, 0, 0))
    return d, 34, False


def c_bi_da(ma="chung"):
    """Trúng cước khi đang ngồi: gập đôi, văng ngửa ra sau, lưng chạm đất 0,7, lộn ngược một vòng tới 1,1, bò dậy lảo đảo 1,7."""
    d = DienXa(ngoi_nghi(ma), ma, 41)
    d.k(3, "ra", hong=(0, 0.16, -0.02), than=(50, 0, 0), dau=(26, 0, 0), tayL=(0.17, -0.215, 0.920), tayR=(-0.17, -0.215, 0.920), khuyuL=(1, 0, 0), khuyuR=(-1, 0, 0), chanL=(0.105, -0.115, 0.36), chanR=(-0.105, -0.105, 0.33), mui_chanL=(-55, 0, 10), mui_chanR=(-50, 0, -10), goiL=(0.2, -0.4, 1), goiR=(-0.2, -0.4, 1))
    d.k(3, lat=(-8, 0, 0)).k(10, "em", lat=(-52, 6, 0)).k(17, "vao", lat=(-96, 0, 0))
    d.k(10, than=(26, 0, 0), dau=(14, 0, 0), hong=(0, 0.06, 0), tayL=(0.30, -0.14, 0.93), tayR=(-0.30, -0.14, 0.93), chanL=(0.13, -0.22, 0.27), chanR=(-0.13, -0.25, 0.32))
    d.k(17, "em", than=(8, 0, 0), dau=(20, 0, 0), hong=(0, 0, 0), tayL=(0.36, 0.02, 0.92), tayR=(-0.36, 0.02, 0.92), chanL=(0.12, -0.235, 0.26), chanR=(-0.12, -0.20, 0.21))
    # lộn ngược qua vai, người cuộn tròn
    d.k(21, "em", than=(46, 0, 0), dau=(30, 0, 0), chanL=(0.10, -0.215, 0.33), chanR=(-0.10, -0.205, 0.30), tayL=(0.20, -0.25, 0.60), tayR=(-0.20, -0.25, 0.60), goiL=(0.5, -1, 0.3), goiR=(-0.5, -1, 0.3))
    d.k(26, "thang", lat=(-292, 0, 0)).k(33, "em", lat=(-338, 0, 0)).k(38, "em", lat=(-360, 0, 0))
    d.k(26, than=(30, 0, 0), dau=(-8, 0, 0), chanL=(0.12, -0.12, 0.17), chanR=(-0.12, -0.04, 0.12), mui_chanL=(30, 0, 14), mui_chanR=(40, 0, -14), tayL=(0.22, -0.26, 0.80), tayR=(-0.22, -0.26, 0.76))
    # chống tay bò dậy: co chân trái trước, chân phải sau
    d.k(30, "em", tayL=(0.24, -0.24, 0.86), tayR=(-0.21, -0.28, 0.72), than=(34, 0, 10), dau=(-20, 0, 12), hong=(0, 0.02, -0.06), chanL=(0.13, -0.15, 0.14)).k(32, chanR=(-0.13, 0.02, 0.10))
    d.k(35, "em", than=(40, 0, -8), dau=(-16, 0, -16), hong=(0, 0.05, -0.11), tayL=(0.21, -0.20, 0.52), tayR=(-0.20, -0.24, 0.50), chanL=(0.13, -0.06, 0.06), mui_chanL=(0, 0, 18)).k(36.5, chanR=(-0.13, 0.04, 0.06), mui_chanR=(0, 0, -20))
    d.k(41, "em", than=(6, -9, 0), dau=(6, 12, 10), hong=(-0.030, 0, -0.045), tayL=(0.32, -0.12, 0.66), tayR=(-0.30, -0.15, 0.55), khuyuL=DUNG["khuyuL"], khuyuR=DUNG["khuyuR"])
    nham_cao(d, vong(1, 17, 0.42), vong(17.5, 21, 0.035))
    cam_do(d, ma, (3, True), (35, True), (41, False))
    return d, 41, False


def an_don_tai(t, p, manh=1.0):
    """Phản lực của bốn cú: 0 má trái, 6 bụng, 12 má phải, 18 sau gáy. Mỗi cú giật trong một khung rồi tắt dần có dội lại."""

    def r(h):
        h = h % 24
        s = 0.0
        for q in (h, h + 24):
            s += (q / 1.5 if q < 1.5 else math.exp(-(q - 1.5) / 3.2) * math.cos((q - 1.5) * 0.55))
        return s * manh

    a, b, c, g = r(t), r(t - 6), r(t - 12), r(t - 18)
    cong(p, "dau", -6 * a + 20 * b - 6 * c + 34 * g, -20 * a + 20 * c, -44 * a + 46 * c + 10 * g)
    cong(p, "than", -4 * a + 40 * b - 4 * c + 20 * g, -13 * a + 13 * c, -20 * a + 20 * c)
    cong(p, "hong", -0.050 * a + 0.050 * c, 0.055 * b - 0.050 * g, -0.055 * b - 0.02 * g)
    cong(p, "co_than", 0.05 * b, 0.02 * b, -0.10 * b)


def c_an_don(ma="chung"):
    """Đứng ăn đòn, lặp: tay khua đỡ mà lần nào cũng trật, chân lạng quạng."""
    d = DienXa(dt.tu_the(hong=(0, 0, -0.045), than=(4, 0, 0), chanL=(0.130, -0.02, 0.06), chanR=(-0.130, 0.02, 0.06), khuyuL=(1, 0.2, -0.5), khuyuR=(-1, 0.2, -0.5)), ma, 24, True)

    def h(t, p):
        w = 2 * math.pi * t / 24
        p["tayL"] = (0.285 + 0.055 * math.cos(2 * w), -0.165 + 0.085 * math.sin(2 * w), 0.790 + 0.150 * math.sin(2 * w + 0.9))
        p["tayR"] = (-0.285 + 0.055 * math.cos(2 * w + 2.4), -0.165 + 0.085 * math.sin(2 * w + 2.6), 0.770 + 0.150 * math.sin(2 * w + 3.7))
        an_don_tai(t, p)
        for b, pha in (("L", 1.0), ("R", 13.0), ("L", 7.0), ("R", 19.0)):  # lảo đảo: nhấc chân đối bên cú đánh
            u = ((t - pha) % 24) / 5
            if u < 1:
                cong(p, "chan" + b, 0, 0, 0.055 * math.sin(math.pi * u))
                cong(p, "mui_chan" + b, 16 * math.sin(math.pi * u), 0, 0)

    nghieng_gay(d, ma)
    return d.cong_them(h), 24, True


def c_dam(ma="chung"):
    """Đánh hội đồng, lặp: đấm phải 0,125, đấm trái 0,375, đá 0,625, gõ đầu 0,875."""
    da = dict(than=(4, 0, -30), hong=(0, 0.015, -0.040), dau=(-4, 0, 24), tayR=(-0.285, 0.045, 0.665), tayL=(0.140, -0.270, 0.740), khuyuL=(1, 0.2, -0.8), khuyuR=(-1, 0.6, -0.3))
    d = DienXa({**THU, **da}, ma, 24, True)
    d.k(3, "vao", than=(15, 0, 34), hong=(0, -0.055, -0.060), dau=(-8, 0, -26), tayR=(-0.055, -0.318, 0.770), tayL=(0.265, -0.02, 0.660)).k(4, than=(15, 0, 34), tayR=(-0.055, -0.318, 0.770))
    d.k(6.6, than=(6, 0, 38), hong=(0, 0.0, -0.040), tayL=(0.290, 0.050, 0.700), tayR=(-0.170, -0.240, 0.700))
    d.k(9, "vao", than=(15, 0, -34), hong=(0, -0.055, -0.060), dau=(-8, 0, 28), tayL=(0.050, -0.318, 0.740), tayR=(-0.265, -0.02, 0.660)).k(10, than=(15, 0, -34), tayL=(0.050, -0.318, 0.740), hong=(0, -0.055, -0.060))
    # đá thẳng chân phải
    d.k(10, chanR=THU["chanR"], mui_chanR=THU["mui_chanR"]).k(12.6, "em", chanR=(-0.090, -0.100, 0.270), mui_chanR=(10, 0, -4), goiR=(-0.2, -1, 0.4), than=(4, 0, -8), hong=(0.025, 0.0, -0.020), tayL=(0.300, -0.10, 0.780), tayR=(-0.300, -0.10, 0.780))
    d.k(15, "vao", chanR=(-0.055, -0.325, 0.385), mui_chanR=(-72, 0, 0), than=(-20, 0, 10), dau=(12, 0, -8), hong=(0.025, -0.055, -0.010)).k(16, chanR=(-0.055, -0.320, 0.380), than=(-20, 0, 10), hong=(0.025, -0.050, -0.010))
    d.k(19.5, "em", chanR=(-0.125, 0.065, 0.06), mui_chanR=THU["mui_chanR"], goiR=THU["goiR"])
    # gõ đầu từ trên xuống
    d.k(18.6, "em", tayR=(-0.265, -0.055, 1.010), khuyuR=(-1, 0.1, 0.2), tayL=(0.170, -0.255, 0.700), than=(-10, 0, -16), dau=(4, 0, 12), hong=(0, 0.02, -0.005))
    d.k(21, "vao", tayR=(-0.105, -0.300, 0.890), than=(27, 0, 16), dau=(-14, 0, -12), hong=(0, -0.045, -0.075)).k(22, tayR=(-0.105, -0.300, 0.880), than=(27, 0, 16))
    d.k(24, "em", chanR=THU["chanR"], **da)
    nghieng_gay(d, ma)
    return d, 24, True


def c_bi_ha(ma="chung"):
    """Cú chót móc từ dưới lên: hất bổng, lưng chạm đất 0,75, nảy một cái, nằm hẳn từ 0,95."""
    d = DienXa(dt.tu_the(hong=(0, 0, -0.045), than=(10, 0, 0), dau=(10, 0, 0), tayL=(0.285, -0.18, 0.780), tayR=(-0.285, -0.18, 0.760), chanL=(0.130, -0.02, 0.06), chanR=(-0.130, 0.02, 0.06)), ma, 38)
    d.k(2, "ra", dau=(-40, 0, 14), than=(-18, 0, 10), hong=(0, -0.02, 0.03), chanL=(0.12, -0.02, 0.085), chanR=(-0.12, 0.02, 0.085), mui_chanL=(40, 0, 8), mui_chanR=(40, 0, -8))
    d.k(3, tayL=(0.27, 0.05, 0.50), tayR=(-0.27, 0.05, 0.50)).k(9, "em", tayL=(0.33, -0.12, 0.88), tayR=(-0.33, -0.12, 0.88))
    d.k(2, lat=(-4, 0, 0), tam=(0, 0)).k(10, "em", lat=(-50, 4, 0)).k(18, "vao", lat=(-94, 0, 0)).k(18, "ra", tam=(0, 0.30))
    d.k(10, "em", dau=(-12, 0, 6), than=(4, 0, 0), hong=(0, 0.02, 0), chanL=(0.12, -0.17, 0.21), chanR=(-0.13, -0.20, 0.27), mui_chanL=(-10, 0, 16), mui_chanR=(-10, 0, -16))
    d.k(18, "em", dau=(-14, 0, 0), than=(-6, 0, 0), chanL=(0.14, -0.20, 0.20), chanR=(-0.14, -0.235, 0.27), tayL=(0.35, -0.20, 0.80), tayR=(-0.35, -0.20, 0.80))
    d.k(20.5, "ra", lat=(-86, 0, 0), dau=(14, 0, 0), than=(8, 0, 0)).k(23, "vao", lat=(-91, 0, 0), dau=(-4, 0, 8)).k(25, "ra", lat=(-90, 0, 0))
    d.k(23, "vao", tayL=(0.40, -0.03, 0.86), tayR=(-0.42, -0.03, 0.70)).k(24.5, "ra", tayL=(0.40, -0.09, 0.86), tayR=(-0.42, -0.08, 0.70)).k(26.5, "vao", tayL=(0.40, -0.03, 0.86), tayR=(-0.42, -0.03, 0.70))
    d.k(20, chanL=(0.14, -0.20, 0.20), chanR=(-0.14, -0.235, 0.27)).k(25, "vao", chanL=NAM["chanL"], mui_chanL=NAM["mui_chanL"], than=NAM["than"]).k(27, "vao", chanR=NAM["chanR"], mui_chanR=NAM["mui_chanR"]).k(29, "nay", dau=(5, 0, 14))
    d.k(30, chanR=NAM["chanR"]).k(32, "ra", chanR=(-0.165, -0.085, 0.085)).k(35, "vao", chanR=NAM["chanR"])  # chân giật một cái cuối
    d.k(17, de=(0,)).k(24, de=(1,))
    nham_cao(d, vong(1.5, 18, 0.46), vong(18, 23, 0.085))
    cam_do(d, ma, (6, True))
    return d, 38, False


def c_phui_tay(ma="chung"):
    """Phủi tay hai cái, gật đầu hài lòng, về đứng."""
    dg = dung_nghi(ma)
    d = DienXa(THU, ma, 43)
    d.k(7, "em", tayL=(0.055, -0.285, 0.665), tayR=(-0.050, -0.292, 0.560), than=(4, 0, 0), dau=(12, 0, 0), hong=(0, 0, -0.018), khuyuL=(1, 0, -0.5), khuyuR=(-1, 0, -0.5))
    for t, s in ((10, 1), (16, -1)):  # hai tay quệt qua nhau
        d.k(t, "vao", tayL=(0.030, -0.292, 0.610 - 0.075 * s), tayR=(-0.030, -0.292, 0.610 + 0.075 * s), than=(6, 0, 9 * s)).k(t + 3, "ra", tayL=(0.120, -0.270, 0.610 - 0.115 * s), tayR=(-0.120, -0.270, 0.610 + 0.115 * s))
    d.k(5, chanL=THU["chanL"], chanR=THU["chanR"]).k(9, chanR=(-0.115, 0.04, 0.10)).k(12, "vao", chanR=dg["chanR"], mui_chanR=dg["mui_chanR"]).k(16, chanL=THU["chanL"]).k(19, chanL=(0.105, -0.05, 0.10)).k(22, "vao", chanL=dg["chanL"], mui_chanL=dg["mui_chanL"])
    d.k(24, "em", tayL=(0.250, -0.050, 0.500), tayR=(-0.250, -0.050, 0.500), khuyuL=(1, 0.8, 0.1), khuyuR=(-1, 0.8, 0.1), than=(-7, 0, 0), hong=(0, -0.01, 0.0))
    d.k(18, dau=(12, 0, 0)).k(24, "em", dau=(-8, 0, 0)).k(28, "vao", dau=(17, 0, 0)).k(32, "ra", dau=(-5, 0, 0)).k(35, "vao", dau=(9, 0, 0)).k(38, "ra", dau=(-2, 0, 0))
    d.k(33, tayL=(0.250, -0.050, 0.500), tayR=(-0.250, -0.050, 0.500), than=(-7, 0, 0))
    d.k(43, "em", **{a: dg[a] for a in ("hong", "than", "dau", "tayL", "tayR", "khuyuL", "khuyuR")})
    nghieng_gay(d, ma, (28, 41))
    return d, 43, False


# ---------- đợt B: súng ----------

def c_ban_tai_ban(ma="chung"):
    """Ngồi nguyên tại bàn: thò tay xuống dưới bàn, rút súng, ngắm, BẮN ở khung 24, thổi khói, quay súng một vòng rồi cất. Mặt tỉnh bơ."""
    g = ngoi_nghi(ma)
    d = DienXa(g, ma, 72, an_do_R=True)
    T, D, r = g["than"], g["dau"], 0.055 * (ma == "lang")  # r: tránh chòm râu
    d.k(5, "em", tayR=(-0.185, -0.205, 0.400), khuyuR=(-1, 0.8, 0.2), vatR=(38, 0, 0), than=(T[0] + 10, 7, -14), dau=(D[0] - 9, -6, 13)).k(7.5, tayR=(-0.195, -0.150, 0.385), vatR=(30, 0, 0), than=(T[0] + 11, 8, -17), dau=(D[0] - 10, -7, 16))
    # kéo lên sát ngực rồi đẩy thẳng ra
    d.k(11, "vao", tayR=(-0.190 - r, -0.165 - r, 0.660), vatR=(-24, 0, 0), khuyuR=(-1, 0.6, -0.4), than=(T[0] - 3, 0, -8), dau=(D[0], 0, 6)).k(14, "ra", tayR=(-0.110, -0.300, 0.745), vatR=(0, 0, 0), than=(T[0] - 2, 0, 12), dau=(D[0] + 3, 5, -10))
    d.k(19, "em", tayR=(-0.108, -0.296, 0.752), than=(T[0], 0, 14), dau=(D[0] + 6, 11, -13)).k(24, "em", tayR=(-0.110, -0.303, 0.745), vatR=(0, 0, 0), than=(T[0] + 2, 0, 13), dau=(D[0] + 6, 12, -13), hong=g["hong"])
    d.k(26, "ra", tayR=(-0.165 - r, -0.185 - r, 0.905 - 0.5 * r), vatR=(-42, 0, 0), than=(T[0] - 13, 0, 19), dau=(D[0] - 3, 4, -15), hong=(0, g["hong"][1] + 0.012, g["hong"][2])).k(33, "em", tayR=(-0.125, -0.288, 0.755), vatR=(4, 0, 0), than=(T[0] + 1, 0, 11), dau=(D[0], 2, -10), hong=g["hong"])
    # đưa nòng lên miệng thổi khói 1,8-2,2 giây
    d.k(36, vatR=(0, 0, 0), tayR=(-0.125, -0.290, 0.752)).k(42.5, "em", tayR=(-0.075, -0.290, 0.700), vatR=(-66, 0, -6), than=(T[0] - 4, 0, 5), dau=(D[0] - 5, 0, -4), nhac_dau=(0, 0, 0)).k(45, "ra", dau=(D[0] + 9, 0, -3), nhac_dau=(0, -0.012, 0), than=(T[0] + 3, 0, 5)).k(52, "em", dau=(D[0] + 6, 0, -3), nhac_dau=(0, -0.012, 0), tayR=(-0.080, -0.296, 0.694), vatR=(-60, 0, -6), than=(T[0] + 1, 0, 4))
    # quay súng một vòng quanh ngón tay, giắt lại dưới bàn
    d.k(55, "em", nhac_dau=(0, 0, 0), dau=(D[0] - 2, 0, 3), tayR=(-0.215, -0.255, 0.640), vatR=(-35, 0, 0)).k(62, "em", vatR=(-360, 0, 0), tayR=(-0.225, -0.250, 0.630), dau=(D[0] + 2, 0, 4), than=(T[0] + 1, 0, -2)).k(66, "em", tayR=(-0.215, -0.190, 0.440), vatR=(-322, 0, 0), than=(T[0] + 7, 5, -9), dau=(D[0] - 5, -4, 9), khuyuR=(-1, 0.6, 0))
    d.k(72, "em", tayR=g["tayR"], khuyuR=g["khuyuR"], vatR=tuple(x - (360 if i == 0 else 0) for i, x in enumerate(g["vatR"])), than=T, dau=D)
    tL = g["tayL"]
    d.k(24, tayL=tL).k(26, "ra", tayL=(tL[0] + 0.02, tL[1] + 0.01, tL[2] + 0.035)).k(32, "em", tayL=tL)
    d.cong_them(tho(36, 1.3))
    d.k(24, gio=(0, 0, 0)).k(25, gio=(0, 0.8, 0.1)).k(29, gio=(0, 0, 0))
    return d, 72, False


def c_trung_dan_ngoi(ma="chung"):
    """Đang ngồi thì trúng đạn ở khung 0: giật, nhìn ngực, nhìn người bắn, chao đảo, quơ tay, ngã ngửa khỏi ghế (lưng chạm đất 1,9), chân chổng lên rồi rơi gác lên ghế 2,3."""
    g = ngoi_nghi(ma)
    y0, z0 = g["hong"][1], 0.36 + g["hong"][2]
    d = DienXa(g, ma, 82, tam=(0, y0, z0 + 0.02))
    T, D = g["than"], g["dau"]
    d.k(0.5, dua=(0,)).k(32, dua=(0,)).k(46, "vao", dua=(1,))
    d.k(2, "ra", than=(T[0] - 31, 0, 9), dau=(D[0] + 30, 0, -8), tayL=(0.300, -0.16, 0.86), tayR=(-0.300, -0.14, 0.84), khuyuL=(1, 0.3, -0.5), khuyuR=(-1, 0.3, -0.5))
    d.k(7, "em", than=(T[0] + 7, 0, -4), dau=(D[0] + 4, 0, 4)).k(8.5, tayL=(0.290, -0.19, 0.70), tayR=(-0.17, -0.245, 0.70))
    d.k(12, "em", dau=(27, 0, -4), than=(15, 0, 0)).k(13, "em", tayR=(-0.055, -0.225, 0.655), tayL=(0.300, -0.18, 0.62)).k(17.5, dau=(24, 0, -6), than=(12, 0, 2))
    d.k(22, "em", dau=(-7, 0, 5), than=(3, 0, 4)).k(26, "em", dau=(-9, 6, 4), than=(-4, 0, 5), tayR=(-0.070, -0.235, 0.650), tayL=(0.310, -0.17, 0.66))
    d.k(31, "em", than=(-15, 0, 0), dau=(20, 0, 0)).k(38, "em", than=(-4, 0, 0), dau=(12, 0, 0)).k(46, than=(-2, 0, 0), dau=(16, 0, 0))
    # ngã: hông trượt qua mép sau ghế, chân đá vọt lên
    d.k(30, lat=(0, 0, 0), tam=(0, 0)).k(35, "vao", lat=(-14, 0, 0), tam=(0, 0.05)).k(46, "vao", lat=(-94, 0, 0)).k(46, "thang", tam=(0, 0.265))
    d.k(29.5, chanL=g["chanL"], chanR=g["chanR"], mui_chanL=g["mui_chanL"], mui_chanR=g["mui_chanR"]).k(36, "em", chanL=(0.115, y0 - 0.245, z0 - 0.120), chanR=(-0.120, y0 - 0.250, z0 - 0.060), mui_chanL=(-26, 0, 12), mui_chanR=(-36, 0, -12))
    d.k(46, "em", chanL=(0.120, y0 - 0.275, z0 - 0.02), chanR=(-0.125, y0 - 0.270, z0 + 0.02), mui_chanL=(-40, 0, 14), mui_chanR=(-20, 0, -14)).k(49.5, "ra", chanL=(0.110, y0 - 0.255, z0 + 0.105), chanR=(-0.115, y0 - 0.240, z0 + 0.135), mui_chanL=(-10, 0, 14), mui_chanR=(5, 0, -14))
    gac = lambda s, z: (s * 0.075, y0 - 0.035, z)
    d.k(50.5, neoL=(*gac(1, 0.275), 0), neoR=(*gac(-1, 0.275), 0)).k(55, "vao", neoL=(*gac(1, 0.275), 1), neoR=(*gac(-1, 0.275), 0.90)).k(56, neoR=(*gac(-1, 0.275), 1))
    d.k(55, "em", mui_chanL=(6, 0, 22), mui_chanR=(8, 0, -22))
    d.k(57, "ra", neoL=(*gac(1, 0.300), 1), neoR=(*gac(-1, 0.292), 1)).k(59, "vao", neoL=(*gac(1, 0.275), 1), neoR=(*gac(-1, 0.275), 1))
    # chân phải tuột khỏi ghế, rơi xuống đất
    d.k(65, neoR=(*gac(-1, 0.275), 1)).k(69, "em", neoR=(-0.215, y0 - 0.02, 0.275, 1)).k(73, "vao", neoR=(-0.265, y0 + 0.005, 0.085, 1), mui_chanR=(8, 0, -48)).k(75, "ra", neoR=(-0.268, y0 + 0.005, 0.105, 1)).k(77, "vao", neoR=(-0.270, y0 + 0.005, 0.082, 1))
    d.k(44, de=(0,)).k(50, de=(1,))
    d.k(47.5, "ra", lat=(-87, 0, 0), dau=(-6, 0, 0)).k(51, "vao", lat=(-92, 0, 0), dau=(4, 0, 0)).k(53, "ra", lat=(-90, 0, 0)).k(60, "nay", dau=(4, 0, 22))
    d.k(38, tayL=(0.310, -0.17, 0.66), tayR=(-0.310, -0.17, 0.66)).k(47, "vao", tayL=(0.39, -0.08, 0.86), tayR=(-0.40, -0.08, 0.78)).k(51, "ra", tayL=(0.385, -0.17, 0.85), tayR=(-0.395, -0.16, 0.77)).k(54.5, "vao", tayL=(0.40, -0.03, 0.86), tayR=(-0.42, -0.03, 0.70))

    def h(t, p):
        chao = float(muot(2, 8, t)) * (1 - float(muot(33, 40, t)))
        manh = chao * (0.7 + t / 26)
        cong(p, "than", 3.0 * manh * math.sin(t * 0.62), 4.6 * manh * math.sin(t * 0.47 + 0.5), 4.0 * manh * math.sin(t * 0.40))
        cong(p, "dau", 0, -4.0 * manh * math.sin(t * 0.47 - 0.2), 0)
        w = float(muot(26.5, 30, t)) * (1 - float(muot(40, 46, t)))  # quơ tay như chong chóng để giữ thăng bằng
        for b, s, pha in (("L", 1, 0.0), ("R", -1, 2.2)):
            a = -2 * math.pi * (t - 27) / 8.5 + pha
            dich = (s * 0.255, -0.055 + 0.225 * math.sin(a), 0.760 + 0.225 * math.cos(a))
            p["tay" + b] = tuple(x + (y - x) * w for x, y in zip(p["tay" + b], dich))

    d.cong_them(h)
    nham_cao(d, vong(32.5, 46, {"tieu_cuc": 0.26, "rua": 0.20}.get(ma, 0.16)), vong(46, 51, 0.045))  # nảy khỏi ghế: đồ sau lưng càng to càng phải bổng
    cam_do(d, ma, (30, False), (40, True))
    return d, 82, False


# ---------- đợt C: rượt đuổi và đấu kiếm ----------

SAI = 1.0  # mét mỗi vòng chạy 12 khung
TRU = 0.34  # phần vòng mà một chân trụ dưới đất


def _chay(t, p, nga, dau):
    """Chạy tại chỗ: chân trụ trôi lùi đúng SAI mét mỗi vòng, giữa hai bước có lúc cả hai chân rời đất."""
    u = t / 12
    for b, s, lech in (("L", 1, 0.0), ("R", -1, 0.5)):
        f = (u + lech) % 1
        dau_y, cuoi_y = -0.160, -0.160 + TRU * SAI
        if f < TRU:
            g = f / TRU
            chui = -10 * (1 - g) ** 2 + 34 * max(0.0, (g - 0.55) / 0.45) ** 1.4
            y, z = dau_y + f * SAI, 0.06 + 0.055 * math.sin(math.radians(max(chui, 0)))
        else:
            g = (f - TRU) / (1 - TRU)
            e = g * g * (3 - 2 * g)
            y = cuoi_y + (dau_y - cuoi_y) * e + 0.075 * math.sin(math.pi * g) * (1 - g) * 2 - 0.045 * math.sin(math.pi * g) * g * 2
            z = 0.06 + 0.031 * (1 - g) ** 3 + 0.185 * math.sin(math.pi * g ** 0.85)
            chui = 34 * (1 - g) ** 1.5 + 62 * math.sin(math.pi * g) * (1 - g) - 10 * g * g
        p["chan" + b], p["mui_chan" + b], p["goi" + b] = (s * 0.085, y, z), (chui, 0, s * 5), (s * 0.15, -1, 0)
    ph = 2 * math.pi * (u - TRU / 2)  # 0 = giữa lúc trụ chân trái
    p["hong"] = (0.016 * math.cos(ph), -0.01, -0.036 - 0.036 * math.cos(2 * ph))
    p["xoay_hong"] = (0, 6 * math.cos(ph), 13 * math.sin(ph))
    p["than"] = (nga, -8 * math.cos(ph), -27 * math.sin(ph))
    p["dau"] = (dau + 3 * math.cos(2 * ph), 5 * math.cos(ph - 0.4), 11 * math.sin(ph))
    return ph


def _chay_tron(t, p):
    """Chạy trối chết: hai tay vung trên trời."""
    ph = _chay(t, p, 13, -9)
    for b, s, k in (("L", 1, 0.0), ("R", -1, math.pi)):
        p["tay" + b] = (s * (0.325 + 0.045 * math.cos(2 * ph + k)), -0.045 + 0.120 * math.sin(ph + k), 0.955 + 0.040 * math.sin(2 * ph + k))
        p["khuyu" + b] = (s, 0.5, 0.2)
    p["vatL"], p["vatR"] = (0, 14 * math.cos(ph), 0), (0, 14 * math.cos(ph), 0)


def _chay_duoi(t, p):
    """Chạy dí theo: chúi tới, tay trái chỉ thẳng, tay phải đánh nhịp."""
    ph = _chay(t, p, 25, -19)
    p["than"] = (25, -8 * math.cos(ph), -14 - 20 * math.sin(ph))
    p["dau"] = (-19 + 3 * math.cos(2 * ph), 5 * math.cos(ph - 0.4), 11 + 7 * math.sin(ph))
    p["tayL"], p["khuyuL"] = (0.120, -0.300, 0.850 + 0.028 * math.sin(2 * ph)), (1, 0.3, -0.3)
    p["tayR"], p["khuyuR"] = (-0.285, 0.020 + 0.135 * math.sin(ph), 0.560 + 0.05 * math.cos(ph)), (-1, 1, 0.1)


def _vong_chay(ham, ma):
    d = DienXa(dung_nghi(ma), ma, 12, True)
    d.vach_ao = float(ma == "lang")
    d.k(0, dua=(0,))
    if ma == "rua":
        ham0 = ham
        ham = lambda t, p: (ham0(t, p), p.__setitem__("vatR", (24, -62, 0)))
    return d.cong_them(ham), 12, True


def c_chay(ma="chung"):
    return _vong_chay(_chay_tron, ma)


def c_chay_duoi(ma="chung"):
    return _vong_chay(_chay_duoi, ma)


def c_bat_chay(ma="chung"):
    """Từ ghế nhún một cái, bật vọt lên, nhập đúng vào vòng `chay`."""
    g = ngoi_nghi(ma)
    d = DienXa(g, ma, 12)
    d.k(0.2, dua=(0,))
    d.k(3, "ra", hong=(0, 0.110, -0.125), than=(30, 0, -14), dau=(-22, 0, 20), tayL=(0.27, 0.07, 0.54), tayR=(-0.27, 0.07, 0.54))
    d.k(3, chanL=g["chanL"], chanR=g["chanR"], xoay_hong=(0, 0, 0)).k(6, xoay_hong=(0, 0, 26)).k(11, xoay_hong=(0, 0, 0))
    d.k(7, "em", hong=(0, 0.0, 0.055), than=(16, 0, 16), dau=(-10, 0, -8), tayL=(0.320, -0.05, 0.93), tayR=(-0.320, -0.05, 0.93), chanL=(0.10, -0.17, 0.26), chanR=(-0.10, 0.16, 0.17), mui_chanL=(-5, 0, 8), mui_chanR=(48, 0, -8))
    dich = c_chay(ma)[0]

    def h(t, p):
        w = float(muot(5.5, 11, t))
        q = dich._xoay(t % 12)
        for a in ("hong", "xoay_hong", "than", "dau", "tayL", "tayR", "khuyuL", "khuyuR", "vatL", "vatR", "chanL", "chanR", "mui_chanL", "mui_chanR", "goiL", "goiR"):
            p[a] = tuple(x + (y - x) * w for x, y in zip(p[a], q[a]))

    return d.cong_them(h), 12, False


THU_K = {**dt.tu_the(hong=(0, 0, -0.050), than=(8, 0, 16), dau=(-5, 0, -12), tayR=(-0.120, -0.275, 0.660), khuyuR=(-1, 0.3, -0.5), tayL=(0.290, 0.060, 0.860), khuyuL=(1, 0.5, 0.1),
                    chanR=(-0.100, -0.130, 0.06), chanL=(0.120, 0.100, 0.06), mui_chanR=(0, 0, -8), mui_chanL=(0, 0, 40)), "luoi": (0.10, -0.62, 0.78)}


class DienKiem(DienXa):
    """Có thêm kênh `luoi`: hướng mũi kiếm trong hệ trục nhân vật. `theo`: hướng này có xoay theo `lat` không."""

    THEM = {**DienXa.THEM, "luoi": THU_K["luoi"]}

    def __init__(self, goc, ma, n, theo=True):
        super().__init__(goc, ma, n, an_do_R=True)
        self.goc["luoi"], self.theo = goc.get("luoi", THU_K["luoi"]), theo
        self.vach_ao = float(ma == "lang")
        self.k(0, dua=(0,))

    def _xoay(self, t):
        p = super()._xoay(t)
        gR, gP, _, _ = giai(p)
        tam, vai = gP["dau"] + gR["dau"] @ np.array([0, 0, 0.23]), DAU["tay_tren_R"]
        tam_than = np.linalg.solve(gR["than"], tam - gP["than"]) + DAU["than"]
        q = np.array(p["tayR"], float)
        for _ in range(8):  # nắm tay ở ngoài đầu, trong tầm với
            q = tam_than + (q - tam_than) * max(1.0, 0.295 / np.linalg.norm(q - tam_than))
            q = vai + (q - vai) * min(1.0, 0.318 / np.linalg.norm(q - vai))
        p["tayR"] = tuple(q)
        tay = gP["than"] + gR["than"] @ (q - DAU["than"])
        R = quay_giua([0, 0, 1], don_vi(np.array(p["luoi"])))
        R = quay(*p["lat"]) @ R if self.theo else R
        for _ in range(4):  # lưỡi, chuôi và tua kiếm không bao giờ quệt vào đầu mình
            h = R[:, 2]
            a = min(0.65, max(-0.21, (tam - tay) @ h))
            q = tay + h * a
            r = np.linalg.norm(q - tam)
            if r >= 0.25 or abs(a) < 0.02:
                break
            R = quay_giua(h * np.sign(a), don_vi(tam + (q - tam) / r * 0.252 - tay)) @ R
        p["vatR"] = goc_euler(R)
        return p

    def cham(self, t, C, da="vao", **dang):
        """Khoá dáng ở khung t rồi hướng lưỡi kiếm đi đúng qua điểm C (hệ trục nhân vật)."""
        self.k(t, da, **dang)
        R, P, _, _ = giai(self._xoay(t))
        d = np.array(C, float) - P["vat_R"]
        dai = np.linalg.norm(d)
        assert 0.09 < dai < 0.62, (t, dai)
        if self.theo:
            d = quay(*super()._xoay(t)["lat"]).T @ d
        return self.k(t, da, luoi=tuple(d / dai))

    def buoc(self, t0, t1, ben, x, y, yaw=None, cao=0.055):
        """Nhấc một chân ở t0, đặt xuống (x, y) ở t1."""
        a = "chan" + ben
        truoc = self.kenh[a][-1][1] if a in self.kenh else self.goc[a]
        self.k(t0, **{a: truoc}).k((t0 + t1) / 2, "thang", **{a: ((truoc[0] + x) / 2, (truoc[1] + y) / 2, 0.06 + cao)}).k(t1, "thang", **{a: (x, y, 0.06)})
        if yaw is not None:
            m = "mui_" + a
            cu = self.kenh[m][-1][1] if m in self.kenh else self.goc[m]
            self.k(t0, **{m: cu}).k(t1, **{m: (0, 0, yaw)})
        return self


CACH = 1.10  # hai gốc cách nhau bấy nhiêu, A ở gốc toạ độ quay -Y, B đối diện
CUA_B = lambda C: (-C[0], -CACH - C[1], C[2])  # điểm trong hệ trục A -> hệ trục B
# (khung, điểm hai lưỡi gặp nhau trong hệ trục A)
GAP = [(10, (0.00, -0.615, 0.98)), (19, (0.12, -0.460, 0.72)), (28, (0.0, -0.62, 0.66)), (36, (0.02, -0.635, 0.98)), (43, (0.10, -0.62, 0.80)), (50, (0.0, -0.55, 0.93))]


NGA = {"tieu_cuc": 1.0, "dong_nat": 0.45, "lang": 0.2}  # đội nón rộng vành, úp nồi, cắm kim trên trán: lúc áp sát thì ngả thân ra sau chừng này để vành không chạm đầu người kia; tay và lưỡi kiếm vẫn tới đúng chỗ


def _ghi(t):
    """Hai người đẩy qua đẩy lại lúc ghì kiếm: độ xê dịch theo trục y."""
    return 0.034 * math.sin((t - 50) * 1.05) + 0.004 * math.sin(t * 5.1)


def c_rut_kiem(ma="chung"):
    """Xoạc chân, với ra sau vai, rút kiếm vòng qua đầu, dừng ở thế thủ. Kiếm hiện từ khung 7."""
    g = dung_nghi(ma)
    d = DienKiem({**g, "luoi": (0, 0.45, -0.9)}, ma, 17)
    d.buoc(1, 5, "L", 0.120, 0.100, 40, 0.04).buoc(5, 9, "R", -0.100, -0.130, -8, 0.06)
    d.k(6, "em", tayR=(-0.215, 0.045, 0.965), khuyuR=(-1, 0.1, 0.6), than=(6, 0, -20), dau=(-4, 0, 16), hong=(0, 0.02, -0.055), tayL=(0.250, -0.170, 0.640)).k(7.5, tayR=(-0.215, 0.055, 0.960), luoi=(0, 0.45, -0.9))
    d.k(10, "vao", tayR=(-0.225, -0.030, 1.035), luoi=(-0.25, 0.85, 0.45), than=(-3, 0, -8)).k(12.5, "thang", luoi=(-0.10, 0.15, 1.0), tayR=(-0.200, -0.190, 0.930))
    d.k(14.5, "ra", tayR=(-0.110, -0.295, 0.625), luoi=(0.10, -0.80, 0.55), than=(12, 0, 22), dau=(-7, 0, -16), hong=(0, -0.02, -0.066), tayL=(0.300, 0.070, 0.870), khuyuL=THU_K["khuyuL"], khuyuR=THU_K["khuyuR"])
    return d.k(17, "em", **{a: THU_K[a] for a in ("tayR", "luoi", "than", "dau", "hong", "tayL")}), 17, False


def c_dau_a(ma="chung"):
    """Người thắng. Chạm kiếm ở 10, 19, 28, 36, 43, 50; ghì tới 60; đâm 68; rút 86; thu kiếm 110."""
    d = DienKiem(THU_K, ma, 120)
    C, g, r = dict(GAP), NGA.get(ma, 0.0), 0.05 * (ma == "lang")  # r: chuôi kiếm tránh chòm râu
    non = ma == "tieu_cuc"  # nón rộng vành: giơ kiếm chếch ra ngoài vành, không giơ thẳng cạnh đầu
    # 1. bổ dọc
    d.k(5, "em", tayR=(-0.310, -0.130, 0.840) if non else (-0.225, -0.045, 1.020), khuyuR=(-1, 0.1, 0.4), luoi=(-0.80, 0.10, 0.55) if non else (0.0, 0.60, 0.80), than=(-9, 0, -12), dau=(4, 0, 10), hong=(0, 0.03, -0.015), tayL=(0.220, -0.215, 0.740))
    d.buoc(4, 9, "R", -0.095, -0.270, -6, 0.08).buoc(8, 12, "L", 0.115, 0.010, 36)
    d.cham(10, C[10], than=(16, 0, 20), dau=(-10, 0, -14), hong=(0, -0.125, -0.060), tayR=(-0.090, -0.295, 0.800), khuyuR=(-1, 0.3, -0.3), tayL=(0.310, 0.05, 0.80))
    d.k(12.5, "ra", tayR=(-0.150 - r, -0.245 - 0.4 * r, 0.880 - r), luoi=(-0.45, -0.50, 0.75) if non else (-0.15, -0.15, 1.0), than=(6, 0, 10), hong=(0, -0.08, -0.045), dau=(-6, 0, -8))
    # 2. lùi, gạt đứng kiếm
    d.buoc(12, 16, "L", 0.125, 0.150, 42).buoc(15, 18.5, "R", -0.100, -0.080, -4)
    d.cham(19, C[19], than=(4, 0, 26), dau=(-3, 0, -18), hong=(0.02, 0.035, -0.060), tayR=(-0.030 - 3 * r, -0.262 - 0.46 * r, 0.640 - 1.6 * r), khuyuR=(-1, 0.2, -0.8), tayL=(0.300, 0.04, 0.66))
    d.k(21, "ra", tayR=(-0.060 - 2.8 * r, -0.265 - 0.4 * r, 0.600 - 1.4 * r), luoi=(0.25, 0.05, 1.0), hong=(0.02, 0.055, -0.055), than=(-3, 0, 20), dau=(4, 0, -12))
    # 3. hất ngược từ dưới lên
    d.k(24, "em", tayR=(-0.300, 0.030, 0.520), khuyuR=(-1, 0.6, 0.0), luoi=(-0.45, 0.45, -0.55), than=(16, 0, -30), dau=(-8, 0, 24), hong=(-0.02, 0.02, -0.075), tayL=(0.180, -0.245, 0.700))
    d.buoc(23, 27, "R", -0.100, -0.240, -8, 0.06)
    d.cham(28, C[28], than=(8, 0, -2), dau=(-6, 0, 4), hong=(0, -0.040, -0.062), tayR=(-0.265, -0.225, 0.560), khuyuR=(-1, 0.3, -0.5), tayL=(0.310, 0.06, 0.72))
    # 4. nhảy qua đường kiếm quét chân, bổ xuống lúc tiếp đất
    d.k(30, "em", hong=(0, -0.03 + 0.020 * g, -0.095), than=(22 - 12 * g, 0, 0), dau=(-10, 0, 0), tayR=(-0.225, -0.120, 0.800), luoi=(-0.60, -0.10, 0.75) if non else (-0.10, 0.10, 1.0), tayL=(0.290, 0.02, 0.56))
    d.k(29.6, chanR=(-0.100, -0.240, 0.06), chanL=(0.125, 0.150, 0.06), mui_chanR=(0, 0, -8), mui_chanL=(0, 0, 42)).k(33, "ra", hong=(0, -0.05, 0.330), chanR=(-0.105, -0.180, 0.490), chanL=(0.115, 0.010, 0.470), mui_chanR=(24, 0, -8), mui_chanL=(34, 0, 14))
    d.k(33, "ra", tayR=(-0.310, -0.130, 0.840) if non else (-0.215, -0.050, 1.025), khuyuR=(-1, 0.1, 0.4), luoi=(-0.80, 0.10, 0.55) if non else (0.0, 0.62, 0.78), than=(-8, 0, -8), dau=(16, 0, 6), tayL=(0.320, -0.04, 0.90))
    d.k(36, "vao", chanR=(-0.105, -0.250, 0.06), chanL=(0.115, 0.020, 0.06), mui_chanR=(0, 0, -8), mui_chanL=(0, 0, 34))
    d.cham(36, C[36], than=(17, 0, 16), dau=(-10, 0, -10), hong=(0, -0.130, -0.055), tayR=(-0.100, -0.295, 0.805), khuyuR=(-1, 0.3, -0.3), tayL=(0.310, 0.05, 0.76))
    # 5. xoay cả vòng quét ngang
    d.k(37.5, "ra", than=(10, 0, -4), hong=(0, -0.09, -0.075), tayR=(-0.200, -0.200, 0.780), luoi=(-0.50, -0.20, 0.70)).k(36.6, lat=(0, 0, 0)).k(42.6, "em", lat=(0, 0, 360))
    d.k(40, "em", than=(6, 0, -26), dau=(-4, 0, 34), tayR=(-0.335, -0.060, 0.730), khuyuR=(-1, 0.4, -0.2), luoi=(-0.95, 0.10, 0.25), tayL=(0.200, -0.230, 0.720), chanR=(-0.090, -0.130, 0.110), chanL=(0.080, -0.010, 0.065), mui_chanL=(16, 0, 14))
    d.k(42.6, "em", chanR=(-0.100, -0.250, 0.06), chanL=(0.120, 0.020, 0.06), mui_chanL=(0, 0, 34))
    d.cham(43, C[43], than=(10, 0, 32), dau=(-7, 0, -24), hong=(0, -0.120, -0.062), tayR=(-0.120, -0.305, 0.720), khuyuR=(-1, 0.3, -0.4), tayL=(0.325, 0.05, 0.74))
    d.k(46, "em", tayR=(-0.310, -0.140, 0.820) if non else (-0.230 - 1.4 * r, -0.050 - 1.6 * r, 1.000 - r), khuyuR=(-1, 0.1, 0.4), luoi=(-0.80, -0.05, 0.55) if non else (-0.10, 0.45, 0.90), than=(-7, 0, -14), dau=(2, 0, 12), hong=(0, -0.08, -0.020))
    # 6. ghì kiếm
    d.buoc(46, 49.5, "L", 0.130, 0.060, 44, 0.03)
    for t in (50, 51.5, 53, 54.5, 56, 57.5, 59, 60):
        y, r = _ghi(t), (1 if int(t * 2) % 3 else -1) * 1.6
        d.cham(t, (0.0, -0.55 + y, 0.93 + 0.006 * r), da="vao" if t == 50 else "em", than=(15 - 13 * g - 60 * y, r, 12), dau=(-6 + 1.5 * r, 0, -9), hong=(0, -0.105 + 0.060 * g + y, -0.075 - 0.4 * abs(y)), tayR=(-0.105, -0.285, 0.720), khuyuR=(-1, 0.3, -0.4), tayL=(0.020 + 0.05, -0.285, 0.660))
    # đẩy bật ra, thu tay, ĐÂM
    d.k(62, "vao", than=(24 - 16 * g, 0, 18), hong=(0, -0.170 + 0.050 * g, -0.060), tayR=(-0.090, -0.310, 0.760), luoi=(-0.10, -0.45, 0.9), tayL=(0.100, -0.300, 0.740), dau=(-14, 0, -12))
    d.k(65.5, "em", than=(6, 0, -36), dau=(-4, 0, 32), hong=(0, -0.065, -0.085), tayR=(-0.300, 0.060, 0.640), khuyuR=(-1, 1, 0.1), luoi=(0.02, -1.0, 0.02), tayL=(0.180, -0.270, 0.790))
    d.buoc(65, 68, "R", -0.120, -0.500, -4, 0.07).buoc(66.5, 70, "L", 0.120, -0.140, 48, 0.02)
    dam = dict(than=(12 - 24 * g, 0, 30), dau=(-6 + 8 * g, 0, -26), hong=(0, -0.300 - 0.020 * g, -0.110), tayR=(-0.390, -0.190, 0.700), khuyuR=(-0.4, 0.2, -1), tayL=(0.310, 0.110, 0.800))
    for t, y, r in ((68, 0, 0), (71, -0.018, 1.5), (74.5, -0.006, -1.0), (78, -0.020, 1.6), (81.5, -0.008, -0.8), (83.5, 0.004, 0)):  # vẫn gồng tay, nghiêng đầu dò xem trúng chưa
        kh = {**dam, "hong": (0, -0.300 - 0.020 * g + y, -0.110 + 0.3 * y), "than": (12 - 24 * g - 60 * y, r, 30), "dau": (-6 + 8 * g - 3 * r, 7 * r, -26 + 5 * r), "tayL": (0.310 + 0.02 * r, 0.110, 0.800 + 0.04 * r)}
        d.cham(t, DAM_QUA, da="vao" if t == 68 else "em", **kh)
    # RÚT 86
    d.k(86, "vao", tayR=(-0.330, 0.030, 0.690), khuyuR=(-1, 1, 0), luoi=(-0.02, -1.0, 0.02), than=(3 - 8 * g, 0, -20), hong=(0, -0.185 + 0.030 * g, -0.075), dau=(-4, 0, 18), tayL=(0.250, -0.180, 0.760))
    d.k(83, chanR=(-0.120, -0.500, 0.06), chanL=(0.120, -0.140, 0.06)).buoc(85, 90, "R", -0.110, -0.220, -10, 0.05).buoc(90, 96, "L", 0.100, -0.060, 14, 0.04).buoc(97, 103, "R", -0.100, -0.060, -12, 0.04)
    # vẩy kiếm, múa một vòng, tra vào sau lưng
    d.k(91, "em", tayR=(-0.330, -0.140, 0.640), luoi=(-0.45, -0.60, -0.45), than=(4, 0, 6), dau=(2, 0, -6), hong=(0, -0.140, -0.050), khuyuR=(-1, 0.4, -0.3), tayL=(0.260, -0.110, 0.540)).k(94, "ra", luoi=(-0.80, -0.50, -0.25), tayR=(-0.345, -0.120, 0.670))
    d.k(99, "em", tayR=(-0.290, -0.180, 0.860), luoi=(-0.30, -0.20, 0.95), than=(0, 0, 0), dau=(0, 0, 0), hong=(0, -0.070, -0.020), khuyuR=(-1, 0.2, 0.2))
    d.k(104, "em", tayR=(-0.310, -0.020, 0.840) if non else (-0.225, 0.010, 1.030), khuyuR=(-1, 0.1, 0.6), luoi=(-0.60, 0.70, 0.10) if non else (-0.10, 0.80, 0.30), than=(2, 0, -14), dau=(2, 0, 10), hong=(0, -0.060, -0.014)).k(110, "em", tayR=(-0.290, 0.040, 0.820) if non else (-0.215, 0.055, 0.960), luoi=(0, 0.45, -0.9), than=(4, 0, -16), dau=(7, 0, 14))
    dg = dung_nghi(ma)
    d.k(104, tayL=(0.260, -0.060, 0.470)).k(111, luoi=(0, 0.45, -0.9)).k(113, dau=(9, 0, 6)).k(120, "em", tayR=dg["tayR"], khuyuR=dg["khuyuR"], tayL=dg["tayL"], khuyuL=dg["khuyuL"], than=dg["than"], dau=dg["dau"], hong=(0, -0.060, -0.012))
    d.k(114, vatL=(0, 0, 0)).k(120, vatL=dg["vatL"])
    return d, 120, False


DAM_QUA = np.array([-0.250, -1.02, 0.575])  # lưỡi kiếm luồn qua dưới nách trái của B (hệ trục A)


def c_dau_b(ma="chung"):
    """Người thua: đỡ, phản công, quét chân, bị ghì, lưỡi kiếm luồn qua nách ở 68, run, quay nửa vòng, đổ sấp chạm đất 103."""
    d = DienKiem(THU_K, ma, 120, theo=False)
    C, g = {t: CUA_B(c) for t, c in GAP}, NGA.get(ma, 0.0)
    # 1. đưa ngang kiếm đỡ trên đầu, khuỵu gối
    d.k(5, "em", tayR=(-0.220, -0.250, 0.700), luoi=(0.10, -0.40, 0.90), than=(2, 0, 8), hong=(0, 0.02, -0.035), dau=(-4, 0, -4), tayL=(0.280, -0.140, 0.780))
    d.cham(10, C[10], than=(-5, 0, 8), dau=(-6, 0, -6), hong=(0, 0.050, -0.085), tayR=(-0.215, -0.215, 0.930), khuyuR=(-1, 0.1, -0.3), tayL=(0.300, -0.10, 0.88))
    d.buoc(9, 12.5, "L", 0.125, 0.160, 44)
    # 2. quét ngang
    d.k(14.5, "em", tayR=(-0.325, 0.020, 0.760), khuyuR=(-1, 0.8, 0.1), luoi=(-0.90, 0.30, 0.30), than=(6, 0, -36), dau=(-4, 0, 30), hong=(0, 0.03, -0.060), tayL=(0.170, -0.260, 0.760))
    d.buoc(14, 18, "R", -0.095, -0.260, -6, 0.07)
    d.cham(19, C[19], than=(9, 0, 30), dau=(-6, 0, -22), hong=(0, -0.065, -0.065), tayR=(-0.150, -0.300, 0.700), khuyuR=(-1, 0.3, -0.4), tayL=(0.325, 0.05, 0.74))
    d.k(21, "ra", tayR=(-0.190, -0.265, 0.740), luoi=(-0.55, -0.60, 0.50), than=(4, 0, 18), hong=(0, -0.055, -0.050), dau=(-4, 0, -12))
    # 3. chúc mũi kiếm gạt xuống
    d.k(24.5, "em", tayR=(-0.290, -0.150, 0.900), khuyuR=(-1, 0.1, 0.4), luoi=(-0.25, -0.45, 0.80), than=(-4, 0, -4), dau=(6, 0, 4), hong=(0, -0.02, -0.020), tayL=(0.280, -0.10, 0.70))
    d.cham(28, C[28], than=(12 - 6 * g, 0, 18), dau=(-2, 0, -12), hong=(0, -0.055 + 0.020 * g, -0.065), tayR=(-0.130, -0.275, 0.880), khuyuR=(-1, 0.2, 0.3), tayL=(0.310, 0.03, 0.68))
    # 4. thụp xuống quét chân rồi vội đỡ
    d.k(30.4, "em", tayR=(-0.310, -0.080, 0.560), khuyuR=(-1, 0.6, 0.2), luoi=(-0.90, -0.40, -0.10), than=(30, 0, -26), dau=(-22, 0, 20), hong=(0, 0.01, -0.105))
    d.k(32.6, "thang", tayR=(-0.110, -0.300, 0.520), luoi=(0.05, -1.0, -0.12), than=(36, 0, 14), dau=(-26, 0, -10), hong=(0, -0.05, -0.115)).k(34, "ra", tayR=(-0.080, -0.290, 0.600), luoi=(0.55, -0.80, 0.25), than=(22, 0, 24), dau=(-20, 0, -14), hong=(0, -0.02, -0.095))
    d.buoc(32.5, 35.5, "L", 0.130, 0.140, 44, 0.03)
    d.cham(36, C[36], than=(-4, 0, 6), dau=(-8, 0, -4), hong=(0, 0.030, -0.090), tayR=(-0.215, -0.220, 0.930), khuyuR=(-1, 0.1, -0.3), tayL=(0.310, -0.09, 0.88))
    # 5. lùi, dựng kiếm đỡ
    d.k(39.5, "em", tayR=(-0.180, -0.245, 0.700), luoi=(-0.10, -0.25, 0.95), than=(2, 0, 2), dau=(-2, 0, 4), hong=(0, 0.040, -0.045), tayL=(0.270, -0.12, 0.66))
    d.buoc(38, 42, "R", -0.105, -0.130, -6, 0.06)
    d.cham(43, C[43], than=(-4, 0, 20), dau=(4, 0, -14), hong=(0, 0.045, -0.070), tayR=(-0.045, -0.290, 0.640), khuyuR=(-1, 0.2, -0.7), tayL=(0.320, -0.02, 0.88))
    d.k(46.5, "em", tayR=(-0.300, -0.090, 0.950), khuyuR=(-1, 0.1, 0.4), luoi=(-0.15, 0.40, 0.90), than=(-6, 0, -12), dau=(2, 0, 10), hong=(0, 0.0, -0.025))
    # 6. ghì kiếm
    d.buoc(45.5, 49, "R", -0.100, -0.240, -6, 0.06).buoc(46.5, 49.8, "L", 0.130, 0.060, 44, 0.03)
    for t in (50, 51.5, 53, 54.5, 56, 57.5, 59, 60):
        y, r = -_ghi(t), (1 if int(t * 2) % 3 else -1) * 1.6
        d.cham(t, CUA_B((0.0, -0.55 - y, 0.93 + 0.006 * r)), da="vao" if t == 50 else "em", than=(15 - 13 * g - 60 * y, -r, 12), dau=(-6 - 1.5 * r, 0, -9), hong=(0, -0.105 + 0.060 * g + y, -0.075 - 0.4 * abs(y)), tayR=(-0.105, -0.285, 0.720), khuyuR=(-1, 0.3, -0.4), tayL=(0.070, -0.285, 0.660))
    # bị đẩy bật, hở nách trái
    d.k(62.5, "vao", than=(-22, 0, 4), dau=(14, 0, 0), hong=(0, 0.010, -0.040), tayR=(-0.330, -0.100, 0.840), luoi=(-0.70, 0.10, 0.70), tayL=(0.330, -0.10, 0.900), khuyuL=(1, 0.3, 0.3))
    d.buoc(60.5, 63, "R", -0.120, -0.040, -14, 0.06).buoc(62.5, 65.5, "L", 0.125, 0.130, 40, 0.05)
    d.k(66.5, "em", than=(8, 0, 4), dau=(-4, 0, -4), hong=(0, 0.000, -0.050), tayR=(-0.330, -0.060, 0.780), luoi=(-0.55, -0.20, 0.80), tayL=(0.340, -0.160, 0.880))
    # 68: "trúng". Giật, cúi nhìn, ngẩng lên, run dần
    d.k(69, "ra", than=(26 - 18.5 * g, 0, -4), dau=(-16 + 10.5 * g, 0, 6), hong=(0, 0.045 + 0.015 * g, -0.055), tayL=(0.375, -0.120, 0.880), tayR=(-0.330, -0.120, 0.620), luoi=(-0.60, -0.50, 0.30)).k(72, "em", than=(12 - 14 * g, 0, 0), dau=(-4, 0, 4), hong=(0, 0.020 + 0.040 * g, -0.050))
    d.k(75, "em", dau=(25, 0, 20), tayL=(0.350, -0.130, 0.700), khuyuL=(1, 0.3, 0.2), than=(6 - 17 * g, 0, 3), hong=(0, 0.050 + 0.020 * g, -0.052)).k(78, dau=(27, 0, 22), than=(5 - 17 * g, 0, 2), tayR=(-0.320, -0.090, 0.500), luoi=(-0.55, -0.55, -0.30)).k(82, "em", dau=(-7, 0, -2), than=(7 - 12 * g, 0, 0), hong=(0, 0.010 + 0.045 * g, -0.050)).k(86, dau=(-9, 0, 3), than=(9 - 12 * g, 0, 0), hong=(0, 0.015 + 0.040 * g, -0.060))
    # 86: kiếm rút ra, chúi theo, quay nửa vòng loạng choạng, đổ sấp
    d.k(83, tayL=(0.350, -0.130, 0.700), tayR=(-0.320, -0.090, 0.500)).k(88, "ra", than=(15 - 13 * g, 0, 8), dau=(6 - 6 * g, 0, -6), hong=(0, -0.045 + 0.050 * g, -0.060), tayL=(0.330, -0.160, 0.640)).k(93, "em", than=(-6, 10, -8), dau=(-6, -8, 10), hong=(0.02, 0.01, -0.040), tayL=(0.340, -0.060, 0.860), tayR=(-0.340, -0.080, 0.720)).k(97, "em", than=(8, -8, 0), dau=(-10, 6, 0), hong=(-0.02, 0, -0.045))
    d.k(86.5, lat=(0, 0, 0)).k(96.5, "em", lat=(-3, 0, 180)).k(103, "vao", lat=(88, 0, 184)).k(105.5, "ra", lat=(82, 0, 184)).k(108, "vao", lat=(89, 0, 184))
    d.buoc(87, 90, "R", -0.110, -0.070, -14, 0.07).buoc(90, 93.5, "L", 0.120, -0.040, 16, 0.07).buoc(93.5, 97, "R", -0.120, 0.040, -16, 0.06)
    d.k(96, dua=(0,)).k(98, dua=(1,)).k(97, tam=(0, 0)).k(103, "ra", tam=(0, 0.300))
    d.k(97, chanL=(0.120, -0.040, 0.06), mui_chanL=(0, 0, 16)).k(103, "em", chanL=(0.125, 0.030, 0.090), chanR=(-0.130, 0.040, 0.100), mui_chanL=(52, 0, 12), mui_chanR=(52, 0, -12)).k(106, "ra", chanR=(-0.130, 0.120, 0.150), chanL=(0.125, 0.090, 0.120)).k(109, "vao", chanR=(-0.130, 0.035, 0.090), chanL=(0.125, 0.030, 0.085))
    d.k(103, "em", than=(-3, 0, 0), dau=(-22, 0, 16), hong=(0, 0, 0), tayL=(0.370, -0.080, 0.930), tayR=(-0.370, -0.080, 0.900), khuyuL=(1, 0, 0.2), khuyuR=(-1, 0, 0.2)).k(108, "em", dau=(-10, 0, 30))
    if ma == "dong_nat":  # đòn cân nằm ngang trên đất
        d.k(108, tayL=(0.440, 0.030, 0.780), vatL=(0, 0, 0))
    d.k(111, chanL=(0.125, 0.030, 0.085)).k(113, "ra", chanL=(0.125, 0.140, 0.140)).k(116, "vao", chanL=(0.125, 0.030, 0.085))  # cẳng chân giật một cái rồi thôi
    d.k(86, luoi=(-0.55, -0.55, -0.30)).k(89.5, "em", luoi=(-0.75, -0.35, 0.45)).k(92.5, "em", luoi=(-0.10, -0.35, 0.95)).k(97, "em", luoi=(0.45, 0.15, 0.85)).k(103, "em", luoi=(0.55, 0.83, 0.03))
    d.k(97, gio=(0, 0, 0)).k(103, gio=(0, 1.0, 1.5))
    nham_cao(d, vong(103, 108, 0.030))

    def h(t, p):  # run tăng dần từ lúc trúng tới lúc rút kiếm
        dt.run(t, p, 2.6 * float(muot(70, 85, t)) * (1 - float(muot(87, 95, t))))
        m = 0.010 * float(muot(70, 85, t)) * (1 - float(muot(87, 95, t)))
        for i, b in enumerate("LR"):
            cong(p, "tay" + b, m * math.sin(t * 2.6 + i), 0, m * math.cos(t * 2.9 + 2 * i))

    return d.cong_them(h), 120, False


CLIP = {"phi_cuoc": c_phi_cuoc, "bi_da": c_bi_da, "an_don": c_an_don, "dam": c_dam, "bi_ha": c_bi_ha, "phui_tay": c_phui_tay, "ban_tai_ban": c_ban_tai_ban, "trung_dan_ngoi": c_trung_dan_ngoi, "bat_chay": c_bat_chay, "chay": c_chay, "chay_duoi": c_chay_duoi, "rut_kiem": c_rut_kiem, "dau_a": c_dau_a, "dau_b": c_dau_b}
RIENG = {ma: ("bi_da", "bi_ha", "ban_tai_ban", "trung_dan_ngoi", "bat_chay", "chay", "rut_kiem", "dau_b") for ma in ("rua", "dong_nat", "lang", "tra_da", "tieu_cuc")}  # clip có nằm hay lăn: mỗi phái một bản
RIENG["lang"] += ("phi_cuoc", "an_don", "dam", "phui_tay", "chay_duoi", "dau_a")  # áo dài chấm gót
RIENG["tra_da"] += ("phi_cuoc", "an_don", "dam", "dau_a")  # khay trà to
RIENG["tieu_cuc"] += ("an_don", "dam", "dau_a")  # dau_a: ngả ra sau vì vành nón
RIENG["dong_nat"] += ("dau_a",)  # vành nồi
RIENG["rua"] += ("phi_cuoc", "an_don", "dam", "phui_tay", "chay_duoi")  # gậy dài

AN_DO_R = {"ban_tai_ban", "rut_kiem", "dau_a", "dau_b"}  # web giấu đồ tay phải để cầm súng, kiếm
