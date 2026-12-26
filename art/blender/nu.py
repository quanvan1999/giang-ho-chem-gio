"""Năm nữ hiệp: hình khối, tóc, nét mặt, đồ nghề. Thuần numpy, trả về các Khoi như nhan_vat.dung_nhan_vat.

Chung bộ xương với nam (xuong.py). Tỉ lệ theo art/concept/nhan-vat-nu-a.png: mặt thon, cổ cao, vai hẹp, eo rõ.
Quy ước như nhan_vat.py: mét, mặt quay -Y, tay trái ở +X. File xuất được phóng CO_NU lần ở nút gốc `khung`.
"""
import math

import numpy as np

import khoi
from khoi import MUC, SON, Khoi, bam, bau, cong, dich, dien_tich, don_vi, dun, elip, hop, luoi_kin, muot, net, ong, pha, quay, so_canh, tien
from nhan_vat import gan, w_than
from xuong import DAU

CO_NU = 1.08        # nữ cao hơn nam một chút: phóng nút `khung`, không đổi xương
DAY_VIEN_NU = 0.0082
TRANG = "#fffaf0"
XA_CAP = "#e3d6b8"

PHAI_NU = {
    "rua": dict(ten="Phái Rùa Núi", tep="rua-nui-nu", ao="#3d8c63", dam="#2a6247", lot="#8fc9a4", dai="#8fc9a4", quan="#234a3b", giay="#2b3a34", da="#f3cba6", toc="#2c2b35", sang="#666a80",
                mong=("#241d24", "#6b5753"), moi="#cf6f6b", may=(0.024, 9, 0.000), may_mau="#2c2b35", ho=0.043, xeo=0.016),
    "dong_nat": dict(ten="Bang Đồng Nát", tep="dong-nat-nu", ao="#d9782f", dam="#a9521f", lot="#a9521f", dai="#5f4030", quan="#cf6d29", giay="#4a372c", da="#c98a5c", toc="#6d3f25", sang="#a86a3e",
                     mong=("#3a2117", "#9a5a2c"), moi="#b4564a", may=(0.030, 13, -0.002), may_mau="#4a2a1b", ho=0.052, xeo=0.014),
    "lang": dict(ten="Hội Lang Vườn", tep="lang-vuon-nu", ao="#f6eedb", dam="#dccfb2", lot="#4fa39a", dai="#3f938b", quan="#e8dcc2", giay="#6f7f7c", da="#f8d9bd", toc="#e4e4ea", sang="#ffffff",
                 mong=("#1f6e72", "#6fd6c8"), moi="#d9817c", may=(0.022, 3, 0.004), may_mau="#a5a5b2", ho=0.047, xeo=0.014),
    "tra_da": dict(ten="Lầu Trà Đá", tep="tra-da-nu", ao="#3f6fa8", dam="#2b4f7f", lot="#e9eef0", dai="#274a78", quan="#9fc0da", giay="#26344f", da="#f8d5b8", toc="#262837", sang="#5d668a",
                   mong=("#231c22", "#5f4a45"), moi="#c9332f", may=(0.023, 10, 0.006), may_mau="#262837", ho=0.038, xeo=0.020),
    "tieu_cuc": dict(ten="Tiêu Cục Giao Nhầm", tep="giao-nham-nu", ao="#d23a30", dam="#9c2823", lot="#9c2823", dai="#54352c", quan="#4b3d3b", giay="#5b4034", da="#dfa378", toc="#2a2630", sang="#5a5468",
                     mong=("#2a1c18", "#6e4630"), moi="#bb5148", may=(0.032, 15, -0.006), may_mau="#2a2630", ho=0.043, xeo=0.016),
}

# ---------- đầu ----------

TAM_DAU = np.array([0, 0, 1.018])
CO_DAU = np.array([0.163, 0.184, 0.205])


def mat_huong(d, noi=0.0):
    """Tia từ tâm đầu theo hướng d gặp mặt đầu: trán tròn, má đầy, cằm nhỏ."""
    d = don_vi(d)
    r = float(np.sum(np.abs(d / CO_DAU) ** 2.3)) ** (-1 / 2.3)
    q = d * (r + noi)
    t = float(muot(-0.050, -0.210, q[2]))
    q[0] *= 1 - 0.31 * t
    if q[1] > 0:
        q[1] *= 1 - 0.30 * float(muot(0.0, -0.20, q[2]))
    return TAM_DAU + q


def mat_goc(a, e, noi=0.0):
    return mat_huong([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)], noi)


def mat_dau(u, v, noi=0.0):
    """Nét mặt nhìn từ trước: u sang +X, v lên trên."""
    return mat_huong([u * 0.68, -0.215, v * 0.68], noi)


# ---------- miếng có chuyển sắc ----------

def dan(k, poly, noi, mau, mat=mat_dau, xuong="dau", vong=2, vl=0):
    """Dán miếng phẳng hình sao. mau: hex, hoặc hàm(u, v) -> hex tô chuyển sắc theo đỉnh."""
    p = np.asarray(poly, float)
    if dien_tich(p) < 0:
        p = p[::-1]
    n, tam = len(p), p.mean(0)
    uv = [tam] + [tam + (q - tam) * j / vong for j in range(1, vong + 1) for q in p]
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(vong - 1):
        a, b = 1 + j * n, 1 + (j + 1) * n
        F += [(a + i, b + i, b + (i + 1) % n, a + (i + 1) % n) for i in range(n)]
    _them(k, [mat(*q, noi(*q) if callable(noi) else noi) for q in uv], F, uv, mau, xuong, vl)


def dai_mau(k, duoi, tren, noi, mau, mat=mat_dau, xuong="dau", vl=0):
    """Dải giữa hai đường (cùng số điểm, đi từ -u sang +u)."""
    a, b = np.asarray(duoi, float), np.asarray(tren, float)
    if a[-1][0] < a[0][0]:
        a, b = a[::-1], b[::-1]
    m = len(a)
    uv = [*a, *b]
    _them(k, [mat(*q, noi) for q in uv], [(i, i + 1, i + 1 + m, i + m) for i in range(m - 1)], uv, mau, xuong, vl)


def _them(k, V, F, uv, mau, xuong, vl):
    g = len(k.F)
    if isinstance(mau, str):
        k.them((np.array(V), F), mau, xuong, vien=0, vl=vl)
        return
    k.mau_dinh = getattr(k, "mau_dinh", {})
    c = [mau(*q) for q in uv]
    k.them((np.array(V), F), c[0], xuong, vien=0, vl=vl)
    for i, f in enumerate(F):
        k.mau_dinh[g + i] = [c[j] for j in f]


def co_cung(k, diem, rong, noi, mau, mat=mat_dau, xuong="dau", buoc=4):
    """Nét cọ có bề rộng riêng ở từng mốc."""
    d = cong(diem, buoc)
    r = np.interp(np.linspace(0, 1, len(d)), np.linspace(0, 1, len(rong)), rong)
    k.them(net(d, r, mat, noi, False), mau, xuong, vien=0)


# ---------- nét mặt ----------

NET_MAT = ("thuong", "nham", "giat_minh", "cuoi", "lem_muoi")
MX, MY = 0.121, -0.062  # tâm mắt
MIENG_Y = -0.254


def ve_mat(ma, kieu="thuong"):
    c, k = PHAI_NU[ma], Khoi()
    da = c["da"]
    nau = pha(da, "#6b2f2a", 0.55)
    ho, hd, rx, xeo = c["ho"] - 0.004, 0.031, 0.079, c["xeo"]
    lem = kieu == "lem_muoi"
    if kieu == "giat_minh":
        ho, hd = 0.062, 0.038
    may_len = {"giat_minh": 0.042, "cuoi": 0.014, "lem_muoi": 0.010}.get(kieu, 0)

    # má hồng
    for s in (-1, 1):
        x, y = s * 0.176, -0.162
        h = pha(da, "#e2574f", 0.34 if kieu != "cuoi" else 0.46)
        dan(k, elip(x, y, 0.058, 0.037, 11, s * 14), 0.0026, lambda u, v, x=x, y=y, h=h: pha(h, da, min(1, math.hypot((u - x) / 0.056, (v - y) / 0.037))))

    for s in (-1, 1):
        nhay = kieu == "cuoi" and ma == "lang" and s > 0  # nháy một mắt
        kin = kieu == "nham" or (kieu == "cuoi" and (ma != "lang" or nhay))
        U = lambda t, s=s: s * (MX + rx * t)
        tren = lambda t: MY + ho * max(0.0, 1 - abs(t + 0.06 if t < 0 else t * 0.94 + 0.06) ** 2.7) ** 0.72 + xeo * t
        duoi = lambda t: MY - hd * max(0.0, 1 - abs(t) ** 2.2) ** 0.75 + xeo * t
        ts = np.linspace(-1, 1, 15)
        # phấn mắt loang lên mí
        phan = pha(da, {"lang": "#c98f8c", "dong_nat": "#8a4a2e", "tieu_cuc": "#96432f"}.get(ma, "#c4605a"), 0.42)
        nen = [(U(t), (tren(t) if not kin else MY + xeo * t) - 0.004) for t in ts]
        cao = [(U(t), (tren(t) if not kin else MY + 0.030 * (1 - t * t) + xeo * t) + 0.016 + 0.018 * (t + 1) / 2) for t in ts]
        vb = {round(q[0], 4): (q[1], r[1]) for q, r in zip(nen, cao)}
        dai_mau(k, nen, cao, 0.0032, lambda u, v, vb=vb: phan if v < sum(vb[round(u, 4)]) / 2 else da)
        if kin:
            vui = kieu == "cuoi"
            q = lambda t: MY - 0.006 + (0.036 * (1 - t * t) - 0.012 if vui else -0.028 * (1 - t * t) + 0.006) + xeo * t * 0.8
            co_cung(k, [(U(t), q(t)) for t in (-1, -0.5, 0, 0.5, 1.0)] + [(U(1.30), q(1) + 0.024)], [0.006, 0.014, 0.019, 0.022, 0.018, 0.002], 0.0088, MUC)
            for t, dx, dy in ((0.45, 0.20, -0.026), (0.75, 0.26, -0.018)):  # mi cong
                g = -1 if not vui else 0.6
                co_cung(k, [(U(t), q(t)), (U(t + dx * 0.6), q(t) + dy * 0.6 * abs(g)), (U(t + dx), q(t) + dy * abs(g))], [0.010, 0.007, 0.001], 0.0086, MUC, buoc=2)
        else:
            vien_mat = [(U(t), tren(t)) for t in ts] + [(U(t), duoi(t)) for t in ts[::-1][1:-1]]
            dan(k, vien_mat, 0.0042, TRANG, vong=1)
            dai_mau(k, [(U(t), tren(t) - 0.012 * (1 - t * t) - 0.001) for t in ts], [(U(t), tren(t)) for t in ts], 0.0048, "#d9cfd6")
            # mống mắt: vòng đậm, lòng chuyển sáng xuống dưới, con ngươi, hai đốm sáng
            r = 0.0435 if kieu != "giat_minh" else 0.0385
            cx, cy = s * (MX - 0.003) + (0.006 if ma == "tra_da" else 0), MY + 0.006
            kep = lambda q: (q[0], min(max(q[1], duoi((abs(q[0]) - MX) / rx) + 0.002), tren((abs(q[0]) - MX) / rx) - 0.001))
            dan(k, [kep(q) for q in elip(cx, cy, r, r * 1.10, 18)], 0.0056, c["mong"][0], vong=1)
            dan(k, [kep(q) for q in elip(cx, cy - 0.001, r * 0.80, r * 0.90, 14)], 0.0064, lambda u, v, cy=cy, r=r: pha(c["mong"][1], c["mong"][0], float(muot(-0.65 * r, 0.75 * r, v - cy))))
            dan(k, [kep(q) for q in elip(cx, cy + 0.002, r * 0.42, r * 0.50, 12)], 0.0072, "#17121a", vong=1)
            dan(k, [kep(q) for q in elip(cx - 0.015, cy + 0.014, 0.0118, 0.0130, 10)], 0.0098, "#ffffff", vong=1)
            dan(k, elip(cx + 0.016, cy - 0.018, 0.0062, 0.0062, 8), 0.0082, "#ffffff", vong=1)
            # mi trên kẻ đuôi hất
            moc = [(U(t), tren(t) + 0.002) for t in (-1.02, -0.7, -0.3, 0.1, 0.5, 0.85, 1.06)] + [(U(1.42), tren(1) + 0.034)]
            co_cung(k, moc, [0.004, 0.011, 0.015, 0.018, 0.021, 0.024, 0.018, 0.001], 0.0088, MUC)
            for t, dx, dy in ((0.70, 0.34, 0.027),):
                co_cung(k, [(U(t), tren(t) + 0.004), (U(t + dx * 0.55), tren(t) + dy * 0.45), (U(t + dx), tren(t) + dy)], [0.011, 0.006, 0.001], 0.0086, MUC, buoc=2)
            co_cung(k, [(U(t), duoi(t) - 0.001) for t in (-0.55, 0, 0.45, 0.8, 1.0)], [0.002, 0.005, 0.007, 0.008, 0.006], 0.0084, pha(da, MUC, 0.72))
            co_cung(k, [(U(t), tren(t) + 0.019 + 0.004 * t) for t in (-0.75, -0.2, 0.4, 0.95)], [0.002, 0.006, 0.006, 0.002], 0.0050, nau)  # mí lót
        # mày
        rm, ng, cm = c["may"]
        tg = math.tan(math.radians(ng * (0.25 if kieu == "giat_minh" else 0.6 if kieu == "cuoi" else 1)))
        yb = 0.052 + cm + may_len + (0.010 if s > 0 and kieu in ("thuong", "lem_muoi") else 0)
        co_cung(k, [(s * (MX - 0.070), yb - 0.070 * tg - 0.004), (s * (MX - 0.020), yb - 0.020 * tg + 0.008), (s * (MX + 0.042), yb + 0.042 * tg + 0.012), (s * (MX + 0.094), yb + 0.056 * tg - 0.010)],
                [rm * 0.55, rm, rm * 0.86, 0.002], 0.0110, c["may_mau"], buoc=5)

    # cánh mũi
    for s in (-1, 1):
        dan(k, elip(s * 0.0165, -0.1870, 0.0085, 0.0040, 8, s * 20), lambda u, v: do_mui(u, v) + 0.0016, nau, vong=1)

    ve_mieng(k, c, ma, kieu, nau)
    if ma == "tra_da":
        dan(k, elip(0.088, -0.286, 0.0078, 0.0082, 10), 0.0060, "#3a2020", vong=1)  # nốt ruồi khóe môi
    if ma == "dong_nat":  # tàn nhang
        for i in range(7):
            dan(k, elip((-1) ** i * (0.105 + 0.095 * bam("tn", i)), -0.150 - 0.030 * bam("tm", i), 0.0042, 0.0038, 6), 0.0034, pha(da, "#7a3a20", 0.45), vong=1)
    if ma == "tieu_cuc":  # bóng nón đổ ngang trán
        g = np.linspace(-0.36, 0.36, 17)
        dai_mau(k, [(u, 0.118 + 0.018 * math.cos(u * 6)) for u in g], [(u, 0.260) for u in g], 0.0022, pha(da, "#5a2a2a", 0.36))
    if lem:  # muội: một vệt quệt má, một chấm đầu mũi, một quầng trên trán
        toi, vua = pha(da, "#2b2430", 0.86), pha(da, "#2b2430", 0.55)
        vet = lambda cx, cy, a, b, g, khoa: [(cx + (x * math.cos(g) - y * math.sin(g)), cy + (x * math.sin(g) + y * math.cos(g))) for i, t in enumerate(np.arange(14) * math.pi / 7)
                                            for x, y in [((a * (0.80 + 0.40 * bam(khoa, i))) * math.cos(t), (b * (0.75 + 0.5 * bam(khoa, i, 1))) * math.sin(t))]]
        dan(k, vet(-0.180, -0.150, 0.085, 0.036, 0.42, "a"), 0.0034, vua, vong=1)
        dan(k, vet(-0.176, -0.148, 0.060, 0.021, 0.42, "b"), 0.0042, toi, vong=1)
        for i in range(3):  # vệt ngón tay quệt
            co_cung(k, [(-0.240 + 0.012 * i, -0.110 - 0.026 * i), (-0.185, -0.122 - 0.024 * i), (-0.125 - 0.012 * i, -0.098 - 0.028 * i)], [0.002, 0.012, 0.002], 0.0050, toi, buoc=2)
        dan(k, vet(0.150, 0.120, 0.060, 0.030, -0.3, "c"), 0.0034, vua, vong=1)
        dan(k, vet(0.154, 0.124, 0.038, 0.016, -0.3, "d"), 0.0042, toi, vong=1)
        dan(k, elip(0.004, -0.166, 0.017, 0.014, 12), lambda u, v: do_mui(u, v) + 0.0016, toi, vong=1)
        dan(k, vet(0.115, -0.315, 0.030, 0.013, 0.5, "e"), 0.0036, vua, vong=1)
    return k


def ve_mieng(k, c, ma, kieu, nau):
    da, moi, y0 = c["da"], c["moi"], MIENG_Y
    w = 0.066 if ma != "tra_da" else 0.070
    dam, nhat = pha(moi, "#5a1420", 0.30), pha(moi, "#ffd9cf", 0.22)
    ts = np.linspace(-1, 1, 17)
    phong = lambda noi: lambda u, v: noi + 0.0055 * max(0.0, 1 - (u / 0.075) ** 2 - ((v - y0) / 0.045) ** 2)
    if kieu == "giat_minh":
        cung = lambda a, b: elip(0, y0 - 0.006, a, b, 18)
        dan(k, cung(0.036, 0.038), phong(0.0040), moi)
        dan(k, cung(0.023, 0.025), phong(0.0052), "#4a141c")
        dan(k, elip(0, y0 - 0.019, 0.015, 0.009, 10), phong(0.0060), "#c4534a", vong=1)
        return
    if kieu == "cuoi":
        L = lambda t: y0 + 0.012 + 0.017 * t * t
        dan(k, [(0.076 * t, L(t) + 0.014 * (1 - t * t) ** 0.7 + 0.002) for t in ts] + [(0.076 * t, L(t) - 0.052 * (1 - t * t) ** 0.6) for t in ts[::-1][1:-1]], phong(0.0040), moi)
        trong = [(0.066 * t, L(t) + 0.001) for t in ts] + [(0.066 * t, L(t) - 0.040 * (1 - t * t) ** 0.6) for t in ts[::-1][1:-1]]
        dan(k, trong, phong(0.0052), "#5a1820")
        dan(k, [(0.060 * t, L(t) - 0.001) for t in ts] + [(0.056 * t, L(t) - 0.0155 * (1 - t ** 4) - 0.001) for t in ts[::-1]], phong(0.0060), TRANG)
        dan(k, elip(0, L(0) - 0.033, 0.026, 0.0075, 12), phong(0.0060), "#d9655c", vong=1)
        return
    cuoi = {"thuong": 0.016, "nham": 0.016, "lem_muoi": 0.002}[kieu]
    lech = 0.007 if kieu == "thuong" else 0.003 if kieu == "lem_muoi" else 0
    L = lambda t: y0 + cuoi * t * t + lech * t * abs(t) - 0.003 * (1 - abs(t))
    tren = lambda t: L(t) + (0.0165 - 0.0055 * math.exp(-((t / 0.13) ** 2)) + 0.0055 * math.exp(-(((abs(t) - 0.28) / 0.17) ** 2))) * max(0.0, 1 - abs(t) ** 1.7)
    duoi = lambda t: L(t) - 0.0270 * max(0.0, 1 - abs(t) ** 2.1) ** 0.9
    X = lambda t: w * t
    t2 = ts * 0.93
    dai_mau(k, [(X(t), L(t)) for t in t2], [(X(t), tren(t)) for t in t2], 0.0062, dam)
    dai_mau(k, [(X(t), duoi(t)) for t in t2 * 0.9], [(X(t), L(t)) for t in t2 * 0.9], 0.0066, moi)
    co_cung(k, [(0.030 * t - 0.004, L(0) - 0.0130 - 0.002 * (1 - t * t)) for t in (-1, 0, 1)], [0.001, 0.0065, 0.001], 0.0078, nhat)
    co_cung(k, [(X(t), L(t)) for t in (-1.10, -0.6, -0.2, 0, 0.2, 0.6, 1.10)], [0.003, 0.0055, 0.006, 0.0045, 0.006, 0.0055, 0.003], 0.0084, pha(moi, "#2a0d14", 0.68))
    for s in (-1, 1):  # khóe môi nhếch
        dan(k, elip(X(s * 1.10), L(s * 1.10) + 0.001, 0.0048, 0.0042, 8), 0.0084, nau, vong=1)
    co_cung(k, [(-0.022, y0 - 0.046), (0, y0 - 0.049), (0.022, y0 - 0.046)], [0.001, 0.0065, 0.001], 0.0030, pha(da, "#8a4a40", 0.34))


# ---------- mũi, tai, cổ ----------

def do_mui(u, v):
    """Độ nhô của mũi tại (u, v) trên mặt."""
    s = float(muot(0.035, -0.160, v))
    goc = float(muot(-0.206, -0.176, v))
    rong = 0.018 + 0.020 * s
    song = math.exp(-((u / rong) ** 2) * 1.6)
    return -0.0015 + (0.004 * float(muot(0.06, 0.0, v)) + 0.0255 * s**1.4) * song * goc


def dau_chung(k, c, chan=None):
    da = c["da"]
    n, tang = so_canh(24), so_canh(14)
    g = np.arange(n) * 2 * math.pi / n
    vong = [np.array([mat_goc(a, -math.pi / 2 + math.pi * t / tang) for a in g]) for t in range(1, tang)]
    V, F = luoi_kin(vong, mat_goc(0, -math.pi / 2), mat_goc(0, math.pi / 2))
    if chan:  # da nằm kín dưới tóc thì bỏ
        def ho(p):
            q = p - TAM_DAU
            return math.asin(max(-1, min(1, q[2] / np.linalg.norm(q)))) < chan(math.atan2(q[0], -q[1])) + 0.10
        F = [f for f in F if any(ho(V[i]) for i in f)]
    k.them((V, F), da, "dau", vl=2)
    us, vs = np.array([-0.056, -0.032, -0.014, 0, 0.014, 0.032, 0.056]), np.array([-0.210, -0.194, -0.184, -0.172, -0.150, -0.110, -0.050, 0.030])
    V = [mat_dau(u, v, do_mui(u, v)) for v in vs for u in us]
    m = len(us)
    k.them((np.array(V), [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(len(vs) - 1) for i in range(m - 1)]), da, "dau", vien=0.30, vl=2)
    for s in (-1, 1):
        p = mat_goc(s * math.pi / 2, -0.24)
        k.them(dich(bau(0.017, 0.029, 0.042, 8, 6), p + [s * 0.006, 0.012, 0], quay(0, s * 14, s * 22)), da, "dau", vl=2)
        k.them(dich(bau(0.006, 0.014, 0.024, 6, 4), p + [s * 0.0195, 0.002, 0.003], quay(0, s * 14, s * 22)), pha(da, "#8a3f34", 0.38), "dau", vien=0, vl=2)
    toi = pha(da, "#8a3f3a", 0.40)
    k.them(tien([(0.046, 0.735), (0.037, 0.775), (0.0350, 0.796), (0.0350, 0.797), (0.036, 0.875)], 10), lambda p: toi if p[2] > 0.7965 and p[1] < 0.02 else da, lambda p: {"dau": float(muot(0.765, 0.83, p[2])), "than": 1 - float(muot(0.765, 0.83, p[2]))}, vl=2)


# ---------- tóc ----------

def lon(k, diem, rong, day, mau, w="dau", sang=None, vet=(), tam=None, buoc=2, vien=0.85, N=None, treo=False, canh=5, soi=None, khe=((-0.45, 0.10, 0.86), (0.42, 0.16, 0.92)), **_):
    """Lọn tóc: dải bầu dẹt dọc theo các điểm, mặt phồng quay ra ngoài, ngọn vuốt nhọn. vet: các khoảng (0..1) có ánh sáng.

    treo=False: lọn áp vào đầu, chỉ nhìn thấy từ ngoài nên bỏ mặt trong của lớp màu và mặt ngoài của vỏ mực.
    """
    P = cong(diem, buoc * (1 if khoi.CHI_TIET == 1 else 2))
    m = len(P)
    t = np.linspace(0, 1, m)
    R = np.interp(t, np.linspace(0, 1, len(rong)), rong)
    if rong[-1] < 0.006:  # ngọn vuốt cong chứ không cụt
        R = np.interp(t, np.linspace(0, 1, len(rong)), [*rong[:-1], rong[-2] * 0.9]) * np.clip((1 - t) / 0.30, 0.03, 1) ** 0.75
    D = np.interp(t, np.linspace(0, 1, len(day)), day) if hasattr(day, "__len__") else np.full(m, day) * np.clip(R / max(R.max(), 1e-6) * 1.6, 0.10, 1)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    n = canh if khoi.CHI_TIET == 1 else 10
    g = np.radians([0, 90, 180]) if n == 3 else np.radians([0, 55, 125, 180, 270]) if n == 5 else np.radians([0, 25, 55, 90, 125, 155, 180, 225, 270, 315])
    vong, BB, NN = [], [], []
    chim = np.zeros(m)
    if not treo or rong[0] > 0.010:
        chim[0], chim[1] = 0.030, 0.007
    if rong[-1] >= 0.006:
        chim[-1], chim[-2] = 0.030, 0.008
    for i in range(m):
        c = np.array([0, 0.01, min(P[i][2], 1.03)]) if tam is None else np.asarray(tam, float)
        nn = don_vi(P[i] - c) if N is None else np.asarray(N(P[i]), float)
        nn = don_vi(nn - (nn @ T[i]) * T[i])
        b = np.cross(nn, T[i])
        P[i] = P[i] - nn * chim[i]
        BB.append(b)
        NN.append(nn)
        vong.append(np.array([P[i] + R[i] * math.cos(a) * b + D[i] * (math.sin(a) if math.sin(a) > 0 else 0.55 * math.sin(a)) * nn for a in g]))
    V, F = luoi_kin(vong, P[0] - T[0] * R[0] * 0.3, P[-1] + T[-1] * R[-1] * 0.3)
    F = dung_chieu(V, F)
    g0 = len(k.F)
    k.them((V, F), mau, w, vien=vien)
    if not treo and hasattr(k, "che"):
        ngoai = n // 2 + (n % 2)
        for i in range(n, len(F) - n):
            k.che[g0 + i] = "chinh" if (i - n) % n < ngoai else "vien"
    net_ve = [(sang, a0, a1, l, q, 0.17) for a0, a1 in vet for l, q in (((0.10, 0.0), (-0.30, 0.07)) if R.max() > 0.028 else ((0.0, 0.0),))] if sang else []
    net_ve += [(soi, a0, a1, l, 0.0, 0.055) for l, a0, a1 in khe] if soi else []  # sợi tóc chạy dọc lọn
    if net_ve:  # vệt bóng: nét cọ mảnh nằm trên sống lọn
        for mau_net, a0, a1, lech, keo, be_ in net_ve:
            for _ in (0,):
                u = np.linspace(a0 + keo, a1 - keo * 0.4, 6)
                be = be_ * R.max() * np.array([0.05, 0.75, 1, 0.9, 0.6, 0.05]) * (1 if not keo else 0.55)
                lay = lambda A, q: np.array([np.interp(q, t, np.array(A)[:, j]) for j in range(3)])
                tam_ = [lay(P, q) + lay(BB, q) * lech * np.interp(q, t, R) + lay(NN, q) * (np.interp(q, t, D) * (0.99 - 0.55 * max(0, abs(lech) - 0.2)) + 0.0030) for q in u]
                VV = np.array([p - lay(BB, q) * e for p, q, e in zip(tam_, u, be)] + [p + lay(BB, q) * e for p, q, e in zip(tam_, u, be)])
                FF = [(i, i + 1, i + 7, i + 6) for i in range(5)]
                nf = np.cross(VV[FF[2][1]] - VV[FF[2][0]], VV[FF[2][2]] - VV[FF[2][0]])
                if nf @ lay(NN, u[2]) < 0:
                    FF = [f[::-1] for f in FF]
                k.them((VV, FF), mau_net, w, vien=0)


def dung_chieu(V, F):
    """Lật mặt nếu khối đang quay vào trong."""
    V = np.asarray(V, float)
    o = V.mean(0)
    vol = sum(float(np.dot(V[f[0]] - o, np.cross(V[f[i]] - o, V[f[i + 1]] - o))) for f in F for i in range(1, len(f) - 1))
    return F if vol > 0 else [tuple(f[::-1]) for f in F]


def H(a, e, noi=0.022):
    return mat_goc(a, e, noi)


def mu_toc(k, c, chan, day=0.020, phong=lambda a, t: 0.0, n=24, hang=(0.09, 0.24, 0.42, 0.62, 0.80, 0.93)):
    """Khối tóc ôm đầu. chan(góc) -> góc nâng chân tóc. phong(góc, t) thêm độ phồng."""
    k.chan = chan
    n = so_canh(n)
    g = np.arange(n) * 2 * math.pi / n
    vong = []
    for t, noi in [(0, -0.02), (0, day * 0.55)] + [(t, None) for t in hang]:
        v = []
        for a in g:
            a2 = (a + math.pi) % (2 * math.pi) - math.pi
            e0 = chan(a2)
            x = noi if noi is not None else day * float(np.interp(t, [0, 0.12, 0.4, 0.7, 1], [0.75, 1.0, 1.3, 1.3, 1.1])) + phong(a2, t) + 0.010 * abs(math.sin(a2)) * float(muot(1.0, 0.6, t))
            v.append(mat_goc(a2, e0 + (math.pi / 2 - e0) * t, x))
        vong.append(np.array(v))
    k.them(luoi_kin(vong, TAM_DAU + [0, 0, 0.05], mat_goc(0, math.pi / 2, day * 1.1 + phong(0, 1))), c["toc"], "dau")


def bong_toc(k, c, day, ds, rong=0.05, phong=lambda a, t: 0.0):
    """Vệt sáng trên tóc: (góc, góc nâng dưới, góc nâng trên)."""
    for a, e0, e1 in ds:
        mg = lambda u, v, noi=0: mat_goc(u, v, noi)
        k.them(net(cong([(a, e0), (a * 0.97, (e0 + e1) / 2), (a * 0.92, e1)], 3), rong, mg, day * 1.42 + 0.004 + phong(a, 0.5)), c["sang"], "dau", vien=0)


def chan_toc(moc):
    a, e = zip(*moc)
    return lambda x: float(np.interp(x, a, e))


def w_rau(z1=0.88, z2=0.76, z3=0.68):
    """Tóc dài phía trước: gốc theo đầu, thân và ngọn đong đưa theo hai xương dư âm rau, rau2."""

    def w(p):
        a, b = float(muot(z1, z1 - 0.08, p[2])), float(muot(z2, z3, p[2]))
        return {"dau": 1 - a, "rau": a * (1 - b), "rau2": a * b}

    return w


def w_gay(p):
    """Tóc sau lưng: gốc theo đầu, dưới vai theo thân, ngọn theo lò xo lưng."""
    a = float(muot(0.92, 0.76, p[2]))
    b = 0.65 * float(muot(0.80, 0.60, p[2]))
    return {"dau": 1 - a, "than": a * (1 - b), "lung": a * b}


# ---------- thân ----------

NUA_TREN = [(0.794, 0.042, 0.041, 0.045), (0.776, 0.062, 0.046, 0.054), (0.752, 0.086, 0.058, 0.064), (0.715, 0.112, 0.077, 0.074), (0.665, 0.117, 0.102, 0.078),
            (0.622, 0.112, 0.113, 0.077), (0.575, 0.103, 0.101, 0.073), (0.525, 0.092, 0.086, 0.070), (0.485, 0.088, 0.081, 0.071), (0.445, 0.097, 0.086, 0.081), (0.400, 0.114, 0.097, 0.098)]
VAY = {
    "ngan": [(0.350, 0.133, 0.112, 0.118), (0.300, 0.146, 0.125, 0.133), (0.272, 0.152, 0.131, 0.139)],
    "dai": [(0.340, 0.130, 0.110, 0.118), (0.270, 0.141, 0.122, 0.132), (0.200, 0.151, 0.133, 0.144), (0.120, 0.163, 0.146, 0.158), (0.030, 0.178, 0.160, 0.172)],
}


class Than:
    """Mặt thân áo theo (góc·0,11 m, z)."""

    def __init__(self, vay, no=0.0):
        hs = (NUA_TREN + VAY[vay])[::-1]
        self.z, self.rx, self.yf, self.yb = map(np.array, zip(*hs))
        self.no = no

    def diem(self, a, z, noi=0.0):
        rx, yf, yb = (float(np.interp(z, self.z, q)) + noi for q in (self.rx, self.yf, self.yb))
        s, c = math.sin(a), -math.cos(a)
        r = (abs(s) ** 2.25 + abs(c) ** 2.25) ** (-1 / 2.25)
        return np.array([rx * s * r, (yf if c < 0 else yb) * c * r, z])

    def __call__(self, u, v, noi=0.0):
        return self.diem(u / 0.11, v, noi)

    def vong(self, z, n, noi=0.0):
        return np.array([self.diem(a, z, noi) for a in np.arange(n) * 2 * math.pi / n])


def than_ao(k, m, c, day_z, mau_day=None, n=16, cac_z=None, mau=None):
    """Thân áo kín từ cổ xuống day_z."""
    n = so_canh(n)
    zs = sorted({day_z, *[z for z in m.z if z > day_z + 0.012], *(cac_z or ())})
    vong = [m.vong(day_z + 0.012, n, -0.020)] + [m.vong(z, n) for z in zs]
    toi = mau_day or pha(c["ao"], MUC, 0.55)
    r0 = m.diem(0.8, day_z, -0.012)
    k.them(luoi_kin(vong, (0, 0, day_z + 0.014), (0, 0, zs[-1] + 0.004)), lambda t: toi if t[2] < day_z + 0.013 and math.hypot(t[0], t[1]) < math.hypot(r0[0], r0[1]) else (mau or c["ao"]), w_than)


def bot_vien(k, g0, g1, kin):
    """Phần áo trong bị áo ngoài che kín thì khỏi cần vỏ mực."""
    for i in range(g0, g1):
        if kin(np.mean([k.V[j] for j in k.F[i]], axis=0)):
            k.che[i] = "chinh"


def bo_mat(k, kin):
    """Bỏ hẳn các mặt váy trong nằm khuất dưới tà: hai lớp sát nhau chia lưới khác nhau, để lại thì khuỵu gối là chọc thủng tà.
    Phải gọi trước khi k.che có gì (mặt được đánh số lại)."""
    assert not k.che
    giu = [i for i, f in enumerate(k.F) if not kin(np.mean([k.V[j] for j in f], axis=0))]
    con = sorted({j for i in giu for j in k.F[i]})
    so = {j: n for n, j in enumerate(con)}
    k.F = [tuple(so[j] for j in k.F[i]) for i in giu]
    k.C, k.tron, k.vl = ([q[i] for i in giu] for q in (k.C, k.tron, k.vl))
    k.V, k.W, k.day = ([q[j] for j in con] for q in (k.V, k.W, k.day))


def ta(k, m, a0, a1, zt, zd, mau, trong, noi=0.006, noi_tren=-0.008, na=10, nz=5, day=0.007, gon=None, w=w_than, vien=1.0, mep=True):
    """Tà áo: tấm cong có bề dày từ góc a0 tới a1, từ zt xuống zd. gon(a) nâng gấu theo góc. mep=False: hai mép dọc không viền mực."""
    na, nz = na * khoi.CHI_TIET, nz * khoi.CHI_TIET
    A, Z = np.linspace(a0, a1, na + 1), np.linspace(0, 1, nz + 1)
    V, mm = [], (na + 1) * (nz + 1)
    for lui in (0, day):
        for t in Z:
            for a in A:
                d = zd + (gon(a) if gon else 0)
                z = zt + (d - zt) * t
                V.append(m.diem(a, z, noi_tren + (noi - noi_tren) * float(muot(0, 0.16, t)) - lui))
    i0 = lambda i, j, s=0: s * mm + j * (na + 1) + i
    F, C = [], []
    for j in range(nz):
        for i in range(na):
            F.append((i0(i, j + 1), i0(i + 1, j + 1), i0(i + 1, j), i0(i, j)))
            C.append(mau)
            F.append((i0(i, j, 1), i0(i + 1, j, 1), i0(i + 1, j + 1, 1), i0(i, j + 1, 1)))
            C.append(trong)
    for i in range(na):
        F += [(i0(i, nz, 1), i0(i + 1, nz, 1), i0(i + 1, nz), i0(i, nz)), (i0(i, 0), i0(i + 1, 0), i0(i + 1, 0, 1), i0(i, 0, 1))]
        C += [mau, mau]
    for j in range(nz):
        F += [(i0(0, j), i0(0, j, 1), i0(0, j + 1, 1), i0(0, j + 1)), (i0(na, j + 1), i0(na, j + 1, 1), i0(na, j, 1), i0(na, j))]
        C += [mau, mau]
    it = iter(C)
    g0 = len(k.F)
    k.them((np.array(V), F), lambda _: next(it), w, vien=vien)
    if hasattr(k, "che"):
        for i in range(0, 2 * na * nz, 2):
            k.che[g0 + i] = "chinh"
    v0 = len(k.V) - len(V)
    for s_ in (0, 1):
        for i in range(na + 1):
            k.day[v0 + i0(i, 0, s_)] = 0  # hàng trên cùng lẩn vào thân: không viền
        if not mep:
            for j in range(nz + 1):
                k.day[v0 + i0(0, j, s_)] = k.day[v0 + i0(na, j, s_)] = 0


def vien_ta(k, m, a0, a1, zt, zd, rong, mau, noi=0.0085, gau=True, hai_ben=True, muc=False, gon=None, vl=0, lui=0.0):
    """Đường viền dọc hai mép tà và gấu, dán lên tà (toạ độ u = góc·0,11)."""
    u0, u1 = a0 * 0.11, a1 * 0.11
    n = 9
    gn = gon or (lambda a: 0)
    if hai_ben:
        for u, s in ((u0 + lui, 1), (u1 - lui, -1)):
            z = np.linspace(zt, zd + gn(u / 0.11), n)
            heso = [0.11 / max(1e-3, float(np.linalg.norm(m(u + 0.001, q) - m(u, q))) / 0.001 * 0.11) for q in z]
            duong = np.array([(u + s * rong * 0.5 * h, q) for h, q in zip(heso, z)])
            if muc:
                k.them(net(duong + [[s * rong * 0.62 * h, 0] for h in heso], 0.0055, m, noi - 0.0005, False), MUC, w_than, vien=0)
            k.them(net(duong, rong * np.array(heso), m, noi, False), mau, w_than, vien=0, vl=vl)
    if gau:
        us = np.linspace(u0, u1, max(10, int((a1 - a0) * 6)))
        d = np.array([(u, zd + gn(u / 0.11) + rong * 0.5 + lui) for u in us])
        if muc:
            k.them(net(d + [0, rong * 0.62], 0.0055, m, noi - 0.0005, False), MUC, w_than, vien=0)
        k.them(net(d, rong, m, noi + 0.0004, False), mau, w_than, vien=0, vl=vl)


def dai_lung(k, m, z0, z1, n=18, noi=0.010, nep=True, mau="#ffffff"):
    n = so_canh(n)
    zs = [(z0, -0.012), (z0 + 0.002, noi * 0.7), ((z0 + z1) / 2, noi), (z1 - 0.002, noi * 0.7), (z1, -0.012)]
    vong = [m.vong(z, n, q) for z, q in zs]
    k.them(luoi_kin(vong, (0, 0, z0), (0, 0, z1)), mau, w_than, vl=1)
    if nep:
        for t, l in ((0.34, 0), (0.67, 1.3)):
            z = z0 + (z1 - z0) * t
            u = np.linspace(-0.30, 0.30, 15)
            k.them(net(np.c_[u, z + 0.0035 * np.sin(u * 26 + l)], 0.0045, m, noi + 0.0022, False), MUC, w_than, vien=0)


def vat_cheo(k, m, mau, lot="#f1e9dc", rong=0.032, day=0.500, mo=0.049, yem=True, muc=True, ngoai=-1):
    """Cổ chéo: vạt ngoài phủ sang bên phải nhân vật."""
    if yem:
        dan(k, [(-0.052, 0.793), (0.052, 0.793), (0.034, 0.740), (0.0, 0.680), (-0.034, 0.740)], 0.0035, lot, m, w_than)
    for s, noi in ((-ngoai, 0.0050), (ngoai, 0.0100)):
        d = [(-s * mo, 0.796), (-s * mo * 0.86, 0.752), (-s * 0.006, 0.675), (s * 0.052, 0.600), (s * 0.092, day)]
        d = cong(d if s == ngoai else [*d[:3], (s * 0.012, 0.650)], 5)
        if muc:
            k.them(net(d, rong + 0.012, m, noi, False), MUC, w_than, vien=0)
        k.them(net(d, rong, m, noi + 0.0025, False), mau, w_than, vien=0)


def nep_ao(k, m, ds, mau=MUC, rong=0.0065, noi=0.0042):
    for u, a, b in ds:
        k.them(net(cong([(u, a), (u * 1.05 + 0.004, (a + b) / 2), (u * 1.10, b)], 3), rong, m, noi), mau, w_than, vien=0)


Z_VAI = 0.725


def w_tay(b, ru):
    s = 1 if b == "L" else -1

    def w(p):
        x = p[0] * s
        a, c = float(muot(0.105, 0.170, x)), float(muot(0.275, 0.355, x))
        r = float(muot(0.030, 0.030 + ru, Z_VAI - p[2])) * float(muot(0.33, 0.42, x)) if ru > 0.03 else 0.0
        return {"than": 1 - a, f"tay_tren_{b}": a * (1 - c), f"tay_duoi_{b}": a * c * (1 - r), f"tay_ao_{b}": a * c * r}

    return w


def tay(k, c, hang, ru=0.0, mau_h=None, xoe=("L", "R"), co_tay=None, n=9, trong=None):
    """Hai tay: hang = [(x, trên, dưới, sâu)] dựng ở dáng chữ T; mau_h(chỉ số vòng) -> màu. xoe: tay nào xoè ngón."""
    toi = trong or pha(c["ao"], MUC, 0.55)
    for b, s in (("L", 1), ("R", -1)):
        m = so_canh(n)
        g = np.arange(m) * 2 * math.pi / m
        vong = [np.c_[np.full(m, x), sau * np.cos(g), Z_VAI + np.where(np.sin(g) > 0, tr, du) * np.sin(g)] for x, tr, du, sau in hang]
        V, F = luoi_kin(vong, (hang[0][0] - 0.006, 0, Z_VAI), (hang[-1][0] - 0.01, 0, Z_VAI))
        lon_nhat = max(range(len(hang)), key=lambda i: hang[i][0])
        mau = []
        for i in range(len(F)):
            h = (i - m) // m if i >= m else -1
            mau.append(toi if h >= lon_nhat else (mau_h(h) if mau_h and h >= 0 else None) or c["ao"])
        V = V * np.array([s, 1, 1])
        F = [f[::-1] for f in F] if s < 0 else F
        it = iter(mau)
        k.them((V, F), lambda _: next(it), w_tay(b, ru))
        ban_tay(k, c, b, s, b in xoe, co_tay)


def ban_tay(k, c, b, s, xoe, co_tay):
    da, bt = c["da"], f"ban_tay_{b}"
    P = lambda x, y, z: (s * x, y, Z_VAI + z)
    k.them(ong([P(0.345, 0, 0), P(0.41, 0, 0), P(0.478, 0, 0)], [0.029, 0.026, 0.0215], 8), co_tay or da, f"tay_duoi_{b}", vien=0.75)
    if xoe:  # bàn tay mềm, ngón hơi cong
        k.them(dich(bau(0.034, 0.029, 0.0165, 9, 6), P(0.503, 0, -0.001)), da, bt, vien=0.75)
        for i, (y, dai, cong_) in enumerate(((-0.0195, 0.047, 0.010), (-0.0065, 0.053, 0.013), (0.0065, 0.050, 0.018), (0.0185, 0.040, 0.024))):
            k.them(ong([P(0.520, y, 0.0), P(0.520 + dai * 0.55, y * 1.15, -cong_ * 0.35), P(0.520 + dai, y * 1.2, -cong_)], [0.0092, 0.0084, 0.0050], 4), da, bt, vien=0.6)
        k.them(ong([P(0.488, -0.020, 0.0), P(0.508, -0.043, -0.006), P(0.530, -0.050, -0.012)], [0.0105, 0.0092, 0.0055], 5), da, bt, vien=0.6)
    else:  # nắm hờ quanh đồ cầm
        k.them(dich(bau(0.035, 0.030, 0.031, 9, 6), P(0.507, 0.002, 0)), da, bt, vien=0.75)
        for i in range(4):
            z = 0.0225 - 0.0150 * i
            k.them(ong([P(0.520, 0.016, z), P(0.5385, -0.006, z), P(0.524, -0.027, z), P(0.507, -0.028, z)], [0.0085, 0.0092, 0.0088, 0.0060], 5), da, bt, vien=0.55)
        k.them(ong([P(0.492, -0.018, 0.018), P(0.510, -0.036, 0.026), P(0.530, -0.033, 0.022)], [0.0105, 0.0095, 0.0060], 5), da, bt, vien=0.6)


def chan(k, c, kieu):
    """kieu: 'bum' quần phồng túm ống + giày bệt · 'xa_cap' · 'ung' (bốt) · 'vay' (chỉ hài và ống quần thẳng)."""
    for b, s in (("L", 1), ("R", -1)):
        x = s * 0.085
        o, bc = f"ong_{b}", f"ban_chan_{b}"
        w = lambda p, b=b: {f"dui_{b}": 1 - float(muot(0.245, 0.165, p[2])), f"ong_{b}": float(muot(0.245, 0.165, p[2]))}
        doc = lambda ds, r, n=8: ong([(x + s * dx, dy, z) for dx, dy, z in ds], r, n)
        if kieu in ("bum", "vay"):
            if kieu == "bum":
                k.them(doc([(-0.022, 0, 0.40), (-0.012, 0, 0.33), (0, 0, 0.25), (0, 0, 0.17), (0, 0, 0.125), (0, 0, 0.100), (0, 0, 0.096)], [0.046, 0.053, 0.060, 0.061, 0.060, 0.043, 0.028], 8), c["quan"], w)
            k.them(doc([(0, 0, 0.115), (0, 0, 0.075), (0, -0.004, 0.045)] if kieu == "bum" else [(0, 0.004, 0.125), (0, 0, 0.085), (0, -0.004, 0.045)], [0.026, 0.0235, 0.026] if kieu == "bum" else [0.020, 0.0245, 0.026], 7), c["da"] if kieu == "bum" else "#f2efe6", o if kieu == "bum" else w, vien=0.75)
        elif kieu == "xa_cap":
            k.them(doc([(-0.022, 0, 0.40), (-0.010, 0, 0.34), (0.004, 0, 0.27), (0.004, -0.002, 0.215), (0.002, 0, 0.178), (0, 0, 0.160), (0, 0, 0.154)], [0.046, 0.054, 0.068, 0.069, 0.062, 0.043, 0.030]), c["quan"], w)
            k.them(doc([(0, 0, 0.180), (0, 0, 0.11), (0, 0, 0.055)], [0.036, 0.034, 0.030], 8), XA_CAP, o, vien=0.85)
            for z, ng in ((0.138, 10), (0.112, -8), (0.088, 9), (0.068, -6)):
                r = 0.0362
                V, F = ong([(r * math.cos(a), r * math.sin(a), r * math.cos(a) * math.tan(math.radians(ng))) for a in np.linspace(0, 2 * math.pi, 10)], 0.0026, 3)
                k.them(dich((V, F[3:-3]), (x, 0, z)), pha(XA_CAP, MUC, 0.6), o, vien=0)
        else:
            k.them(doc([(-0.022, 0, 0.40), (-0.010, 0, 0.34), (0.003, 0, 0.27), (0.003, -0.002, 0.215), (0, 0, 0.185), (0, 0, 0.170)], [0.026, 0.036, 0.059, 0.063, 0.053, 0.036]), c["quan"], w)
            k.them(doc([(0, 0, 0.196), (0, 0, 0.192), (0, 0, 0.150), (0, 0, 0.100), (0, -0.003, 0.050)], [0.030, 0.046, 0.044, 0.037, 0.036], 9), c["giay"], o)
            for z, g_ in ((0.105, 9), (0.080, -7)):
                r = 0.0390
                V, F = ong([(r * math.cos(a), r * math.sin(a), r * math.cos(a) * math.tan(math.radians(g_))) for a in np.linspace(-math.pi * 0.95, -0.05 * math.pi, 7)], 0.0024, 4)
                k.them(dich((V, F), (x, 0, z)), MUC, o, vien=0)
        # bàn chân
        if kieu == "ung":
            k.them(dich(bau(0.039, 0.074, 0.034, 10, 6), (x, -0.030, 0.036)), c["giay"], bc)
        else:
            k.them(dich(bau(0.031, 0.056, 0.030, 9, 5), (x, -0.020, 0.036)), c["da"] if kieu == "bum" else "#f2efe6" if kieu == "vay" else XA_CAP, bc, vien=0.6)
            n = so_canh(11)
            g = np.arange(n) * 2 * math.pi / n  # hài mũi thon, cổ khoét
            vg = []
            for q, z in ((0.86, 0.004), (1.0, 0.012), (1.0, 0.026), (0.93, 0.036), (0.74, 0.039)):
                vg.append(np.array([(x + 0.0375 * q * math.cos(a), -0.028 + (0.076 if math.sin(a) < 0 else 0.066) * q * math.sin(a), z + (0.012 if q < 1 and z > 0.03 else 0.004) * max(0, -math.sin(a)) ** 2 * (z > 0.02)) for a in g]))
            k.them(luoi_kin(vg, (x, -0.028, 0.003), (x, -0.028, 0.026)), c["giay"], bc)
        k.them(dich(bau(0.0405, 0.078, 0.010, 9, 3), (x, -0.030, 0.010)), "#e9dfc6" if kieu != "ung" else "#3a2a24", bc, vien=0.6)


def quai(k, m, mau, rong=0.026):
    for s in (-1, 1):
        d = cong([(s * 0.108, 0.752), (s * 0.104, 0.700), (s * 0.118, 0.630), (s * 0.150, 0.560), (s * 0.215, 0.520)], 4)
        k.them(net(d, rong + 0.012, m, 0.0125, False), MUC, w_than, vien=0)
        k.them(net(d, rong, m, 0.0150, False), mau, w_than, vien=0)
        k.them(ong([m(s * 0.108, 0.742, 0.010), (s * 0.097, -0.012, 0.772), (s * 0.092, 0.040, 0.766), (s * 0.088, 0.090, 0.720)], 0.0125, 6, 0.5), mau, "than", vien=0.7)


def chun(k, m, u, v, dai=0.020, vl=0, mau="#8fc9a4", goc=0):
    """Khuy tết: một thanh ngang hai đầu tròn."""
    h = np.array([math.cos(goc), math.sin(goc)]) * dai
    k.them(net(np.array([(u, v) - h, (u, v), (u, v) + h]), 0.0095, m, 0.0100, False), mau, w_than, vien=0, vl=vl)
    for q in ((u, v) - h, (u, v) + h):
        k.them(dich(bau(0.0074, 0.0074, 0.0074, 5, 3), m(*q, 0.010)), mau, w_than, vien=0.45, vl=vl)


# ---------- từng phái ----------

def dung_rua(k, c):
    m = Than("dai")
    than_ao(k, m, c, 0.352)
    chan(k, c, "bum")
    # tà trước, tà sau xẻ cao hai bên
    gon = lambda a: 0.012 * (abs(a if abs(a) < math.pi / 2 else math.pi - abs(a)) / 1.3) ** 2
    ta(k, m, -1.36, 1.36, 0.440, 0.118, c["ao"], c["dam"], noi=0.012, na=10)
    ta(k, m, math.pi - 1.36, math.pi + 1.36, 0.440, 0.128, c["ao"], c["dam"], noi=0.012, na=8)
    vien_ta(k, m, -1.36, 1.36, 0.390, 0.118, 0.013, "#ffffff", vl=1, noi=0.0155)
    vien_ta(k, m, math.pi - 1.36, math.pi + 1.36, 0.390, 0.128, 0.013, "#ffffff", vl=1, noi=0.0155)
    hoa = pha(c["ao"], "#d9f2dc", 0.34)
    for s in (-1, 1):  # vân mây thêu ở góc tà
        for (x, y), r in (((0.082, 0.165), 0.017), ((0.108, 0.205), 0.013), ((0.052, 0.150), 0.011)):
            d = [(s * (x + r * (1 - t / 7) * math.cos(t)), y + r * (1 - t / 7) * math.sin(t)) for t in np.linspace(0, 5.6, 9)]
            k.them(net(np.array(d), 0.0045, m, 0.0145, False), hoa, w_than, vien=0)
    for (x, y), g in (((0.036, 0.655), 0.6), ((-0.020, 0.300), 1.2), ((0.035, 0.420), 2.3), ((0.060, 0.545), -0.5)):  # cành hoa chìm
        for j in range(3):
            q = g + j * 1.15
            dan(k, elip(x + 0.013 * math.cos(q), y + 0.013 * math.sin(q), 0.0105, 0.0050, 8, math.degrees(q)), 0.0142 if y < 0.40 else 0.0030, hoa, m, w_than, vong=1)
    # cổ đứng, vạt cài khuy
    k.them(tien([(0.040, 0.762), (0.053, 0.764), (0.0475, 0.806), (0.038, 0.808)], 14, 0.96), c["ao"], "than")
    k.them(tien([(0.038, 0.798), (0.0500, 0.799), (0.0480, 0.811), (0.036, 0.812)], 14, 0.96), "#ffffff", "than", vien=0.5, vl=1)
    d = cong([(0.0, 0.768), (-0.026, 0.738), (-0.066, 0.702), (-0.115, 0.668), (-0.140, 0.600), (-0.150, 0.480), (-0.150, 0.390)], 4)
    k.them(net(d, 0.0075, m, 0.0050, False), "#ffffff", w_than, vien=0, vl=1)
    for u, v, g in ((-0.012, 0.752, 0.9), (-0.066, 0.703, 0.9), (-0.142, 0.575, 0), (-0.150, 0.515, 0), (-0.150, 0.455, 0)):
        chun(k, m, u, v, 0.017, 1, "#ffffff", g)
    nep_ao(k, m, [(0.075, 0.600, 0.545), (-0.050, 0.480, 0.415), (0.090, 0.470, 0.400)], pha(c["ao"], MUC, 0.62))
    nep_ao(k, m, [(-0.055, 0.36, 0.20), (0.050, 0.34, 0.22)], pha(c["ao"], MUC, 0.55), noi=0.0145)
    hang = [(0.055, 0.022, 0.044, 0.045), (0.095, 0.034, 0.049, 0.048), (0.150, 0.0415, 0.050, 0.049), (0.225, 0.045, 0.047, 0.046), (0.300, 0.047, 0.054, 0.049), (0.370, 0.052, 0.074, 0.055), (0.415, 0.056, 0.086, 0.060),
            (0.428, 0.057, 0.089, 0.061), (0.436, 0.057, 0.090, 0.061), (0.436, 0.048, 0.080, 0.052), (0.380, 0.034, 0.045, 0.036)]
    tay(k, c, hang, 0.05, lambda h: {5: pha(c["ao"], c["lot"], 0.45), 6: c["lot"], 7: c["dam"]}.get(h), xoe=("L",))

    mai_ngoc(k)
    quai(k, m, "#9a7446")

    # tóc: rẽ lệch, ôm mặt, gom sang vai phải buộc lại
    ch = chan_toc([(-math.pi, -0.62), (-2.2, -0.60), (-1.75, -0.42), (-1.45, 0.02), (-1.10, 0.06), (-0.75, 0.26), (-0.30, 0.52), (0.10, 0.66), (0.45, 0.46), (0.80, 0.14), (1.10, -0.18), (1.50, -0.42), (2.2, -0.60), (math.pi, -0.62)])
    mu_toc(k, c, ch, 0.022, n=22)
    bong_toc(k, c, 0.022, [(-0.95, 0.72, 0.98), (-0.62, 0.80, 1.05), (0.62, 0.66, 0.95), (0.90, 0.62, 0.86), (-1.9, 0.45, 0.85), (2.0, 0.40, 0.80), (2.7, 0.45, 0.85)])
    for a in (1.8, 2.15, 2.5, 2.85, -3.05, -2.7, -2.35, -2.0):  # sợi chải sau gáy
        co_cung(k, [(a * 0.9, 0.95), (a, 0.45), (a * 1.01, -0.10), (a * 1.0, -0.45)], [0.002, 0.026, 0.026, 0.002], 0.0345, pha(c["toc"], c["sang"], 0.40), mat_goc, buoc=2)
    T, S, X = c["toc"], c["sang"], pha(c["toc"], c["sang"], 0.45)
    lon(k, [H(0.16, 1.10, 0.020), H(-0.10, 0.72, 0.030), H(-0.52, 0.44, 0.032), H(-0.98, 0.22, 0.030), H(-1.42, 0.10, 0.030), H(-1.85, -0.02, 0.028)], [0.020, 0.044, 0.050, 0.044, 0.036, 0.018], 0.020, T, "dau", S, [(0.30, 0.52)], soi=X)
    lon(k, [H(0.20, 1.12, 0.018), H(-0.35, 0.92, 0.030), H(-0.95, 0.62, 0.032), H(-1.55, 0.36, 0.030), H(-2.05, 0.05, 0.026)], [0.022, 0.050, 0.056, 0.050, 0.020], 0.018, T, "dau", S, [(0.34, 0.50)], soi=X)
    lon(k, [H(0.10, 1.10, 0.020), H(0.34, 0.76, 0.032), H(0.68, 0.40, 0.034), H(0.96, 0.02, 0.034), H(1.08, -0.38, 0.030), (0.158, -0.092, 0.862), (0.150, -0.112, 0.800)], [0.020, 0.042, 0.050, 0.050, 0.042, 0.024, 0.003], 0.020, T,
        w_rau(0.90, 0.60, 0.50), S, [(0.24, 0.42)], treo=True, soi=X)
    lon(k, [H(0.55, 1.05, 0.018), H(0.90, 0.62, 0.030), H(1.22, 0.12, 0.032), H(1.45, -0.36, 0.030), (0.172, 0.000, 0.850), (0.160, 0.010, 0.795)], [0.022, 0.050, 0.056, 0.050, 0.034, 0.004], 0.022, T, w_rau(0.90, 0.60, 0.50), S, [(0.26, 0.40)], treo=True, soi=X)
    lon(k, [H(-1.22, 0.02, 0.012), H(-1.16, -0.28, 0.018), (-0.158, -0.075, 0.880), (-0.140, -0.095, 0.835)], [0.012, 0.015, 0.012, 0.002], 0.009, T, vien=0.8)
    # đuôi tóc vắt trước vai phải
    wt = w_rau(0.86, 0.74, 0.66)
    lon(k, [H(2.6, -0.02, 0.012), H(-2.75, -0.30, 0.022), H(-2.20, -0.52, 0.024), (-0.128, 0.058, 0.838), (-0.138, -0.020, 0.812), (-0.118, -0.098, 0.768), (-0.096, -0.140, 0.712)], [0.05, 0.085, 0.080, 0.064, 0.055, 0.046, 0.024], [0.02, 0.04, 0.050, 0.050, 0.046, 0.040, 0.022], T, wt, S, [(0.62, 0.80)], treo=True, soi=X,
        N=lambda p: (p[0] * 1.0, p[1] - 0.02, 0.05 + (0.35 if p[2] < 0.85 else 0)))
    k.them(dich(bau(0.027, 0.025, 0.013, 10, 5), (-0.095, -0.142, 0.704), quay(-8, 6, 0)), "#ffffff", "rau", vien=0.8, vl=1)
    lon(k, [(-0.096, -0.143, 0.700), (-0.106, -0.158, 0.655), (-0.098, -0.160, 0.605), (-0.086, -0.150, 0.548)], [0.018, 0.034, 0.028, 0.003], [0.018, 0.028, 0.022, 0.004], T, wt, S, [(0.25, 0.55)], treo=True, N=lambda p: (0, -1, 0))
    lon(k, [(-0.090, -0.146, 0.698), (-0.084, -0.160, 0.650), (-0.078, -0.156, 0.592)], [0.012, 0.020, 0.002], [0.014, 0.016, 0.004], T, wt, treo=True, N=lambda p: (0.2, -1, 0))
    # trâm ngọc đầu mây, tua rủ
    ngoc, ngoc2 = "#5fb58a", "#9fe0bd"
    A, B = np.array([-0.130, 0.100, 1.065]), np.array([-0.275, 0.060, 1.082])
    k.them(ong([A, (A + B) / 2 + [0, 0, 0.004], B], [0.006, 0.008, 0.010], 6), ngoc, "dau", vien=0.8)
    for dx, dz, r in ((0, 0.004, 0.018), (-0.016, 0.014, 0.013), (0.012, 0.018, 0.012), (-0.014, -0.008, 0.011)):
        k.them(dich(bau(r, r * 0.8, r, 7, 5), B + [dx, 0, dz]), ngoc2 if dx else ngoc, "dau", vien=0.7)
    k.them(ong([B + [-0.004, 0, -0.012], B + [-0.004, 0, -0.045]], 0.0028, 4), ngoc, "mu", vien=0.4)
    k.them(dich(bau(0.0085, 0.0085, 0.0085, 6, 5), B + [-0.004, 0, -0.050]), ngoc2, "mu", vien=0.7)
    k.them(ong([B + [-0.004, 0, -0.056], B + [-0.004, 0, -0.075], B + [-0.004, 0, -0.112]], [0.005, 0.0095, 0.0070], 6), ngoc, "mu", vien=0.7)


def mai_ngoc(k):
    """Mai rùa ngọc bóng, nhỏ và cao hơn mai nam, ôm gọn lưng."""
    rx, rz, sau, tam = 0.222, 0.272, 0.165, np.array([0, 0.112, 0.575])
    R = quay(-7)

    def vom(x, z, noi=0.0):
        p = min(1.0, math.hypot(x / rx, z / rz))
        return tam + R @ np.array([x, sau * (1 - p**2.4) ** 0.72 + noi, z])

    n = so_canh(24)
    g = np.arange(n) * 2 * math.pi / n
    vong = [np.array([vom(rx * p * math.cos(a), -rz * p * math.sin(a)) for a in g]) for p in (1.0, 0.97, 0.88, 0.72, 0.5, 0.26)]
    k.them(luoi_kin(vong, tam + R @ np.array([0, -0.022, 0]), vom(0, 0)), "#4c7f4c", "lung")
    so, m = 24, 5
    V = []
    for i in range(so):
        a = 2 * math.pi * i / so
        ra = np.array([math.cos(a), 0, math.sin(a)])
        V += [tam + R @ (ra * [rx * 1.01, 0, rz * 1.01] + 0.022 * (math.cos(t) * ra + math.sin(t) * np.array([0, 1, 0]))) for t in np.arange(m) * 2 * math.pi / m]
    F = [(i * m + j, ((i + 1) % so) * m + j, ((i + 1) % so) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(so) for j in range(m)]
    P = [np.array(V[q]) for q in F[0]]
    if np.cross(P[1] - P[0], P[2] - P[0]) @ (P[0] - (tam + R @ np.array([rx * 1.01, 0, 0]))) < 0:
        F = [f[::-1] for f in F]
    k.them((np.array(V), F), lambda t: "#b9b46a" if int((math.atan2(t[2] - tam[2], t[0]) / (2 * math.pi) % 1) * 24) % 2 else "#a39c55", "lung")
    ep = lambda u, v, noi: vom(-u, v, noi)

    def vay_rua(poly, mau):
        p = np.asarray(poly, float)
        p = np.vstack([(p[i], (p[i] + p[(i + 1) % len(p)]) / 2) for i in range(len(p))])
        t = p.mean(0)
        rong = float(np.mean(np.linalg.norm(p - t, axis=1)))
        for lui, noi, m_ in ((0.0, 0.0045, MUC), (0.0065, 0.0085, mau), (0.022, 0.0125, pha(mau, "#d9f0a8", 0.42))):
            dan(k, t + (p - t) * (1 - lui / rong), noi, m_, ep, "lung", vong=1)
        q = t + np.array([0.030, 0.034]) * (rong / 0.075)  # ánh ngọc
        dan(k, elip(*q, rong * 0.20, rong * 0.09, 6, 35), 0.0165, "#eefbd8", ep, "lung", vong=1)

    zs = np.linspace(rz * 0.86, -rz * 0.86, 6)
    q = rx / 0.345
    for i in range(5):
        a, b = zs[i], zs[i + 1]
        w1, w2, rr = (0.055 if i == 0 else 0.068) * q, (0.055 if i == 4 else 0.068) * q, (0.098 if 0 < i < 4 else 0.082) * q
        vay_rua([(-w1, a), (-rr, (a + b) / 2), (-w2, b), (w2, b), (rr, (a + b) / 2), (w1, a)], "#74a65a")
    giua = [(zs[i] + zs[i + 1]) / 2 for i in range(5)]
    bien = lambda z: rx * 0.90 * math.sqrt(max(0.05, 1 - (z / rz) ** 2))
    for s in (-1, 1):
        for i in range(4):
            a, b, m_ = giua[i], giua[i + 1], zs[i + 1]
            p = [((0.097 if i else 0.081) * q, a), (0.067 * q, m_), ((0.097 if i < 3 else 0.081) * q, b), (bien(b * 1.06), b * 1.06), (bien(m_), m_), (bien(a * 1.06), a * 1.06)]
            vay_rua([(s * u, v) for u, v in p], "#639650")


def gay_truc():
    """Gậy trúc mảnh, gốc là chỗ nắm."""
    k = Khoi()
    moc = np.linspace(-0.455, 0.66, 8)
    tre, dot = "#b9a659", "#8d7a38"
    for i in range(7):
        a, b = moc[i], moc[i + 1]
        k.them(ong([(0, 0, a + 0.003), (0, 0, (a + b) / 2), (0, 0, b - 0.003)], [0.0148, 0.0126, 0.0148], 6), pha(tre, "#d9cd7e", 0.25 * (i % 2)), vien=0.9)
        if i:
            k.them(ong([(0, 0, a - 0.004), (0, 0, a + 0.004)], 0.0172, 6), dot, vien=0.6)
        k.them(ong([(0.004, -0.0125, a + 0.03), (0.004, -0.0125, b - 0.05)], 0.0022, 3), "#ece2a4", vien=0)
    return k


def dung_dong_nat(k, c):
    m = Than("ngan")
    than_ao(k, m, c, 0.276)
    chan(k, c, "xa_cap")
    da = c["da"]
    dan(k, [(-0.056, 0.794), (0.056, 0.794), (0.036, 0.740), (0.0, 0.680), (-0.036, 0.740)], 0.0035, "#efe0c2", m, w_than)
    dan(k, [(-0.050, 0.794), (0.050, 0.794), (0.034, 0.756), (0.0, 0.738), (-0.034, 0.756)], 0.0045, da, m, w_than, vl=0)
    vat_cheo(k, m, c["lot"], yem=False, rong=0.030, mo=0.060)
    k.them(net(cong([(0.060, 0.445), (0.072, 0.37), (0.078, 0.280)], 4), 0.0075, m, 0.0042, False), MUC, w_than, vien=0)
    g = np.linspace(-math.pi, math.pi, 34) * 0.11
    k.them(net(np.c_[g, np.full(34, 0.284)], 0.014, m, 0.0045, False), c["lot"], w_than, vien=0)
    dai_lung(k, m, 0.448, 0.512)
    nep_ao(k, m, [(-0.075, 0.440, 0.360), (0.030, 0.440, 0.375), (0.115, 0.440, 0.350), (-0.130, 0.440, 0.340), (0.070, 0.560, 0.518), (-0.075, 0.600, 0.545)])

    def va(mt, w, u, v, r, mau, goc, hoa=False, lat=False, ngang=1.0):
        t = math.radians(goc)
        q = np.array([(-r, -r), (r, -r), (r, r), (-r, r)]) @ np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]])
        p = np.vstack([np.linspace(q[i], q[(i + 1) % 4], 3)[:-1] for i in range(4)]) * [ngang, 1] + [u, v]
        g0 = len(k.F)
        tam = p.mean(0)
        dan(k, tam + (p - tam) * 1.16, 0.0050, MUC, mt, w)
        dan(k, p, 0.0070, mau, mt, w)
        for i in range(8):
            h = don_vi(np.r_[(p[i] - tam), 0])[:2]
            if i % 2:
                k.them(net(np.array([p[i] - h * 0.005, p[i] + h * 0.007]), 0.0040, mt, 0.0088, False), MUC, w, vien=0)
        if hoa:  # miếng vá thêu hoa năm cánh
            for i in range(5):
                a = 2 * math.pi * i / 5 + 0.3
                dan(k, elip(tam[0] + r * 0.40 * math.cos(a), tam[1] + r * 0.40 * math.sin(a), r * 0.30, r * 0.19, 8, math.degrees(a)), 0.0086, "#f0c36a", mt, w, vong=1)
            dan(k, elip(*tam, r * 0.17, r * 0.17, 8), 0.0096, "#c8352b", mt, w, vong=1)
        if lat:
            k.F[g0:] = [f[::-1] for f in k.F[g0:]]

    va(m, w_than, -0.062, 0.655, 0.018, "#8d877f", 8, True)
    va(m, w_than, 0.098, 0.340, 0.021, "#7f8a94", -8)
    va(m, w_than, 0.085, 0.575, 0.016, "#e8b45c", 6)
    va(m, w_than, -0.300, 0.620, 0.026, "#8d877f", 10, True)
    va(m, w_than, 0.300, 0.330, 0.026, "#7f8a94", 0)
    for b, s in (("L", 1), ("R", -1)):
        mq = lambda u, v, noi=0, s=s: np.array([s * 0.088 + math.sin(u / 0.07) * ((r := float(np.interp(v, [0.178, 0.215, 0.27, 0.34], [0.062, 0.070, 0.071, 0.067]))) + noi), -math.cos(u / 0.07) * (r + noi), v])
        va(mq, lambda p, b=b: {f"dui_{b}": 1 - float(muot(0.245, 0.165, p[2])), f"ong_{b}": float(muot(0.245, 0.165, p[2]))}, 0.008 * s, 0.236, 0.024, "#7f8a94" if s > 0 else "#8d877f", 5 * s, s < 0)
        mt = lambda u, v, noi=0, s=s: np.array([s * v, -math.cos(u / 0.05) * (0.050 + noi), Z_VAI + math.sin(u / 0.05) * (0.053 + noi)])
        va(mt, w_tay(b, 0.0), 0.018, 0.205, 0.022, "#8d877f" if s < 0 else "#e8b45c", 5, s < 0, lat=s > 0)
    # tay áo xắn, cẳng tay trần, vòng ốc vít
    hang = [(0.055, 0.022, 0.044, 0.045), (0.095, 0.035, 0.050, 0.050), (0.150, 0.0440, 0.054, 0.053), (0.225, 0.053, 0.055, 0.054), (0.290, 0.055, 0.058, 0.056), (0.325, 0.052, 0.055, 0.053), (0.332, 0.056, 0.059, 0.057),
            (0.358, 0.056, 0.059, 0.057), (0.364, 0.050, 0.053, 0.051), (0.350, 0.034, 0.036, 0.035)]
    tay(k, c, hang, 0.0, lambda h: c["lot"] if h in (6, 7) else None, xoe=("R",))
    sat, sang = "#a9acb3", "#d6d8db"
    for i, x in enumerate((0.412, 0.430, 0.448)):
        for s, b in ((-1, "R"), (1, "L")):
            if s > 0 and i == 0:
                continue
            V, F = ong([(0, 0.0300 * math.cos(a), 0.0300 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)], 0.0078, 3)
            k.them(dich((V, F[3:-3]), (s * x, 0, Z_VAI), quay(0, 6 * (i - 1), 0)), sat if i % 2 else sang, f"tay_duoi_{b}", vien=0.6)
    for a in (-0.6, 0.6, 1.8):
        k.them(dich(tien([(0.004, 0), (0.0085, 0.001), (0.0085, 0.007), (0.004, 0.008)], 6), (-0.430, 0.0345 * math.sin(a) * -1, Z_VAI + 0.0345 * math.cos(a)), quay(math.degrees(a), 0, 0)), "#e0a94a", "tay_duoi_R", vien=0.5)
    toc_xoan(k, c)


def xoan(k, dau, cuoi, r, vong_, ban, mau, sang, w, pha_=0.0, buoc=5, n=4, vien=0.75):
    """Lọn tóc xoăn lò xo từ dau tới cuoi."""
    dau, cuoi = np.asarray(dau, float), np.asarray(cuoi, float)
    T = don_vi(cuoi - dau)
    u = don_vi(np.cross(T, [0, 1, 0.1]))
    v = np.cross(T, u)
    m = int(vong_ * buoc) + 1
    t = np.linspace(0, 1, m)
    bk = r * np.interp(t, [0, 0.15, 0.75, 1], [0.3, 1, 0.95, 0.55])
    P = [dau + (cuoi - dau) * q + b * (math.cos(2 * math.pi * vong_ * q + pha_) * u + math.sin(2 * math.pi * vong_ * q + pha_) * v) for q, b in zip(t, bk)]
    k.them(ong(P, ban * np.interp(t, [0, 0.2, 0.8, 1], [0.8, 1.0, 0.85, 0.15]), n), lambda p: sang if (don_vi(np.r_[p[:2] - (dau + (cuoi - dau) * 0.5)[:2], 0]) @ np.array([-0.4, -0.9, 0])) > 0.88 else mau, w, vien=vien)


def toc_xoan(k, c):
    T, S = c["toc"], c["sang"]
    ch = chan_toc([(-math.pi, -0.62), (-2.2, -0.55), (-1.75, -0.40), (-1.40, 0.04), (-1.10, 0.10), (-0.80, 0.24), (-0.45, 0.47), (-0.12, 0.55), (0.06, 0.62), (0.30, 0.52), (0.60, 0.40), (0.90, 0.18), (1.15, 0.08), (1.45, 0.02), (1.75, -0.40), (2.2, -0.55), (math.pi, -0.62)])
    song = lambda a, t: 0.007 * math.sin(7 * a + 2.0 * math.sin(6 * t)) * math.sin(math.pi * min(1, t * 1.15)) + 0.006
    mu_toc(k, c, ch, 0.024, song, n=22)
    for i, (a, e0, e1) in enumerate([(-1.15, 0.45, 0.85), (-0.70, 0.72, 1.02), (-0.25, 0.80, 1.08), (0.25, 0.78, 1.06), (0.72, 0.68, 1.00), (1.15, 0.45, 0.85), (-1.8, 0.2, 0.75), (1.8, 0.2, 0.75), (2.5, 0.1, 0.7), (-2.5, 0.1, 0.7)]):
        d = [(a + 0.055 * math.sin(4.5 * q + i), e0 + (e1 - e0) * q) for q in np.linspace(0, 1, 7)]
        k.them(net(np.array(d), 0.045, lambda u, v, noi=0: mat_goc(u, v, noi), 0.046), S, "dau", vien=0)
    X = pha(T, S, 0.55)
    wr = w_rau(0.92, 0.72, 0.62)

    def song_(A, B, bien, so, rong, w, lech=0.0, noi=0.030, day=0.011):
        """Lọn gợn chữ S từ A tới B, mỗi đầu là (góc, nâng) trên đầu hoặc điểm 3D."""
        diem = lambda q: H(*q, noi) if len(q) == 2 else np.array(q, float)
        a, b_ = diem(A), diem(B)
        t = don_vi(b_ - a)
        n_ = don_vi(np.array([a[0], a[1], 0.0]))
        v = don_vi(np.cross(t, n_))
        m_ = int(so * 2) + 1
        P = [a + (b_ - a) * i / (m_ - 1) + v * bien * (0 if i == 0 else 1) * (-1) ** i * math.cos(lech) + n_ * bien * 0.5 * math.sin(math.pi * i / (m_ - 1)) for i in range(m_)]
        lon(k, P, [rong * 0.8, rong, rong, rong * 0.9, rong * 0.6, 0.002], day, T, w, S, [(0.30, 0.52)], buoc=2, vien=0.8, canh=3)

    for s in (-1, 1):  # mái rẽ hai bên, mỗi bên ba lọn gợn sóng
        lon(k, [H(s * 0.03, 0.98, 0.026), H(s * 0.16, 0.72, 0.040), H(s * 0.36, 0.66, 0.034), H(s * 0.52, 0.44, 0.042), H(s * 0.76, 0.40, 0.034), H(s * 0.88, 0.16, 0.040), H(s * 1.06, 0.12, 0.030)], [0.014, 0.027, 0.027, 0.025, 0.022, 0.018, 0.003], 0.018, T, "dau", S, [(0.20, 0.38), (0.52, 0.64)], soi=X)
        lon(k, [H(s * 0.10, 1.06, 0.026), H(s * 0.42, 0.88, 0.042), H(s * 0.62, 0.72, 0.034), H(s * 0.88, 0.60, 0.044), H(s * 1.08, 0.38, 0.036), H(s * 1.32, 0.30, 0.042), H(s * 1.48, 0.08, 0.026)], [0.016, 0.029, 0.029, 0.028, 0.028, 0.024, 0.003], 0.019, T, "dau", S, [(0.24, 0.42), (0.56, 0.70)], soi=X)
        lon(k, [H(s * 0.40, 1.14, 0.026), H(s * 0.90, 0.92, 0.042), H(s * 1.18, 0.74, 0.034), H(s * 1.50, 0.58, 0.044), H(s * 1.72, 0.32, 0.036), H(s * 1.95, 0.22, 0.030)], [0.018, 0.032, 0.032, 0.032, 0.026, 0.012], 0.019, T, "dau", S, [(0.28, 0.46)], soi=X)
        song_((s * 0.98, 0.20), (s * 0.158, -0.088, 0.838), 0.011, 2.5, 0.0115, wr)
        song_((s * 1.22, 0.10), (s * 0.182, -0.040, 0.862), 0.012, 2.5, 0.0120, wr, noi=0.034)
    song_((-0.30, 0.60), (-0.40, 0.17), 0.010, 1.5, 0.0095, "dau")
    song_((0.27, 0.62), (0.33, 0.27), 0.009, 1.5, 0.0088, "dau")
    # búi rối trên đỉnh
    O = np.array([0.0, 0.060, 1.226])
    for i, (x, y, z, r) in enumerate([(0, 0, 0.050, 0.078), (-0.062, -0.014, 0.042, 0.050), (0.060, -0.012, 0.046, 0.051), (0.004, 0.052, 0.034, 0.054), (0.026, -0.010, 0.100, 0.046), (-0.036, -0.012, 0.096, 0.042)]):
        k.them(dich(bau(r, r * 0.95, r * 0.86, 8, 5), O + [x, y, z], quay(20 * i, 30 * i, 0)), T, "mu", vien=0.9)
        for h_ in (-0.45, 0.45):
            if i:
                break
            d = [O + [x, y, z] + np.array([(r + 0.002) * math.sin(a + h_), -(r + 0.002) * 0.95 * math.cos(a + h_), (r + 0.002) * 0.80 * math.sin(a * 1.4)]) for a in np.linspace(-0.7, 0.7, 5)]
            k.them(ong(d, [0.001, 0.003, 0.0035, 0.003, 0.001], 3), X, "mu", vien=0)
        q = O + [x, y, z]
        d = [q + quay(0, 25 * i, 0) @ np.array([(r + 0.003) * math.cos(a), -(r + 0.003) * 0.95 * math.sin(a) * 0.80, (r + 0.003) * 0.50 * math.sin(a)]) for a in np.linspace(0.9, 2.2, 5)]
        k.them(ong(d, [0.001, 0.0045, 0.0055, 0.0045, 0.001], 4), S, "mu", vien=0)
    for i, (a, g) in enumerate(((2.6, 0.5), (0.5, 0.2))):
        p = O + [0.060 * math.cos(a), 0.055 * math.sin(a) * 0.8, 0.105]
        xoan(k, p, p + [0.045 * math.cos(a), 0.03 * math.sin(a), 0.035], 0.012, 1.1, 0.0065, T, S, "mu", g)
    # muỗng, nĩa, cán đũa cắm chéo
    bac, bong = "#aeb3bb", "#e6e9ec"
    kim = lambda A, B, r=0.0060: k.them(ong([A, B], r, 6), bac, "mu", vien=0.8)
    C = O + [0, -0.052, 0.046]
    d1, d2 = don_vi([-1, -0.12, 0.50]), don_vi([1, -0.10, 0.55])
    kim(C - d1 * 0.115, C + d1 * 0.125)
    R1 = np.c_[np.cross([0, -1, 0], d1), [0, -1, 0], d1]
    k.them(dich(bau(0.026, 0.0095, 0.036, 10, 6), C + d1 * 0.150, R1), bac, "mu", vien=0.8)
    k.them(dich(bau(0.018, 0.0050, 0.026, 8, 5), C + d1 * 0.150 + [0, -0.0070, 0], R1), bong, "mu", vien=0)
    kim(C - d2 * 0.150, C + d2 * 0.115)
    R2 = np.c_[don_vi(np.cross([0, -1, 0], d2)), [0, -1, 0], d2]
    k.them(dich(hop(0.040, 0.010, 0.030), C + d2 * 0.128, R2), bac, "mu", tron=False, vien=0.8)
    for x in (-0.0155, -0.0052, 0.0052, 0.0155):
        k.them(dich(hop(0.0062, 0.0085, 0.044), C + d2 * 0.162 + R2 @ np.array([x, 0, 0]), R2), bac, "mu", tron=False, vien=0.5)


def can_hai_dia():
    """Đòn cân đồng hai đĩa. Gốc là chỗ nắm giữa đòn; đòn nằm chéo, đầu trong chếch ra trước để tránh bụng."""
    k = Khoi()
    go, sat, sang = "#8a5a35", "#7c7f87", "#b4b8bf"
    h = quay(0, 0, 20)
    X = lambda x, y=0, z=0: h @ np.array([x, y, z])
    k.them(ong([X(-0.235), X(0), X(0.235)], [0.0095, 0.0125, 0.0095], 8), go, vien=0.85)
    for x in (-0.240, 0.240):
        k.them(dich(bau(0.0125, 0.0125, 0.0125, 7, 5), X(x)), "#c9973f", vien=0.7)
    for i in (-3, -2, 2, 3):
        if i:
            V, F = ong([X(0.052 * i, 0.0118 * math.cos(a), 0.0118 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)], 0.0024, 3)
            k.them((V, F[3:-3]), "#e0b052", vien=0)
    for s in (-1, 1):
        O = X(s * 0.215)
        k.them(ong([O, O + [0, 0, -0.036]], 0.0042, 5), "#c9973f", vien=0.4)
        z = -0.158
        for i in range(3):
            a = math.radians(90 + 120 * i)
            k.them(ong([O + [0, 0, -0.034], O + [0.058 * math.cos(a), 0.058 * math.sin(a), z]], 0.0028, 3), "#4a3a34", vien=0)
        k.them(dich(tien([(0.020, -0.026), (0.050, -0.018), (0.066, 0.0), (0.070, 0.005), (0.060, 0.001), (0.038, -0.010), (0.010, -0.014)], 11), O + [0, 0, z]), lambda t, z=z: sat, vien=0.8)
        k.them(dich(tien([(0.066, 0.002), (0.0715, 0.003), (0.0705, 0.007), (0.066, 0.007)], 11), O + [0, 0, z]), sang, vien=0)
    return k


def dung_lang(k, c):
    m = Than("dai")
    than_ao(k, m, c, 0.044, cac_z=(0.235, 0.075), mau_day="#b9ab8c")
    bo_mat(k, lambda p: 0.10 < p[2] < 0.43 and not (p[1] < 0 and abs(p[0]) < 0.085))
    chan(k, c, "vay")
    for u in (-0.022, 0.003, 0.025):  # nếp váy trong, nằm gọn trong khe hở của áo khoác
        k.them(net(cong([(u, 0.36), (u * 1.15, 0.20), (u * 1.3, 0.056)], 4), 0.0055, m, 0.0060), pha(c["ao"], MUC, 0.42), w_than, vien=0)
    # áo khoác lụa mở trước, viền ngọc
    a0 = 0.36
    ta(k, m, a0, 2 * math.pi - a0, 0.455, 0.092, c["ao"], c["dam"], noi=0.014, na=16, nz=5, mep=False)
    vien_ta(k, m, a0, 2 * math.pi - a0, 0.448, 0.092, 0.024, c["lot"], noi=0.0170, muc=True)
    nep_ao(k, m, [(0.105, 0.40, 0.17), (-0.105, 0.40, 0.17), (0.165, 0.38, 0.14), (-0.165, 0.38, 0.14), (0.25, 0.40, 0.16), (-0.25, 0.40, 0.16), (0.32, 0.40, 0.18)], pha(c["ao"], MUC, 0.45), noi=0.0165)
    vat_cheo(k, m, c["lot"], "#fffdf6", rong=0.026)
    for s in (-1, 1):  # nẹp áo khoác thẳng từ vai xuống đai
        d = cong([(s * 0.092, 0.756), (s * 0.086, 0.68), (s * 0.074, 0.58), (s * 0.060, 0.505)], 4)
        k.them(net(d, 0.036, m, 0.0128, False), MUC, w_than, vien=0)
        k.them(net(d, 0.025, m, 0.0150, False), c["lot"], w_than, vien=0)
    dai_lung(k, m, 0.448, 0.516, noi=0.015)
    y = m.diem(0, 0.482)[1] - 0.022
    w_dai = lambda p: {"hong": 1 - float(muot(0.46, 0.40, p[2])), "dai": float(muot(0.46, 0.40, p[2]))}
    for s in (-1, 1):  # nơ
        k.them(ong([(s * 0.004, y, 0.482), (s * 0.030, y - 0.010, 0.496), (s * 0.052, y - 0.006, 0.482), (s * 0.030, y - 0.004, 0.470), (s * 0.004, y, 0.480)], [0.006, 0.011, 0.013, 0.010, 0.006], 6), "#ffffff", "hong", vien=0.7, vl=1)
    k.them(dich(bau(0.016, 0.013, 0.017, 8, 6), (0, y - 0.004, 0.482)), "#ffffff", "hong", vien=0.8, vl=1)
    for s, dai in ((-1, 0.215), (1, 0.165)):
        d = [(s * 0.006, y - 0.004, 0.472), (s * 0.022, y - 0.020, 0.400), (s * 0.034, y - 0.034, 0.472 - dai)]
        k.them(ong(d, [0.010, 0.016, 0.021], 6, 0.30), "#ffffff", w_dai, vien=0.8, vl=1)
    # tay áo rộng
    hang = [(0.055, 0.022, 0.044, 0.045), (0.095, 0.034, 0.049, 0.049), (0.150, 0.0415, 0.053, 0.050), (0.225, 0.048, 0.060, 0.050), (0.300, 0.052, 0.088, 0.054), (0.365, 0.058, 0.128, 0.060), (0.408, 0.062, 0.156, 0.066),
            (0.424, 0.063, 0.166, 0.067), (0.432, 0.063, 0.168, 0.067), (0.432, 0.053, 0.154, 0.057), (0.370, 0.034, 0.060, 0.036)]
    tay(k, c, hang, 0.09, lambda h: {6: c["lot"], 7: c["lot"]}.get(h), xoe=("L", "R"), trong="#7e938e", n=10)
    ho_lo_vang(k, m)

    T, S, ND = c["toc"], c["sang"], "#b3b3c2"
    ch = chan_toc([(-math.pi, -0.62), (-2.0, -0.55), (-1.60, -0.30), (-1.25, 0.00), (-0.95, 0.10), (-0.55, 0.36), (-0.22, 0.60), (0.0, 0.70), (0.22, 0.60), (0.55, 0.36), (0.95, 0.10), (1.25, 0.00), (1.60, -0.30), (2.0, -0.55), (math.pi, -0.62)])
    mu_toc(k, c, ch, 0.020, n=22)
    for a, e0, e1 in [(-0.9, 0.62, 1.15), (-0.45, 0.80, 1.20), (0.0, 0.85, 1.22), (0.45, 0.80, 1.20), (0.9, 0.62, 1.15), (-1.7, 0.35, 1.0), (1.7, 0.35, 1.0), (2.5, 0.30, 1.0), (-2.5, 0.30, 1.0), (3.1, 0.30, 1.0)]:
        k.them(net(cong([(a, e0), (a * 0.96, (e0 + e1) / 2), (a * 0.88, e1)], 3), 0.022, lambda u, v, noi=0: mat_goc(u, v, noi), 0.0325), ND, "dau", vien=0)
    wr = w_rau(0.90, 0.76, 0.64)
    for s in (-1, 1):
        # mái rẽ đôi: ba lọn xếp lớp vòng qua thái dương, cuộn ra sau
        lon(k, [H(s * 0.40, 1.14, 0.018), H(s * 0.84, 0.86, 0.028), H(s * 1.24, 0.62, 0.030), H(s * 1.70, 0.44, 0.030), H(s * 2.20, 0.36, 0.022)], [0.020, 0.036, 0.037, 0.034, 0.012], 0.016, T, "dau", S, [(0.30, 0.52)], soi=ND)
        lon(k, [H(s * 0.12, 1.08, 0.020), H(s * 0.46, 0.80, 0.031), H(s * 0.86, 0.52, 0.034), H(s * 1.28, 0.32, 0.036), H(s * 1.72, 0.24, 0.032), H(s * 2.15, 0.26, 0.022)], [0.016, 0.031, 0.034, 0.033, 0.029, 0.010], 0.018, T, "dau", S, [(0.28, 0.50)], soi=ND)
        lon(k, [H(s * 0.02, 0.96, 0.018), H(s * 0.20, 0.72, 0.028), H(s * 0.48, 0.46, 0.032), H(s * 0.82, 0.24, 0.036), H(s * 1.16, 0.08, 0.042), H(s * 1.55, 0.06, 0.040), H(s * 1.95, 0.16, 0.026)], [0.014, 0.028, 0.031, 0.030, 0.026, 0.021, 0.010], 0.019, T, "dau", S, [(0.26, 0.46)], soi=ND)
        # suối tóc hai bên trước vai và sau vai
        lon(k, [H(s * 1.00, 0.14, 0.020), H(s * 1.10, -0.22, 0.024), (s * 0.150, -0.072, 0.850), (s * 0.140, -0.108, 0.775), (s * 0.134, -0.138, 0.690), (s * 0.140, -0.146, 0.600), (s * 0.136, -0.134, 0.520)], [0.012, 0.021, 0.024, 0.026, 0.026, 0.022, 0.003], 0.013, T, wr, S, [(0.34, 0.60)], treo=True, soi=ND, buoc=2, N=lambda p, s=s: (s * 0.45, -1, 0.1))
        lon(k, [H(s * 1.50, 0.10, 0.016), H(s * 1.62, -0.30, 0.026), (s * 0.170, 0.066, 0.840), (s * 0.182, 0.100, 0.750), (s * 0.208, 0.110, 0.650), (s * 0.236, 0.096, 0.530)], [0.020, 0.036, 0.040, 0.042, 0.036, 0.003], 0.018, T, w_gay, S, [(0.40, 0.62)], treo=True, soi=ND, buoc=1, N=lambda p, s=s: (s * 1, 0.35 if p[2] < 0.86 else 0, 0.1))
    for i, (x, z1, r) in enumerate(((-0.118, 0.500, 0.046), (0.118, 0.500, 0.046), (-0.046, 0.440, 0.050), (0.046, 0.455, 0.050), (0.0, 0.400, 0.044))):  # suối tóc sau lưng
        day_ = 0.014 if i == 4 else 0.005 if i > 1 else 0
        lon(k, [H(math.pi - x * 5, 0.95, 0.006), H(math.pi - x * 5, 0.42, 0.024 + day_), H(math.pi - x * 5, -0.12, 0.026 + day_), (x * 0.98, 0.150 + day_ - abs(x) * 0.3, 0.870), (x * 1.0, 0.130 + day_, 0.770), (x * 1.08, 0.126 + day_, 0.640), (x * 1.15, 0.132 + day_, z1)], [r * 0.5, r, r, r, r, r * 0.86, 0.004], 0.020, T, w_gay, S, [(0.26, 0.40)], treo=True, soi=ND, buoc=1, N=lambda p: (p[0] * 2, 1, 0.1))
    # búi tròn, dây ngọc, trâm kim châm
    O = np.array([0, 0.050, 1.228])
    k.them(dich(tien([(0.060, -0.030), (0.046, 0.004), (0.042, 0.018), (0.058, 0.034), (0.072, 0.064), (0.068, 0.094), (0.046, 0.118), (0.020, 0.127)], 10), O), T, "mu")
    k.them(dich(tien([(0.036, 0.004), (0.054, 0.006), (0.055, 0.026), (0.040, 0.030)], 11), O), c["lot"], "mu", vien=0.8)
    for a in (-0.9, -0.3, 0.35, 1.0, 2.2, 3.6):
        d = [O + [(r + 0.002) * math.sin(a * f), -(r + 0.002) * math.cos(a * f), z] for f, r, z in ((1, 0.060, 0.038), (0.95, 0.0735, 0.066), (0.8, 0.065, 0.098))]
        k.them(ong(d, [0.001, 0.0035, 0.001], 4), ND, "mu", vien=0)
    bac = "#c3c7cf"
    for (x, z), (x2, z2), y in (((-0.128, 0.060), (0.110, 0.012), -0.052), ((-0.142, 0.012), (0.118, 0.062), -0.044), ((-0.110, 0.030), (0.134, 0.030), 0.050)):
        A, B = O + [x, y, z], O + [x2, y, z2]
        k.them(ong([A, (A + B) / 2, B], [0.0042, 0.0040, 0.0012], 5), bac, "mu", vien=0.7)
        k.them(dich(bau(0.0098, 0.0098, 0.0098, 7, 5), A), "#eef1f4" if y < 0 else "#e0b052", "mu", vien=0.7)
    for s in (-1, 1):  # khuyên ngọc
        p = mat_goc(s * math.pi / 2, -0.24) + [s * 0.012, -0.004, -0.050]
        k.them(dich(bau(0.0085, 0.0085, 0.012, 7, 5), p), c["lot"], "dau", vien=0.6)


def ho_lo_vang(k, m):
    """Hồ lô vàng nhỏ treo bên hông trái."""
    T = lambda vf: dich(vf, m.diem(0.92, 0.400) + [0.030, -0.045, 0.0], quay(0, -10, 0))
    w = lambda p: {"hong": 0.35, "dai": 0.65}
    k.them(T(tien([(0.016, -0.094), (0.040, -0.086), (0.056, -0.052), (0.052, -0.020), (0.030, 0.006), (0.024, 0.014), (0.032, 0.026), (0.039, 0.046), (0.032, 0.068), (0.015, 0.084), (0.011, 0.094), (0.013, 0.098)], 11)), "#e2ab36", w, vien=0.9)
    k.them(T(ong([(0, 0, 0.096), (0.002, 0, 0.112)], [0.010, 0.0085], 7)), "#8a5b38", w, vien=0.7)
    k.them(T(tien([(0.016, 0.007), (0.029, 0.009), (0.029, 0.019), (0.016, 0.021)], 8)), "#a13a2c", w, vien=0.5)
    for x, z, a, b in ((-0.022, -0.036, 0.007, 0.016), (-0.015, 0.052, 0.005, 0.009)):
        k.them(T(dich(bau(a, 0.004, b, 6, 4), (x, -math.sqrt(max(0, (0.052 if z < 0 else 0.037) ** 2 - x * x)), z), quay(0, 14, 0))), "#fff0b8", w, vien=0)
    k.them(T(ong([(-0.018, -0.024, 0.014), (-0.026, -0.036, -0.012), (-0.022, -0.046, -0.046)], [0.003, 0.004, 0.0065], 5)), "#a13a2c", w, vien=0.5)
    k.them(T(ong([(0.0, 0.0, 0.100), (-0.012, 0.020, 0.125)], 0.0035, 4)), "#a13a2c", "hong", vien=0.4)


def kim_ba():
    """Ba kim châm xoè giữa các ngón tay phải."""
    k = Khoi()
    for i, g in enumerate((-20, 0, 20)):
        T = lambda vf: dich(vf, (0.006 * (i - 1), -0.026, 0.0), quay(0, g, 0))
        k.them(T(ong([(0, 0, -0.030), (0, 0, 0.060), (0, 0, 0.215)], [0.0052, 0.0048, 0.0010], 5)), "#dfe4e8", vien=0.65)
        k.them(T(ong([(0, 0, -0.045), (0, 0, 0.022)], 0.0082, 5)), "#3f938b", vien=0.65)
        k.them(T(dich(bau(0.0105, 0.0105, 0.0105, 5, 4), (0, 0, -0.050))), "#e9a52b", vien=0.65)
    return k


def dung_tra_da(k, c):
    m = Than("dai")
    # váy lót xanh nhạt dưới áo dài lam
    than_ao(k, m, c, 0.062, cac_z=(0.235,), mau=None, mau_day="#6f8fa8")
    goc_ = lambda p: math.atan2(p[0] / np.interp(p[2], m.z, m.rx), -p[1] / np.interp(p[2], m.z, m.yf))
    bo_mat(k, lambda p: 0.12 < p[2] < 0.43 and abs(goc_(p) - 0.98) > 0.25)  # chỉ chừa dải lót lộ ra ở đường xẻ
    n0 = len(k.F)
    for i in range(n0):  # phần dưới là váy lót
        z = np.mean([k.V[j][2] for j in k.F[i]])
        if z < 0.31 and k.C[i] == c["ao"]:
            k.C[i] = c["quan"]
    chan(k, c, "vay")
    xe = 0.98  # đường xẻ bên trái
    ta(k, m, xe + 0.10, xe + 2 * math.pi - 0.10, 0.455, 0.112, c["ao"], c["dam"], noi=0.012, na=18, nz=5)
    vien_ta(k, m, xe + 0.10, xe + 2 * math.pi - 0.10, 0.400, 0.112, 0.010, c["dam"], noi=0.0150)
    for u in np.linspace(-0.33, 0.33, 9):
        k.them(net(cong([(u, 0.108), (u * 1.01, 0.09), (u * 1.02, 0.066)], 2), 0.0050, m, 0.0040), pha(c["quan"], MUC, 0.5), w_than, vien=0)
    nep_ao(k, m, [(-0.060, 0.42, 0.18), (0.030, 0.42, 0.22), (-0.140, 0.42, 0.16), (0.200, 0.40, 0.16), (-0.230, 0.40, 0.18), (0.29, 0.40, 0.18)], pha(c["ao"], MUC, 0.55), noi=0.0148)
    vat_cheo(k, m, c["dam"], c["lot"], rong=0.030)
    for s, noi in ((1, 0.0042), (-1, 0.0088)):  # cổ lót trắng ló ra
        d = cong([(-s * 0.042, 0.795), (-s * 0.034, 0.756), (-s * -0.002, 0.700)], 5)
        k.them(net(d, 0.014, m, noi, False), c["lot"], w_than, vien=0)
    dai_lung(k, m, 0.444, 0.520, noi=0.014)
    k.them(net(np.c_[np.linspace(-0.33, 0.33, 25), np.full(25, 0.520)], 0.0060, m, 0.0120, False), "#c9a24a", w_than, vien=0)
    hang = [(0.055, 0.022, 0.044, 0.045), (0.095, 0.034, 0.049, 0.049), (0.150, 0.0415, 0.052, 0.050), (0.225, 0.048, 0.058, 0.050), (0.300, 0.052, 0.082, 0.054), (0.360, 0.057, 0.112, 0.059), (0.405, 0.060, 0.132, 0.064),
            (0.420, 0.061, 0.138, 0.065), (0.427, 0.061, 0.140, 0.065), (0.427, 0.051, 0.128, 0.055), (0.370, 0.034, 0.055, 0.036)]
    tay(k, c, hang, 0.08, lambda h: c["dam"] if h in (6, 7) else None, xoe=(), trong="#cfdbe2", n=11)
    for b, s in (("L", 1), ("R", -1)):  # tay áo lót trắng
        k.them(ong([(s * 0.375, 0, Z_VAI), (s * 0.43, 0, Z_VAI - 0.004), (s * 0.446, 0, Z_VAI - 0.006)], [0.034, 0.037, 0.037], 9), c["lot"], f"tay_duoi_{b}", vien=0.7)

    T, S = c["toc"], c["sang"]
    ch = chan_toc([(-math.pi, -0.66), (-2.0, -0.60), (-1.68, -0.40), (-1.42, 0.00), (-1.15, 0.05), (-0.85, 0.30), (-0.60, 0.50), (-0.30, 0.66), (0.0, 0.56), (0.30, 0.66), (0.60, 0.50), (0.85, 0.30), (1.15, 0.05), (1.42, 0.00), (1.68, -0.40), (2.0, -0.60), (math.pi, -0.66)])
    ph = lambda a, t: (0.016 * math.sin(math.pi * min(1, t * 1.1)) + 0.010 * math.exp(-(((abs(a) - 1.45) / 0.5) ** 2)) * math.sin(math.pi * min(1, t * 1.4)))
    mu_toc(k, c, ch, 0.026, ph, n=28)
    for a, e0, e1 in [(-1.05, 0.55, 0.85), (-0.72, 0.78, 1.02), (-0.36, 0.92, 1.14), (0.36, 0.92, 1.14), (0.72, 0.78, 1.02), (1.05, 0.55, 0.85), (-1.9, 0.35, 0.7), (1.9, 0.35, 0.7), (2.7, 0.3, 0.7), (-2.7, 0.3, 0.7)]:
        k.them(net(cong([(a, e0), (a * 0.96, (e0 + e1) / 2), (a * 0.90, e1)], 3), 0.060, lambda u, v, noi=0: mat_goc(u, v, noi), 0.0590), S, "dau", vien=0)
    for s in (-1, 1):  # mai chải bóng ôm thái dương, vòng ra sau gáy
        lon(k, [H(s * 0.03, 0.94, 0.030), H(s * 0.30, 0.88, 0.044), H(s * 0.66, 0.66, 0.046), H(s * 1.02, 0.40, 0.046), H(s * 1.42, 0.20, 0.046), H(s * 1.90, -0.02, 0.040), H(s * 2.40, -0.25, 0.026)], [0.016, 0.036, 0.044, 0.046, 0.046, 0.040, 0.014], 0.022, T, "dau", S, [(0.30, 0.46)], soi=pha(T, S, 0.45))
        lon(k, [H(s * 1.08, 0.18, 0.014), H(s * 1.16, -0.02, 0.018), H(s * 1.14, -0.24, 0.014)], [0.012, 0.014, 0.002], 0.008, T, "dau", vien=0.7)
    # búi thấp sau gáy
    k.them(dich(bau(0.082, 0.052, 0.055, 11, 7), (0.030, 0.150, 0.868), quay(-14, 0, 0)), T, "dau")
    for i in (-1, 0, 1):
        d = [np.array([0.030 + 0.080 * math.sin(a), 0.150 + 0.054 * math.cos(a) * 0.95, 0.868 + 0.022 * i + 0.010 * math.cos(a)]) for a in np.linspace(-0.9, 0.9, 6)]
        k.them(ong(d, [0.001, 0.004, 0.005, 0.005, 0.004, 0.001], 4), S, "dau", vien=0)
    # búi cao cuộn hai tầng, dây lam, trâm
    O = np.array([0.008, 0.062, 1.228])
    R = quay(-16, 7, 0)
    TT = lambda vf: dich(vf, O, R)
    k.them(TT(dich(bau(0.105, 0.092, 0.056, 13, 7), (0, 0, 0.040))), T, "mu")
    k.them(TT(dich(bau(0.076, 0.068, 0.052, 11, 7), (0.012, 0, 0.082), quay(0, 14, 0))), T, "mu")
    k.them(TT(tien([(0.070, 0.004), (0.098, 0.006), (0.104, 0.020), (0.076, 0.024)], 16, 0.88)), "#4f80b8", "mu", vien=0.8)
    for r0, z, a0_ in ((0.108, 0.046, -0.7), (0.108, 0.050, 0.5), (0.080, 0.090, -0.5), (0.080, 0.094, 0.6)):
        d = [(r0 * math.sin(a) * 0.98, -r0 * 0.88 * math.cos(a), z + 0.010 * math.cos((a - a0_) * 2)) for a in np.linspace(a0_ - 0.40, a0_ + 0.40, 5)]
        k.them(TT(ong(d, [0.001, 0.0045, 0.006, 0.0045, 0.001], 4)), S, "mu", vien=0)
    k.them(TT(ong([(-0.090, 0.010, 0.030), (0.150, -0.004, 0.012)], [0.006, 0.0045], 6)), "#d8d3c4", "mu", vien=0.7)
    # hoa sen cài bên phải
    P = np.array([-0.118, -0.020, 1.226])
    Rh = quay(38, -32, 0)
    for i, (sl, r, ng, dai, mau) in enumerate(((7, 0.018, 62, 0.046, "#f3b9b4"), (5, 0.010, 32, 0.042, "#fbdcd4"))):
        for j in range(sl):
            a = 2 * math.pi * j / sl + i * 0.5
            q = quay(0, 0, math.degrees(a)) @ quay(0, ng, 0)
            canh = [q @ np.array(v) for v in ((0, 0, 0), (0, 0, dai * 0.5), (0, 0, dai))]
            k.them(dich(ong(np.array(canh) + [r * math.cos(a), r * math.sin(a), 0], [0.006, 0.0135, 0.0015], 4, 0.5), P, Rh), mau, "dau", vien=0.6 if i == 0 else 0.4)
    k.them(dich(bau(0.011, 0.011, 0.010, 7, 5), P + Rh @ np.array([0, 0, 0.014]), Rh), "#f0c45a", "dau", vien=0.4)
    for a, l in ((2.6, 0.060), (3.5, 0.052)):
        q = np.array([math.cos(a), math.sin(a), 0.0])
        k.them(dich(ong([q * 0.016, q * l * 0.7 + [0, 0, -0.006], q * l * 1.15 + [0, 0, 0.004]], [0.006, 0.016, 0.001], 5, 0.35), P, Rh), "#5f9a5c", "dau", vien=0.6)
    for s in (-1, 1):  # khuyên tai ngọc trai
        p = mat_goc(s * math.pi / 2, -0.24) + [s * 0.012, -0.004, -0.046]
        k.them(ong([p, p + [0, 0, -0.016]], 0.0020, 4), "#c9a24a", "dau", vien=0.3)
        k.them(dich(bau(0.0085, 0.0085, 0.0100, 7, 5), p + [0, 0, -0.024]), "#f4f1ea", "dau", vien=0.6)


def quat_xoe():
    """Quạt giấy xoè. Nan cuối theo xương lac_L, nan đầu theo vat_L, ở giữa pha dần: quay lac_L là khép quạt.

    Trả về Khoi có W riêng (đặt sẵn theo tay trái).
    """
    k = Khoi()
    goc, n = DAU["vat_L"], 14
    A0, A1 = math.radians(152), math.radians(22)  # góc nan đầu và nan cuối, đo từ +X
    r1, r2 = 0.108, 0.232
    O = np.array([0, -0.004, -0.020])
    P = lambda t, r, y=0.0: O + [r * math.cos(A0 + (A1 - A0) * t), y, r * math.sin(A0 + (A1 - A0) * t)]
    w = lambda t: {"vat_L": 1 - t, "lac_L": t}

    def tam(a, b, r0, r3, y0, y1, mau, day=0.0035, vien=0.0):
        V = [P(a, r0, y0), P(b, r0, y1), P(b, r3, y1), P(a, r3, y0)]
        V = np.array([v + [0, -day / 2, 0] for v in V] + [v + [0, day / 2, 0] for v in V])
        F = dung_chieu(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        i0 = len(k.V)
        k.them((V, F), mau, "vat_L", tron=False, vien=vien)
        k.W[i0:] = [w(t) for t in (a, b, b, a, a, b, b, a)]

    for i in range(n):
        a, b = i / n, (i + 1) / n
        y = 0.0040 if i % 2 else -0.0040
        tam(a, b, r1, r2, y, -y, "#efd9a4" if i % 2 else "#dcc084", vien=0.75)
        for lat in (-1, 1):
            i0 = len(k.V)
            V = np.array([P(q, r, yy + lat * 0.0032) for q, r, yy in ((a, r2 - 0.012, y), (b, r2 - 0.012, -y), (b, r2 - 0.004, -y), (a, r2 - 0.004, y))])
            k.them((V, [(3, 2, 1, 0) if np.cross(V[1] - V[0], V[2] - V[0])[1] * lat < 0 else (0, 1, 2, 3)]), "#3f6fa8", "vat_L", tron=False, vien=0)
            k.W[i0:] = [w(q) for q in (a, b, b, a)]
    for i in range(0, n + 1):
        t = i / n
        bien = i in (0, n)
        i0 = len(k.V)
        V, F = ong([P(t, -0.018), P(t, r1 * 0.6), P(t, r2 + 0.002 if bien else r1 + 0.012)], [0.0055, 0.0055, 0.0065] if bien else [0.0030, 0.0032, 0.0036], 5 if bien else 3)
        k.them((V, F), "#8a5b32" if bien else "#a87a44", "vat_L", vien=0.7 if bien else 0)
        k.W[i0:] = [w(t)] * (len(k.V) - i0)
    i0 = len(k.V)
    k.them(dich(bau(0.0085, 0.0085, 0.0085, 7, 5), O), "#c9a24a", "vat_L", vien=0.6)
    k.V = [tuple(np.array(v) + goc) for v in k.V]
    k.san = True
    return k


def am_tra_nu():
    """Ấm sứ men ngà nhỏ, gốc là chỗ cầm quai trên."""
    k = Khoi()
    O = np.array([0, 0, -0.112])
    men, dam = "#dcd2b6", "#b5a988"
    k.them(dich(tien([(0.036, -0.060), (0.062, -0.050), (0.080, -0.010), (0.074, 0.028), (0.048, 0.050), (0.034, 0.054)], 12), O), men, vien=0.9)
    k.them(dich(tien([(0.040, 0.049), (0.043, 0.056), (0.028, 0.066), (0.010, 0.069), (0.014, 0.080), (0.007, 0.087)], 8), O), dam, vien=0.8)
    k.them(ong(cong([O + (0, -0.062, -0.022), O + (0, -0.098, 0.0), O + (0, -0.118, 0.034), O + (0, -0.142, 0.052)], 2), [0.022, 0.020, 0.018, 0.015, 0.012, 0.0105, 0.0115], 7), men, vien=0.8)
    k.them(ong([O + (0, 0.066 * math.cos(a), 0.022 + 0.089 * math.sin(a)) for a in np.linspace(0.12 * math.pi, 0.88 * math.pi, 9)], 0.0078, 6), "#7a4f33", vien=0.7)
    k.them(dich(bau(0.010, 0.005, 0.022, 6, 4), O + (-0.052, -0.052, 0.006), quay(0, 0, -45)), "#fffaf0", vien=0)
    return k


def dung_giao(k, c):
    m = Than("ngan")
    than_ao(k, m, c, 0.262)
    chan(k, c, "ung")
    vat_cheo(k, m, c["dam"], "#f4ead6", rong=0.032)
    k.them(net(cong([(0.050, 0.445), (0.058, 0.37), (0.064, 0.268)], 4), 0.024, m, 0.0045, False), c["dam"], w_than, vien=0)
    for dx in (-0.013, 0.013):
        k.them(net(cong([(0.050 + dx, 0.445), (0.058 + dx, 0.37), (0.064 + dx, 0.264)], 4), 0.0050, m, 0.0055, False), MUC, w_than, vien=0)
    for s in (-1, 1):  # xẻ hông
        co_cung(k, [(s * 0.160, 0.262), (s * 0.163, 0.300), (s * 0.165, 0.350)], [0.012, 0.007, 0.001], 0.0048, MUC, m, w_than)
    g = np.linspace(-math.pi, math.pi, 34) * 0.11
    k.them(net(np.c_[g, np.full(34, 0.270)], 0.0120, m, 0.0042, False), c["dam"], w_than, vien=0)
    dai_lung(k, m, 0.440, 0.518, noi=0.012)
    nep_ao(k, m, [(-0.070, 0.436, 0.350), (0.110, 0.436, 0.345), (-0.125, 0.436, 0.330), (0.070, 0.580, 0.525), (-0.075, 0.600, 0.540)])
    # tay áo phồng, bao cổ tay da
    hang = [(0.055, 0.022, 0.044, 0.045), (0.095, 0.035, 0.050, 0.050), (0.150, 0.0435, 0.054, 0.053), (0.225, 0.050, 0.053, 0.052), (0.300, 0.053, 0.060, 0.056), (0.345, 0.054, 0.062, 0.057), (0.372, 0.042, 0.047, 0.044), (0.376, 0.030, 0.034, 0.032)]
    tay(k, c, hang, 0.0, None, xoe=("L",))
    for b, s in (("L", 1), ("R", -1)):
        k.them(ong([(s * 0.362, 0, Z_VAI), (s * 0.368, 0, Z_VAI), (s * 0.42, 0, Z_VAI), (s * 0.468, 0, Z_VAI), (s * 0.472, 0, Z_VAI)], [0.030, 0.039, 0.035, 0.031, 0.024], 9), c["dai"], f"tay_duoi_{b}", vien=0.85)
        for x, r in ((0.388, 0.0385), (0.412, 0.0368), (0.436, 0.0350)):
            V, F = ong([(0.008 * math.cos(a), r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)], 0.0022, 4)
            k.them(dich((V, F[4:-4]), (s * x, 0, Z_VAI)), MUC, f"tay_duoi_{b}", vien=0)
    quai(k, m, "#bfa673")
    thung_no(k)

    T, S = c["toc"], c["sang"]
    ch = chan_toc([(-math.pi, -0.62), (-2.0, -0.56), (-1.65, -0.35), (-1.35, 0.00), (-1.05, 0.02), (-0.70, 0.22), (-0.30, 0.46), (0.0, 0.58), (0.30, 0.46), (0.70, 0.22), (1.05, 0.02), (1.35, 0.00), (1.65, -0.35), (2.0, -0.56), (math.pi, -0.62)])
    mu_toc(k, c, ch, 0.016, n=24, hang=(0.10, 0.25, 0.45, 0.68, 0.88))
    for s in (-1, 1):
        lon(k, [H(0, 0.86, 0.014), H(s * 0.28, 0.58, 0.024), H(s * 0.64, 0.34, 0.026), H(s * 0.98, 0.12, 0.026), H(s * 1.40, -0.02, 0.024)], [0.014, 0.034, 0.040, 0.036, 0.012], 0.016, T, "dau", S, [(0.35, 0.55)])
    wr = w_rau(0.90, 0.72, 0.62)
    lon(k, [H(-0.86, 0.22, 0.020), H(-1.02, -0.08, 0.026), H(-1.06, -0.40, 0.026), (-0.150, -0.106, 0.842), (-0.132, -0.120, 0.790)], [0.014, 0.022, 0.020, 0.013, 0.002], 0.011, T, wr, S, [(0.30, 0.50)], treo=True, soi=pha(T, S, 0.45))
    lon(k, [H(0.92, 0.18, 0.020), H(1.04, -0.10, 0.024), H(1.04, -0.36, 0.022)], [0.012, 0.015, 0.002], 0.009, T, "dau", treo=True)
    # bím tóc vắt vai trái
    D = cong([H(2.3, -0.46, 0.014), (0.118, 0.074, 0.838), (0.140, 0.004, 0.808), (0.126, -0.080, 0.778), (0.106, -0.132, 0.720), (0.102, -0.150, 0.650), (0.098, -0.150, 0.590)], 8)
    L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]
    dot = 10
    wb = w_rau(0.84, 0.74, 0.64)
    for i in range(dot):
        q = (i + 0.5) / dot * L_[-1]
        p = np.array([np.interp(q, L_, D[:, j]) for j in range(3)])
        p2 = np.array([np.interp(min(q + 0.012, L_[-1]), L_, D[:, j]) for j in range(3)])
        p1 = np.array([np.interp(max(q - 0.012, 0), L_, D[:, j]) for j in range(3)])
        t = don_vi(p2 - p1)
        nn = don_vi(np.array([p[0] * 0.8, p[1] - 0.03, 0.25 if p[2] > 0.76 else 0]))
        nn = don_vi(nn - (nn @ t) * t)
        b = np.cross(nn, t)
        co = float(np.interp(i, [0, 2, dot - 1], [1.0, 1.0, 0.72]))
        for s in (-1, 1):
            Rm = np.c_[b, nn, t] @ quay(0, s * 38, 0)
            Rm = Rm if np.linalg.det(Rm) > 0 else Rm * [-1, 1, 1]
            k.them(dich(bau(0.0170 * co, 0.0185 * co, 0.0340 * co, 6, 5), p + b * s * 0.0125 * co + t * (0.008 * s), Rm), T, wb, vien=0.75)
            q2 = p + b * s * 0.0135 * co + t * (0.008 * s) + nn * 0.0185 * co
            if (i + s) % 2 == 0:
                k.them(dich(bau(0.0036, 0.0022, 0.0125, 4, 3), q2, Rm), S, wb, vien=0)
    k.them(dich(bau(0.0195, 0.0190, 0.0120, 9, 5), (0.098, -0.150, 0.580)), "#ffffff", wb, vien=0.8, vl=1)
    lon(k, [(0.098, -0.151, 0.574), (0.106, -0.160, 0.535), (0.098, -0.156, 0.490)], [0.013, 0.023, 0.002], [0.013, 0.017, 0.003], T, wb, S, [(0.2, 0.6)], treo=True, N=lambda p: (0, -1, 0))
    non_nghieng(k)


def non_nghieng(k):
    """Nón lá rộng vừa, vành sờn, một nẹp nan; đội hơi hếch."""
    T = lambda vf: dich(vf, (0, 0.012, 1.104), quay(-7, 0, 0))
    n, cot = 26, [(0.366, 0.0), (0.300, 0.050), (0.232, 0.102), (0.165, 0.152), (0.098, 0.202), (0.016, 0.262)]
    ho_so = [(0.200, 0.078), (0.352, -0.004)] + cot
    F0 = len(k.F)
    k.them(T(tien(ho_so, n, goc=True)), "#8f7443", "mu")
    n = so_canh(n)
    for i in range(F0, len(k.F)):
        h = (i - F0 - n) // n
        if h >= 1:
            k.C[i] = ("#e8cd8a" if (h + i // khoi.CHI_TIET) % 2 else "#dcbd74") if (i * 7 + h) % 11 else "#cfa95c"
    r, z = cot[2]
    V, F = ong([(r * math.cos(a), r * math.sin(a), z + 0.003) for a in np.arange(27) * 2 * math.pi / 26], 0.0070, 4)
    k.them(T((V, F[4:-4])), "#a5793c", "mu", vien=0.4)
    ph = lambda u, v, noi=0: T((np.array([[(v + 0) * math.sin(u), -v * math.cos(u), float(np.interp(v, [0.098, 0.165, 0.232, 0.300, 0.366], [0.202, 0.152, 0.102, 0.050, 0.0])) + noi]]), []))[0][0]
    for q in (0.098, 0.165, 0.300, 0.262, 0.336):  # vòng nan
        g_ = np.arange(27) * 2 * math.pi / 26
        VV = np.array([ph(a, q - 0.0016, 0.0035) for a in g_] + [ph(a, q + 0.0016, 0.0035) for a in g_])
        k.them((VV, [(i, i + 27, i + 28, i + 1) for i in range(26)]), "#b28d4a", "mu", vien=0)
    for u in (-0.42, 0.24, 1.35, 2.6, -1.9):  # vết nứt ở vành
        V, F = net(np.array([(u, 0.367), (u + 0.012, 0.348), (u - 0.004, 0.330)]), np.array([0.050, 0.026, 0.002]), ph, 0.004, False)
        k.them((V, [f[::-1] for f in F]), "#5f4a26", "mu", vien=0)
    for s in (-1, 1):  # quai lụa ôm má
        d = [(s * 0.178, -0.012, 1.13), mat_goc(s * 1.32, -0.02, 0.030), mat_goc(s * 1.20, -0.55, 0.012), mat_goc(s * 0.85, -1.00, 0.010), mat_goc(s * 0.1, -1.18, 0.010)]
        k.them(ong(cong(d, 2), 0.0062, 5), "#c9ae78", "dau", vien=0.6)


def thung_no(k):
    """Thùng gỗ gọn thắt nơ; hộp quà trên nóc nảy riêng theo xương lung2."""
    go, dam, day = "#a8713f", "#80512e", "#dcc48e"
    tam, (sx, sy, sz) = np.array([0, 0.262, 0.575]), (0.300, 0.215, 0.400)
    T = lambda vf: dich(vf, tam, quay(-3, 0, 0))
    k.them(T(hop(sx, sy, sz)), go, "lung", tron=False)
    for i in range(1, 4):
        k.them(T(dich(hop(0.006, sy + 0.004, sz * 0.97), (-sx / 2 + sx * i / 4, 0, 0))), "#5a3820", "lung", tron=False, vien=0)
    for i in (1, 2):
        k.them(T(dich(hop(sx + 0.004, 0.006, sz * 0.97), (0, -sy / 2 + sy * i / 3, 0))), "#5a3820", "lung", tron=False, vien=0)
    for z in (-0.180, 0.180):
        k.them(T(dich(hop(sx + 0.022, sy + 0.022, 0.036), (0, 0, z))), dam, "lung", tron=False, vien=0.8)
    for z in (-0.075, 0.075):
        k.them(T(dich(hop(sx + 0.018, sy + 0.018, 0.016), (0, 0, z))), day, "lung", tron=False, vien=0.7)
    k.them(T(dich(hop(0.018, sy + 0.026, sz + 0.010), (0.0, 0, 0))), day, "lung", tron=False, vien=0.7)
    mt = 0.85 * np.array([(-0.052, -0.009), (0.014, -0.009), (0.014, -0.029), (0.060, 0.0), (0.014, 0.029), (0.014, 0.009), (-0.052, 0.009)])
    for dz, h in ((0.125, 1), (-0.125, -1)):  # hai mũi tên ngược nhau
        k.them(T(dich(dun(mt * [h, 1], 0.004), (-0.078 * h, sy / 2 + 0.004, dz))), SON, "lung", tron=False, vien=0)
    T2 = lambda vf: dich(vf, tam + [0.0, 0.010, sz / 2 + 0.040], quay(-3, 0, 0))
    k.them(T2(hop(0.296, 0.212, 0.066)), "#c08a52", "lung2", tron=False)
    k.them(T2(dich(hop(0.326, 0.240, 0.050), (0, 0, 0.012))), "#b07a45", "lung2", tron=False, vien=0.8)
    k.them(T2(hop(0.024, 0.250, 0.084)), day, "lung2", tron=False, vien=0.5)
    k.them(T2(hop(0.336, 0.024, 0.084)), day, "lung2", tron=False, vien=0.5)
    for s in (-1, 1):  # nơ đỏ
        d = [(0, 0, 0.050), (s * 0.034, -0.004, 0.084), (s * 0.070, 0, 0.080), (s * 0.058, 0.004, 0.056), (s * 0.004, 0, 0.050)]
        k.them(T2(ong(d, [0.007, 0.013, 0.016, 0.012, 0.006], 6, 0.8)), "#e6cf98", "lung2", vien=0.7)
        k.them(T2(ong([(s * 0.006, -0.010, 0.050), (s * 0.034, -0.048, 0.056), (s * 0.052, -0.094, 0.030)], [0.006, 0.010, 0.013], 6, 0.4)), "#e6cf98", "lung2", vien=0.6)
    k.them(T2(dich(bau(0.014, 0.014, 0.012, 7, 5), (0, 0, 0.054))), "#e6cf98", "lung2", vien=0.6)


def hoa_don():
    """Tờ biên nhận nhỏ có dấu môi son."""
    k = Khoi()
    k.them(dun(np.array([(-0.062, -0.01), (0.062, -0.01), (0.062, 0.165), (-0.062, 0.165)]), 0.006), "#fffaf0", tron=False, vien=0.75)
    ph = lambda u, v, noi=0: np.array([u, -0.0038 - noi, v])
    for i in range(4):
        k.them(net(np.array([(-0.044, 0.145 - 0.021 * i), (0.044 - 0.020 * (i % 2), 0.145 - 0.021 * i)]), 0.0062, ph, 0, False), "#6b6470", vien=0)
    dan(k, elip(0.020, 0.038, 0.021, 0.021, 14), 0.0010, SON, ph, None, vong=1)
    dan(k, elip(0.020, 0.038, 0.0115, 0.0115, 10), 0.0020, "#fffaf0", ph, None, vong=1)
    return k


DO_VAT = {
    "rua": {"R": (gay_truc, "vat_R")},
    "dong_nat": {"L": (can_hai_dia, "lac_L")},
    "lang": {"R": (kim_ba, "vat_R")},
    "tra_da": {"R": (am_tra_nu, "vat_R"), "L": (quat_xoe, "vat_L")},
    "tieu_cuc": {"R": (hoa_don, "vat_R")},
}
DUNG = {"rua": dung_rua, "dong_nat": dung_dong_nat, "lang": dung_lang, "tra_da": dung_tra_da, "tieu_cuc": dung_giao}


def dung_nu(ma):
    """{'than', 'do_L'/'do_R', 'mat_<kiểu>'}: cùng khuôn với nhan_vat.dung_nhan_vat."""
    c, k = PHAI_NU[ma], Khoi()
    k.che = {}  # {mặt: 'chinh' | 'vien'}: mặt chỉ có ở lớp màu, hoặc chỉ có ở vỏ mực
    DUNG[ma](k, c)
    dau_chung(k, c, k.chan)
    ra = {"than": k}
    for b, (ham, xuong) in DO_VAT[ma].items():
        d = ham()
        ra[f"do_{b}"] = d if getattr(d, "san", False) else gan(d, xuong, DAU[f"vat_{b}"])
    for kieu in NET_MAT:
        ra[f"mat_{kieu}"] = ve_mat(ma, kieu)
    return ra
