"""Kiểm cứng cho clip xô xát, thuần numpy (không cần mở Blender). Thoát khác 0 nếu hỏng.
<python của Blender> -B kiem_xo_xat.py [clip ...]
  lún đất: thân không quá 3,5 cm, đồ cầm tay không quá 6 cm, cho cả năm phái, với đúng bản clip mà web sẽ chọn
  đông cứng: không đoạn 0,25 giây nào mà đầu, hai tay, hai chân đều dưới 0,1 m/giây, trừ khi đã nằm
  mốc: chạm đất, chạm mục tiêu, hai lưỡi kiếm giao nhau
  đầu với đầu lúc đấu kiếm: đủ 10 x 10 cặp nam nữ, vành nón và nồi tính bằng lưới thật, luôn cách nhau ít nhất 1 cm
"""
import contextlib
import functools
import io
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import do_xuyen as dx  # đặt trước numpy: nó khoá số luồng
import numpy as np

import dong_tac as dt
import ne_do
import xo_xat as xx

PHAI = ("rua", "dong_nat", "lang", "tra_da", "tieu_cuc")
loi = []


@functools.cache
def mau(ten, ma="chung"):
    """Mẫu clip đúng như lúc xuất glb: bản riêng đã cộng đường né đồ cầm tay."""
    return dt.lay_mau(ne_do.rieng_nam(ma)[ten]() if rieng(ten, ma) else xx.CLIP[ten](ma))


def rieng(ten, ma):
    return ma != "chung" and (ten in xx.RIENG[ma] or f"nam/{ma}/{ten}" in ne_do.BANG)


def bao(dung, chu):
    if not dung:
        loi.append(chu)
    return "đạt" if dung else "HỎNG"


def cham_dat(ma, M, tu):
    """Khung đầu tiên từ `tu` mà người chạm đất trở lại."""
    return next((f for f in range(tu, len(M)) if xx.thap_nhat(ma, M[f][0], M[f][1]) < 0.012), None)


def xuyen_mat(ma, M, an_do):
    """Đồ cầm tay lọt vào quả cầu đầu (bán kính 0,235) sâu nhất bao nhiêu mét, ở khung nào."""
    sau, khi = 0.0, 0
    for f, m in enumerate(M):
        A, P = xx.ma_tran(m[0], m[1])
        for t, (b, v) in xx.diem_do(ma).items():
            if t == "R" and an_do:
                continue
            r = np.linalg.norm(P[b] + (v - xx.DAU[b]) @ A[b].T - (P["dau"] + A["dau"] @ np.array([0, 0, 0.23])), axis=1).min()
            if 0.235 - r > sau:
                sau, khi = 0.235 - r, f
    return sau, khi


def min_lung(ma, m):
    A, P = xx.ma_tran(m[0], m[1])
    return min(float((P[b] + (v - xx.DAU[b]) @ A[b].T)[:, 2].min()) for b, v in xx.diem(ma).items() if b[:4] not in ("dui_", "ong_", "ban_"))


def xuyen_ghe(ma, m):
    """Đỉnh thân lọt vào khối ghế (0,36 x 0,25 x 0,205) sâu nhất bao nhiêu mét, xương nào."""
    A, P = xx.ma_tran(m[0], m[1])
    sau, ten = 0.0, "-"
    for b, v in xx.diem(ma).items():
        X = P[b] + (v - xx.DAU[b]) @ A[b].T
        s = np.minimum.reduce([0.205 - X[:, 2], 0.18 - abs(X[:, 0]), 0.125 - abs(X[:, 1] - dt.LUI_GHE)]).max()
        if s > sau:
            sau, ten = float(s), b
    return sau, ten


def doan_gan(p, q, r, s):
    """Khoảng cách hai đoạn thẳng pq, rs và vị trí 0..1 trên từng đoạn."""
    d1, d2, w = q - p, s - r, p - r
    a, b, c, d, e = d1 @ d1, d1 @ d2, d2 @ d2, d1 @ w, d2 @ w
    D = a * c - b * b
    x = np.clip((b * e - c * d) / D, 0, 1) if D > 1e-9 else 0.0
    y = np.clip((b * x + e) / c, 0, 1)
    x = np.clip((b * y - d) / a, 0, 1)
    return float(np.linalg.norm(p + x * d1 - r - y * d2)), float(x), float(y)


def cap_lang(ten):
    """Lang Vườn áo dài nên thân nhích lên theo gấu áo: kiểm riêng khi đấu với người khác."""
    print("CẶP lang-rua, rồi rua-lang")
    dau_kiem("lang", "chung")
    dau_kiem("chung", "lang")
    print("CẶP có bản ngả ra sau vì nón, nồi")
    for a, b in (("tieu_cuc", "tieu_cuc"), ("tieu_cuc", "chung"), ("chung", "tieu_cuc"), ("dong_nat", "dong_nat"), ("tieu_cuc", "lang")):
        dau_kiem(a, b)


def dau_voi_dau():
    """Hai cái đầu, kể cả vành nón, nồi, búi tóc, không bao giờ chạm nhau suốt trận đấu."""
    R, _ = dx.moi_cap()
    for (a, b), khe in R.items():
        i = int(np.argmin(khe))
        ghi = min(k for f, k in zip(dx.KHUNG_DAU, khe) if f in dx.KHUNG_GHI)
        chu = lambda k: f"hơn {k * 100:.0f}" if k >= 0.05 else f"{k * 100:.1f}"
        print("DAU", "/".join(a), "đấu", "/".join(b), f"khe hẹp nhất {chu(khe[i])} cm ở khung {dx.KHUNG_DAU[i]}, lúc ghì {chu(ghi)} cm", bao(khe[i] >= dx.HO, f"dau: đầu {'/'.join(a)} và {'/'.join(b)} chỉ cách {khe[i] * 100:.1f} cm ở khung {dx.KHUNG_DAU[i]}"))


def dau_kiem(ma_a="chung", ma_b="chung"):
    """Ráp cặp: gốc cách nhau 1,10 m, quay mặt vào nhau. Lưỡi giao đúng mốc, không chém qua thân, qua đầu ai."""
    MA, MB = mau("dau_a", ma_a), mau("dau_b", ma_b)
    lat, goc = np.diag([-1.0, -1, 1]), np.array([0, -xx.CACH, 0])

    def nguoi(m, b):
        f = (lambda v: goc + lat @ v) if b else (lambda v: v)
        R, P = m[2], m[3]
        q = lambda x, v: f(P[x] + R[x] @ np.array(v, float))
        return {"chuoi": q("vat_R", (0, 0, 0.06)), "mui": q("vat_R", (0, 0, 0.65)), "dau": q("dau", (0, 0, 0.23)), "hong": q("than", (0, 0, 0.0)), "vai": q("than", (0, 0, 0.30)), "ban": P["vat_R"]}

    gan, bang, ngoai = [], {}, []
    for t in range(0, 111):
        a, b = nguoi(MA[t], False), nguoi(MB[t], True)
        d, x, y = doan_gan(a["chuoi"], a["mui"], b["chuoi"], b["mui"])
        gan.append(d)
        bang[t] = (d, x, y)
        for ten, k, n in (("A", a, b), ("B", b, a)):
            if ten == "B" and t > 86:
                continue
            for ai, ng in (("đầu người kia", n), ("đầu mình", k)):
                r = doan_gan(k["chuoi"], k["mui"], ng["dau"], ng["dau"] + [0, 0, 1e-3])[0]
                if r < 0.235:
                    ngoai.append((t, f"kiếm {ten} vào {ai}", round(0.235 - r, 3)))
            r = doan_gan(k["chuoi"], k["mui"], n["hong"], n["vai"])[0]
            if r < 0.20:
                ngoai.append((t, f"kiếm {ten} vào thân người kia", round(0.20 - r, 3)))
        dd = float(np.linalg.norm(a["dau"] - b["dau"]))
        if dd < 0.52:
            ngoai.append((t, "đụng đầu", round(dd, 3)))
    for t, _ in xx.GAP:
        d, x, y = bang[t]
        print(f"MOC dau: khung {t} ({t / 24:.2f} giây) hai lưỡi cách {d * 1000:.0f} mm, ở {x:.2f} lưỡi A, {y:.2f} lưỡi B", bao(d < 0.020 and 0.02 < x < 0.98 and 0.02 < y < 0.98, f"dau: kiếm không giao ở khung {t} ({d:.3f}, {x:.2f}, {y:.2f})"))
    print("MOC dau: ghì 50-60 lưỡi cách xa nhất", round(max(gan[50:61]) * 1000), "mm", bao(max(gan[50:61]) < 0.030, "dau: lúc ghì kiếm rời nhau"))
    print("MOC dau: các khung khác mà lưỡi chạm:", [t for t in range(111) if gan[t] < 0.02 and t not in dict(xx.GAP) and not 50 < t < 60])
    a, b = nguoi(MA[69], False), nguoi(MB[69], True)
    print("MOC dau: khung 69 mũi kiếm A ở", np.round(a["mui"], 3), "| tâm ngực B", np.round((b["hong"] + b["vai"]) / 2, 3), bao(a["mui"][1] < b["vai"][1] - 0.18, "dau: mũi kiếm không ló ra sau lưng B"))
    print("MOC dau: va chạm sai:", ngoai or "không", bao(not ngoai, f"dau: {len(ngoai)} chỗ kiếm xuyên người"))
    for ma in PHAI if ma_a == "chung" else ():
        M = mau("dau_b", ma)
        f = next(g for g in range(90, len(M)) if min_lung(ma, M[g]) < 0.015)
        print("MOC dau_b", ma, "thân chạm đất khung", f, bao(f in (102, 103, 104), f"dau_b {ma} chạm đất khung {f}"))


def chung(ten):
    for ma in PHAI:
        co_rieng = rieng(ten, ma)
        M = mau(ten, ma if co_rieng else "chung")
        an_do = ten in xx.AN_DO_R
        z = [xx.thap_nhat(ma, m[0], m[1]) for m in M]
        zd = [min([v for t, v in xx.thap_do(ma, m[0], m[1]).items() if not (t == "R" and an_do)], default=9) for m in M]
        i, j = int(np.argmin(z)), int(np.argmin(zd))
        nam = [m[3]["dau"][2] < 0.62 and m[3]["hong"][2] < 0.62 for m in M]
        X = np.array([[m[3][b] + m[2][b] @ d for b, d in (("dau", (0, 0, 0.23)), ("ban_tay_L", (0, 0, 0)), ("ban_tay_R", (0, 0, 0)), ("ban_chan_L", (0, 0, 0)), ("ban_chan_R", (0, 0, 0)))] for m in M])
        v = np.linalg.norm(np.diff(X, axis=0), axis=2).max(1) * dt.FPS
        im = dai = cuoi = 0
        for f, x in enumerate(v):
            im = im + 1 if x < 0.1 and not nam[f] else 0
            if im > dai:
                dai, cuoi = im, f + 1
        giat = int(np.argmax(v))
        print(f"{ten:15s} {ma:9s} {'riêng' if co_rieng else 'chung'} {len(M) - 1} khung | thân thấp nhất {z[i]:.3f} ở {i} | đồ thấp nhất {zd[j]:.3f} ở {j} | đứng im lâu nhất {dai} khung tới {cuoi} | nhanh nhất {v[giat]:.1f} m/s ở {giat}")
        bao(z[i] > -0.035, f"{ten} {ma}: thân lún {z[i]:.3f} ở khung {i}")
        bao(zd[j] > -0.06, f"{ten} {ma}: đồ lún {zd[j]:.3f} ở khung {j}")
        s, k = xuyen_mat(ma, M, an_do)
        bao(s < 0.03, f"{ten} {ma}: đồ cầm tay chọc vào đầu {s:.3f} m ở khung {k}")
        bao(dai <= 6, f"{ten} {ma}: đông cứng {dai} khung, tới khung {cuoi}")


def moc(ten):
    if ten == "phi_cuoc":
        M = mau(ten)
        de = [float((m[3]["ban_chan_R"] + m[2]["ban_chan_R"] @ np.array([0, -0.02, -0.055]))[1]) for m in M]
        print("MOC phi_cuoc: gan bàn chân ở", round(-de[13], 3), "m trước gốc lúc khung 13 (0,54 giây); xa nhất", round(-min(de), 3), bao(0.66 <= -de[13] <= 0.80 and -de[13] > -min(de) - 0.02, "phi_cuoc không chạm mục tiêu"))
        print("MOC phi_cuoc: đáp đất khung", cham_dat("chung", M, 10), bao(cham_dat("chung", M, 10) in (22, 23, 24), "phi_cuoc đáp sai mốc"))
    for t, dung in (("bi_da", 17), ("bi_ha", 18)):
        if ten == t:
            for ma in PHAI:
                f = cham_dat(ma, mau(t, ma), 6)
                print("MOC", t, ma, "lưng chạm đất khung", f, bao(abs(f - dung) <= 1, f"{t} {ma} chạm đất khung {f}, phải {dung}"))
    if ten == "trung_dan_ngoi":
        for ma in PHAI:
            M = mau(ten, ma)
            f = next(g for g in range(35, len(M)) if min_lung(ma, M[g]) < 0.012)
            s, k, x = max((*xuyen_ghe(ma, m), g) for g, m in enumerate(M) if g >= 20)
            nen = max(xuyen_ghe(ma, M[g])[0] for g in range(3))
            print("MOC trung_dan_ngoi", ma, "lưng chạm đất khung", f, bao(abs(f - 45.5) <= 1.5, f"{ten} {ma} lưng chạm đất khung {f}"), f"| ăn vào ghế sâu nhất {s:.3f} ({k}, khung {x}), lúc ngồi sẵn {nen:.3f}", bao(s < max(0.030, nen + 0.012), f"{ten} {ma} xuyên ghế {s:.3f} {k} khung {x}"))
    if ten == "ban_tai_ban":
        for ma in PHAI:
            M = mau(ten, ma)
            noi = lambda m, v: m[3]["vat_R"] + m[2]["vat_R"] @ np.array(v, float)
            for f in (15, 20, 24):
                a, b = noi(M[f], (0, -0.04, 0.054)), noi(M[f], (0, -0.30, 0.054))
                doc, lech = np.degrees(np.arcsin((b - a)[2] / 0.26)), np.degrees(np.arctan2(b[0] - a[0], a[1] - b[1]))
                print("MOC ban_tai_ban", ma, f"khung {f}: đầu nòng ({b[0]:.3f}, {b[1]:.3f}, {b[2]:.3f}) chếch {doc:.1f} độ, lệch {lech:.1f} độ", bao(abs(doc) < 2 and abs(lech) < 2 and min(a[2], b[2]) > 0.47, f"{ten} {ma} nòng không ngang ở khung {f}"))
            giat = min(range(20, 34), key=lambda g: -noi(M[g], (0, -0.30, 0.054))[2])
            print("MOC ban_tai_ban", ma, "giật cao nhất khung", giat, bao(giat in (25, 26, 27), f"{ten} {ma} giật ở khung {giat}"))
    if ten in ("chay", "chay_duoi"):
        M = mau(ten)
        for b, k in (("L", 0), ("R", 6)):
            y = [float(M[(f + k) % 12][3]["ban_chan_" + b][1]) for f in range(5)]
            v = np.diff(y) * dt.FPS
            print("MOC", ten, "chân", b, "trụ: mặt đất trôi", np.round(v, 2), "m/giây", bao(abs(v - 2.0).max() < 0.12, f"{ten} chân {b} trượt {v}"))
    if ten == "bat_chay":
        for ma in PHAI:
            a, b = mau(ten, ma)[-1], mau("chay", ma if rieng("chay", ma) else "chung")[0]
            lech = max(float(np.linalg.norm(a[3][x] - b[3][x])) for x in ("dau", "ban_tay_L", "ban_tay_R", "ban_chan_L", "ban_chan_R"))
            print("MOC bat_chay", ma, "khung cuối lệch khung đầu của chay", round(lech, 3), "m", bao(lech < 0.02, f"bat_chay {ma} không khớp chay: {lech:.3f}"))
    if ten == "dau_a":
        dau_kiem()
    if ten == "dam":
        M = mau(ten)
        for f, b in ((3, "ban_tay_R"), (9, "ban_tay_L"), (15, "ban_chan_R"), (21, "ban_tay_R")):
            y = [M[g][3][b][1] for g in range(max(0, f - 3), f + 4)]
            g = max(0, f - 3) + int(np.argmin(y))
            print("MOC dam", b, "vươn xa nhất khung", g, round(-min(y), 3), "m", bao(abs(g - f) <= 1, f"dam {b} chạm khung {g}, phải {f}"))


def mot_viec(viec):
    """Một phần việc chạy ở tiến trình riêng: (hàm, clip) -> (chữ in ra, lỗi)."""
    ham, ten = viec
    loi.clear()
    ra = io.StringIO()
    with contextlib.redirect_stdout(ra):
        if ham == "cap_lang":
            cap_lang(ten)
        else:
            chung(ten)
            moc(ten)
    return ra.getvalue(), list(loi)


if __name__ == "__main__":
    het = []
    with ProcessPoolExecutor(4) as ex:
        viec = [(h, t) for t in sys.argv[1:] or xx.CLIP for h in ("ca_hai",) + (("cap_lang",) if t == "dau_a" else ())]
        for chu, l in ex.map(mot_viec, sorted(viec, key=lambda v: "dau" not in v[1])):  # việc nặng chạy trước
            print(chu, end="")
            het += l
    if not sys.argv[1:] or {"dau_a", "dau_b"} & set(sys.argv[1:]):
        loi.clear()
        dau_voi_dau()
        het += loi
    print("STAGE_DONE kiem_xo_xat" if not het else "STAGE_FAILED\n  " + "\n  ".join(het))
    sys.exit(1 if het else 0)
