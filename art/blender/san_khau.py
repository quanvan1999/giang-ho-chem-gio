"""Sân khấu: một đỉnh núi chứa cả sân ra mắt lẫn bàn trà, quanh là núi đá vôi và mây giấy cắt. Thuần numpy."""
import math

import numpy as np

import khoi
from khoi import (GIAY, LUC, MUC, NGHE, SON, Khoi, bam, bau, cong, dich, don_vi, dun, elip, hop, luoi_kin, mieng, muot, net, ong, pha,
                  quay, sao, tien)

# ---------- bố cục, dùng chung với phim và GLB ----------
BAN = np.array([0.0, 0.0])          # tâm bàn trà
BAN_R, BAN_CAO = 0.66, 0.42
GHE_R, GHE_CAO = 1.08, 0.205        # tâm ghế cách tâm bàn; mặt ghế đẩu
GOC_GHE = {"rua": -90, "tieu_cuc": -18, "lang": 54, "tra_da": 126, "dong_nat": 198}  # độ, trong Blender
RA_MAT = {"rua": (-6.35, -0.55), "dong_nat": (-5.15, 0.0), "tra_da": (-3.82, 0.12), "lang": (-2.92, 0.10), "tieu_cuc": (-2.02, 0.0)}
SAN = np.array([-6.2, -0.35])       # tâm sân ra mắt
SAN_R = 1.75


def ghe(ma):
    g = math.radians(GOC_GHE[ma])
    return np.array([GHE_R * math.cos(g), GHE_R * math.sin(g)])


def huong_vao_ban(ma):
    """Góc yaw để nhân vật ngồi ở ghế quay mặt vào tâm bàn (yaw 0 = nhìn về -Y)."""
    x, y = -ghe(ma)
    return math.degrees(math.atan2(x, -y))


phang_z = lambda z: (lambda u, v, noi=0.0: np.array([u, v, z + noi]))


def nam(vf):
    """Miếng dựng trong (u, v) nằm ngang: đảo chiều nếu mặt quay xuống."""
    V, F = vf
    a, b, c = (np.asarray(V[i]) for i in F[0][:3])
    return (V, [f[::-1] for f in F]) if np.cross(b - a, c - a)[2] < 0 else (V, F)


# ---------- đồ trên bàn ----------

KE_DAT = 0.013  # chân gỗ kê cao hơn đất một nét mực, để nét dưới đáy không chìm


def ban_tra():
    k = Khoi()
    go, dam, sang = "#a5673a", "#7b4a2a", "#bd7d49"
    z = BAN_CAO
    k.them(tien([(BAN_R - 0.05, z - 0.080), (BAN_R - 0.012, z - 0.070), (BAN_R, z - 0.050), (BAN_R, z - 0.014), (BAN_R - 0.014, z)], 40),
           lambda t: sang if t[2] > z - 0.012 else go, vien=1.3)
    for i, y in enumerate((-0.40, -0.17, 0.09, 0.33)):  # khe ván
        x = math.sqrt(BAN_R**2 - y * y) - 0.02
        d = np.array([(-x + 2 * x * t, y + 0.006 * math.sin(9 * t + i)) for t in np.linspace(0, 1, 12)])
        k.them(nam(net(d, 0.009, phang_z(z + 0.0015), 0, False)), dam, vien=0)
    for i in range(11):  # vân gỗ
        a, r = bam("van", i) * 6.28, 0.15 + 0.42 * bam("vr", i)
        o = np.array([r * math.cos(a), r * math.sin(a)])
        d = cong([o + (-0.08, 0), o + (0, 0.010), o + (0.09, 0.002)], 3)
        k.them(nam(net(d, 0.006, phang_z(z + 0.0015), 0)), "#9a6237", vien=0)
    for i in range(4):  # chân bàn choãi
        a = math.radians(45 + 90 * i)
        h = np.array([math.cos(a), math.sin(a), 0])
        V, F = hop(0.085, 0.085, z - 0.07)
        V = V + [0, 0, (z - 0.07) / 2]
        V = V @ quay(0, 0, 45 + 90 * i).T
        V = V + h * 0.44 + h * (0.075 * (1 - V[:, 2:3] / (z - 0.07)))
        V[:, 2] = np.maximum(V[:, 2], KE_DAT)
        k.them((V, F), dam, tron=False)
    k.them(dich(hop(0.62, 0.05, 0.05), (0, 0, 0.13), quay(0, 0, 45)), dam, tron=False)
    k.them(dich(hop(0.62, 0.05, 0.05), (0, 0, 0.13), quay(0, 0, -45)), dam, tron=False)
    return k


def ghe_dau():
    k = Khoi()
    go, dam = "#9a6036", "#744627"
    k.them(dich(hop(0.36, 0.25, 0.042), (0, 0, GHE_CAO - 0.021)), go, tron=False)
    k.them(dich(hop(0.35, 0.006, 0.002), (0, 0.03, GHE_CAO + 0.001)), dam, tron=False, vien=0)
    for x in (-1, 1):
        for y in (-1, 1):
            V, F = hop(0.044, 0.044, GHE_CAO - 0.04)
            V = V + [x * 0.125, y * 0.080, (GHE_CAO - 0.04) / 2]
            V[:, 0] += x * 0.030 * (1 - V[:, 2] / GHE_CAO)
            V[:, 1] += y * 0.018 * (1 - V[:, 2] / GHE_CAO)
            V[:, 2] = np.maximum(V[:, 2], KE_DAT)
            k.them((V, F), dam, tron=False, vien=0.9)
        k.them(dich(hop(0.03, 0.17, 0.028), (x * 0.138, 0, 0.085)), dam, tron=False, vien=0.8)
    k.them(dich(hop(0.26, 0.03, 0.028), (0, 0, 0.105)), dam, tron=False, vien=0.8)
    return k


def bi_kip():
    """Cuốn bí kíp đóng chỉ. Gốc ở giữa đáy sách, gáy bên trái."""
    k = Khoi()
    sx, sy = 0.225, 0.300
    k.them(dich(hop(sx - 0.012, sy - 0.014, 0.046), (0.004, 0, 0.030)), "#efe2bf", tron=False, vien=0.7)
    for z in (0.018, 0.030, 0.042):
        k.them(dich(hop(sx - 0.009, sy - 0.011, 0.0022), (0.004, 0, z)), "#bba67a", tron=False, vien=0)
    for z in (0.005, 0.058):
        k.them(dich(hop(sx, sy, 0.010), (0, 0, z)), "#33628f" if z > 0.03 else "#264f76", tron=False)
    k.them(dich(hop(0.014, sy, 0.056), (-sx / 2 + 0.004, 0, 0.0315)), "#264f76", tron=False, vien=0)
    t = 0.0640
    p = lambda w, h, x, y, m, dz: k.them(dich(hop(w, h, 0.001), (x, y, t + dz)), m, tron=False, vien=0)
    p(0.070, 0.190, 0.030, 0.020, MUC, 0.0)
    p(0.060, 0.180, 0.030, 0.020, GIAY, 0.0006)
    # hình triện trừu tượng, cố ý không phải chữ
    k.them(nam(mieng(elip(0.030, 0.062, 0.021, 0.021, 14), phang_z(t + 0.0022), 0, 1)), SON, vien=0)
    q = np.linspace(0, 1, 22)
    k.them(nam(net(np.c_[0.030 + (0.021 - 0.017 * q) * np.cos(9.4 * q), -0.022 + (0.021 - 0.017 * q) * np.sin(9.4 * q)], 0.007, phang_z(t + 0.0022), 0)), MUC, vien=0)
    k.them(nam(net(np.array([(0.012, -0.056), (0.030, -0.053), (0.048, -0.056)]), 0.006, phang_z(t + 0.0022), 0)), MUC, vien=0)
    for y in (-0.120, -0.060, 0.0, 0.060, 0.120):
        p(0.030, 0.006, -sx / 2 + 0.014, y, GIAY, 0.0006)
    p(0.005, 0.246, -sx / 2 + 0.029, 0, GIAY, 0.0008)
    return k


def chong_bai(n=16):
    k = Khoi()
    w, h, d = 0.150, 0.210, 0.0042
    for i in range(n):
        R = quay(0, 0, (bam("bai", i) - 0.5) * 7)
        o = ((bam("bx", i) - 0.5) * 0.007, (bam("by", i) - 0.5) * 0.007, d * (i + 0.5))
        k.them(dich(hop(w, h, d * 0.94), o, R), "#f4ead0" if i % 2 else "#d9caa4", tron=False, vien=0.8 if i in (0, n - 1) else 0)
    R, z = quay(0, 0, (bam("bai", n - 1) - 0.5) * 7), d * n + 0.0004
    tam = lambda u, v, noi=0: R @ np.array([u, v, 0]) + [(bam("bx", n - 1) - 0.5) * 0.007, (bam("by", n - 1) - 0.5) * 0.007, z + noi]
    chu_nhat = lambda a, b: np.array([(-a, -b), (a, -b), (a, b), (-a, b)])
    k.them(nam(mieng(chu_nhat(0.066, 0.096), tam, 0.0004, 1)), SON, vien=0)
    k.them(nam(mieng(chu_nhat(0.058, 0.088), tam, 0.0010, 1)), "#a52820", vien=0)
    k.them(nam(mieng(np.array([(0, -0.062), (0.040, 0), (0, 0.062), (-0.040, 0)]), tam, 0.0016, 1)), NGHE, vien=0)
    k.them(nam(mieng(np.array([(0, -0.044), (0.028, 0), (0, 0.044), (-0.028, 0)]), tam, 0.0022, 1)), "#a52820", vien=0)
    k.them(nam(mieng(elip(0, 0, 0.013, 0.013, 12), tam, 0.0028, 1)), NGHE, vien=0)
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        k.them(nam(mieng(elip(a * 0.044, b * 0.072, 0.007, 0.007, 8), tam, 0.0016, 1)), NGHE, vien=0)
    return k


def chen_tra():
    k = Khoi()
    k.them(tien([(0.022, 0), (0.026, 0.006), (0.040, 0.030), (0.046, 0.056), (0.041, 0.056), (0.036, 0.044)], 14), lambda t: "#a8662f" if t[2] > 0.043 and math.hypot(t[0], t[1]) < 0.034 else "#ece5cf", vien=0.8)
    return k


def dia_lac():
    k = Khoi()
    k.them(tien([(0.035, 0), (0.060, 0.008), (0.078, 0.020), (0.072, 0.020), (0.045, 0.012)], 16), "#7fa08c", vien=0.8)
    for i in range(9):
        a, r = bam("lac", i) * 6.28, 0.040 * math.sqrt(bam("lr", i))
        k.them(dich(bau(0.017, 0.010, 0.010, 7, 5), (r * math.cos(a), r * math.sin(a), 0.020 + 0.008 * (i % 3 == 0)), quay(0, 0, 360 * bam("lq", i))), "#d8a860", vien=0.5)
    return k


# ---------- mặt đất ----------

def mep_nui(a):
    """Bán kính mép đỉnh núi theo góc quanh (-3, -1)."""
    r = 7.6 + 0.35 * math.sin(3 * a + 1) + 0.22 * math.sin(7 * a) + 0.15 * math.sin(13 * a + 2)
    return r * (0.72 if 0 < (a % (2 * math.pi)) < math.pi else 1.0) if False else r * (1 - 0.40 * float(muot(-0.05, 0.75, math.sin(a))))


def mat_dat():
    k = Khoi()
    dat, dam, co = "#d9b679", "#c39d62", "#a9a35c"
    o = np.array([-3.0, -1.0])
    n = 72
    g = np.arange(n) * 2 * math.pi / n
    vong = lambda he, z, them=0.0: np.array([(o[0] + (mep_nui(a) * he + them) * math.cos(a), o[1] + (mep_nui(a) * he + them) * math.sin(a), z) for a in g])
    V, F = luoi_kin([vong(0.55, -5.0), vong(0.86, -2.2), vong(0.97, -0.9), vong(1.03, -0.28), vong(1.02, -0.05), vong(0.985, 0.0), vong(0.6, 0.0)], (*o, -5.0), (*o, 0.0))
    k.them((V, F), lambda t: dat if t[2] > -0.02 else co if t[2] > -0.1 else ("#a98d62" if int(math.atan2(t[1] + 1, t[0] + 3) * 9) % 2 else "#96794f"), vien=2.0)
    # dải cỏ ven mép
    for i in range(26):
        a = 2 * math.pi * (i + 0.6 * bam("co", i)) / 26
        r = mep_nui(a) * (0.90 + 0.05 * bam("cr", i))
        rx, ry = 0.55 + 0.6 * bam("cx", i), 0.22 + 0.2 * bam("cy", i)
        q = np.array([(1 + 0.12 * math.sin(5 * t + i) + 0.06 * math.sin(11 * t)) for t in np.arange(26) * 2 * math.pi / 26])
        e = elip(0, 0, rx, ry, 26) * q[:, None]
        d = a + math.pi / 2
        e = e @ np.array([[math.cos(d), math.sin(d)], [-math.sin(d), math.cos(d)]]) + o + r * np.array([math.cos(a), math.sin(a)])
        k.them(nam(mieng(e, phang_z(0.004 + 0.0004 * i), 0, 1)), pha(co, "#8f9a55", bam("cm", i)), vien=0)
    # mảng đất sẫm
    for i in range(16):
        x, y = -8.5 + 11.5 * bam("dx", i), -5.0 + 7.0 * bam("dy", i)
        if math.hypot(x, y) < 1.2 or math.hypot(x - SAN[0], y - SAN[1]) < SAN_R + 0.4:
            continue
        q = np.array([(1 + 0.15 * math.sin(3 * t + i) + 0.08 * math.sin(7 * t)) for t in np.arange(24) * 2 * math.pi / 24])
        e = elip(0, 0, 0.35 + 0.5 * bam("drx", i), 0.10 + 0.12 * bam("dry", i), 24) * q[:, None] + [x, y]
        k.them(nam(mieng(e, phang_z(0.003 + 0.0003 * i), 0, 1)), pha(dat, dam, 0.55), vien=0)
    # sân ra mắt: nền đá mài tròn, hai vành và nan
    k.them(dich(tien([(SAN_R + 0.02, -0.05), (SAN_R + 0.03, 0.015), (SAN_R, 0.030)], 56), (*SAN, 0)), "#e4d1a2", vien=1.4)
    z = 0.030
    for r, w in ((SAN_R - 0.13, 0.020), (SAN_R - 0.30, 0.012), (0.72, 0.014), (0.62, 0.008)):
        c = elip(*SAN, r, r, 72)
        k.them(nam(net(np.vstack([c, c[:2]]), w, phang_z(z + 0.0015), 0, False)), "#a98a58", vien=0)
    for i in range(16):
        a = 2 * math.pi * i / 16
        h = np.array([math.cos(a), math.sin(a)])
        k.them(nam(net(np.array([SAN + h * 0.72, SAN + h * (SAN_R - 0.30)]), 0.011, phang_z(z + 0.0012), 0, False)), "#bfa06c", vien=0)
    for i in range(16):  # hoa văn sóng mây quanh vành
        a = 2 * math.pi * (i + 0.5) / 16
        h, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        p = SAN + h * (SAN_R - 0.215)
        k.them(nam(net(cong([p - t * 0.16 - h * 0.03, p - t * 0.05 + h * 0.045, p + t * 0.05 - h * 0.02, p + t * 0.16 + h * 0.03], 4), 0.022, phang_z(z + 0.0015), 0)), "#b98f55", vien=0)
    return k


def da(khoa, co=1.0, det=0.62):
    """Tảng đá đẽo mặt."""
    k = Khoi()
    cu, khoi.CHI_TIET = khoi.CHI_TIET, 1  # đá luôn ít mặt
    V, F = bau(1, 1, 1, 7, 5)
    khoi.CHI_TIET = cu
    V = np.array([v * (0.82 + 0.36 * bam(khoa, "v", i)) for i, v in enumerate(V)]) * [1, 0.8, det]
    V[:, 2] = np.maximum(V[:, 2], -0.18)
    sang = ["#b7a387", "#a8937a", "#c4b194"]
    k.them((V * co, F), lambda t: sang[int(bam(khoa, round(float(t[0]), 3), round(float(t[1]), 3)) * 3)], tron=False, vien=min(1.6, 0.9 + co))
    return k


def bui_co(khoa, co=1.0):
    k = Khoi()
    for i in range(8):
        a = (bam(khoa, i) - 0.5) * 2.4
        l = co * (0.16 + 0.16 * bam(khoa, "l", i))
        x0 = (i - 3.5) * 0.016 * co
        V = np.array([(x0 - 0.011 * co, 0, 0), (x0 + 0.011 * co, 0, 0), (x0 + 0.5 * l * math.sin(a) + 0.007 * co, 0, 0.62 * l), (x0 + l * math.sin(a), 0, l * math.cos(a * 0.8)), (x0 + 0.5 * l * math.sin(a) - 0.007 * co, 0, 0.62 * l)])
        F = [(0, 1, 2, 4), (4, 2, 3)]
        n = len(V)
        V2 = np.vstack([V + [0, -0.004, 0], V + [0, 0.004, 0]])
        F2 = F + [tuple(reversed([j + n for j in f])) for f in F] + [(0, n, n + 1, 1), (1, n + 1, n + 2, 2), (2, n + 2, n + 3, 3), (3, n + 3, n + 4, 4), (4, n + 4, n, 0)]
        k.them(dich((V2, F2), (0, (bam(khoa, "y", i) - 0.5) * 0.05 * co, 0), quay(0, 0, (bam(khoa, "q", i) - 0.5) * 80)), ("#7f8a45", "#95994f", "#6d7a40")[i % 3], tron=False, vien=0.55)
    return k


def cay_thong():
    """Thông núi: thân vặn, tán xếp tầng dẹt, mọc từ khe đá."""
    k = Khoi()
    than = cong([(0, 0, -0.1), (0.10, 0, 0.5), (-0.08, 0.05, 1.05), (0.18, 0.02, 1.65), (0.10, 0, 2.25), (0.42, 0, 2.7)], 4)
    k.them(ong(than, np.linspace(0.17, 0.045, len(than)), 9), "#7a563a", vien=1.4)
    tan = [((0.55, 0, 2.86), 0.62), ((-0.10, 0.1, 2.52), 0.50), ((0.95, -0.05, 2.28), 0.52), ((-0.62, 0, 1.92), 0.58), ((0.72, 0.1, 1.62), 0.40)]
    goc = [(0.40, 0, 2.66), (0.10, 0, 2.25), (0.16, 0, 1.95), (0.06, 0, 1.40), (0.14, 0, 1.52)]
    for i, ((t, r), g) in enumerate(zip(tan, goc)):
        t, g = np.array(t), np.array(g)
        k.them(ong(cong([g, (g + t) / 2 + [0, 0, 0.03], t + [0, 0, -0.02]], 3), [0.05, 0.046, 0.042, 0.038, 0.034, 0.03, 0.025], 6), "#7a563a", vien=1.1)
        for j in range(5):  # tán: vài múi dẹt chồng nhau
            a = 2 * math.pi * j / 5 + i
            q = t + np.array([math.cos(a) * r * 0.50, math.sin(a) * r * 0.30, 0.0])
            k.them(dich(bau(r * 0.52, r * 0.42, r * 0.20, 12, 7), q), "#4d7a50" if j % 2 else "#44704b", vien=1.3)
        k.them(dich(bau(r * 0.58, r * 0.46, r * 0.24, 12, 7), t + [0, 0, r * 0.10]), "#5a8a58", vien=1.3)
        for j in range(4):  # nét lá kim
            x = (j - 1.5) * r * 0.32
            mm = lambda u, v, noi=0, t=t, r=r: t + np.array([u, -r * 0.47 * math.sqrt(max(0.02, 1 - (u / (r * 0.6)) ** 2)) - 0.02, r * 0.10 + v])
            k.them(net(np.array([(x, r * 0.02), (x + 0.03, r * 0.13)]), 0.016, mm, 0), "#2f5638", vien=0)
    return k


# ---------- nền giấy cắt ----------

NEN_TAM = np.array([-3.0, 0.0])
VIEN_XA = "#7d5c3c"


def the_dung(goc, R, z, V2F, noi=0.0):
    """Đặt miếng phẳng (u, v) dựng đứng ở phương vị goc (độ, 90 = +Y), quay mặt vào tâm."""
    V, F = V2F
    a = math.radians(goc)
    ra = np.array([math.cos(a), math.sin(a), 0])
    ngang = np.array([math.sin(a), -math.cos(a), 0])
    P = np.array([*NEN_TAM, z]) + ra * (R - noi) + V[:, :1] * ngang + V[:, 2:3] * np.array([0, 0, 1])
    return P, F


def mieng2(poly):
    """Đa giác bất kỳ thành một mặt trong (x, 0, z), nhìn từ -Y."""
    p = np.asarray(poly, float)
    from khoi import dien_tich

    if dien_tich(p) < 0:
        p = p[::-1]
    return np.c_[p[:, 0], np.zeros(len(p)), p[:, 1]], [tuple(range(len(p)))]


phang_xz = lambda u, v, noi=0.0: np.array([u, 0, v])


def cot_nui(khoa, w, h):
    """Cột đá vôi: đường viền gãy khúc, một sống núi chia sáng tối. Trả về (thân, mảng tối, mảng nhạt, các nét)."""
    B = lambda *q: bam(khoa, *q)
    n = 6
    trai, phai = [], []
    ngh = 0.16 * (B("ng") - 0.5) * w  # cả cột nghiêng nhẹ
    lech = lambda t: ngh * t * t
    for i in range(n + 1):
        t = i / n
        co = 0.50 * (1 - 0.58 * t**1.25)
        trai.append((lech(t) - w * (co + 0.075 * (B("t", i) - 0.5)), h * t * (0.86 + 0.08 * B("d"))))
        phai.append((lech(t) + w * (co + 0.075 * (B("p", i) - 0.5)), h * t * (0.76 + 0.16 * B("e"))))
        if i in (2, 4):  # gờ đá
            trai.append((trai[-1][0] + 0.055 * w, trai[-1][1] + 0.012 * h))
            phai.append((phai[-1][0] - 0.060 * w, phai[-1][1] + 0.015 * h))
    dinh = [(ngh - (0.10 + 0.05 * B(3)) * w, h * (0.93 + 0.04 * B(1))), (ngh - 0.02 * w, h), (ngh + (0.07 + 0.05 * B(4)) * w, h * (0.93 + 0.05 * B(2)))]
    than = trai + dinh + phai[::-1]
    song = [(-0.02 * w, h), (0.07 * w, h * 0.80), (-0.01 * w, h * 0.62), (0.10 * w, h * 0.42), (0.03 * w, h * 0.22), (0.09 * w, 0)]
    song = [(x + lech(y / h) + 0.05 * w * (B("s", i) - 0.5) * (i > 0), y) for i, (x, y) in enumerate(song)]
    toi = song + phai + [dinh[2]]
    i0 = 3
    nhat = [trai[i0], trai[i0 + 2], trai[-1], dinh[0], (lech(0.8) - 0.10 * w, h * 0.80), (lech(0.6) - 0.18 * w, h * 0.62), (-0.15 * w, h * 0.45)]
    nets = [song[:4], [(-0.26 * w, h * 0.58), (-0.22 * w, h * 0.42), (-0.28 * w, h * 0.27)], [(0.25 * w, h * 0.66), (0.21 * w, h * 0.50), (0.27 * w, h * 0.36)], [(lech(0.8) - 0.10 * w, h * 0.80), (lech(0.6) - 0.18 * w, h * 0.62), (-0.15 * w, h * 0.45)]]
    return than, toi, nhat, nets


def day_nui(k, R, ds, mau, z0, net_day):
    """ds: [(phương vị, rộng, cao, khoá)]. mau: (thân, tối, nhạt, nét)."""
    for i, (g, w, h, khoa) in enumerate(ds):
        than, toi, nhat, nets = cot_nui(khoa, w, h)
        lat = -1 if bam(khoa, "lat") > 0.80 else 1
        f = lambda p: np.asarray(p, float) * [lat, 1]
        r = R + 0.25 * i
        dat = lambda vf, noi, m: k.them(the_dung(g, r, z0, vf, noi), m, vien=0)
        dat(mieng2(f(than)), 0.0, mau[0])
        dat(mieng2(f(toi)), 0.03, mau[1])
        dat(mieng2(f(nhat)), 0.03, mau[2])
        for d in nets:
            dat(huong_truoc(net(f(d), net_day * 0.55, phang_xz, 0)), 0.06, mau[3])
        dat(huong_truoc(net(f(than), net_day, phang_xz, 0, False)), 0.07, mau[3])


def huong_truoc(vf):
    V, F = vf
    ra = []
    for f in F:
        a, b, c = (V[i] for i in f[:3])
        ra.append(f if np.cross(b - a, c - a)[1] < 0 else f[::-1])
    return V, ra


def may_cuon(khoa, w):
    """Mây cuộn: vành múi tròn, đuôi vuốt nhọn hai bên. Trả về (thân, bóng dưới, các nét xoáy)."""
    B = lambda *q: bam(khoa, *q)
    mui = [(-0.27, 0.030, 0.085), (-0.155, 0.075, 0.105), (0.0, 0.120 + 0.03 * B(1), 0.150), (0.15, 0.075, 0.105), (0.265, 0.030, 0.080)]
    if B("lat") > 0.5:
        mui = [(-x, y, r) for x, y, r in mui][::-1]
    xs = np.linspace(-0.345, 0.340, 90)
    tren = []
    for x in xs:
        z = max([y + math.sqrt(r * r - (x - cx) ** 2) for cx, y, r in mui if abs(x - cx) < r] + [0.012])
        tren.append((x, z))
    duoi = cong([(0.340, 0.012), (0.50, -0.012), (0.58, -0.002), (0.44, -0.040), (0.27, -0.050), (0.10, -0.030), (-0.06, -0.052), (-0.24, -0.034), (-0.40, -0.052), (-0.60, -0.020), (-0.47, 0.0), (-0.345, 0.012)], 5)[1:-1]
    than = np.vstack([tren, duoi]) * w
    bong = np.vstack([cong([(-0.36, 0.010), (-0.18, 0.020), (0.0, 0.040), (0.17, 0.018), (0.36, 0.010)], 5), duoi]) * w
    nets = []
    for cx, y, r in (mui[1], mui[2], mui[3]):
        s = 1 if cx <= 0 else -1
        t = np.linspace(0, 1, 26)
        a = math.pi * (0.10 if s > 0 else 0.90) + s * t * 3.5 * math.pi
        ban = r * (0.62 - 0.50 * t)
        nets.append(np.c_[cx + ban * np.cos(a), y + 0.10 * r + ban * np.sin(a)] * w)
    return than, bong, nets


def dat_may(k, g, R, z, w, khoa, nhat=0.0):
    than, bong, nets = may_cuon(khoa, w)
    m1, m2, m3 = (pha(x, "#f6d48c", nhat) for x in ("#f8ecd2", "#e6cfa3", "#8d6a45"))
    dat = lambda vf, noi, m: k.them(the_dung(g, R, z, vf, noi), m, vien=0)
    dat(mieng2(than), 0.0, m1)
    dat(mieng2(bong), 0.04, m2)
    for d in nets:
        dat(huong_truoc(net(d, w * 0.0085, phang_xz, 0)), 0.08, m3)
    dat(huong_truoc(net(np.vstack([than, than[:1]]), w * 0.0075, phang_xz, 0, False)), 0.09, m3)


def nen_troi():
    k = Khoi()
    # vòm trời chuyển sắc nghệ
    n = 48
    g = np.arange(n) * 2 * math.pi / n
    cao = [(-25, "#f8e6b8"), (-3, "#f8e6b8"), (3, "#f9dc9c"), (9, "#f6c86c"), (18, "#efb04a"), (32, "#e79b32"), (60, "#dd8c28"), (90, "#d98624")]
    V, F, C = [], [], []
    for z, m in cao:
        r = 95
        V += [(NEN_TAM[0] + r * math.cos(a), NEN_TAM[1] + r * math.sin(a), z) for a in g]
    for i in range(len(cao) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            F.append((a, a + n, b + n, b))
    k0 = len(k.F)
    k.them((np.array(V, float), F), "#ffffff", vien=0)
    k.mau_dinh = {k0 + i * n + j: (cao[i][1], cao[i + 1][1], cao[i + 1][1], cao[i][1]) for i in range(len(cao) - 1) for j in range(n)}
    return k


def nen_nui():
    k = Khoi()
    tang = [  # xa -> gần
        (62, 15, ("#ecc98a", "#e3ba79", "#f1d59d", "#c99f63"), 0.10, (9, 17), (12, 24), -7),
        (46, 13, ("#dcb47c", "#cb9e69", "#e8c691", "#a97b4d"), 0.13, (7, 13), (10, 21), -7),
        (33, 11, ("#c79f70", "#ad835a", "#d8b587", "#83603f"), 0.15, (5, 9.5), (6, 16), -7),
    ]
    for t, (R, n, mau, nd, (w0, w1), (h0, h1), z0) in enumerate(tang):
        ds = []
        for i in range(n):
            g = -35 + 250 * (i + 0.15 + 0.7 * bam("nui", t, i)) / n
            hh = bam("nh", t, i)
            # chừa khoảng trời thoáng trước sân ra mắt và trước bàn
            che = max(math.exp(-(((g - 99) / 13) ** 2)), math.exp(-(((g - 62) / 11) ** 2)))
            h = (h0 + (h1 - h0) * hh) * (1 - (0.50 if t == 2 else 0.30) * che)
            ds.append((g, w0 + (w1 - w0) * bam("nw", t, i), h - z0, f"n{t}-{i}"))
        ds.sort(key=lambda q: -q[2])
        day_nui(k, R, ds, mau, z0, nd)
    return k


def nen_may():
    k = Khoi()
    # biển mây: dải sương trước mỗi lớp núi
    for t, (R, z, bien, mau, vien_m) in enumerate([(58, 0.6, 1.3, "#f6dfae", "#e4c081"), (42, -0.3, 1.2, "#f7e4bb", "#dcb67a"), (29, -1.6, 1.0, "#f8ead0", "#c9a068"), (21, -3.2, 0.9, "#faf0da", "#b58c5a")]):
        dg = 250 / 180
        mui, g0 = [], -38.0
        while g0 < 218:  # múi mây chồng nhau, to nhỏ xen kẽ
            r_ = (3.2 + 5.0 * bam("mui", t, len(mui))) * (1.0 if len(mui) % 3 else 1.7)
            mui.append((g0, r_, z + bien * (1.1 * bam("muiz", t, len(mui)) - 0.35)))
            g0 += r_ * 1.25
        bk = R * math.pi / 180
        dinh = []
        for i in range(721):
            g = -35 + i * 250 / 720
            zz = max(zc - 0.55 * r_ * bk + 0.55 * r_ * bk * 2 * math.sqrt(1 - ((g - gc) / r_) ** 2) * 0.5 + 0.0 for gc, r_, zc in mui if abs(g - gc) < r_)
            dinh.append((g, zz))
        P = lambda g, r, z: (NEN_TAM[0] + r * math.cos(math.radians(g)), NEN_TAM[1] + r * math.sin(math.radians(g)), z)
        V = [P(g, R, -14) for g, _ in dinh] + [P(g, R, z1) for g, z1 in dinh]
        n = len(dinh)
        k.them((np.array(V), [(i, i + n, i + 1 + n, i + 1) for i in range(n - 1)]), mau, vien=0)
        w = 0.0035 * R
        V = [P(g, R - 0.05, z1 - w) for g, z1 in dinh] + [P(g, R - 0.05, z1 + w * 0.3) for g, z1 in dinh]
        k.them((np.array(V), [(i, i + n, i + 1 + n, i + 1) for i in range(n - 1)]), vien_m, vien=0)
        for j, (gc, r_, zc) in enumerate(mui):  # nét xoáy trong các múi lớn
            if j % 3 or not -30 < gc < 210:
                continue
            q = np.linspace(0, 1, 30)
            a_ = math.pi * 0.95 - q * 3.3 * math.pi
            ban = 0.42 * r_ * bk * (1 - 0.86 * q)
            V, F = huong_truoc(net(np.c_[ban * np.cos(a_), 0.55 * ban * np.sin(a_)] * [1, 1.15], w * 0.9, phang_xz, 0))
            k.them(the_dung(gc, R, zc - 0.50 * r_ * bk, (V, F), 0.12), vien_m, vien=0)
    for i, (g, R, z, w) in enumerate([(116, 41, 13.0, 19), (74, 45, 15.5, 20), (95, 55, 17.5, 13), (44, 38, 10.0, 15), (143, 38, 11.0, 16), (12, 38, 13, 14), (172, 38, 14, 14), (59, 34, 6.6, 7), (103, 30, 5.6, 5.5), (-14, 34, 11, 12), (198, 34, 11, 12)]):
        dat_may(k, g, R, z, w, f"may{i}", 0.18 if R > 41 else 0.0)
    return k


# ---------- bày biện: (tên, hàm, vị trí, xoay z, cỡ) ----------

def bay_bien():
    ds = [("ban", ban_tra(), (0, 0, 0), 0, 1), ("bi_kip", bi_kip(), (-0.13, 0.02, BAN_CAO), 9, 1), ("chong_bai", chong_bai(), (0.20, 0.03, BAN_CAO), -12, 1),
          ("dia_lac", dia_lac(), (0.04, 0.30, BAN_CAO), 0, 1)]
    for ma, g in GOC_GHE.items():
        x, y = ghe(ma)
        ds.append((f"ghe_{ma}", ghe_dau(), (x, y, 0), huong_vao_ban(ma), 1))
        a = math.radians(g - 13)
        ds.append((f"chen_{ma}", chen_tra(), (0.50 * math.cos(a), 0.50 * math.sin(a), BAN_CAO), 0, 1))
    for i, (x, y, co) in enumerate([(-8.6, 1.6, 0.55), (-9.1, 0.7, 0.32), (-4.4, 2.35, 0.42), (-3.7, 2.55, 0.26), (1.9, 2.15, 0.50), (2.55, 1.6, 0.28), (3.2, -0.9, 0.36), (2.9, -3.6, 0.62), (-2.6, -4.6, 0.55), (-3.4, -4.9, 0.30), (-9.3, -3.0, 0.5),
                                    (-0.7, 2.75, 0.24), (1.75, -1.75, 0.09), (-1.75, -1.55, 0.08), (-3.3, -1.7, 0.10), (2.0, 0.5, 0.10), (-7.9, -2.2, 0.12), (0.6, 2.0, 0.10)]):
        ds.append((f"da_{i}", da(f"da{i}", co), (x, y, 0), 60 * bam("dq", i), 1))
    for i, (x, y, co) in enumerate([(-8.1, 1.45, 1.4), (-4.9, 2.2, 1.2), (1.4, 2.25, 1.3), (2.75, 1.25, 1.2), (2.9, -1.2, 1.1), (2.4, -3.3, 1.5), (-2.0, -4.4, 1.4), (-8.7, -2.7, 1.3), (-1.15, 2.6, 1.0), (-3.2, 2.4, 1.0), (0.2, 2.7, 1.1),
                                    (1.95, -1.6, 0.7), (-1.95, -1.4, 0.7), (-7.0, 2.0, 1.0), (-2.5, 1.8, 0.7), (2.2, 0.75, 0.8), (-9.2, 0.2, 1.1)]):
        ds.append((f"co_{i}", bui_co(f"co{i}", co), (x, y, 0), 0, 1))
    ds.append(("thong_1", cay_thong(), (-8.35, 1.25, 0), 0, 1.15))
    ds.append(("thong_2", cay_thong(), (2.55, 2.05, 0), 180, 1.0))
    return ds
