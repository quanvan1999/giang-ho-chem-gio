"""Diễn xuất riêng của năm nữ hiệp. Dùng máy của dong_tac.py, chỉ thêm bảng khoá mới. Thuần numpy, 24 hình/giây."""
import functools
import math

import numpy as np

import dong_tac as dt
import nu
from dong_tac import HA_HONG, LUI_GHE, Dien, cong, dung_nghi, muot, ngoi_nghi, run, tho
from khoi import quay
from xo_xat import goc_euler, ma_tran, thap_nhat
from xuong import DAU, XUONG, giai

_g = -HA_HONG

# Dáng đứng: dồn trọng tâm một bên, hông đẩy nhẹ, vai nghiêng ngược, đầu nghiêng duyên
CAM_NU = {
    "rua": dict(tayR=(-0.245, -0.150, 0.500), tayL=(0.205, -0.010, 0.440), khuyuL=(1, 0.7, -0.3), hong=(0.014, 0, -0.012), xoay_hong=(0, 3, -4), than=(0, -4, 6), dau=(-1, 5, -2), chanL=(0.080, 0.005, 0.06), chanR=(-0.080, -0.045, 0.06), mui_chanR=(0, 0, -20)),
    "dong_nat": dict(tayL=(0.215, -0.210, 0.560), tayR=(-0.090, -0.245, 0.545), khuyuL=(1, 0.3, -0.7), khuyuR=(-1, 0.3, -0.7), vatL=(0, 0, -28), hong=(-0.014, 0, -0.012), xoay_hong=(0, -3, 3), than=(-2, 4, -4), dau=(-2, -5, 4), chanL=(0.085, -0.045, 0.06), chanR=(-0.085, 0, 0.06), mui_chanL=(0, 0, 20)),
    "lang": dict(tayR=(-0.185, -0.205, 0.560), tayL=(0.215, -0.060, 0.465), vatR=(0, -6, 0), khuyuL=(1, 0.5, -0.4), hong=(0.010, 0, -0.012), xoay_hong=(0, 2, 0), than=(-1, -3, 4), dau=(2, 5, -3)),
    "tra_da": dict(tayR=(-0.225, -0.110, 0.470), tayL=(0.150, -0.250, 0.660), vatL=(6, 14, 4), khuyuL=(1, 0.3, -0.7), hong=(-0.016, 0, -0.012), xoay_hong=(0, -4, 6), than=(-2, 5, -10), dau=(1, -5, 8), chanL=(0.075, -0.040, 0.06), chanR=(-0.080, 0.005, 0.06)),
    "tieu_cuc": dict(tayR=(-0.190, -0.220, 0.560), tayL=(0.170, 0.020, 0.455), khuyuL=(1, 0.9, 0.1), vatR=(-22, 0, 12), hong=(0.016, 0, -0.012), xoay_hong=(0, 4, -4), than=(3, -4, 6), dau=(1, 4, -4), chanL=(0.090, 0, 0.06), chanR=(-0.095, -0.050, 0.06), mui_chanR=(0, 0, -22)),
}
CAM_NGOI_NU = {
    "rua": dict(tayR=(-0.240, -0.170, 0.470 + _g), tayL=(0.080, -0.205, 0.360 + _g), than=(0, -3, 4), dau=(1, 5, -2)),
    "dong_nat": dict(tayL=(0.215, -0.210, 0.560 + _g), tayR=(-0.090, -0.235, 0.545 + _g), khuyuL=(1, 0.3, -0.7), khuyuR=(-1, 0.3, -0.7), vatL=(0, 0, -28), than=(-1, 3, -4), dau=(-1, -5, 4)),
    "lang": dict(tayR=(-0.150, -0.225, 0.470 + _g), tayL=(0.070, -0.215, 0.375 + _g), vatR=(8, -8, 0), than=(1, -2, 3), dau=(2, 5, -3)),
    "tra_da": dict(tayR=(-0.265, -0.13, 0.520 + _g), tayL=(0.140, -0.245, 0.585 + _g), vatL=(6, 12, 4), khuyuL=(1, 0.3, -0.7), than=(-2, 3, -8), dau=(1, -5, 8)),
    "tieu_cuc": dict(tayR=(-0.160, -0.225, 0.430 + _g), tayL=(0.110, -0.195, 0.355 + _g), vatR=(4, 0, 10), than=(4, -2, 3), dau=(0, 4, -4)),
}


def nap():
    """Đưa bảng dáng nữ vào dong_tac trong tiến trình này: từ đây mọi clip lấy ma nữ đều dùng dáng nữ."""
    dt.CAM.update(CAM_NU)
    dt.CAM_NGOI.update({k: {**dict(chanL=(0.070, -0.015, 0.06), chanR=(-0.070, -0.035, 0.06), goiL=(0.12, -1, 0.35), goiR=(-0.12, -1, 0.35), mui_chanL=(0, 0, 8), mui_chanR=(0, 0, -8)), **v} for k, v in CAM_NGOI_NU.items()})


# ---------- máy lấy mẫu ----------

N_RA_MAT = 84
KHEP_QUAT = -130.0  # độ quay lac_L quanh trục Y để các nan quạt của Trà Đá chập làm một


def xoan_chan(mau):
    """Người xoay quanh trục đứng thì đùi và ống chân phải xoáy theo. Bộ giải chỉ biết hướng đốt chân, nên váy dài bám theo chân bị bóp."""
    L, lech, R, P = mau
    G = R["goc"]
    if G[2, 2] < 0.999 or abs(G[1, 0]) < 1e-6 and G[0, 0] > 0:
        return mau
    L = dict(L)
    for b in "LR":
        dui, ong = R[f"dui_{b}"] @ G, R[f"ong_{b}"] @ G
        L[f"dui_{b}"], L[f"ong_{b}"], L[f"ban_chan_{b}"] = R["hong"].T @ dui, dui.T @ ong, ong.T @ R[f"ban_chan_{b}"]
    return L, lech, R, P


@functools.cache
def dinh_mem(ma):
    """{xương vải: đỉnh nó giữ} của tóc, váy, đai, tay áo; và đỉnh cây gậy của Rùa Núi."""
    hinh = nu.dung_nu(ma)
    ra = {}
    for v, w in zip(hinh["than"].V, hinh["than"].W):
        b = max(w, key=w.get)
        if b in VAI:
            ra.setdefault(b, []).append(v)
    if ma == "rua":
        ra["vat_R"] = hinh["do_R"].V
    return {b: np.array(v, float) for b, v in ra.items()}


VAI = ("vay", "dai", "rau", "rau2", "tay_ao_L", "tay_ao_R")
SAN = -0.010  # vải được chấm đất tới đây


def giu_tren_dat(ma, M, chong, nam, hien_gay):
    """Tóc, váy, tay áo chạm đất thì nằm rạp chứ không xuyên xuống; người nằm thì đồ sau lưng tì đúng mặt đất; gậy trượt trong tay cho chấm đất.
    hien_gay(khung): tay phải đang cầm gậy; lúc cầm kiếm hay súng thì không trượt, kẻo kiếm tuột khỏi tay."""
    V = dinh_mem(ma)
    ra = [(dict(L), {**lech}, R, P) for L, lech, R, P in M]
    diem = lambda A, P, b: P[b] + (V[b] - DAU[b]) @ A[b].T
    if nam:  # hạ hoặc nâng gốc cho điểm cứng thấp nhất chạm đất
        for L, lech, R, _ in ra:
            e = float(muot(55, 80, math.degrees(math.acos(max(-1.0, min(1.0, R["goc"][2, 2]))))))
            if e > 0:
                lech["goc"] = np.asarray(lech["goc"], float) + [0, 0, -e * (thap_nhat(ma, L, lech) + 0.008)]
    for f, (L, lech, *_) in enumerate(ra):
        for b in VAI:
            if b not in V:
                continue
            A, P = ma_tran(L, lech)
            thap = float(diem(A, P, b)[:, 2].min())
            if thap >= SAN:
                continue
            if b == "vay" and A[b][2, 2] > 0.75:  # người còn đứng hay ngồi: vải dồn lại
                tam = P[b][2]
                L[b] = L[b] @ np.diag([1, 1, max(0.62, (tam - SAN) / max(tam - thap, 1e-3))])
                A, P = ma_tran(L, lech)
                if float(diem(A, P, b)[:, 2].min()) >= SAN - 0.004:
                    continue
            xuoi = A[b] @ (V[b].mean(0) - DAU[b])
            t = np.cross(xuoi, [0, 0, 1.0])
            t = t / np.linalg.norm(t) if np.linalg.norm(t) > 1e-3 else np.array([1.0, 0, 0])
            W = (V[b] - DAU[b]) @ A[b].T
            for g in range(5, 121, 5):  # quay vải lên quanh gốc của nó tới khi rời đất
                if P[b][2] + float((W @ quay_truc(t, g).T)[:, 2].min()) >= SAN:
                    break
            L[b] = np.linalg.inv(A[XUONG[b][0]]) @ quay_truc(t, g) @ A[b]
            if b == "dai":  # nằm sấp: gốc đai cũng dưới đất, nhấc cả dải lên
                A, P = ma_tran(L, lech)
                thieu = SAN - float(diem(A, P, b)[:, 2].min())
                if thieu > 0:
                    lech[b] = np.linalg.inv(A["hong"]) @ np.array([0, 0, thieu])
    for f, (L, lech, *_) in enumerate(ra):
        if ma == "rua" and hien_gay(f):
            A, P = ma_tran(L, lech)
            d = A["vat_R"][:, 2]
            z = float(diem(A, P, "vat_R")[:, 2].min())
            if abs(d[2]) > 0.75:
                can = -z / d[2]
                can = min(can, 0.34) if can > 0 else max(can, -0.16) * chong(f)
                lech["vat_R"] = np.linalg.inv(A["ban_tay_R"]) @ (d * can)
    return ra


def quay_truc(t, g):
    """Quay g độ quanh trục đơn vị t."""
    a, K = math.radians(g), np.array([[0, -t[2], t[1]], [t[2], 0, -t[0]], [-t[1], t[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def lay_mau(clip, ma, ten):
    """Như dong_tac.lay_mau; `ten` là tên clip, để biết khung nào tay phải cầm kiếm. Riêng quạt của Trà Đá không rủ theo trọng lực: nan cuối do kênh `khep` (0 xoè, 1 khép) quyết."""
    from do_xuyen import hien

    ra = giu_tren_dat(ma, [xoan_chan(m) for m in dt.lay_mau(clip)], getattr(clip[0], "chong", lambda t: 0.0), getattr(clip[0], "nam", False), lambda f: hien(ten, "R", f))
    if ma == "tra_da":
        khep = getattr(clip[0], "khep", lambda t: 0.0)
        for f, (L, *_) in enumerate(ra):
            L["lac_L"] = quay(0, KHEP_QUAT * khep(f), 0)
    return ra


def dat_xuong(p, b, R_dich, P_dich):
    """Sửa kênh của xương 'lung' hay 'lung2' để nó nằm đúng chỗ cho trước trong không gian nhân vật."""
    R, P, *_ = giai(p)
    cha = XUONG[b][0]
    off = R[cha].T @ (np.asarray(P_dich, float) - P[cha]) - (DAU[b] - DAU[cha])
    p["nhac_" + b] = tuple(off)
    if b == "lung":
        p["lung"] = goc_euler(R[cha].T @ R_dich)


def dung_hinh(t, *moc):
    """1 trong khoảng (vào0, vào1) .. (ra0, ra1), mềm hai đầu."""
    a, b, c, e = moc
    return float(muot(a, b, t) * (1 - muot(c, e, t)))


def nhip(t, t0, ky, so):
    """0..1..0 lặp `so` lần, mỗi lần `ky` khung, từ khung t0."""
    x = (t - t0) / ky
    return math.sin(math.pi * (x % 1)) ** 2 if 0 <= x < so else 0.0


def xong(d, manh=1.3):
    d.cong_them(tho(52, manh))
    return d, N_RA_MAT, False


# ---------- Rùa Núi ----------

def rua_1(ma="rua"):
    """Múa gậy trúc hái sao: xoay gậy hai vòng, kiễng chân với lên trời, giật hụt một lần, hái được, ngắm, rồi vứt qua vai."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.chong = lambda t: float(1 - muot(2, 7, t) + muot(31, 37, t))
    d.k(8, "em", hong=(0, 0.01, -0.045), than=(8, 0, 16), dau=(2, 0, -10), tayR=(-0.205, -0.265, 0.640), tayL=(0.200, -0.120, 0.520), khuyuR=(-1, 0.2, -0.6))
    d.k(7, vatR=(0, 0, 0)).k(30, "em", vatR=(0, 720, 0))
    d.k(18, "em", hong=(0.02, 0, -0.012), than=(-2, 4, -10), dau=(0, -6, 10), tayR=(-0.215, -0.290, 0.790), tayL=(0.300, 0.030, 0.760), khuyuL=(1, 0.5, -0.2))
    d.k(28, "em", tayR=(-0.225, -0.275, 0.760), than=(0, 0, 4)).k(26, tayL=(0.300, -0.060, 0.600))
    d.k(36, "em", tayR=(-0.280, -0.150, 0.560), khuyuR=dg["khuyuR"])
    # với tay trái lên cao, người vươn thành một đường cong
    d.k(26, hong=(0, 0, -0.030)).k(40, "em", hong=(0.030, 0, 0.034), xoay_hong=(0, 6, 0), than=(-9, 9, 14), dau=(-20, 10, 16), tayL=(0.250, -0.060, 1.020), khuyuL=(1, 0.2, -0.1))
    d.k(28, chanL=dg["chanL"], mui_chanL=dg["mui_chanL"], chanR=dg["chanR"], mui_chanR=dg["mui_chanR"])
    d.k(40, "em", chanL=(0.070, 0.005, 0.100), mui_chanL=(38, 0, 10), chanR=(-0.060, 0.120, 0.170), mui_chanR=(62, 0, -8), goiR=(-0.2, -1, -0.2))
    d.k(44, tayL=(0.250, -0.060, 1.020), hong=(0.030, 0, 0.034)).k(47, "ra", tayL=(0.225, -0.110, 0.960), hong=(0.026, 0, 0.018)).k(51, "em", tayL=(0.250, -0.055, 1.025), hong=(0.030, 0, 0.036)).k(54, dau=(-20, 10, 16), than=(-9, 9, 14))
    d.k(53, tayL=(0.250, -0.055, 1.025), hong=(0.030, 0, 0.036), chanL=(0.070, 0.005, 0.100), mui_chanL=(38, 0, 10), chanR=(-0.060, 0.120, 0.170), mui_chanR=(62, 0, -8))
    d.k(62, "em", tayL=(0.120, -0.275, 0.800), khuyuL=(1, 0.2, -0.8), hong=(0.010, 0, -0.014), xoay_hong=(0, 3, 0), than=(1, 0, 4), dau=(8, 7, 8), chanL=dg["chanL"], mui_chanL=dg["mui_chanL"], chanR=dg["chanR"], mui_chanR=dg["mui_chanR"], goiR=dg["goiR"])
    # ngắm xong hất qua vai, mặt nhìn thẳng
    d.k(69, dau=(8, 7, 8), tayL=(0.120, -0.275, 0.800), than=(1, 0, 4)).k(72, "vao", tayL=(0.105, -0.270, 0.740)).k(74.5, "em", tayL=(0.270, -0.170, 0.880)).k(77, "ra", tayL=(0.285, 0.060, 0.930), khuyuL=(1, 0.1, 0.3), than=(-2, 2, 10), dau=(-1, 5, -4)).k(84, "em", tayL=(0.245, -0.050, 0.640), khuyuL=(1, 0.5, -0.4), dau=(1, 6, -5))
    return xong(d)


MAI_TAM = np.array([0, 0.112, 0.575])  # tâm mai lúc đeo (nu.mai_ngoc)
MAI_NGOI = 0.022  # y của mai khi làm bồ đoàn


def rua_2(ma="rua"):
    """Ngồi thiền trên mai: nhún nhảy, mai tuột xuống làm bồ đoàn, ngồi khoanh chân nhắm mắt; mai tự bò, vỗ một cái thì nằm im."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.chong = lambda t: float(1 - muot(7, 10, t) + muot(19, 21, t))
    d.k(6, "em", hong=(0, 0.01, -0.070), than=(12, 0, 0), dau=(-4, 0, 0), tayL=(0.230, 0.050, 0.520), tayR=(-0.275, -0.180, 0.560))
    d.k(12, "ra", hong=(0, 0, 0.165), than=(2, 0, 0), dau=(2, 0, 0), tayL=(0.310, -0.060, 0.800), tayR=(-0.290, -0.180, 0.620))
    d.k(7, chanL=(0.080, 0.005, 0.06), chanR=(-0.080, -0.030, 0.06), mui_chanL=(0, 0, 12))
    d.k(13, "ra", chanL=(0.060, -0.080, 0.330), chanR=(-0.060, -0.080, 0.320), mui_chanL=(20, 0, -10), mui_chanR=(20, 0, 10), goiL=(1, -0.6, 0.2), goiR=(-1, -0.6, 0.2))
    ngoi_z = -0.086
    d.k(21, "vao", hong=(0, MAI_NGOI, ngoi_z - 0.012), than=(7, 0, 0)).k(19, dau=(4, 0, 0)).k(27, "nay", hong=(0, MAI_NGOI, ngoi_z), than=(-2, 0, 0), dau=(-3, 0, 0))
    d.k(21, "vao", chanL=(-0.055, -0.185, 0.200), chanR=(0.060, -0.215, 0.180), mui_chanL=(0, 0, -62), mui_chanR=(0, 0, 62), goiL=(1, -0.55, 0.25), goiR=(-1, -0.55, 0.25))
    d.k(21, tayL=(0.290, -0.10, 0.70)).k(34, "em", tayL=(0.060, -0.262, 0.690), khuyuL=(1, 0.2, -0.7), tayR=(-0.262, -0.190, 0.560)).k(36, "em", dau=(3, 0, 0))
    # mai bò: khung 46 tới 68, vỗ mai ở khung 72
    d.k(64, tayL=(0.060, -0.262, 0.690), dau=(3, 0, 0), than=(-2, 0, 0)).k(70, "em", tayL=(0.250, -0.080, 0.500), khuyuL=(1, 0.5, 0), than=(2, 9, 0), dau=(6, 4, 16)).k(72, "vao", tayL=(0.245, -0.070, 0.440)).k(74, "ra", tayL=(0.255, -0.080, 0.500)).k(76, "vao", tayL=(0.245, -0.070, 0.440)).k(77, dau=(6, 4, 16), than=(2, 9, 0)).k(84, "em", tayL=(0.080, -0.255, 0.670), khuyuL=(1, 0.2, -0.7), than=(-2, 0, 0), dau=(1, 3, 0))
    d.cong_them(tho(52, 1.6))
    R1 = quay(97)

    def mai(t, p):
        bo = float(muot(45, 50, t) * (1 - muot(70, 74, t)))
        a = (t - 45) * 2 * math.pi / 11
        x, lac = 0.022 * bo * math.sin(a), 6.5 * bo * math.sin(a + 0.8)
        z = 0.012 * bo * abs(math.sin(a))
        cong(p, "hong", x, 0, z)
        cong(p, "xoay_hong", 0, lac, 0)
        cong(p, "than", 0, -0.9 * lac, 0)
        for b in "LR":
            cong(p, "chan" + b, x, 0, z)
        cong(p, "tayR", 0, 0, -z)
        e = float(muot(7, 17, t))
        if e <= 0:
            return
        R, P, *_ = giai(p)
        Ra, Pa = R["than"], P["than"] + R["than"] @ (DAU["lung"] - DAU["than"])
        Rb = quay(0, lac, 0) @ R1
        Pb = np.array([x, MAI_NGOI, 0.030 + z]) - Rb @ (MAI_TAM - DAU["lung"])
        Rm = quay(0, lac, 0) @ quay(97 * e) @ quay(*(q * (1 - e) for q in goc_euler(Ra)))
        dat_xuong(p, "lung", Rm, Pa + (Pb - Pa) * e + np.array([0, 0.10 * math.sin(math.pi * e), 0]))
        p["de"] = (1.0,)

    d.cong_them(mai)
    return d, N_RA_MAT, False


def rua_3(ma="rua"):
    """Che miệng ngáp duyên: hít một hơi dài, tay áo che miệng, ngáp, ngủ gật vào gậy, choàng tỉnh vuốt tóc như chưa có gì."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.chong = lambda t: 1.0
    d.k(12, "em", hong=(-0.010, 0, -0.006), xoay_hong=(0, -3, 0), than=(-5, -5, 0), dau=(-7, -4, 6), tayR=(-0.265, -0.150, 0.560), tayL=(0.270, -0.120, 0.640), co_than=(1.02, 1.03, 1.015))
    d.k(24, "em", tayL=(0.125, -0.238, 0.885), khuyuL=(1, 0.3, -0.25), than=(-9, -6, -4), dau=(-4, -8, 12), co_than=(1.035, 1.05, 1.02), hong=(-0.016, 0, 0.004))
    d.k(38, "em", dau=(-7, -10, 10), than=(-11, -6, -5), tayL=(0.122, -0.238, 0.890))
    d.k(48, "em", dau=(4, -8, -2), than=(1, -5, -2), co_than=(1, 1, 1), hong=(-0.018, 0, -0.016)).k(44, tayL=(0.125, -0.238, 0.880)).k(54, "em", tayL=(0.170, -0.220, 0.560), khuyuL=(1, 0.5, -0.5))
    # gục dần vào gậy, choàng tỉnh ở khung 66
    d.k(62, "vao", dau=(20, -13, -4), than=(8, -7, -4), tayR=(-0.290, -0.160, 0.560), hong=(-0.024, 0, -0.030), tayL=(0.200, -0.120, 0.480)).k(63, dau=(21, -13, -4)).k(66, "ra", dau=(-5, 3, 4), than=(-4, 2, 2), hong=(0.004, 0, 0.004), nhac_dau=(0, 0, 0.014)).k(70, nhac_dau=(0, 0, 0))
    d.k(65, tayL=(0.200, -0.120, 0.480)).k(74, "em", tayL=(0.225, -0.165, 0.880), khuyuL=(1, 0.2, -0.2), dau=(-2, 8, -4)).k(84, "em", tayL=(0.245, -0.120, 0.690), dau=(0, 7, -5), than=(-1, -3, 5), hong=(0.012, 0, -0.012), xoay_hong=(0, 3, 0))
    return xong(d, 1.1)


# ---------- Đồng Nát ----------

def dong_nat_1(ma="dong_nat"):
    """Gõ muỗng gọi khách: nghiêng đầu gõ muỗng trên búi ba nhịp, khum tay bên miệng gọi, đợi, búi tuột thì gõ lại cho thẳng."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(8, "em", hong=(0.010, 0, -0.030), than=(5, -4, -10), dau=(3, 6, 6), tayR=(-0.230, -0.200, 0.600)).k(16, "em", hong=(-0.020, 0, 0.004), xoay_hong=(0, -5, 0), than=(-3, 4, -6), dau=(12, -24, 4), tayR=(-0.285, -0.075, 0.985), khuyuR=(-1, 0.2, -0.1))
    for t in (20, 26, 32):  # gõ
        d.k(t - 2, "em", tayR=(-0.300, -0.070, 0.975), mu=(0, 0, 0)).k(t, "vao", tayR=(-0.245, -0.080, 1.010), mu=(0, 7, 0), dau=(12, -21, 4)).k(t + 3, "ra", tayR=(-0.300, -0.070, 0.975), mu=(0, -3, 0), dau=(12, -25, 4))
    d.k(38, mu=(0, 0, 0), than=(-3, 4, -6), hong=(-0.020, 0, 0.004))
    # khum tay gọi khách: vươn người ra trước
    d.k(46, "em", tayR=(-0.165, -0.265, 0.820), khuyuR=(-1, 0.2, -0.5), dau=(-7, 4, -14), than=(12, -3, -14), hong=(0.012, -0.030, -0.030), xoay_hong=(0, 3, 0))
    d.k(50, "ra", dau=(-13, 4, -14), than=(15, -3, -14)).k(55, dau=(-6, 4, -12)).k(59, "ra", dau=(-13, 2, -4), than=(15, -3, -10)).k(63, dau=(-8, 2, -4), than=(12, -3, -10))
    # búi tóc tuột nghiêng; một ngón tay gõ lại, mắt không chớp
    d.k(58, mu=(0, 0, 0)).k(62, "vao", mu=(4, -17, 0)).k(64, mu=(4, -14, 0)).k(62, tayR=(-0.165, -0.265, 0.820)).k(72, "em", tayR=(-0.290, -0.080, 0.970), khuyuR=(-1, 0.2, -0.1), dau=(9, -21, 0), than=(-1, 3, -5), hong=(-0.014, 0, -0.012), xoay_hong=(0, -3, 0))
    d.k(73, mu=(4, -14, 0)).k(75, "vao", mu=(0, 4, 0), tayR=(-0.240, -0.085, 1.010)).k(78, "em", mu=(0, 0, 0), dau=(4, -8, 2)).k(84, "em", tayR=(-0.260, -0.150, 0.720), dau=(-2, -5, 4))
    return xong(d)


def dong_nat_2(ma="dong_nat"):
    """Vác đòn cân hất tóc: xốc đòn lên vai trái, đẩy hông, hất đầu, tay phải vuốt tóc; lọn mái rơi lại xuống mặt, thổi phù một cái."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(8, "em", hong=(0.010, 0.01, -0.055), than=(12, 0, 8), dau=(-4, 0, -6), tayL=(0.250, -0.220, 0.520), vatL=(0, 0, -18), tayR=(-0.200, -0.180, 0.500))
    d.k(19, "ra", hong=(0, 0, 0.006), than=(-4, -3, -8), tayL=(0.245, -0.150, 0.880), vatL=(0, 0, 26), khuyuL=(1, 0.1, -0.6)).k(24, "em", tayL=(0.235, -0.130, 0.850), vatL=(0, 0, 34))
    d.k(12, chanR=dg["chanR"], mui_chanR=dg["mui_chanR"]).k(18, chanR=(-0.120, -0.060, 0.100)).k(23, "em", chanR=(-0.140, -0.075, 0.06), mui_chanR=(0, 0, -30))
    d.k(26, "em", hong=(0.036, 0, -0.022), xoay_hong=(0, 8, -4), than=(-3, -9, 6)).k(24, "em", dau=(16, 12, 26)).k(27, dau=(17, 13, 28))
    # hất tóc ở khung 33
    d.k(20, tayR=(-0.220, -0.200, 0.620)).k(27, "em", tayR=(-0.165, -0.235, 0.880), khuyuR=(-1, 0.1, -0.3)).k(34, "ra", dau=(-15, -10, -26), than=(-7, -10, -6), tayR=(-0.290, 0.010, 0.960), khuyuR=(-1, 0.4, 0)).k(42, "em", dau=(-5, -8, -10), than=(-4, -9, 0)).k(46, "em", tayR=(-0.240, 0.020, 0.520), khuyuR=(-1, 0.6, 0.2))
    # tóc mai rơi xuống mặt: liếc lên, thổi phù ở khung 62
    d.k(50, dau=(-5, -8, -10)).k(54, "em", dau=(5, -4, 0)).k(59, "em", dau=(-6, -4, 0), nhac_dau=(0, 0.008, 0.004), co_dau=(1.012, 1.012, 0.995)).k(62, "ra", dau=(3, -4, 0), nhac_dau=(0, -0.016, 0.004), co_dau=(0.992, 0.992, 1.008)).k(68, "em", dau=(-4, -8, 6), nhac_dau=(0, 0, 0), co_dau=(1, 1, 1))
    d.k(68, hong=(0.036, 0, -0.022), than=(-4, -9, 0)).k(74, "em", hong=(0.024, 0, -0.030), than=(-2, -5, 0)).k(80, "em", hong=(0.036, 0, -0.018), than=(-5, -9, 2), dau=(-6, -9, 8))
    d.cong_them(lambda t, p: cong(p, "gio", 0.9 * dung_hinh(t, 29, 33, 35, 40), 0.5 * dung_hinh(t, 60, 61, 63, 67), 0.5 * dung_hinh(t, 60, 61, 63, 67)))
    return xong(d)


def dong_nat_3(ma="dong_nat"):
    """Soi gương bằng đáy chảo: nâng đĩa cân lên ngang mặt, nghiêng trái phải ngắm mình, vén tóc, gật; đĩa đung đưa cụng trán."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(8, "em", hong=(0, 0, -0.030), than=(7, 0, 6), dau=(6, 0, 4), tayL=(0.250, -0.220, 0.560), vatL=(0, 0, -18))
    d.k(20, "em", hong=(-0.018, 0, 0.004), xoay_hong=(0, -4, 0), than=(-4, 4, 6), tayL=(0.255, -0.165, 0.985), vatL=(0, 8, 16), khuyuL=(1, 0.2, -0.2)).k(24, "em", dau=(9, 4, 12))
    d.k(22, tayR=(-0.090, -0.245, 0.545)).k(32, "em", tayR=(-0.215, -0.190, 0.870), khuyuR=(-1, 0.2, -0.3), dau=(8, 12, 24)).k(37, "em", tayR=(-0.255, -0.090, 0.900)).k(44, "em", dau=(7, -12, 0), tayR=(-0.215, -0.190, 0.860)).k(49, "em", tayR=(-0.255, -0.090, 0.890))
    d.k(50, than=(-4, 4, 6)).k(57, "em", dau=(10, 2, 14), tayR=(-0.230, -0.110, 0.640))
    # ngắm kỹ quá, chồm tới: đĩa cụng trán ở khung 66
    d.k(64, "em", than=(6, 2, 6), dau=(15, 0, 12), hong=(-0.010, -0.020, -0.006)).k(66, "vao", than=(8, 2, 6)).k(69, "ra", than=(-6, 3, 6), dau=(-9, 0, 8), nhac_dau=(0, 0.014, 0), hong=(-0.018, 0.010, 0)).k(74, "em", nhac_dau=(0, 0, 0), dau=(-3, -5, 2)).k(68, tayL=(0.255, -0.165, 0.985), vatL=(0, 8, 16))
    d.k(80, "em", tayL=(0.260, -0.200, 0.780), vatL=(0, 0, -8), dau=(-2, -6, 4), than=(-2, 4, 0))
    d.cong_them(lambda t, p: cong(p, "gio", 0, -0.55 * dung_hinh(t, 56, 60, 61, 64) + 0.9 * dung_hinh(t, 63, 65, 66, 69), 0))
    return xong(d)


# ---------- Lang Vườn ----------

def lang_1(ma="lang"):
    """Kẹp kim cười hiền: vẽ một vòng kim qua trước mặt, dừng bên má, nghiêng đầu cười; chích nhanh một phát về phía trước rồi lại cười."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(9, "em", hong=(0, 0, -0.026), than=(5, 0, 14), dau=(3, 0, -8), tayR=(0.010, -0.275, 0.560), vatR=(0, 34, 0), khuyuR=(-1, 0.2, -0.7), tayL=(0.190, -0.170, 0.480))
    d.k(20, "em", tayR=(-0.300, -0.140, 0.780), vatR=(0, -46, 0), than=(-3, 3, -12), dau=(-3, -5, 8), hong=(0.012, 0, 0))
    d.k(31, "em", tayR=(-0.262, -0.205, 0.765), vatR=(0, -20, 0), khuyuR=(-1, 0.3, -0.7), than=(-2, -4, 6)).k(30, tayL=(0.020, -0.255, 0.560), khuyuL=(1, 0.3, -0.7)).k(38, "em", dau=(2, -12, -6), hong=(-0.018, 0, -0.012), xoay_hong=(0, -4, 0))
    d.k(50, dau=(2, -12, -6), tayR=(-0.262, -0.205, 0.765), vatR=(0, -20, 0), than=(-2, -4, 6), hong=(-0.018, 0, -0.012))
    d.k(55, "em", tayR=(-0.205, -0.150, 0.810), than=(-4, -3, -8), vatR=(20, -8, 0)).k(58, "ra", tayR=(-0.110, -0.318, 0.790), vatR=(82, 0, 0), than=(9, 0, 18), hong=(-0.004, -0.020, -0.028), dau=(-5, -6, -14)).k(62, tayR=(-0.110, -0.318, 0.790), vatR=(82, 0, 0), than=(9, 0, 18), hong=(-0.004, -0.020, -0.028), dau=(-5, -6, -14))
    d.k(73, "em", tayR=(-0.262, -0.205, 0.765), vatR=(0, -20, 0), than=(-2, -4, 6), hong=(-0.018, 0, -0.012), dau=(4, -12, -6)).k(84, "em", dau=(2, -8, -4), than=(-1, -3, 4))
    return xong(d, 1.5)


def xoay_nguoi(t0, t1, vong=360.0, chum=0.082):
    """Xoay tròn trên mũi chân quanh trục: hai chân chụm sát trục nên không quệt đất."""

    def h(t, p):
        e = float(muot(t0, t1, t))
        if e <= 0 or e >= 1:
            return
        y = vong * e
        Q = quay(0, 0, y)
        g = float(muot(t0, t0 + 4, t) * (1 - muot(t1 - 4, t1, t)))
        cong(p, "hong", 0, 0, 0.030 * g)
        cong(p, "xoay_goc", 0, 0, y)
        for b, s in (("L", 1), ("R", -1)):
            c = np.array(p["chan" + b]) * (1 - g) + np.array([s * chum, 0.010 * s, 0.112]) * g
            p["chan" + b] = tuple(Q @ c)
            p["goi" + b] = tuple(Q @ np.array(p["goi" + b]))
            m = p["mui_chan" + b]
            p["mui_chan" + b] = (m[0] * (1 - g) + 46 * g, m[1], m[2] * (1 - g) + y)
            cong(p, "vat" + b, 0, 0, y)

    return h


def lang_2(ma="lang"):
    """Tung thuốc như tung hoa: gom tay áo, xoay một vòng tung lên trời, hai tay thả xuống như cánh hoa; bột thuốc bay vào mũi, hắt hơi."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(11, "em", hong=(0, 0.01, -0.055), than=(12, 0, 16), dau=(6, 0, -4), tayL=(0.110, -0.225, 0.470), tayR=(-0.090, -0.235, 0.480), vatR=(0, 26, 0))
    d.k(24, "em", hong=(0, 0, 0.004), than=(-4, 0, -6), dau=(-10, 0, -6), tayL=(0.330, -0.060, 0.830), khuyuL=(1, 0.4, -0.3), tayR=(-0.330, -0.060, 0.830), khuyuR=(-1, 0.4, -0.3), vatR=(0, -30, 0))
    d.k(36, "em", tayL=(0.285, -0.060, 0.985), tayR=(-0.285, -0.060, 0.985), dau=(-17, 5, 0), than=(-8, 0, 0)).k(40, tayL=(0.285, -0.060, 0.985), tayR=(-0.285, -0.060, 0.985), dau=(-17, 5, 0))
    d.k(56, "em", tayL=(0.290, -0.130, 0.620), tayR=(-0.285, -0.140, 0.640), vatR=(0, -10, 0), dau=(-4, 8, 6), than=(-2, -3, 4), hong=(0.014, 0, -0.012), xoay_hong=(0, 3, 0))
    # hắt hơi: hít vào 58-65, hắt ở 68 sau tay áo
    d.k(58, dau=(-4, 8, 6)).k(65, "em", dau=(-17, 2, 0), than=(-9, 0, 0), tayL=(0.122, -0.238, 0.880), khuyuL=(1, 0.3, -0.25), co_than=(1.03, 1.04, 1.01)).k(68, "vao", dau=(18, 0, 0), than=(17, 0, 0), hong=(0.006, 0.020, -0.050), co_than=(0.985, 0.98, 0.99)).k(71, dau=(16, 0, 0), than=(15, 0, 0))
    d.k(72, tayL=(0.122, -0.238, 0.880)).k(80, "em", dau=(-1, 6, -4), than=(-1, -3, 4), hong=(0.012, 0, -0.012), co_than=(1, 1, 1), tayL=(0.180, -0.200, 0.600), khuyuL=(1, 0.4, -0.6), tayR=(-0.190, -0.210, 0.580))
    d.cong_them(xoay_nguoi(15, 38))
    d.cong_them(lambda t, p: cong(p, "gio", 0, 0, 0.7 * dung_hinh(t, 16, 22, 34, 44)))
    return xong(d, 1.4)


def lang_3(ma="lang"):
    """Nếm thuốc nháy mắt: chấm ngón tay vào hồ lô, đưa lên môi, nghĩ, nháy mắt; thuốc ngấm, người nảy lên một cái rồi đứng thẳng lại."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(12, "em", hong=(0.006, 0, -0.030), than=(9, 6, 4), dau=(12, 4, 16), tayL=(0.205, -0.195, 0.470), khuyuL=(1, 0.6, -0.1)).k(16, "vao", tayL=(0.200, -0.195, 0.430)).k(19, tayL=(0.200, -0.195, 0.435), dau=(12, 4, 16), than=(9, 6, 4))
    d.k(30, "em", tayL=(0.122, -0.238, 0.880), khuyuL=(1, 0.3, -0.25), than=(-2, -2, 4), dau=(3, 4, -2), hong=(0.012, 0, -0.012)).k(33, dau=(5, 4, -2)).k(38, "em", tayL=(0.115, -0.262, 0.760), dau=(-9, 9, 12)).k(47, "em", dau=(-8, -7, 10))
    d.k(30, tayR=dg["tayR"], vatR=dg["vatR"]).k(44, "em", tayR=(-0.250, -0.170, 0.700), vatR=(0, -20, 0))
    # nháy mắt ở khung 53
    d.k(50, dau=(-8, -7, 10), tayL=(0.115, -0.262, 0.760)).k(54, "nay", dau=(4, 11, -7), than=(3, -5, 8), hong=(-0.016, 0, -0.016), xoay_hong=(0, -4, 0), tayL=(0.200, -0.240, 0.740)).k(63, dau=(4, 11, -7), than=(3, -5, 8), hong=(-0.016, 0, -0.016), tayL=(0.200, -0.240, 0.740))
    # thuốc ngấm
    d.k(66, "vao", hong=(-0.010, 0, -0.045), nhac_dau=(0, 0, -0.012)).k(69, "ra", hong=(0, 0, 0.016), nhac_dau=(0, 0, 0.024), dau=(-6, 0, 0), than=(-5, 0, 0), tayL=(0.290, -0.180, 0.700), tayR=(-0.290, -0.180, 0.720)).k(74, "em", hong=(0, 0, -0.012), nhac_dau=(0, 0, 0)).k(82, "em", dau=(1, 6, -4), than=(-1, -3, 4), tayL=(0.200, -0.170, 0.560), tayR=(-0.200, -0.205, 0.600))
    d.cong_them(lambda t, p: run(t, p, 1.5 * dung_hinh(t, 67, 69, 72, 79), ("than", "dau")))
    return xong(d, 1.4)


# ---------- Trà Đá ----------

def tra_da_1(ma="tra_da"):
    """Rót trà không cần nhìn: ấm đưa lên cao, mặt ngoảnh đi phe phẩy quạt, trà rót 1,42 tới 2,50 giây, ngắt đúng giọt, liếc một cái."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(10, "em", than=(5, 0, 12), tayR=(-0.200, -0.190, 0.470), tayL=(0.150, -0.250, 0.560), vatL=(8, -10, 6), dau=(4, 0, -12), hong=(0, 0, -0.030))
    d.k(26, "em", tayR=(-0.330, -0.120, 0.880), khuyuR=(-1, 0.3, -0.2), than=(-4, 6, -8), hong=(-0.022, 0, -0.008), xoay_hong=(0, -5, 4)).k(24, "em", tayL=(0.170, -0.255, 0.690), vatL=(6, 18, 6)).k(28, "em", dau=(-5, 7, 32))
    d.k(29, tayR=(-0.330, -0.120, 0.880), vatR=(0, 0, 0)).k(34, "em", vatR=(38, 0, 6), tayR=(-0.330, -0.130, 0.930)).k(58, vatR=(38, 0, 6), tayR=(-0.330, -0.130, 0.905)).k(61, "ra", vatR=(-10, 0, 0), tayR=(-0.330, -0.120, 0.930)).k(66, "em", vatR=(0, 0, 0))
    # chỉ liếc xuống khi đã rót xong, gật
    d.k(62, dau=(-5, 7, 32)).k(69, "em", dau=(7, -3, -22)).k(72, dau=(7, -3, -22)).k(75, "em", dau=(12, -3, -22)).k(82, "em", dau=(0, -5, 6), tayR=(-0.300, -0.130, 0.720))
    d.cong_them(lambda t, p: cong(p, "vatL", 0, 13 * math.sin((t - 30) * 2 * math.pi / 10) * dung_hinh(t, 28, 33, 60, 66), 0))
    return xong(d)


def tra_da_2(ma="tra_da"):
    """Khép quạt lộ nốt ruồi: quạt che nửa mặt chỉ chừa mắt, khép dần, đầu quạt chỉ vào nốt ruồi khóe môi, rồi phạch một cái xoè ra che lại."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(9, "em", than=(4, 0, 14), dau=(5, 0, -8), hong=(0, 0, -0.030), tayL=(0.160, -0.240, 0.540), vatL=(4, 24, 8))
    d.k(20, "em", tayL=(0.125, -0.280, 0.795), vatL=(4, -4, 0), than=(-4, 4, -14), hong=(-0.018, 0, -0.008), xoay_hong=(0, -5, 4)).k(22, "em", dau=(7, -3, 14)).k(30, "em", dau=(6, -8, 6))
    # khép 34 tới 44; đầu quạt chỉ khóe môi trái
    d.k(33, tayL=(0.125, -0.280, 0.795), vatL=(4, -4, 0)).k(45, "em", tayL=(0.255, -0.230, 0.765), vatL=(6, 20, 0), khuyuL=(1, 0.4, -0.5), dau=(1, -8, 2)).k(54, "em", dau=(-3, -6, -8))
    d.k(49, tayL=(0.250, -0.232, 0.770)).k(52, "vao", tayL=(0.236, -0.232, 0.772)).k(55, "ra", tayL=(0.252, -0.235, 0.770))
    d.k(62, dau=(-3, -6, -8), tayL=(0.252, -0.235, 0.770), vatL=(6, 20, 0)).k(66, "ra", tayL=(0.128, -0.280, 0.798), vatL=(4, -6, 0), dau=(6, -4, 12), than=(-3, 4, -16)).k(72, "em", dau=(4, 3, 16)).k(84, "em", dau=(5, -5, 12))
    d.k(16, tayR=(-0.225, -0.110, 0.470)).k(28, "em", tayR=(-0.245, 0.010, 0.500), khuyuR=(-1, 0.6, 0))
    d.khep = lambda t: float(muot(34, 44, t) * (1 - muot(62.5, 65.5, t)))
    d.cong_them(lambda t, p: cong(p, "vatL", 0, 7 * math.sin((t - 68) * 2 * math.pi / 8) * dung_hinh(t, 68, 70, 79, 83), 0))
    return xong(d)


def tra_da_3(ma="tra_da"):
    """Tựa vai kể chuyện mật: nghiêng người như tựa vai ai, quạt che miệng thì thầm, ngó quanh, kể tiếp, rồi đứng thẳng như chưa nói gì."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(9, "em", dau=(2, 0, 30), than=(2, 0, 8), hong=(0, 0, -0.016)).k(16, "em", dau=(2, 0, -26), than=(2, 0, -8))
    d.k(27, "em", hong=(-0.052, 0, -0.022), xoay_hong=(0, -7, 0), than=(5, -11, -14), dau=(4, -13, -16), tayL=(0.090, -0.285, 0.832), vatL=(6, 6, -26), khuyuL=(1, 0, -0.6), tayR=(-0.265, -0.060, 0.520))
    d.k(20, chanL=dg["chanL"], mui_chanL=dg["mui_chanL"]).k(27, "em", chanL=(0.085, 0.030, 0.092), mui_chanL=(32, 0, 10))
    d.k(45, dau=(4, -13, -16), than=(5, -11, -14)).k(50, "em", dau=(-1, -4, 26), than=(3, -9, -6)).k(55, dau=(-1, -4, 26), than=(3, -9, -6)).k(60, "em", dau=(5, -15, -18), than=(6, -12, -15))
    d.k(68, dau=(5, -15, -18), than=(6, -12, -15), hong=(-0.052, 0, -0.022), tayL=(0.090, -0.285, 0.832), vatL=(6, 6, -26), chanL=(0.085, 0.030, 0.092), mui_chanL=(32, 0, 10), xoay_hong=(0, -7, 0))
    d.k(74, "ra", hong=(-0.008, 0, -0.008), xoay_hong=(0, -2, 2), than=(-4, 2, -4), dau=(-6, 0, 4), tayL=(0.180, -0.245, 0.600), vatL=(6, 26, 4), chanL=dg["chanL"], mui_chanL=dg["mui_chanL"]).k(84, "em", dau=(-3, -3, 14), than=(-3, 4, -8))

    def thi_tham(t, p):  # môi thì thầm: đầu gật nhỏ theo từng tiếng
        e = dung_hinh(t, 28, 31, 42, 46) + dung_hinh(t, 60, 62, 66, 69)
        a = (t - 28) * 2 * math.pi
        cong(p, "dau", 2.6 * e * math.sin(a / 5), 1.8 * e * math.sin(a / 9), 0)
        cong(p, "vatL", 0, 5 * e * math.sin(a / 7), 0)

    d.cong_them(thi_tham)
    return xong(d)


# ---------- Giao Nhầm ----------

def giao_1(ma="tieu_cuc"):
    """Nghiêng nón giao hàng: kéo nón che mắt, hất vành lên, cúi người chìa biên nhận; đợi; xoè tay trái xin tiền công."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(10, "em", tayL=(0.250, -0.150, 0.960), khuyuL=(1, 0.2, -0.2), than=(4, -3, 10), dau=(8, 4, -6), hong=(0.010, 0, -0.026)).k(8, mu=(0, 0, 0)).k(16, "em", mu=(13, 5, 0), nhac_mu=(0, -0.012, -0.012), dau=(14, 6, -8)).k(24, mu=(13, 5, 0), nhac_mu=(0, -0.012, -0.012), dau=(14, 6, -8), tayL=(0.250, -0.158, 0.945))
    d.k(30, "ra", mu=(-9, -6, 0), nhac_mu=(0, 0.010, 0.006), dau=(-6, -5, 8), tayL=(0.262, -0.140, 0.990), than=(-3, 4, -4), hong=(-0.014, 0, -0.004)).k(36, "em", mu=(-3, -3, 0), nhac_mu=(0, 0, 0))
    # bước chân, chìa giấy
    d.k(30, chanR=dg["chanR"], mui_chanR=dg["mui_chanR"]).k(35, chanR=(-0.090, -0.115, 0.105)).k(39, "em", chanR=(-0.085, -0.135, 0.06), mui_chanR=(0, 0, -10))
    d.k(32, tayR=dg["tayR"], vatR=dg["vatR"]).k(41, "em", tayR=(-0.130, -0.312, 0.790), vatR=(-6, 0, 4), khuyuR=(-1, 0.1, -0.6), than=(13, 0, 12), hong=(-0.008, -0.045, -0.034), dau=(-9, 6, -10), mu=(0, 0, 0)).k(35, tayL=(0.262, -0.140, 0.990)).k(45, "em", tayL=(0.235, 0.030, 0.520), khuyuL=(1, 0.8, 0.1))
    d.k(54, dau=(-9, 6, -10), tayR=(-0.130, -0.312, 0.790), than=(13, 0, 12), vatR=(-6, 0, 4)).k(58, "em", dau=(-9, -7, -8))
    # không ai trả tiền: tay trái xoè ra, ngoắc hai cái
    d.k(57, tayL=(0.235, 0.030, 0.520)).k(65, "em", tayL=(0.150, -0.292, 0.640), khuyuL=(1, 0.3, -0.7), than=(9, 0, -4), tayR=(-0.190, -0.260, 0.700), vatR=(-16, 0, 10))
    d.k(68, tayL=(0.150, -0.292, 0.640)).k(70, "em", tayL=(0.150, -0.262, 0.690)).k(72, "em", tayL=(0.150, -0.292, 0.640)).k(75, "em", tayL=(0.150, -0.262, 0.690)).k(78, "em", tayL=(0.150, -0.292, 0.640)).k(70, dau=(-9, -7, -8)).k(80, "em", dau=(-6, 8, 4))
    return xong(d)


def giao_2(ma="tieu_cuc"):
    """Tung hàng xoay người bắt: hích hông tung nắp hộp lên trời, xoay một vòng, hứng gọn trên nóc thùng, nặng quá ngửa ra sau, tỉnh bơ chỉnh nón."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(9, "em", hong=(0, 0.02, -0.085), than=(20, 0, 0), dau=(-10, 0, 0), tayL=(0.250, -0.080, 0.520), tayR=(-0.240, -0.140, 0.560))
    d.k(14, "ra", hong=(0, -0.010, 0.010), than=(24, 0, 0), dau=(-16, 0, 0), tayL=(0.320, -0.040, 0.680), tayR=(-0.310, -0.090, 0.700))
    d.k(24, "em", than=(16, 0, 0), dau=(-10, 0, 0), tayL=(0.320, -0.020, 0.760), tayR=(-0.320, -0.040, 0.760)).k(42, "em", than=(14, 0, 0), dau=(-12, 0, 0), tayL=(0.300, -0.040, 0.680), tayR=(-0.300, -0.080, 0.680))
    d.k(41, chanL=dg["chanL"], chanR=dg["chanR"])
    # hứng ở khung 46: chùng gối, bị kéo ngửa, lấy lại thăng bằng
    d.k(45, hong=(0, 0, -0.012)).k(49, "ra", hong=(0, 0.020, -0.095), than=(9, 0, 0), dau=(-3, 0, 0)).k(56, "em", hong=(0, -0.020, -0.050), than=(-15, 0, 0), dau=(9, 0, 0), tayL=(0.330, -0.140, 0.860), tayR=(-0.330, -0.140, 0.860)).k(60, than=(-16, 0, 0)).k(68, "em", hong=(0.014, 0, -0.014), than=(5, -4, 6), dau=(-2, 0, 0), tayR=(-0.190, -0.220, 0.560), tayL=(0.250, -0.120, 0.700))
    d.k(44, chanL=dg["chanL"], chanR=dg["chanR"]).k(46, chanL=(0.105, 0, 0.082), chanR=(-0.108, -0.030, 0.082)).k(48, "em", chanL=(0.120, 0.000, 0.06), chanR=(-0.120, -0.020, 0.06))
    d.k(70, chanL=(0.120, 0.000, 0.06), chanR=(-0.120, -0.020, 0.06))
    d.k(75, "em", tayL=(0.258, -0.150, 0.960), khuyuL=(1, 0.2, -0.2), dau=(3, 4, -4)).k(77, mu=(0, 0, 0)).k(80, "em", mu=(6, 6, 0), dau=(5, 6, -4)).k(84, "em", mu=(2, 2, 0))
    d.cong_them(tho(52, 1.0))
    d.cong_them(xoay_nguoi(17, 41))

    def nap_hop(t, p):  # nắp hộp bay thẳng đứng trong không gian, lùi ra sau để tránh vành nón
        if not 12 < t < 46:
            return
        e = (t - 12) / 34
        R, P, *_ = giai(p)
        cho = P["lung"] + R["lung"] @ (DAU["lung2"] - DAU["lung"])
        dau_, cuoi = np.array([0.0, 0.225, 0.985]), np.array([0.0, 0.300, 0.905])
        bay = dau_ + (cuoi - dau_) * e + np.array([0.0, 0.62 * math.sin(math.pi * e), 4 * 0.62 * e * (1 - e)])
        gan_ = float(muot(12, 15, t) * (1 - muot(43, 46, t)))
        dich = cho * (1 - gan_) + bay * gan_
        p["nhac_lung2"] = tuple(R["lung"].T @ (dich - P["lung"]) - (DAU["lung2"] - DAU["lung"]))
        p["de"] = (1.0,)

    d.cong_them(nap_hop)
    return d, N_RA_MAT, False


def giao_3(ma="tieu_cuc"):
    """Thổi hôn gửi hóa đơn: hôn đầu ngón tay, thổi đi, tay phải theo ngay sau chìa hóa đơn; chưa thấy trả thì rung tờ giấy hai cái."""
    dg = dung_nghi(ma)
    d = Dien(dg)
    d.k(8, "em", hong=(0, 0, -0.026), than=(5, 0, -8), dau=(4, 0, 4), tayL=(0.200, -0.180, 0.620))
    d.k(18, "em", tayL=(0.122, -0.238, 0.880), khuyuL=(1, 0.3, -0.25), than=(-3, 4, -8), dau=(3, 6, 6), hong=(-0.018, 0, -0.012), xoay_hong=(0, -5, 0)).k(26, tayL=(0.122, -0.238, 0.880), dau=(6, 6, 4))
    d.k(24, than=(-3, 4, -8)).k(35, "em", khuyuL=(1, 0.2, -0.6), tayL=(0.165, -0.300, 0.780), than=(9, 2, -14), dau=(-6, 9, 8), hong=(-0.010, -0.030, -0.018)).k(26, nhac_dau=(0, 0, 0)).k(30, "ra", nhac_dau=(0, -0.014, 0)).k(38, "em", nhac_dau=(0, 0, 0))
    d.k(20, chanL=dg["chanL"], mui_chanL=dg["mui_chanL"]).k(32, "em", chanL=(0.070, 0.075, 0.110), mui_chanL=(46, 0, 8))
    # hóa đơn
    d.k(36, tayR=dg["tayR"], vatR=dg["vatR"]).k(46, "em", tayR=(-0.110, -0.318, 0.790), vatR=(-4, 0, 4), khuyuR=(-1, 0.1, -0.6), than=(10, -2, 14), dau=(-6, 5, -10)).k(40, tayL=(0.165, -0.300, 0.780), chanL=(0.070, 0.075, 0.110), mui_chanL=(46, 0, 8)).k(50, "em", tayL=(0.215, 0.030, 0.500), khuyuL=(1, 0.9, 0.1), chanL=dg["chanL"], mui_chanL=dg["mui_chanL"])
    d.k(56, dau=(-6, 5, -10), than=(10, -2, 14)).k(62, "em", dau=(-4, -9, -10), hong=(0.012, -0.030, -0.018), xoay_hong=(0, 3, 0))
    for t in (64, 69):  # rung giấy
        d.k(t, "em", tayR=(-0.110, -0.318, 0.790), vatR=(-4, 0, 4)).k(t + 2, "vao", tayR=(-0.110, -0.296, 0.765), vatR=(-18, 0, 4)).k(t + 4, "ra", tayR=(-0.110, -0.320, 0.795), vatR=(8, 0, 4))
    d.k(78, "em", vatR=(-4, 0, 4), dau=(-3, -9, -8)).k(84, "em", dau=(0, -10, -8))
    return xong(d)


RA_MAT = {
    "rua": (rua_1, rua_2, rua_3), "dong_nat": (dong_nat_1, dong_nat_2, dong_nat_3), "lang": (lang_1, lang_2, lang_3),
    "tra_da": (tra_da_1, tra_da_2, tra_da_3), "tieu_cuc": (giao_1, giao_2, giao_3),
}


# ---------- ngồi xuống ----------

def c_ngoi_xuong(ma):
    """Ngồi xuống uyển chuyển: liếc ghế, tay vuốt vạt, hạ hông êm, khép gối, mỗi người một nét."""
    dg, ng = dung_nghi(ma), ngoi_nghi(ma)
    d = Dien(dg)
    d.chong = lambda t: 1.0
    T = {"rua": 30, "dong_nat": 22, "lang": 30, "tra_da": 24, "tieu_cuc": 24}[ma]  # khung chạm ghế
    yaw = {"rua": 26, "dong_nat": -26, "lang": 24, "tra_da": -28, "tieu_cuc": 26}[ma]
    d.k(T * 0.38, "em", than=(5, 0, yaw * 0.35), dau=(9, 0, yaw)).k(T * 0.25, hong=dg["hong"], xoay_hong=dg["xoay_hong"])
    d.k(T, "em", hong=(0, LUI_GHE, HA_HONG - 0.006), xoay_hong=(0, 0, 0), than=(14, 0, 0)).k(T + 7, "em", hong=ng["hong"])
    d.k(T * 0.85, "em", dau=(-3, 0, 0)).k(T + 8, "em", than=(-3, 0, 0), dau=(-4, 0, 0)).k(T + 18, "em", than=ng["than"], dau=ng["dau"])
    for b, a0 in (("R", 0.35), ("L", 0.55)):  # thu từng chân về trước ghế
        c0, c1 = dg["chan" + b], ng["chan" + b]
        d.k(T * a0, **{"chan" + b: c0, "mui_chan" + b: dg["mui_chan" + b]}).k(T * (a0 + 0.2), **{"chan" + b: tuple((x + y) / 2 + (0.022 if i == 2 else 0) for i, (x, y) in enumerate(zip(c0, c1)))}).k(T * (a0 + 0.4), "em", **{"chan" + b: c1, "mui_chan" + b: ng["mui_chan" + b]})
        d.k(T, "em", **{"goi" + b: ng["goi" + b]})
    if ma == "rua":  # tay trái vuốt vạt áo, ngồi rồi hất đuôi tóc
        d.k(12, "em", tayL=(0.225, 0.040, 0.420)).k(T, "em", tayL=(0.205, -0.130, 0.430)).k(T, tayR=(-0.262, -0.165, 0.540)).k(T + 8, "em", tayL=(-0.010, -0.262, 0.690), khuyuL=(1, 0.2, -0.6)).k(T + 13, "em", tayL=(0.090, -0.270, 0.720)).k(T + 22, "em", tayL=ng["tayL"], khuyuL=ng["khuyuL"], tayR=ng["tayR"])
        return d, T + 22, False
    if ma == "dong_nat":  # nhún vai, thả nhẹ, gõ nhịp tay
        d.k(10, "em", tayL=(0.230, -0.200, 0.620), tayR=(-0.215, -0.100, 0.480)).k(T, "em", tayR=(-0.235, -0.120, 0.520)).k(T + 10, "em", tayL=ng["tayL"], vatL=ng["vatL"]).k(T + 9, "em", tayR=(-0.190, -0.230, 0.760), khuyuR=(-1, 0.2, -0.4)).k(T + 20, "em", tayR=ng["tayR"], khuyuR=ng["khuyuR"])
        return d, T + 20, False
    if ma == "lang":  # hai tay áo mở như cánh hạc rồi khép lại trên gối
        d.k(14, "em", tayL=(0.310, -0.060, 0.600), tayR=(-0.310, -0.080, 0.620), vatR=(0, -24, 0)).k(T, "em", tayL=(0.300, -0.120, 0.640), tayR=(-0.300, -0.130, 0.650)).k(T + 16, "em", tayL=ng["tayL"], tayR=ng["tayR"], vatR=ng["vatR"], khuyuL=ng["khuyuL"])
        return d, T + 20, False
    if ma == "tra_da":  # quạt gạt vạt áo, ngồi xong phẩy một cái
        d.k(9, "em", tayL=(0.250, -0.120, 0.520), vatL=(10, 50, 10)).k(T * 0.75, "em", tayL=(0.140, -0.260, 0.500), vatL=(10, -20, 6)).k(T + 7, "em", tayL=(0.200, -0.220, 0.660), vatL=(4, 34, 0)).k(T + 16, "em", tayL=ng["tayL"], vatL=ng["vatL"], khuyuL=ng["khuyuL"]).k(T, "em", tayR=(-0.290, -0.110, 0.600)).k(T + 12, "em", tayR=ng["tayR"])
        return d, T + 18, False
    # giao nhầm: thùng kéo ngửa nhẹ, tay giữ nón
    d.k(9, "em", tayL=(0.240, -0.060, 0.500)).k(T, "em", tayL=(0.250, -0.140, 0.840), khuyuL=(1, 0.2, -0.3)).k(T + 7, "em", tayL=(0.255, -0.150, 0.965)).k(T + 11, tayL=(0.255, -0.150, 0.960)).k(T + 22, "em", tayL=ng["tayL"], khuyuL=ng["khuyuL"]).k(T + 5, mu=(0, 0, 0)).k(T + 9, "em", mu=(5, 4, 0)).k(T + 15, "em", mu=(0, 0, 0))
    d.k(T, tayR=(-0.200, -0.215, 0.600)).k(T + 14, "em", tayR=ng["tayR"], vatR=ng["vatR"])
    return d, T + 22, False


def c_khinh_cong_nu(ma):
    """Bản chung của nữ, cầm đồ và rời chân theo dáng riêng; đòn cân và quạt đưa ra xa người lúc lấy đà."""
    d, n, lap = dt.c_khinh_cong_nu(ma)
    if ma in ("dong_nat", "tra_da"):
        xa = 0.095 if ma == "dong_nat" else 0.055  # đĩa cân treo rủ, cần rộng chỗ hơn quạt
        lay_da, tiep = (lambda t: dung_hinh(t, 2, 8, 14, 20)), (lambda t: dung_hinh(t, 27, 32, 36, 42))
        d.cong_them(lambda t, p: cong(p, "tayL", xa * lay_da(t) + 0.06 * tiep(t), -0.045 * lay_da(t) - 0.07 * tiep(t), 0.03 * dung_hinh(t, 6, 10, 14, 20) + 0.03 * dung_hinh(t, 29, 33, 36, 42)))
    return d, n, lap


def tho_chong_gay(clip):
    clip[0].chong = lambda t: 1.0
    return clip


def c_trung_dan(ma):
    d, n, lap = dt.c_trung_dan(ma)
    d.nam = True
    if ma == "rua":  # gậy ngã theo người
        d.k(60, vatR=(0, 0, 0)).k(71, "vao", vatR=(-88, 0, 12))
    return d, n, lap


def c_dau_kiem_thua(ma):
    d, n, lap = dt.c_dau_kiem(ma, False)
    d.nam = True
    return d, n, lap


def cac_clip(ma):
    """{tên clip: (Dien, số khung, lặp)} của các clip riêng, chưa kể nhóm nằm và chạy (xuat_nu.py thêm vào)."""
    a, b, c = RA_MAT[ma]
    return {"dung_tho": tho_chong_gay(dt.c_dung_tho(ma)), "ngoi_tho": tho_chong_gay(dt.c_ngoi_tho(ma)), "ngoi_xuong": c_ngoi_xuong(ma), "ra_mat": a(ma), "ra_mat_2": b(ma), "ra_mat_3": c(ma)}
