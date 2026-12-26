"""Năm đại hiệp: một hàm dựng, một bộ xương, khác nhau ở tham số và phụ kiện. Thuần numpy, trả về các Khoi.

Tỉ lệ và nét mặt theo art/concept/phong-cach-a.png; đồ bựa theo nhan-vat-nam-b.png. Đơn vị mét, mặt quay về -Y, cao khoảng 1,3 m.
"""
import math

import numpy as np

import khoi
from khoi import (GIAY, LAM, LUC, MUC, NGHE, SON, Khoi, bam, bau, cong, day_canh, dich, don_vi, dun, elip, hop, luoi_kin, mieng, muot, net,
                  ong, pha, quay, quay_giua, so_canh, tien)
from xuong import DAU

TRANG = "#fbf5e6"
BAC = "#e6e4dc"
XA_CAP = "#e3d6b8"

# phong: bụng phệ đẩy ra trước mấy mét · ho_bung: áo ngắn hở bụng · dep: chân nào đi dép lê · dat: chân nào đi đất
# may: (rộng, nghiêng độ, nâng) · mi: mắt mở tới đâu (0 khép, 1 mở hết) · tron: con ngươi lệch
PHAI = {
    "rua": dict(ten="Phái Rùa Núi", tep="rua-nui", ao=LUC, lot="#e9dfc4", dai="#2c5a45", quan="#37704f", giay="#3a332f", co_tay=XA_CAP,
                da="#e9b98a", toc="#3d3029", beo=1.12, dau=1.03, may=(0.034, 6, -0.004), mi=0.42, tron=(0.004, -0.004), ho_bung=True, dep="LR"),
    "dong_nat": dict(ten="Bang Đồng Nát", tep="dong-nat", ao="#c46a2d", lot="#8f4a22", dai="#5a3a28", quan="#b65f27", giay="#8a5a34", co_tay=None,
                     da="#dba06c", toc="#2e2830", beo=1.02, dau=1.0, may=(0.042, 24, -0.014), mi=0.56, tron=(0.006, 0.0)),
    "lang": dict(ten="Hội Lang Vườn", tep="lang-vuon", ao="#efe7d3", lot="#2f8f8a", dai="#2f8f8a", quan="#d5ccb4", giay="#4a4a50", co_tay=None,
                 da="#ebbd92", toc="#ecebe5", beo=1.0, dau=1.0, may=(0.030, -14, 0.010), mi=0.30, tron=(0.0, 0.0), dai_ao=True, ru=0.085),
    "tra_da": dict(ten="Lầu Trà Đá", tep="tra-da", ao=LAM, lot="#dfe3e2", dai="#1f3d5e", quan="#454a57", giay="#22293a", co_tay=None,
                   da="#f0c69c", toc="#2a2735", beo=0.94, dau=0.98, may=(0.030, 10, 0.004), mi=0.44, tron=(0.016, 0.0), ru=0.055, phong=0.075),
    "tieu_cuc": dict(ten="Tiêu Cục Giao Nhầm", tep="giao-nham", ao=SON, lot="#ecd9b0", dai="#4a2f28", quan="#b52e26", giay="#3a3338", co_tay=None,
                     da="#e2a878", toc="#2b2630", beo=1.0, dau=1.0, may=(0.040, 15, -0.012), mi=0.50, tron=(-0.004, 0.0), dep="R", dat="L"),
}

# ---------- mặt cong gốc ----------

TAM_DAU = np.array([0, 0, 1.03])
DA_U = np.array([0.224, 0.220, 0.236])


def mat_huong(d, noi=0.0):
    """Tia từ tâm đầu theo hướng d gặp mặt đầu (khối vuông bo tròn, cằm thon)."""
    d = don_vi(d)
    r = float(np.sum(np.abs(d / DA_U) ** 2.9)) ** (-1 / 2.9)
    q = d * (r + noi)
    t = float(muot(-0.04, -0.22, q[2]))
    q[0] *= 1 - 0.20 * t
    if q[1] > 0:
        q[1] *= 1 - 0.18 * t
    return TAM_DAU + q


def mat_goc(a, e, noi=0.0):
    return mat_huong([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)], noi)


MAT = 0.68  # cỡ nét mặt


def mat_dau(u, v, noi=0.0):
    """Toạ độ nét mặt nhìn từ trước: u sang +X, v lên trên, gốc giữa mặt."""
    return mat_huong([u * MAT, -0.215, v * MAT], noi)


Z_VAI = 0.725
SAU_THAN = 0.84


def ho_so_than(dai_ao):
    duoi = [(0.100, 0.220), (0.17, 0.213), (0.26, 0.202)] if dai_ao else [(0.285, 0.212), (0.33, 0.200)]
    return duoi + [(0.38, 0.184), (0.43, 0.170), (0.47, 0.170), (0.56, 0.180), (0.66, 0.178), (0.725, 0.150), (0.765, 0.105), (0.80, 0.078)]


def r_than(z, c):
    zs, rs = zip(*ho_so_than(c.get("dai_ao")))
    return float(np.interp(z, zs, rs)) * (1 + (c["beo"] - 1) * float(muot(0.78, 0.60, z)))


def phinh(V, c):
    """Đẩy phần trước của thân áo ra thành cái bụng (kênh `phong` của phái). Không khai báo thì giữ nguyên."""
    V, b = np.array(V, float), c.get("phong", 0.0)
    if not b:
        return V
    x, y, z = V.T
    truoc = np.clip(-y / np.maximum(np.hypot(x, y), 1e-6), 0, 1) ** 1.5
    V[:, 1] -= b * truoc * np.exp(-(((z - 0.515) / np.where(z > 0.515, 0.095, 0.070)) ** 2))
    return V


def mat_than(c):
    """Mặt thân áo: u là góc nhân 0.19 m, v là cao độ z."""

    def m(u, v, noi=0.0):
        a, r = u / 0.19, r_than(v, c) + noi
        return phinh([[math.sin(a) * r, -math.cos(a) * r * SAU_THAN, v]], c)[0]

    return m


# ---------- trọng số ----------

def w_than(p):
    x, y, z = p
    t = float(muot(0.40, 0.48, z))
    con = 1 - t
    dui = 0.85 * float(muot(0.42, 0.30, z)) * con * (1 - 0.80 * float(muot(0.0, 0.11, y)))  # vạt sau rủ, không theo đùi
    ong_ = float(muot(0.24, 0.13, z))
    ben = float(muot(-0.09, 0.09, x))
    return {"than": t, "dui_L": dui * ben * (1 - ong_), "dui_R": dui * (1 - ben) * (1 - ong_), "ong_L": dui * ben * ong_, "ong_R": dui * (1 - ben) * ong_, "vay": con - dui}


def w_tay(b, sau_ru):
    s = 1 if b == "L" else -1

    def w(p):
        x = p[0] * s
        a = float(muot(0.115, 0.175, x))
        c = float(muot(0.275, 0.355, x))
        ru = float(muot(0.03, 0.03 + sau_ru, Z_VAI - p[2])) * float(muot(0.34, 0.43, x)) if sau_ru > 0.03 else 0.0
        return {"than": 1 - a, f"tay_tren_{b}": a * (1 - c), f"tay_duoi_{b}": a * c * (1 - ru), f"tay_ao_{b}": a * c * ru}

    return w


# ---------- thân chung ----------

def than_chung(k, c):
    dai_ao, toi, dam = c.get("dai_ao"), pha(c["ao"], MUC, 0.55), pha(c["ao"], MUC, 0.20)
    m, hs = mat_than(c), ho_so_than(c.get("dai_ao"))
    z0 = hs[0][0]
    cac_z = [z for z, _ in hs]
    if dai_ao:  # áo dài cần đủ vòng để vạt uốn theo gối cùng nhịp với viền ngọc dán trên nó
        cac_z = sorted({*cac_z, *(round(z, 3) for z in np.linspace(z0, 0.40, 8)[1:-1])})
    vong = [(r_than(z0, c) * 0.86, z0 + 0.012)] + [(r_than(z, c), z) for z in cac_z]
    if c.get("phong"):
        vong = vong[:-1] + [(r_than(z, c), z) for z in (0.515, 0.61)] + vong[-1:]
        vong = vong[:1] + sorted(vong[1:], key=lambda q: q[1])
    V, F = tien(vong, 22, SAU_THAN)
    k.them((phinh(V, c), F), lambda t: toi if t[2] < z0 + 0.010 and math.hypot(t[0], t[1]) < r_than(z0, c) * 0.92 else c["ao"], w_than)
    # yếm trong ở cổ
    k.them(mieng([(-0.05, 0.795), (0.05, 0.795), (0.0, 0.70)], m, 0.003, 2), "#efe6cf", w_than, vien=0)
    # vạt chéo
    for s, noi in ((-1, 0.004), (1, 0.010)):
        d = cong([(s * 0.085, 0.795), (s * 0.075, 0.735), (-s * 0.015, 0.62), (-s * 0.115, 0.48)], 5)
        if c.get("ho_bung"):
            d = d[d[:, 1] > 0.600]
        k.them(net(d, 0.054, m, noi, False), MUC, w_than, vien=0)
        k.them(net(d, 0.036, m, noi + 0.003, False), c["lot"] if dai_ao or c["tep"] != "rua-nui" else dam, w_than, vien=0)
    # đường vạt áo dưới đai, chạy xuống gấu
    if dai_ao:
        for s in (-1, 1):
            d = cong([(s * 0.045, 0.40), (s * 0.055, 0.25), (s * 0.07, 0.115)], 6)
            k.them(net(d, 0.052, m, 0.008, False), MUC, w_than, vien=0)
            k.them(net(d, 0.034, m, 0.012, False), c["lot"], w_than, vien=0)
    else:
        k.them(net(cong([(-0.07, 0.40), (-0.085, 0.34), (-0.09, z0 + 0.004)], 4), 0.011, m, 0.004, False), MUC, w_than, vien=0)
    # gấu áo sẫm
    g = np.linspace(-math.pi, math.pi, 45) * 0.19
    k.them(net(np.c_[g, np.full(45, z0 + 0.016)], 0.026, m, 0.0065 if dai_ao else 0.0045, False), c["lot"] if dai_ao else dam, w_than, vien=0)
    # nếp áo
    nep = [(-0.17, 0.395, 0.33), (0.10, 0.395, 0.32), (0.19, 0.395, 0.34), (-0.13, 0.52, 0.475), (0.15, 0.55, 0.478), (0.40, 0.395, 0.33), (-0.40, 0.395, 0.33)]
    if dai_ao:
        nep += [(-0.15, 0.30, 0.12), (0.17, 0.32, 0.14), (0.0, 0.26, 0.10), (0.32, 0.30, 0.12), (-0.32, 0.30, 0.12)]
    if c.get("ho_bung"):
        nep = [q for q in nep if q[1] < 0.45]
        bung_phe(k, c, dam)
    for u, a, b in nep:
        k.them(net(cong([(u, a), (u * 1.03 + 0.006, (a + b) / 2), (u * 1.08, b)], 3), 0.0085, m, 0.0045), MUC, w_than, vien=0)
    # đai lưng: vật liệu riêng "dai_lung" để web đổi màu
    r = lambda z: r_than(z, c)
    V, F = tien([(r(0.40) * 0.9, 0.398), (r(0.405) + 0.012, 0.404), (r(0.44) + 0.016, 0.435), (r(0.47) + 0.012, 0.468), (r(0.47) * 0.9, 0.474)], 22, SAU_THAN)
    k.them((phinh(V, c), F), "#ffffff", w_than, vl=1)
    for z in (0.424, 0.448):
        k.them(net(np.c_[np.linspace(-0.26, 0.26, 13), z + 0.004 * np.sin(np.linspace(0, 9, 13))], 0.0065, m, 0.018), MUC, w_than, vien=0)
    y = float(m(0, 0.435, 0.0)[1]) - 0.018
    k.them(dich(bau(0.030, 0.020, 0.028, 8, 6), (0.055, y, 0.435)), "#ffffff", "hong", vl=1)
    w_dai = lambda p: {"hong": 1 - float(muot(0.43, 0.38, p[2])), "dai": float(muot(0.43, 0.38, p[2]))}
    for dx, dai in ((-0.016, 0.150), (0.020, 0.115)):
        d = np.array([(0.055, y - 0.004, 0.43), (0.055 + dx, y - 0.026, 0.38), (0.055 + dx * 1.5, y - 0.040, 0.43 - dai)])
        k.them(ong(d, [0.012, 0.018, 0.021], 6, 0.35), "#ffffff", w_dai, vien=0.8, vl=1)
    # cổ
    k.them(tien([(0.070, 0.74), (0.066, 0.86)], 10), c["da"], "dau", vien=0)
    ru = c.get("ru", 0.022)
    for b, s in (("L", 1), ("R", -1)):
        # tay áo: vai tròn, bắp phồng nhẹ, cổ tay loe; đáy rủ sâu theo tham số ru
        hang = [(0.075, 0.060, 0.070), (0.125, 0.078, 0.082), (0.20, 0.076, 0.080), (0.275, 0.070, 0.074), (0.315, 0.070, 0.074 + ru * 0.3), (0.38, 0.068, 0.070 + ru * 0.8),
                (0.435, 0.070, 0.068 + ru), (0.441, 0.058, 0.056 + ru), (0.395, 0.040, 0.042 + ru * 0.6)]
        n, vg = so_canh(12), []
        g = np.arange(n) * 2 * math.pi / n
        for x, tr, du in hang:
            vg.append(np.c_[np.full(n, x), tr * 0.92 * np.cos(g), Z_VAI + np.where(np.sin(g) > 0, tr, du) * np.sin(g)])
        V, F = luoi_kin(vg, (0.065, 0, Z_VAI), (0.385, 0, Z_VAI))
        mau = []
        for i in range(len(F)):
            h = (i - n) // n if i >= n else -1
            mau.append(toi if h >= 6 else (c["lot"] if dai_ao else dam) if h == 5 else c["ao"])
        V = V * np.array([s, 1, 1])
        if s < 0:
            F = [f[::-1] for f in F]
        it = iter(mau)
        k.them((V, F), lambda t, it=it: next(it), w_tay(b, ru))
        # cẳng tay, bàn tay: nắm đấm, khối ngón, ngón cái
        bt = f"ban_tay_{b}"
        k.them(ong([(s * 0.39, 0, Z_VAI), (s * 0.44, 0, Z_VAI), (s * 0.49, 0, Z_VAI)], [0.036, 0.034, 0.032], 8), c["co_tay"] or c["da"], f"tay_duoi_{b}", vien=0.7)
        k.them(dich(bau(0.047, 0.040, 0.045, 10, 7), (s * 0.512, 0, Z_VAI)), c["da"], bt)
        for i in range(3):  # đốt ngón gập
            k.them(dich(bau(0.015, 0.022, 0.014, 6, 5), (s * 0.545, -0.012, Z_VAI + 0.024 - 0.024 * i)), c["da"], bt, vien=0.55)
        k.them(dich(bau(0.028, 0.017, 0.017, 7, 5), (s * 0.512, -0.040, Z_VAI + 0.024), quay(0, -s * 25, 0)), c["da"], bt, vien=0.6)
        # quần phồng, xà cạp, giày vải
        x = s * 0.085
        w_chan = lambda p, b=b: {f"dui_{b}": 1 - float(muot(0.245, 0.165, p[2])), f"ong_{b}": float(muot(0.245, 0.165, p[2]))}
        k.them(ong([(x, 0, 0.40), (x, 0, 0.335), (x, 0, 0.265), (x, -0.002, 0.205), (x, 0, 0.165), (x, 0, 0.145), (x, 0, 0.140)], [0.060, 0.086, 0.090, 0.088, 0.076, 0.056, 0.040], 10), c["quan"], w_chan)
        k.them(ong([(x, 0, 0.17), (x, 0, 0.11), (x, 0, 0.055)], [0.045, 0.043, 0.040], 9), XA_CAP, f"ong_{b}", vien=0.9)
        for z, ng in ((0.125, 10), (0.098, -8), (0.074, 9)):  # vòng quấn
            V, F = ong([(0.0455 * math.cos(a), 0.0455 * math.sin(a), 0.0455 * math.cos(a) * math.tan(math.radians(ng))) for a in np.linspace(0, 2 * math.pi, 13)], 0.0032, 4)
            k.them(dich((V, F[4:-4]), (x, 0, z)), MUC, f"ong_{b}", vien=0)
        bc = f"ban_chan_{b}"
        if b in c.get("dep", "") + c.get("dat", ""):
            chan_tran(k, c, x, bc, b in c.get("dep", ""))
            continue
        k.them(dich(bau(0.052, 0.088, 0.040, 10, 6), (x, -0.030, 0.040)), c["giay"], bc)
        k.them(dich(bau(0.054, 0.091, 0.013, 10, 4), (x, -0.031, 0.013)), "#e9dfc6", bc, vien=0.7)


def bung_phe(k, c, dam):
    """Áo ngắn cũn: bụng phệ thòi ra giữa gấu áo và đai lưng, lòi rốn."""
    tam, R = np.array([0, -0.075, 0.520]), np.array([0.174, 0.176, 0.085])
    V, F = bau(*R, 14, 7)
    F = [f for f in F if min(V[i][1] for i in f) < 0.035]  # nửa sau chìm trong áo
    k.them(dich((V, F), tam), c["da"], w_than)

    def m(u, v, noi=0.0):  # mặt bụng nhìn từ trước
        t = max(0.0, 1 - (u / R[0]) ** 2 - (v / R[2]) ** 2)
        return tam + [u, -R[1] * math.sqrt(t) - noi, v]

    k.them(mieng(elip(0, -0.010, 0.017, 0.013, 8), m, 0.003, 1), MUC, w_than, vien=0)
    k.them(mieng(elip(0.002, -0.013, 0.008, 0.006, 6), m, 0.005, 1), pha(c["da"], "#c0563f", 0.55), w_than, vien=0)
    nhan = pha(c["da"], MUC, 0.45)
    k.them(net(cong([(-0.030, 0.010), (0, 0.018), (0.030, 0.010)], 3), 0.007, m, 0.003), nhan, w_than, vien=0)
    k.them(net(cong([(-0.075, -0.040), (0, -0.052), (0.075, -0.040)], 4), 0.009, m, 0.003), nhan, w_than, vien=0)
    # gấu áo cong lên trên bụng
    a = np.linspace(-1.45, 1.45, 12)
    than = mat_than(c)
    vien_ = np.array([than(0.19 * g, 0.500 + 0.092 * math.cos(g) ** 0.8, 0.0) for g in a])
    for noi, rong, mau in ((0.010, 0.046, MUC), (0.015, 0.030, dam)):
        V, G = [], []
        for i, p in enumerate(vien_):
            h = don_vi(p * [1, 1, 0])
            q = p + h * (noi + 0.028 * math.cos(a[i]) ** 2)
            V += [q - [0, 0, rong / 2] + h * 0.006, q + [0, 0, rong / 2]]
        for i in range(len(a) - 1):
            G.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        k.them((np.array(V), G), mau, w_than, vien=0)


def chan_tran(k, c, x, bc, dep):
    """Bàn chân trần năm ngón; dep=True thì xỏ thêm dép lê."""
    len_ = 0.016 if dep else 0.0
    k.them(dich(bau(0.046, 0.076, 0.033, 10, 6), (x, -0.024, 0.034 + len_)), c["da"], bc)
    s = 1 if x > 0 else -1
    for i in range(5):  # ngón cái ở phía trong
        to = (0.017, 0.013, 0.012, 0.011, 0.010)[i]
        k.them(dich(bau(to, to * 1.25, to, 5, 4), (x - s * (0.030 - 0.0165 * i), -0.100 + 0.0045 * i * i * 0.5, 0.017 + len_)), c["da"], bc, vien=0.55 if i == 0 else 0)
    if dep:
        k.them(dich(bau(0.062, 0.104, 0.013, 10, 4), (x, -0.036, 0.012)), "#7a5437", bc, vien=0.9)
        for y0, y1 in ((-0.078, -0.036),):  # quai ngang mu bàn chân
            for noi, le, mau in ((0.006, 0.006, MUC), (0.010, 0.0, "#4a3226")):
                V, G = [], []
                g = np.linspace(math.pi, 0, 8)
                for t in g:
                    for y in (y0 - le, y1 + le):
                        q = math.sqrt(max(0.05, 1 - ((y + 0.024) / 0.076) ** 2))
                        V.append((x + (0.046 * q + noi) * math.cos(t), y, 0.030 + len_ + (0.033 * q + noi) * math.sin(t)))
                G = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(g) - 1)]
                k.them((np.array(V), G), mau, bc, vien=0)


# ---------- đầu, tóc ----------

def dau_chung(k, c):
    n, tang = so_canh(24), so_canh(14)
    g = np.arange(n) * 2 * math.pi / n
    vong = [np.array([mat_goc(a, -math.pi / 2 + math.pi * t / tang) for a in g]) for t in range(1, tang)]
    k.them(luoi_kin(vong, mat_goc(0, -math.pi / 2), mat_goc(0, math.pi / 2)), c["da"], "dau", vl=2)
    for s in (-1, 1):  # tai
        p = mat_goc(s * math.pi / 2, -0.10)
        k.them(dich(bau(0.026, 0.038, 0.058, 8, 6), p + [s * 0.006, 0.012, 0], quay(0, s * 10, s * 18)), c["da"], "dau", vl=2)
        k.them(dich(bau(0.012, 0.018, 0.032, 6, 4), p + [s * 0.022, -0.006, 0.002], quay(0, s * 10, s * 18)), pha(c["da"], MUC, 0.30), "dau", vien=0, vl=2)
    # mũi: sống và đầu mũi
    d = [mat_dau(0, 0.02, -0.010), mat_dau(0, -0.025, 0.010), mat_dau(0, -0.070, 0.020), mat_dau(0, -0.085, 0.006)]
    k.them(ong(d, [0.010, 0.016, 0.024, 0.014], 8), c["da"], "dau", vien=0.40, vl=2)


def toc(k, c, chan_toc, day=0.016, mau=None):
    """Mũ tóc chải ngược. chan_toc(góc) -> góc nâng của chân tóc (rad)."""
    n, vong = so_canh(24), []
    g = np.arange(n) * 2 * math.pi / n
    hang = [(0, -0.03), (0, day * 0.6)] + [(t, float(np.interp(t, [0, 0.1, 0.35, 0.65, 0.88], [day * 0.8, day, day * 1.25, day * 1.3, day]))) for t in ([0.08, 0.20, 0.35, 0.50, 0.65, 0.80, 0.91] if khoi.CHI_TIET == 1 else np.linspace(0.06, 0.94, 10))]
    for t, noi in hang:
        v = []
        for a in g:
            a2 = (a + math.pi) % (2 * math.pi) - math.pi
            e0 = chan_toc(a2)
            v.append(mat_goc(a2, e0 + (math.pi / 2 - e0) * t, noi))
        vong.append(np.array(v))
    k.them(luoi_kin(vong, TAM_DAU + [0, 0, 0.05], mat_goc(0, math.pi / 2, day)), mau or c["toc"], "dau")
    # nét chải
    sang = pha(mau or c["toc"], "#ffffff", 0.22) if not mau else "#a9a8a6"
    mg = lambda u, v, noi=0: mat_goc(u, v, noi)
    for a in (-1.1, -0.55, 0.0, 0.5, 1.15):
        e0 = chan_toc(a) + 0.10
        k.them(net(cong([(a, e0), (a * 0.92, e0 + (1.35 - e0) * 0.45), (a * 0.7, e0 + (1.35 - e0) * 0.8)], 4), 0.030, mg, day * 1.3 + 0.0035), sang, "dau", vien=0)


def bui(k, mau, day_buoc, cao=0.0, to=1.0, tram=None, dai_buoc=False):
    """Búi tóc trên đỉnh đầu, dây buộc, trâm cài. cao: kéo dài thân búi."""
    O = np.array([0, 0.025, 1.262])
    R = quay(-6)
    T = lambda vf: dich(vf, O, R)
    k.them(T(tien([(0.085 * to, -0.03), (0.062 * to, 0.012), (0.052 * to, 0.030), (0.054 * to, 0.034 + cao), (0.082 * to, 0.062 + cao), (0.090 * to, 0.098 + cao), (0.072 * to, 0.136 + cao), (0.034 * to, 0.156 + cao)], 12)), mau, "mu")
    k.them(T(tien([(0.045 * to, 0.010), (0.066 * to, 0.012), (0.067 * to, 0.034 + cao * 0.6), (0.045 * to, 0.038 + cao * 0.6)], 12)), day_buoc, "mu", vien=0.8)
    for a in (-0.6, 0.5):  # nét tóc trên búi
        q = lambda u, v, noi=0: (T((np.array([[math.sin(u) * (0.088 * to + noi), -math.cos(u) * (0.088 * to + noi), v + cao]]), [])))[0][0]
        k.them(net(cong([(a, 0.068), (a * 0.8, 0.095), (a * 0.5, 0.120)], 3), 0.05 * 0.2, q, 0.003), pha(mau, "#ffffff" if mau != BAC and mau != "#ecebe5" else MUC, 0.25), "mu", vien=0)
    if tram:
        k.them(T(ong([(-0.150, 0, 0.026 + cao * 0.5), (0.150, 0, 0.044 + cao * 0.5)], [0.006, 0.008], 6)), tram, "mu", vien=0.7)
        k.them(T(dich(bau(0.018, 0.018, 0.018, 7, 5), (-0.158, 0, 0.026 + cao * 0.5))), tram, "mu", vien=0.7)
    if dai_buoc:
        for x, z in ((0.10, 0.015), (0.085, -0.045)):
            d = [(0.045, 0.02, 0.022), (0.075, 0.03, 0.03), (0.045 + x, 0.04, z)]
            k.them(T(ong(d, [0.008, 0.016, 0.020], 6, 0.35)), day_buoc, "mu", vien=0.7)


# ---------- nét mặt ----------

NET_MAT = ("thuong", "nham", "giat_minh", "cuoi", "lem_muoi")


def ve_mat(ma, kieu="thuong"):
    """Lớp mắt mày miệng dán ngoài đầu. Đổi nét mặt = bật lưới khác."""
    c, k = PHAI[ma], Khoi()

    def d(poly, noi, mau, vong=2):
        k.them(mieng(poly, mat_dau, noi, vong), mau, "dau", vien=0)

    def n(diem, rong, noi=0.010, mau=MUC, vuot=True):
        k.them(net(cong(diem, 4), rong, mat_dau, noi, vuot), mau, "dau", vien=0)

    nhan = pha(c["da"], MUC, 0.45)  # nét nhăn
    lem = kieu == "lem_muoi"
    if lem:  # muội loang quanh mắt mũi, chừa tròng trắng
        g = np.arange(40) * 2 * math.pi / 40
        song = lambda a, l: 1 + 0.10 * math.sin(3 * a + l) + 0.07 * math.sin(7 * a + 2 * l) + 0.06 * math.sin(12 * a + l)
        r = np.array([song(a, 1) for a in g])
        k.them(mieng(np.c_[0.265 * r * np.cos(g), -0.015 + 0.215 * r * np.sin(g)], mat_dau, 0.0025, 6), pha(c["da"], MUC, 0.62), "dau", vien=0)
        r = np.array([song(a, 3) for a in g])
        k.them(mieng(np.c_[0.215 * r * np.cos(g), 0.012 + 0.150 * r * np.sin(g)], mat_dau, 0.0035, 6), "#3a323c", "dau", vien=0)
        k.them(ong([mat_dau(0, 0.0, 0.0), mat_dau(0, -0.025, 0.012), mat_dau(0, -0.070, 0.0225), mat_dau(0, -0.088, 0.006)], [0.012, 0.0172, 0.0252, 0.0155], 8), "#4a414c", "dau", vien=0)

    rong_may, nghieng, cao_may = c["may"]
    mo = kieu in ("giat_minh", "lem_muoi")
    for s in (-1, 1):
        x, y, rx, ry = s * 0.118, 0.0, 0.066, 0.052
        mi = c["mi"]
        if ma == "dong_nat":  # một mắt nheo
            mi += 0.06 if s > 0 else -0.14
        if mo:
            rx, ry, mi = 0.070, 0.078, 1.0
        if kieu in ("nham", "cuoi"):
            h = -0.026 if kieu == "nham" else 0.040
            n([(x - 0.060, y - 0.008), (x, y + h), (x + 0.060, y - 0.008)], 0.021)
        elif ma == "lang" and not mo:  # mắt cụ lang híp thành khe
            d(np.array([(x - 0.062, y - 0.006), (x, y - 0.020), (x + 0.062, y - 0.006), (x, y + 0.012)]), 0.006, MUC)
            d(np.array([(x - 0.040, y - 0.006), (x, y - 0.014), (x + 0.040, y - 0.006), (x, y + 0.002)]), 0.0075, TRANG)
            d(elip(x, y - 0.005, 0.018, 0.0085, 10), 0.009, MUC)
            n([(x - 0.070, y - 0.002), (x, y + 0.016), (x + 0.070, y - 0.002)], 0.016, 0.0095)
        else:
            d(elip(x, y, rx + 0.010, ry + 0.010, 24), 0.004, MUC)
            d(elip(x, y, rx, ry, 24), 0.0055, TRANG)
            if mo:
                d(elip(x, y, 0.017, 0.019, 12), 0.007, MUC)
            else:
                tx, ty = c["tron"]
                d(elip(x + tx, y + ty, 0.031, 0.036, 18), 0.007, MUC)
                yl = y - ry + 2 * ry * mi
                t = (yl - y) / ry
                rong = (rx + 0.011) * math.sqrt(max(0, 1 - t * t))
                e = elip(x, y, rx + 0.0115, ry + 0.0115, 40)
                tren = [q for q in e if q[1] > yl]
                tren = sorted(tren, key=lambda q: math.atan2(q[1] - yl, q[0] - x))
                d(np.array([(x + rong, yl)] + tren + [(x - rong, yl)]), 0.0085, pha(c["da"], MUC, 0.12), 3)  # mi trên
                ng = s * 0.10 * (rx if ma in ("dong_nat", "tieu_cuc", "tra_da") else 0)
                n([(x - rong - 0.006, yl - 0.003 - ng), (x, yl + 0.004), (x + rong + 0.006, yl - 0.003 + ng)], 0.022, 0.0100)
                n([(x - 0.050, yl + 0.030), (x, yl + 0.046), (x + 0.050, yl + 0.030)], 0.008, 0.0100, nhan)  # nếp mí
                n([(x - 0.046, y - ry - 0.018), (x, y - ry - 0.030), (x + 0.046, y - ry - 0.018)], 0.009, 0.005, nhan)  # bọng mắt
                if ma == "tra_da":
                    n([(x + s * 0.062, yl), (x + s * 0.086, yl + 0.006), (x + s * 0.104, yl + 0.024)], 0.014, 0.0102)
        # lông mày
        cao = 0.088 + cao_may + (0.060 if mo else 0.020 if kieu == "cuoi" else 0)
        t = math.tan(math.radians(-16 if mo else nghieng * (0.3 if kieu == "cuoi" else 1)))
        mau_may = {"lang": "#f2f1ec"}.get(ma, c["toc"] if ma != "tieu_cuc" else MUC)
        dai = 0.066
        diem = [(x - s * dai, cao - t * dai), (x - s * 0.01, cao + 0.008), (x + s * dai, cao + t * dai)]
        if ma == "lang":
            diem.append((x + s * (dai + 0.050), cao + t * dai - 0.050))
            n(diem, rong_may + 0.020, 0.0105)
        n(diem, rong_may, 0.0120, mau_may if not lem else MUC, vuot=ma != "lang")

    if ma in ("dong_nat", "tieu_cuc"):  # bóng nồi, bóng nón vẽ thẳng lên trán
        g = np.linspace(-0.33, 0.33, 15)
        day_bong = 0.118 if ma == "dong_nat" else 0.128
        d_ = np.vstack([np.c_[g, day_bong - 0.022 * np.cos(g * 5)], np.c_[g[::-1], np.full(15, 0.235)]])
        F_ = [(i, i + 1, 28 - i, 29 - i) for i in range(14)]
        k.them((np.array([mat_dau(*q, 0.0022) for q in d_]), F_), pha(c["da"], MUC, 0.34), "dau", vien=0)
    # nếp rãnh mũi má và giữa trán
    if ma in ("rua", "dong_nat", "lang"):
        for s in (-1, 1):
            n([(s * 0.060, -0.075), (s * 0.095, -0.105), (s * 0.104, -0.140)], 0.009, 0.006, nhan)
    if ma in ("dong_nat", "tieu_cuc") and kieu == "thuong":
        for s in (-1, 1):
            n([(s * 0.016, 0.075), (s * 0.020, 0.095), (s * 0.014, 0.115)], 0.009, 0.006, nhan)
    if ma in ("rua", "lang"):
        for i, z in enumerate((0.165, 0.190)):
            n([(-0.07 + 0.02 * i, z), (0, z + 0.006), (0.07 - 0.02 * i, z)], 0.008, 0.005, nhan)

    # miệng
    my = -0.152
    if kieu == "giat_minh":
        d(elip(0, my - 0.012, 0.040, 0.050, 18), 0.005, MUC)
        d(elip(0, my - 0.034, 0.024, 0.018, 12), 0.0065, "#b5483f")
    elif kieu == "cuoi":
        g = np.linspace(math.pi, 2 * math.pi, 14)
        d(np.c_[0.088 * np.cos(g), my + 0.026 + 0.074 * np.sin(g)], 0.005, MUC, 3)
        d(np.array([(-0.074, my + 0.023), (0.074, my + 0.023), (0.064, my + 0.004), (-0.064, my + 0.004)]), 0.0065, TRANG)
        d(elip(0, my - 0.028, 0.034, 0.013, 12), 0.0065, "#c4534a")
        if ma == "dong_nat":  # sún hai cái
            for a, b in ((-0.030, -0.002), (0.034, 0.052)):
                d(np.array([(a, my + 0.026), (b, my + 0.026), (b, my + 0.001), (a, my + 0.001)]), 0.0080, MUC, 1)
    elif lem:
        d(elip(0, my - 0.006, 0.036, 0.029, 16), 0.0055, "#8a7f86")
        d(elip(0, my - 0.006, 0.023, 0.018, 12), 0.007, MUC)
    else:
        cong_xuong = {"rua": 0.016, "dong_nat": 0.026, "lang": 0.010, "tra_da": 0.004, "tieu_cuc": 0.012}[ma]
        lech = {"tra_da": 0.010, "dong_nat": -0.006}.get(ma, 0)
        r = {"tra_da": 0.042, "lang": 0.034}.get(ma, 0.062)
        n([(-r, my - cong_xuong), (0, my + 0.006), (r, my - cong_xuong + lech)], 0.016)
        if ma == "dong_nat":  # hé miệng khinh khỉnh, lòi hàm răng sún
            d(np.array([(-0.066, my - 0.030), (-0.050, my + 0.004), (0.0, my + 0.014), (0.056, my + 0.006), (0.070, my - 0.026), (0.030, my - 0.030), (-0.030, my - 0.032)]), 0.0105, MUC)
            for a, b, h in ((-0.046, -0.022, 0.022), (-0.019, 0.004, 0.025), (0.031, 0.052, 0.020)):
                d(np.array([(a, my + 0.004), (b, my + 0.007), (b - 0.001, my + 0.006 - h), (a + 0.001, my + 0.005 - h)]), 0.0125, "#f1e3b4", 1)
        if ma != "lang":
            n([(-0.022, my - 0.034), (0, my - 0.030), (0.022, my - 0.034)], 0.010, 0.006, nhan)

    if ma == "dong_nat":
        for i in range(12):  # râu lởm chởm
            u, v = -0.11 + 0.02 * i, -0.215 - 0.022 * bam("rau", i) + 0.5 * (0.02 * (i - 5.5)) ** 2 * 6
            n([(u, v), (u + 0.003, v - 0.014)], 0.007, 0.004, nhan)
        for q, a in (((0.215, -0.085), 25), ((-0.20, 0.02), -30)):  # vệt nhọ
            d(elip(*q, 0.034, 0.014, 12, a), 0.0035, pha(c["da"], MUC, 0.38))
    if ma == "tieu_cuc":  # vết xước giao hàng
        n([(0.180, -0.055), (0.205, -0.085), (0.215, -0.120)], 0.012, 0.004, "#b5533c")
        n([(0.205, -0.050), (0.222, -0.072)], 0.010, 0.004, "#b5533c")
    return k


# ---------- phụ kiện ----------

def quai(k, c, mau="#a5814f"):
    m = mat_than(c)
    for s in (-1, 1):
        d = cong([(s * 0.150, 0.765), (s * 0.150, 0.70), (s * 0.175, 0.60), (s * 0.24, 0.52)], 4)
        k.them(net(d, 0.050, m, 0.018, False), MUC, w_than, vien=0)
        k.them(net(d, 0.034, m, 0.021, False), mau, w_than, vien=0)


def mai_rua(k, c):
    rx, rz, sau, tam = 0.345, 0.335, 0.235, np.array([0, 0.165, 0.585])
    R = quay(-11)

    def vom(x, z, noi=0.0):
        p = min(1.0, math.hypot(x / rx, z / rz))
        return tam + R @ np.array([x, sau * (1 - p**2.5) ** 0.75 + noi, z])

    n = so_canh(28)
    g = np.arange(n) * 2 * math.pi / n
    vong = [np.array([vom(rx * p * math.cos(a), -rz * p * math.sin(a)) for a in g]) for p in ((1.0, 0.97, 0.88, 0.72, 0.5, 0.26) if khoi.CHI_TIET == 1 else (1.0, 0.985, 0.95, 0.9, 0.82, 0.72, 0.6, 0.46, 0.3, 0.14))]
    k.them(luoi_kin(vong, tam + R @ np.array([0, -0.035, 0]), vom(0, 0)), "#5d7a45", "lung")
    # vành rìa: 24 tấm
    so, m = 24 * (1 if khoi.CHI_TIET == 1 else 2), so_canh(6)  # vành khép kín thật, không có mối nối
    V = []
    for i in range(so):
        a = 2 * math.pi * i / so
        ra = np.array([math.cos(a), 0, math.sin(a)])
        V += [tam + R @ (ra * [rx * 1.01, 0, rz * 1.01] + 0.036 * (math.cos(t) * ra + math.sin(t) * np.array([0, 1, 0]))) for t in np.arange(m) * 2 * math.pi / m]
    F = [(i * m + j, ((i + 1) % so) * m + j, ((i + 1) % so) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(so) for j in range(m)]
    P = [np.array(V[q]) for q in F[0]]
    if np.cross(P[1] - P[0], P[2] - P[0]) @ (P[0] - (tam + R @ np.array([rx * 1.01, 0, 0]))) < 0:
        F = [f[::-1] for f in F]
    k.them((np.array(V), F), lambda t: "#a99a5c" if int((math.atan2(t[2] - tam[2], t[0]) / (2 * math.pi) % 1) * 24) % 2 else "#8f8449", "lung")

    # 5 vảy giữa, 4 cặp vảy bên: đúng cách xếp của mai rùa thật
    def vay_rua(poly, mau):
        tho = khoi.CHI_TIET == 1  # bản web: thưa hơn, vẫn đủ ôm mặt vòm
        p = day_canh(poly, 2 if tho else 3)
        ep = lambda u, v, noi: vom(-u, v, noi)
        t = p.mean(0)
        rong = float(np.mean(np.linalg.norm(p - t, axis=1)))
        for lui, noi, m in ((0.0, 0.004, MUC), (0.0085, 0.0085, mau), (0.030, 0.0130, pha(mau, "#d8c77c", 0.38))):
            k.them(mieng(t + (p - t) * (1 - lui / rong), ep, noi, 2 if tho else 3), m, "lung", vien=0)

    zs = np.linspace(rz * 0.86, -rz * 0.86, 6)
    for i in range(5):
        a, b = zs[i], zs[i + 1]
        w1, w2, rr = (0.055 if i == 0 else 0.068), (0.055 if i == 4 else 0.068), (0.098 if 0 < i < 4 else 0.082)
        vay_rua([(-w1, a), (-rr, (a + b) / 2), (-w2, b), (w2, b), (rr, (a + b) / 2), (w1, a)], "#7a8f4e")
    giua = [(zs[i] + zs[i + 1]) / 2 for i in range(5)]
    bien = lambda z: rx * 0.90 * math.sqrt(max(0.05, 1 - (z / rz) ** 2))
    for s in (-1, 1):
        for i in range(4):
            a, b, m = giua[i], giua[i + 1], zs[i + 1]
            p = [(0.097 if i else 0.081, a), (0.067, m), (0.097 if i < 3 else 0.081, b), (bien(b * 1.06), b * 1.06), (bien(m), m), (bien(a * 1.06), a * 1.06)]
            vay_rua([(s * u, v) for u, v in p], "#6c8347")
    for x, z, ng in ((0.150, 0.130, 38), (-0.165, 0.060, -30)):  # băng keo dán chéo chỗ nứt
        for g_, dai in ((ng, 0.092), (ng + 78, 0.066)):
            t = math.radians(g_)
            h, w = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
            ep = lambda u, v, noi: vom(-u, v, noi)
            for le, noi, mau in ((0.005, 0.0165, MUC), (0.0, 0.0200, "#e6cfa0")):
                p = np.array([[x, z] + h * a + w * b for a, b in ((-dai - le, -0.024 - le), (dai + le, -0.024 - le), (dai + le, 0.024 + le), (-dai - le, 0.024 + le))])
                k.them(mieng(day_canh(p, 2), ep, noi, 2), mau, "lung", vien=0)
    quai(k, c)


def gay():
    """Gậy gỗ. Gốc toạ độ là chỗ nắm."""
    k = Khoi()
    d = cong([(0, 0, -0.44), (0.008, 0, -0.12), (-0.005, 0, 0.25), (0.006, 0, 0.46), (0.0, 0, 0.60)], 3)
    k.them(ong(d, np.interp(np.arange(len(d)) / len(d), [0, 0.5, 0.9, 1], [0.019, 0.023, 0.030, 0.027]), 7), "#8a5b38")
    for z, a in ((-0.28, 0), (0.14, 90), (0.36, 200)):
        k.them(dich(bau(0.012, 0.012, 0.018, 5, 3), (0.021 * math.cos(math.radians(a)), 0.021 * math.sin(math.radians(a)), z)), "#6d452a", vien=0.5)
    k.them(tien([(0.020, 0.40), (0.034, 0.405), (0.034, 0.455), (0.020, 0.46)], 8), LUC, vien=0.7)
    return k


def noi_up(k, c):
    T = lambda vf: dich((np.asarray(vf[0]) - [0, 0, 1.15], vf[1]), (0.012, 0.012, 1.162), quay(-7, 14, 8))
    sat, sang = "#8b8d93", "#a9abb0"
    k.them(T(tien([(0.22, 1.125), (0.282, 1.105), (0.296, 1.112), (0.294, 1.132), (0.272, 1.140), (0.262, 1.22), (0.246, 1.335), (0.225, 1.362), (0.12, 1.374)], 24)),
           lambda t: "#5c5d66" if t[2] < 1.128 and math.hypot(t[0], t[1]) < 0.27 else sang if t[2] < 1.15 or t[2] > 1.33 else sat, "mu")
    for s in (-1, 1):  # hai quai nồi
        d = [(s * (0.262 + 0.072 * math.sin(a)), 0.058 * math.cos(a), 1.170) for a in np.linspace(0, math.pi, 8)]
        k.them(T(ong(d, 0.015, 7)), sang, "mu", vien=0.8)
    mn = lambda u, v, noi=0: T((np.array([[math.sin(u) * ((r := float(np.interp(v, [1.14, 1.22, 1.335], [0.272, 0.262, 0.246]))) + noi), -math.cos(u) * (r + noi), v]]), []))[0][0]
    for u, v, a, b, q in ((-0.45, 1.27, 0.16, 0.022, 10), (0.55, 1.20, 0.20, 0.018, -8), (0.2, 1.30, 0.10, 0.014, 0), (1.5, 1.26, 0.2, 0.03, 5), (-2.2, 1.24, 0.22, 0.028, 0)):  # gỉ
        g = np.arange(16) * 2 * math.pi / 16
        r = np.array([1 + 0.25 * math.sin(3 * t + q) for t in g])
        k.them(mieng(np.c_[u + a * r * np.cos(g), v + b * r * np.sin(g)], mn, 0.004, 2), "#a8714a", "mu", vien=0)
    k.them(net(cong([(-0.95, 1.17), (-0.97, 1.24), (-0.93, 1.31)], 3), 0.05, mn, 0.004), "#d3d5d8", "mu", vien=0)


def do_deo_hong(k, c):
    """Lon sữa bò với cái chảo con lủng lẳng ở hông."""
    m = mat_than(c)
    for u, z, mau, ng in ((-0.150, 0.325, "#b8423a", 7), (-0.070, 0.315, "#8f9aa3", -6)):
        p = m(u, 0.40, 0.045)
        T = lambda vf: dich(vf, (p[0], p[1] - 0.012, z), quay(ng, ng, 0))
        k.them(T(tien([(0.030, -0.042), (0.033, -0.038), (0.033, 0.038), (0.030, 0.042)], 9)), lambda t, z=z, mau=mau: "#d9dbdd" if abs(t[2] - z) > 0.036 else mau, "dai", vien=0.8)
        k.them(T(tien([(0.0338, -0.012), (0.0342, 0.014)], 9)), "#efe6cf", "dai", vien=0)
        k.them(ong([(p[0], p[1] - 0.004, 0.425), (p[0], p[1] - 0.012, z + 0.040)], 0.0045, 4), MUC, "dai", vien=0)
    p = m(0.34, 0.40, 0.030)  # chảo: lòng quay ra ngoài
    h = don_vi(p * [1, 1, 0])
    T = lambda vf: dich((np.asarray(vf[0]) @ quay_giua([0, 0, 1], h).T, vf[1]), p + h * 0.004 + [0, 0, -0.125])
    k.them(T(tien([(0.045, -0.016), (0.066, 0.006), (0.060, 0.007), (0.040, -0.008)], 14)), lambda t: "#5c5d66", "hong", vien=0.8)
    k.them(ong([p + [0, 0, -0.070], p + [0, 0, 0.020]], [0.010, 0.007], 6), "#6d452a", "hong", vien=0.7)


def mieng_va(k, c):
    def va(m, w, u, v, r, mau, g, ngang=1.0):
        t = math.radians(g)
        goc = np.array([(-r, -r), (r, -r), (r, r), (-r, r)]) @ np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]])
        day = np.vstack([np.linspace(goc[i], goc[(i + 1) % 4], 4)[:-1] for i in range(4)]) * [ngang, 1] + [u, v]
        tam = day.mean(0)
        k.them(mieng(tam + (day - tam) * 1.20, m, 0.005, 2), MUC, w, vien=0)
        k.them(mieng(day, m, 0.008, 2), mau, w, vien=0)
        for i in range(12):  # mũi khâu ngắn vắt qua mép vá
            if i % 3 == 0:
                continue
            h = don_vi(np.r_[(day[i] - tam), 0])[:2]
            k.them(net(np.array([day[i] - h * 0.007, day[i] + h * 0.005]), 0.0050, m, 0.0105, False), "#dcc096", w, vien=0)

    m = mat_than(c)
    for a in [(-0.128, 0.650, 0.034, "#8a7f74", 10), (0.118, 0.545, 0.036, "#7f8a94", -8), (-0.175, 0.345, 0.030, "#8f5328", 6), (0.47, 0.62, 0.042, "#7f8a94", 8), (0.44, 0.350, 0.026, "#8a7f74", 0), (-0.46, 0.555, 0.040, "#8f5328", 0)]:
        va(m, w_than, *a)
    for b, s in (("L", 1), ("R", -1)):  # gối quần
        mq = lambda u, v, noi=0, s=s: np.array([s * 0.085 + math.sin(u / 0.09) * ((r := float(np.interp(v, [0.165, 0.205, 0.265, 0.335], [0.076, 0.088, 0.090, 0.086]))) + noi), -math.cos(u / 0.09) * (r + noi), v])
        va(mq, lambda p, b=b: {f"dui_{b}": 1 - float(muot(0.245, 0.165, p[2])), f"ong_{b}": float(muot(0.245, 0.165, p[2]))}, 0.01 * s, 0.240, 0.036, "#7f8a94" if s > 0 else "#8a7f74", 6 * s)
        ma = lambda u, v, noi=0, s=s: np.array([s * v, -math.cos(u / 0.075) * (0.070 + noi), Z_VAI + math.sin(u / 0.075) * (0.076 + noi)])
        V_mau = "#7f8a94" if s < 0 else "#93562c"
        k0 = len(k.F)
        va(ma, w_tay(b, 0.0), 0.03, 0.225, 0.034, V_mau, 5)
        if s > 0:  # đổi chiều mặt vì hệ (u, v) lật
            k.F[k0:] = [f[::-1] for f in k.F[k0:]]


def don_can():
    """Đòn cân treo dưới tay. Cả bộ gắn xương lac nên tự đung đưa."""
    k = Khoi()
    k.them(ong([(0, 0, 0.0), (0, 0, -0.050)], 0.005, 5), MUC, vien=0)
    k.them(ong([(-0.15, 0, -0.062), (0.34, 0, -0.040)], [0.014, 0.010], 8), "#7d4f31", vien=0.8)
    for i in range(6):
        k.them(dich(bau(0.0125, 0.0125, 0.0035, 6, 4), (0.05 + 0.045 * i, 0, -0.053 + 0.002 * i), quay(0, 90, 0)), NGHE, vien=0)
    k.them(ong([(-0.135, 0, -0.06), (-0.135, 0, -0.10)], 0.006, 5), "#55505e", vien=0.4)
    z = -0.255
    for i in range(3):
        a = math.radians(90 + 120 * i)
        k.them(ong([(-0.135, 0, -0.10), (-0.135 + 0.080 * math.cos(a), 0.080 * math.sin(a), z)], 0.0038, 4), MUC, vien=0)
    k.them(dich(tien([(0.03, -0.040), (0.070, -0.028), (0.092, 0.0), (0.097, 0.006), (0.084, 0.002), (0.055, -0.014), (0.015, -0.022)], 16), (-0.135, 0, z)), "#77727f", vien=0.8)
    for x, y, s, m in ((-0.155, 0.01, 0.030, "#a8714a"), (-0.115, -0.02, 0.026, "#8b8d93")):
        k.them(dich(hop(s * 1.4, s, s), (x, y, z + 0.006), quay(20, 30, 300 * x)), m, tron=False, vien=0.5)
    k.them(ong([(0.25, 0, -0.044), (0.25, 0, -0.10)], 0.0045, 4), SON, vien=0)
    k.them(dich(tien([(0.026, -0.026), (0.031, -0.014), (0.025, 0.014), (0.011, 0.026)], 10), (0.25, 0, -0.125)), "#55505e", vien=0.8)
    return k


def rau_bac(k, c):
    cot = [(-0.185, 0.925, 0.165), (-0.215, 0.885, 0.175), (-0.232, 0.82, 0.160), (-0.236, 0.74, 0.128), (-0.232, 0.65, 0.088), (-0.226, 0.575, 0.050), (-0.215, 0.50, 0.010)]
    n = so_canh(14)
    g = np.arange(n) * 2 * math.pi / n
    vong = [np.c_[r * np.cos(g), y + 0.34 * r * np.sin(g), np.full(n, z)] for y, z, r in cot[::-1]]

    def w(p):
        a, b = float(muot(0.93, 0.84, p[2])), float(muot(0.80, 0.68, p[2]))
        return {"dau": 1 - a, "rau": a * (1 - b), "rau2": a * b}

    k.them(luoi_kin(vong, (0, -0.213, 0.49), (0, -0.16, 0.93)), BAC, w)
    zs, ys, rs = [q[1] for q in cot[::-1]], [q[0] for q in cot[::-1]], [q[2] for q in cot[::-1]]

    def f(u, v, noi=0):
        r = float(np.interp(v, zs, rs))
        return np.array([u, float(np.interp(v, zs, ys)) - 0.34 * r * math.sqrt(max(0, 1 - (u / max(r, 0.02)) ** 2)) - noi, v])

    for u0, z0, z1 in ((-0.10, 0.86, 0.72), (-0.055, 0.83, 0.62), (-0.01, 0.80, 0.55), (0.045, 0.83, 0.60), (0.09, 0.86, 0.70)):
        k.them(net(cong([(u0, z0), (u0 * 0.9 + 0.008, (z0 + z1) / 2), (u0 * 0.5, z1)], 3), 0.010, f, 0.006), "#a3a19f", w, vien=0)
    for s in (-1, 1):  # ria mép và tóc mai nối râu
        d = [mat_dau(s * 0.010, -0.105, 0.016), mat_dau(s * 0.070, -0.118, 0.026), mat_dau(s * 0.130, -0.160, 0.028), mat_dau(s * 0.165, -0.235, 0.020)]
        k.them(ong(cong(d, 2), [0.014, 0.022, 0.026, 0.026, 0.022, 0.015, 0.004], 7), "#f4f2ea", "dau", vien=0.7)
        d = [mat_goc(s * 1.22, 0.30, 0.000), mat_goc(s * 1.16, -0.05, 0.004), mat_goc(s * 1.02, -0.42, 0.006)]
        k.them(ong(d, [0.010, 0.022, 0.032], 7), BAC, "dau", vien=0.6)


def ho_lo(k, c):
    T = lambda vf: dich(vf, (0.215, 0.215, 0.60), quay(-8, 14, 0))
    ho_so = [(0.05, -0.185), (0.115, -0.170), (0.168, -0.100), (0.172, -0.030), (0.140, 0.045), (0.082, 0.105), (0.066, 0.130), (0.082, 0.165), (0.120, 0.225),
             (0.120, 0.285), (0.085, 0.345), (0.042, 0.385), (0.032, 0.415), (0.036, 0.425)]
    k.them(T(tien(ho_so, 18)), "#d9a63c", "lung")
    k.them(T(dich(tien([(0.024, 0), (0.030, 0.02), (0.026, 0.055), (0.010, 0.062)], 8), (0, 0, 0.418))), "#8a5b38", "lung", vien=0.8)
    k.them(T(tien([(0.055, 0.110), (0.082, 0.114), (0.085, 0.130), (0.080, 0.146), (0.055, 0.150)], 14)), "#8d3b2a", "lung", vien=0.8)
    zs, rs = [q[1] for q in ho_so], [q[0] for q in ho_so]
    m = lambda u, v, noi=0: T((np.array([[math.sin(u) * ((r := float(np.interp(v, zs, rs))) + noi), -math.cos(u) * (r + noi), v]]), []))[0][0]
    for u, v0, v1, w in ((-0.6, -0.11, 0.02, 0.10), (-0.5, 0.21, 0.29, 0.10)):
        k.them(net(cong([(u, v0), (u - 0.10, (v0 + v1) / 2), (u, v1)], 3), w, m, 0.004), "#f3d27c", "lung", vien=0)
    for x, dai in ((0.03, 0.17), (0.055, 0.13)):
        d = [(0.05 + x, -0.07, 0.125), (0.07 + x, -0.135, 0.06), (0.07 + x, -0.175, 0.125 - dai)]
        k.them(T(ong(d, [0.006, 0.007, 0.012], 5)), "#8d3b2a", "lung", vien=0.5)
    # nứt một đường, rỉ nước
    for d in ([(0.15, 0.300), (0.30, 0.270), (0.22, 0.240), (0.42, 0.205)], [(0.30, 0.270), (0.46, 0.285)]):
        k.them(net(np.array(d), 0.035, m, 0.004), MUC, "lung", vien=0)
    k.them(net(np.array([(0.40, 0.215), (0.47, 0.150), (0.46, 0.075), (0.50, 0.010)]), 0.10, m, 0.006), "#8fd0ea", "lung", vien=0)
    for u, v, to in ((0.42, 0.200, 0.016), (0.50, -0.030, 0.022)):
        p = m(u, v, 0.0)
        giot(k, p, don_vi(p - np.array([0.215, 0.215, p[2]])), to, "lung")
    m2 = mat_than(c)
    d = cong([(0.150, 0.765), (0.150, 0.70), (0.170, 0.60), (0.23, 0.52)], 4)
    k.them(net(d, 0.036, m2, 0.018, False), MUC, w_than, vien=0)
    k.them(net(d, 0.021, m2, 0.021, False), "#8a5b38", w_than, vien=0)


def kinh_va_kim(k):
    """Kính tròn đeo lệch và mấy cây kim châm cứu còn quên trên đầu, trên mặt."""
    t = math.radians(-11)
    X = lambda u, v, noi: mat_dau(u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t) - 0.012, noi)
    dong = "#6d5233"
    for s in (-1, 1):
        g = np.linspace(0, 2 * math.pi, 15)
        V, F = ong([X(s * 0.122 + 0.098 * math.cos(a), 0.090 * math.sin(a), 0.026) for a in g], 0.0065, 4)
        k.them((V, F[4:-4]), dong, "dau", vien=0)
        k.them(net(np.array([(s * 0.122 - 0.045, 0.030), (s * 0.122 - 0.015, 0.056)]), 0.012, X, 0.022), "#ffffff", "dau", vien=0)
        k.them(ong([X(s * 0.218, 0.010, 0.026), mat_goc(s * 1.25, 0.02, 0.018), mat_goc(s * 1.52, 0.03, 0.020)], 0.0055, 4), dong, "dau", vien=0)
    k.them(ong([X(-0.028, 0.012, 0.027), X(0, 0.026, 0.033), X(0.028, 0.012, 0.027)], 0.0060, 4), dong, "dau", vien=0)
    for a, e, dai in ((-0.95, 0.52, 0.085), (-0.45, 0.92, 0.080), (0.40, 0.98, 0.080), (0.92, 0.62, 0.085), (1.35, 0.42, 0.080), (-1.42, 0.30, 0.080), (0.16, 0.56, 0.060), (-0.98, -0.20, 0.050), (1.02, -0.26, 0.050)):
        p = mat_goc(a, e, 0.006)
        h = don_vi(p - TAM_DAU + [0, 0, 0.03 * math.sin(7 * a)])
        k.them(ong([p - h * 0.01, p + h * dai], 0.0060, 4), "#7c858e", "dau", vien=0)  # đủ dày và sẫm để còn thấy ở cỡ trong game
        k.them(dich(bau(0.0100, 0.0100, 0.0100, 5, 3), p + h * dai), MUC if e < 0.2 else "#2f8f8a", "dau", vien=0)


def giot(k, p, h, to, xuong, vien=0.6):
    """Giọt nước: bầu dưới, nhọn trên, dính vào điểm p, hơi nhô ra theo hướng h."""
    k.them(dich(tien([(0.35 * to, -0.95 * to), (0.85 * to, -0.45 * to), (0.95 * to, 0.05 * to), (0.55 * to, 0.80 * to), (0.10 * to, 1.75 * to)], 6), np.asarray(p) + np.asarray(h) * to * 0.55), "#8fd0ea", xuong, vien=vien)
    k.them(dich(bau(0.28 * to, 0.20 * to, 0.40 * to, 4, 3), np.asarray(p) + np.asarray(h) * to * 1.38 + [0.30 * to, 0, 0.15 * to]), "#ffffff", xuong, vien=0)


def tam_va_khan(k, c):
    """Tăm ngậm khoé miệng, khăn mặt vắt cổ."""
    k.them(ong([mat_dau(-0.030, -0.158, -0.004), mat_dau(-0.080, -0.172, 0.030), mat_dau(-0.130, -0.200, 0.062)], [0.0038, 0.0038, 0.0016], 5), "#e0bf80", "dau", vien=0.35)
    m = mat_than(c)
    for s in (-1, 1):
        d = [m(s * 0.105, 0.560 if s > 0 else 0.585, 0.022), m(s * 0.105, 0.640, 0.022), m(s * 0.115, 0.715, 0.022), np.array([s * 0.108, -0.045, 0.792]), np.array([s * 0.085, 0.060, 0.812]), np.array([0, 0.098, 0.815])]
        k.them(ong(cong(d, 2), [0.040, 0.041, 0.040, 0.040, 0.040, 0.040, 0.040, 0.038, 0.036, 0.035, 0.034], 8, 0.34), "#efe9da", "than", vien=0.8)
        for z in (0.592, 0.612):  # sọc khăn
            k.them(net(np.array([(s * 0.105 - 0.036, z + (0.025 if s < 0 else 0)), (s * 0.105 + 0.036, z + (0.025 if s < 0 else 0))]), 0.008, m, 0.038, False), "#5b8fb8", "than", vien=0)


def kim():
    """Kim châm cứu ngoại cỡ."""
    k = Khoi()
    k.them(ong([(0, 0, -0.06), (0, 0, 0.10), (0, 0, 0.30)], [0.010, 0.009, 0.0015], 6), "#e8ecee", vien=0.7)
    k.them(ong([(0, 0, -0.065), (0, 0, 0.050)], 0.015, 8), "#2f8f8a", vien=0.7)
    k.them(dich(bau(0.018, 0.018, 0.018, 8, 5), (0, 0, -0.075)), NGHE, vien=0.7)
    k.them(ong(cong([(0, 0, -0.085), (0.018, 0.01, -0.13), (-0.004, 0.01, -0.17), (0.012, 0, -0.21)], 3), 0.005, 5), SON, vien=0)
    return k


def am_tra():
    """Ấm sứ men tro, gốc là chỗ cầm quai trên."""
    k = Khoi()
    O = np.array([0, 0, -0.135])
    men, dam = "#cfc7ae", "#a89f86"
    k.them(dich(tien([(0.045, -0.075), (0.080, -0.062), (0.104, -0.012), (0.096, 0.038), (0.060, 0.066), (0.042, 0.071)], 16), O), men, vien=0.9)
    k.them(dich(tien([(0.050, 0.064), (0.054, 0.074), (0.035, 0.086), (0.014, 0.090), (0.018, 0.104), (0.009, 0.113)], 12), O), dam, vien=0.8)
    k.them(ong(cong([O + (0, -0.080, -0.025), O + (0, -0.128, 0.0), O + (0, -0.153, 0.046), O + (0, -0.182, 0.070)], 2), [0.028, 0.026, 0.023, 0.019, 0.015, 0.0135, 0.0145], 8), men, vien=0.8)
    k.them(ong([O + (0, 0.085 * math.cos(a), 0.028 + 0.107 * math.sin(a)) for a in np.linspace(0.12 * math.pi, 0.88 * math.pi, 9)], 0.010, 6), "#5b4a3c", vien=0.7)
    return k


def quat_nan():
    """Quạt nan tròn, nan toả từ cán. Gốc là chỗ nắm."""
    k = Khoi()
    t = np.array([0, 0.205])
    p = elip(*t, 0.140, 0.140, 28)
    k.them(dun(p, 0.012), "#e2c581")
    for y0, lat in ((-0.0075, False), (0.0075, True)):
        phang = lambda u, v, noi=0, y0=y0: np.array([u, y0 + math.copysign(noi, y0), v])
        for i in range(-6, 7):  # nan toả
            a = math.radians(12.5 * i)
            o = np.array([0, 0.080])
            h = np.array([math.sin(a), math.cos(a)])
            b = o + h * 0.3
            while np.linalg.norm(b - t) > 0.130:
                b = b - h * 0.004
            V, F = net(np.array([o + h * 0.01, b]), 0.0075, phang, 0.001, False)
            k.them((V, [f[::-1] for f in F] if lat else F), "#a87a34", vien=0)
        V, F = net(elip(*t, 0.129, 0.129, 29)[list(range(29)) + [0]], 0.009, phang, 0.0015, False)
        k.them((V, [f[::-1] for f in F] if lat else F), "#8f6a2c", vien=0)
    k.them(ong([(0, 0, -0.085), (0, 0, 0.02), (0, 0, 0.105)], [0.013, 0.012, 0.010], 7), "#8a5b38", vien=0.8)
    return k


def non_la(k, c):
    T = lambda vf: dich(vf, (0, 0.004, 1.128), quay(-7, 0, 0))
    n, cot = 28, [(0.455, 0.0), (0.385, 0.050), (0.312, 0.100), (0.240, 0.150), (0.168, 0.200), (0.096, 0.250), (0.034, 0.292)]
    ho_so = [(0.25, 0.085), (0.440, -0.004)] + cot
    F0 = len(k.F)
    k.them(T(tien(ho_so, n, goc=True)), "#8f7443", "mu")
    n = so_canh(n)
    for i in range(F0, len(k.F)):
        h = (i - F0 - n) // n
        if h >= 1:  # lá xếp nan xen màu
            k.C[i] = ("#e3c681" if h % 2 else "#d6b56c") if (i // khoi.CHI_TIET + h) % 7 else "#c9a558"
    # mép rách: khoét ba đỉnh vành, kéo theo cả mặt dưới; lỗ thủng gần đó
    g0 = len(k.V) - (1 + n * len(ho_so) + 1)
    for i, vao, ha in ((-7, 0.050, -0.012), (-6, 0.095, 0.006), (-4, 0.035, -0.022)):
        i = i * khoi.CHI_TIET % n
        for vong in (1, 2):
            q = g0 + 1 + vong * n + i
            tam = np.array([0, 0.004, 1.128])
            p = np.array(k.V[q]) - tam
            k.V[q] = tuple(tam + p * (1 - vao / 0.45) + [0, 0, ha])
    mn = lambda u, v, noi=0: T((np.array([[math.sin(u) * ((r := float(np.interp(v, [z for _, z in cot], [r for r, _ in cot]))) + noi), -math.cos(u) * (r + noi), v + noi * 0.8]]), []))[0][0]
    ho = np.array([(0.12, 0.004), (0.045, 0.018), (0.02, 0.040), (-0.055, 0.020), (-0.125, 0.026), (-0.080, 0.000), (-0.115, -0.026), (-0.020, -0.017), (0.040, -0.038), (0.055, -0.012)])
    k.them(mieng(ho * [1.25, 1.25] + [0.62, 0.088], mn, 0.007, 2), "#8f6a2c", "mu", vien=0)
    k.them(mieng(ho * [0.92, 0.92] + [0.62, 0.088], mn, 0.010, 2), MUC, "mu", vien=0)
    for u, v, du, dv in ((0.74, 0.100, 0.10, -0.028), (0.52, 0.066, -0.05, -0.030), (0.60, 0.118, 0.05, 0.030)):  # cọng lá bung ra
        k.them(ong([mn(u, v, 0.008), mn(u + du * 0.5, v + dv * 0.5, 0.026), mn(u + du, v + dv, 0.020)], [0.006, 0.005, 0.002], 4), "#d6b56c", "mu", vien=0)
    for r, z in cot[1:-1]:
        V, F = ong([(r * math.cos(a), r * math.sin(a), z + 0.003) for a in np.linspace(0, 2 * math.pi, 25)], 0.0042, 4)
        k.them(T((V, F[4:-4])), "#8f6a2c", "mu", vien=0)
    for s in (-1, 1):  # quai nón buộc dưới cằm
        d = [(s * 0.236, -0.03, 1.13), mat_goc(s * 1.25, -0.1, 0.012), mat_goc(s * 1.0, -0.6, 0.012), mat_goc(s * 0.6, -1.0, 0.012), mat_goc(s * 0.1, -1.15, 0.012)]
        k.them(ong(cong(d, 2), 0.008, 6), "#c9ae78", "dau", vien=0.6)
    k.them(dich(bau(0.024, 0.016, 0.016, 8, 5), mat_goc(0, -1.1, 0.02)), "#c9ae78", "dau", vien=0.7)


def mo_hoi(k):
    for u, v, to in ((-0.215, 0.085, 0.0115), (0.205, 0.060, 0.0100), (0.255, -0.080, 0.0130), (-0.255, -0.110, 0.0105)):
        p = mat_dau(u, v, 0.0)
        giot(k, p, don_vi(p - TAM_DAU), to, "dau", 0.5)


def chong_hang(k, c):
    go, dam, thung = "#a06a3f", "#7d4f2e", "#dcc48e"
    tam, (sx, sy, sz) = np.array([0, 0.375, 0.625]), (0.44, 0.30, 0.60)
    T = lambda vf: dich(vf, tam, quay(-3, 0, 0))
    k.them(T(hop(sx, sy, sz)), go, "lung", tron=False)
    for i in range(1, 4):  # khe ván: rãnh mực mảnh
        x = -sx / 2 + sx * i / 4
        k.them(T(dich(hop(0.007, sy + 0.004, sz * 0.98), (x, 0, 0))), MUC, "lung", tron=False, vien=0)
    for i in (1, 2):
        k.them(T(dich(hop(sx + 0.004, 0.007, sz * 0.98), (0, -sy / 2 + sy * i / 3, 0))), MUC, "lung", tron=False, vien=0)
    for z in (-0.26, 0.26):  # nẹp
        k.them(T(dich(hop(sx + 0.030, sy + 0.030, 0.052), (0, 0, z))), dam, "lung", tron=False, vien=0.8)
    for z in (-0.10, 0.12):  # dây thừng
        k.them(T(dich(hop(sx + 0.026, sy + 0.026, 0.026), (0, 0, z))), thung, "lung", tron=False, vien=0.85)
    for x in (-0.13, 0.13):
        k.them(T(dich(hop(0.026, sy + 0.034, sz + 0.028), (x, 0, 0))), thung, "lung", tron=False, vien=0.85)
    # hai mũi tên son chỉ hai hướng ngược nhau: giao nhầm
    mt = np.array([(-0.075, -0.013), (0.02, -0.013), (0.02, -0.042), (0.085, 0.0), (0.02, 0.042), (0.02, 0.013), (-0.075, 0.013)])
    for dz, h in ((0.195, 1), (-0.18, -1)):
        k.them(T(dich(dun(mt * [h, 1], 0.004), (0, sy / 2 + 0.004, dz))), SON, "lung", tron=False, vien=0)
    # kiện nhỏ đặt trên nóc thùng, nảy riêng theo xương lung2
    T2 = lambda vf: dich(vf, (0.03, 0.445, 1.005), quay(-3, 2, 9))
    k.them(T2(hop(0.25, 0.16, 0.13)), "#d9bd8a", "lung2", tron=False)
    k.them(T2(hop(0.022, 0.170, 0.140)), SON, "lung2", tron=False, vien=0.5)
    k.them(T2(hop(0.260, 0.170, 0.022)), SON, "lung2", tron=False, vien=0.5)
    quai(k, c, "#c9ae78")


def bien_nhan():
    """Tờ biên nhận có dấu son."""
    k = Khoi()
    k.them(dun(np.array([(-0.080, -0.01), (0.080, -0.01), (0.080, 0.20), (-0.080, 0.20)]), 0.007), TRANG, tron=False, vien=0.8)
    phang = lambda u, v, noi=0: np.array([u, -0.0045 - noi, v])
    for i in range(3):
        k.them(net(np.array([(-0.055, 0.172 - 0.027 * i), (0.055 - 0.026 * (i == 2), 0.172 - 0.027 * i)]), 0.008, phang, 0, False), "#6b6470", vien=0)
    k.them(mieng(elip(0.03, 0.045, 0.027, 0.027, 14), phang, 0.001, 1), SON, vien=0)
    k.them(mieng(elip(0.03, 0.045, 0.015, 0.015, 12), phang, 0.002, 1), TRANG, vien=0)
    return k


def sung():
    """Súng hoả mai loe nòng, gốc là báng, nòng chỉ về -Y."""
    k = Khoi()
    k.them(ong([(0, 0.04, -0.06), (0, 0.01, 0.0), (0, -0.05, 0.030), (0, -0.14, 0.038)], [0.022, 0.022, 0.024, 0.019], 8), "#8a5b38", vien=0.8)
    k.them(ong([(0, -0.04, 0.054), (0, -0.24, 0.054), (0, -0.30, 0.054), (0, -0.31, 0.054), (0, -0.27, 0.054)], [0.019, 0.019, 0.042, 0.032, 0.012], 10), "#77727f", vien=0.8)
    k.them(dich(bau(0.010, 0.019, 0.017, 6, 5), (0, -0.035, 0.082)), NGHE, vien=0.6)
    return k


def kiem():
    """Kiếm, gốc là chuôi, lưỡi chỉ lên +Z."""
    k = Khoi()
    k.them(ong([(0, 0, -0.09), (0, 0, 0.04)], 0.014, 7), "#5c3b2a", vien=0.7)
    k.them(dich(hop(0.11, 0.030, 0.019), (0, 0, 0.05)), NGHE, tron=False, vien=0.7)
    k.them(dun(np.array([(-0.019, 0.06), (0.019, 0.06), (0.017, 0.58), (0, 0.65), (-0.017, 0.58)]), 0.009), "#e4ecef", tron=False, vien=0.8)
    k.them(ong([(0, 0, -0.09), (0.017, 0, -0.15), (0.004, 0, -0.20)], [0.005, 0.009, 0.012], 5), SON, vien=0.5)
    return k


# ---------- lắp ráp ----------

def gan(k_do, xuong, goc):
    """Dời đạo cụ từ gốc chỗ nắm sang vị trí tay ở dáng gốc, gắn cứng vào một xương."""
    k = Khoi()
    k.V = [tuple(np.array(v) + goc) for v in k_do.V]
    k.F, k.C, k.tron, k.day, k.vl = k_do.F, k_do.C, k_do.tron, k_do.day, k_do.vl
    k.W = [{xuong: 1.0}] * len(k.V)
    return k


DO_VAT = {  # phái: {tay: (hàm, xương)}
    "rua": {"R": (gay, "vat_R")},
    "dong_nat": {"L": (don_can, "lac_L")},
    "lang": {"R": (kim, "vat_R")},
    "tra_da": {"R": (am_tra, "vat_R"), "L": (quat_nan, "vat_L")},
    "tieu_cuc": {"R": (bien_nhan, "vat_R")},
}


def dung_nhan_vat(ma):
    """Trả về {'than': Khoi, 'do_L'/'do_R': Khoi, 'mat_<kiểu>': Khoi}."""
    c, k = PHAI[ma], Khoi()
    than_chung(k, c)
    dau_chung(k, c)
    # chân tóc: trán cao, vòng qua trên tai rồi xuống gáy
    ct = lambda tran, nhon=0.0: lambda a: float(np.interp(abs(a), [0, 0.35, 0.80, 1.10, 1.45, 1.75, 2.3, math.pi], [tran - nhon, tran, tran - 0.05, 0.28, 0.22, -0.35, -0.55, -0.6]))
    if ma == "rua":
        toc(k, c, ct(0.62))
        bui(k, c["toc"], "#5aa37a", dai_buoc=True)
        mai_rua(k, c)
    elif ma == "dong_nat":
        toc(k, c, ct(0.45), mau=None)
        noi_up(k, c)
        mieng_va(k, c)
        do_deo_hong(k, c)
    elif ma == "lang":
        toc(k, c, ct(0.72, 0.10), mau=c["toc"])
        bui(k, c["toc"], c["lot"], tram="#8a5b38")
        rau_bac(k, c)
        kinh_va_kim(k)
        ho_lo(k, c)
    elif ma == "tra_da":
        toc(k, c, ct(0.66, 0.16), day=0.018)
        bui(k, c["toc"], "#3f74ad", cao=0.055, to=1.08, tram="#46424f")
        tam_va_khan(k, c)
    else:
        toc(k, c, ct(0.45))
        non_la(k, c)
        mo_hoi(k)
        chong_hang(k, c)
    ra = {"than": k}
    for b, (ham, xuong) in DO_VAT[ma].items():
        ra[f"do_{b}"] = gan(ham(), xuong, DAU[f"vat_{b}"])
    for kieu in NET_MAT:
        ra[f"mat_{kieu}"] = ve_mat(ma, kieu)
    return ra
