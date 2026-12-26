"""Ba hình tĩnh. Blender -b --python-exit-code 1 -P hinh.py -- <ra-mat|ban-choi|tau-hoa> <file ra> <rộng> <cao> [mẫu]"""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY))

import numpy as np
from mathutils import Vector

import khoi

khoi.CHI_TIET = 2
import dong_tac as dt
import nhan_vat as nvm
import hieu_ung as hu
import phim
import san_khau as sk
from blender_cau import NhanVat, den_nang, may_quay, ngam, render, thanh_vat, vat_lieu, xoa_canh
from canh import bo, dung_san_khau
from khoi import NGHE, SON, bam, quay
from xuong import giai

PHE = list(sk.GOC_GHE)


def bay(d, t):
    """Lấy tư thế ở khung t của clip, có dư âm chạy từ đầu."""
    ds = dt.lay_mau((d, int(t), False))
    return ds[-1][:2]


def dat_ngoi(nv, ma, L, lech):
    nv.dat(L, lech, (*phim.cho_ngoi(ma), 0), sk.huong_vao_ban(ma))


def huong_may(o, may_vt):
    """Quay mặt -Y của vật về phía máy."""
    d = Vector(may_vt) - o.location
    o.rotation_euler = d.to_track_quat("-Y", "Z").to_euler()


def ra_mat(may, vat):
    nv = NhanVat("rua")
    d, *_ = dt.c_ra_mat("rua")
    nv.dat(*bay(d, 46), (*sk.SAN, 0.030), 24)
    x, y = sk.SAN
    o = thanh_vat("bui", hu.bui_dat("rm"), [vat_lieu("nen_giay", kieu="phang")], vien=0, bong=False)
    o.location, o.scale = (x, y - 0.02, 0.032), (1.25,) * 3
    ngam(may, (x + 0.02, y - 3.70, 0.56), (x + 0.64, y, 0.60), 42)


def ban_choi(may, vat):
    nhin = {"dong_nat": (-6, 0, -52), "tra_da": (-2, 0, -4), "lang": (-3, 0, 6), "tieu_cuc": (-10, 0, 50)}
    for ma in PHE:
        if ma == "rua":
            vat["ghe_rua"].hide_render = True
            continue
        nv = NhanVat(ma)
        p = dt.ngoi_nghi(ma)
        dt.cong(p, "dau", *nhin[ma])
        dt.cong(p, "than", 0, 0, nhin[ma][2] * 0.45)
        L, lech = bay(dt.Dien(p), 24)
        dat_ngoi(nv, ma, L, lech)
    ngam(may, (0, -2.66, 1.42), (0, 0.45, 0.72), 24.5)
    may.data.shift_y = -0.060  # đẩy bàn lên, chừa phần dưới cho bài trên tay


def tau_hoa(may, vat):
    nan = "lang"
    a = math.radians(sk.GOC_GHE[nan])
    h = np.array([math.cos(a), math.sin(a), 0])
    g = math.radians(259)  # máy đứng sau lưng Rùa rụt cổ, thấy rõ ba bộ mặt giật mình
    mv = np.array([3.72 * math.cos(g), 3.72 * math.sin(g), 1.62])
    ngam(may, mv, (0.10, 0.50, 0.90), 27, nghieng=-4)
    # nạn nhân: bung người giữa vụ nổ
    nv = NhanVat(nan)
    d, *_ = dt.c_tau_hoa(nan)
    L, lech = bay(d, 57)
    nv.dat(L, lech, (*phim.cho_ngoi(nan), 0.05), sk.huong_vao_ban(nan) - 6)
    nv.net_mat("lem_muoi")
    for ma in PHE:
        if ma == nan:
            continue
        x = NhanVat(ma)
        d, *_ = dt.c_giat_minh(ma)
        t = {"rua": 7, "tieu_cuc": 6, "tra_da": 7, "dong_nat": 6}[ma]
        if ma == "rua":  # rùa rụt cổ
            d.k(33).k(34, nhac_dau=(0, 0, 0))
            d.kenh["nhac_dau"] = [(0, (0, 0, 0), "em"), (4, (0, 0.06, -0.215), "ra"), (40, (0, 0.06, -0.215), "em")]
            d.kenh["tayR"] = [(0, d.goc["tayR"], "em"), (5, (-0.32, -0.16, 0.80), "ra")]
            x.vat["do_R"].hide_render = True  # giật mình buông gậy: gậy văng lên trời
        if ma == "tieu_cuc":
            d.kenh["tayR"] = [(0, d.goc["tayR"], "em"), (5, (-0.36, -0.02, 0.86), "ra")]
        if ma == "dong_nat":
            d.k(34, nhac_mu=(0, 0, 0))
            d.kenh["nhac_mu"] = [(0, (0, 0, 0), "em"), (3, (0, 0, 0), "em"), (7, (0, 0.03, 0.12), "ra")]
            d.kenh["mu"] = [(0, (0, 0, 0), "em"), (7, (-14, 8, 0), "ra")]
        goc_nan = math.degrees(math.atan2(*(np.array(phim.cho_ngoi(nan)) - phim.cho_ngoi(ma))[[0, 1]] * [1, -1]))
        lech_g = (goc_nan - sk.huong_vao_ban(ma) + 180) % 360 - 180
        for k_, he in (("dau", 0.45), ("than", 0.18)):
            d.kenh[k_] = [(q, tuple(np.add(v, (0, 0, max(-40, min(40, lech_g)) * he))), e) for q, v, e in d.kenh.get(k_, [(0, d.goc[k_], "em")])]
        L, lech = bay(d, t)
        dat_ngoi(x, ma, L, lech)
        x.net_mat("giat_minh")
    tam = np.array([*phim.cho_ngoi(nan), 0.98])
    h = np.array([*(tam - mv)[:2], 0])  # từ đây dàn khói theo hướng nhìn của máy
    h /= np.linalg.norm(h)
    ngang = np.array([h[1], -h[0], 0])
    vl, pt = [vat_lieu("mau_phang")], [vat_lieu("nen_giay", kieu="phang")]
    o = thanh_vat("no", hu.vet_no(), pt, vien=0, bong=False)
    o.location = tam + h * 0.95 + [0, 0, 0.05]
    huong_may(o, mv)
    o = thanh_vat("tia", hu.tia("tia", r0=1.9, r1=3.4), pt, vien=0, bong=False)
    o.location = tam + h * 1.05
    huong_may(o, mv)
    for i in range(11):  # khói quây quanh, chừa mặt nạn nhân
        g = 2 * math.pi * (i + 0.3 * bam("k", i)) / 11
        r = 0.88 + 0.22 * bam("kr", i)
        co = 0.55 + 0.45 * bam("kc", i)
        toi = bam("km", i) > 0.55
        mau = ("#8b7f80", "#6f6569", "#a39794") if toi else ("#f3e4c0", "#dccaa2", "#fbf3dc")
        o = thanh_vat(f"khoi{i}", hu.cum_khoi(f"cum{i}", 8, 0.25, (0.30, 0.22, 0.24), mau), vl, vien=0.0095, bong=False)
        o.location = tam + ngang * r * 1.08 * math.cos(g) + np.array([0, 0, 0.86 * r * math.sin(g) - 0.10]) + h * (0.42 + 0.20 * bam("kh", i))
        o.scale = (co,) * 3
    o = thanh_vat("khoi_ghe", hu.cum_khoi("ghe", 9, 0.17, (0.30, 0.22, 0.10)), vl, vien=0.0095, bong=False)
    o.location = np.array([*sk.ghe(nan), 0.16])
    for i in range(9):
        g = 2 * math.pi * (i + 0.5 * bam("s", i)) / 9 + 0.3
        r = 1.05 + 0.40 * bam("sr", i)
        o = thanh_vat(f"sao{i}", hu.ngoi_sao(0.085 + 0.065 * bam("sc", i), (NGHE, "#fbe9a8", SON)[i % 3]), vl, vien=0.009, bong=False)
        o.location = tam + ngang * r * 1.25 * math.cos(g) + np.array([0, 0, 0.72 * r * math.sin(g) + 0.10]) - h * (0.05 + 0.3 * bam("sd", i))
        huong_may(o, mv)
        o.rotation_euler.rotate_axis("Y", 6 * bam("sq", i))
    for i in (0, 1, 2, 4, 5, 6, 7):  # tờ số 3 rơi đúng sau đầu Trà Đá, nhìn như cái sừng
        g = 2 * math.pi * (i + 0.6 * bam("g2", i)) / 8 + 0.5
        r = 1.0 + 0.45 * bam("gr2", i)
        o = thanh_vat(f"giay{i}", hu.to_giay(f"g{i}"), vl, vien=0.007)
        o.location = tam + ngang * r * 1.3 * math.cos(g) + np.array([0, 0, 0.60 * r * math.sin(g) + 0.12]) - h * (0.10 + 0.25 * bam("gd", i))
        o.rotation_euler = [6.28 * bam("gx", i), 6.28 * bam("gy", i), 6.28 * bam("gz", i)]
    o = thanh_vat("gay_vang", nvm.gay(), vl, vien=0.0105)
    o.location = np.array([1.30, -0.35, 2.02])
    o.rotation_euler = [0.5, 1.02, 0.2]
    # bàn rung: chén nảy, sách bật mở nắp
    for ma in PHE:
        c = vat[f"chen_{ma}"]
        c.location.z += 0.03 + 0.10 * bam("cz", ma)
        c.rotation_euler = (0.5 * (bam("ca", ma) - 0.5), 0.7 * (bam("cb", ma) - 0.5), 0)
    vat["bi_kip"].location.z += 0.13
    vat["bi_kip"].rotation_euler = (0.35, -0.30, 0.5)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1 :]
    xoa_canh()
    den_nang()
    may = may_quay()
    vat = dung_san_khau()
    {"ra-mat": ra_mat, "ban-choi": ban_choi, "tau-hoa": tau_hoa}[a[0]](may, vat)
    render(a[1], int(a[2]), int(a[3]), int(a[4]) if len(a) > 4 else 32)
    print("STAGE_DONE hinh", a[0])
