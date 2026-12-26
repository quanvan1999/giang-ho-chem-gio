"""Khói, bụi, sao, vệt nổ kiểu hoạt hình. Thuần numpy."""
import math

import numpy as np

from khoi import GIAY, MUC, NGHE, SON, Khoi, bam, bau, cong, dich, don_vi, dun, mieng, net, pha, quay, sao
from san_khau import huong_truoc, may_cuon, mieng2, phang_xz


def cum_khoi(khoa, n=9, r=0.30, toa=(0.42, 0.42, 0.30), mau=("#efe2c4", "#d8c6a2", "#f8efd8")):
    """Cụm khói: nhiều múi tròn chồng nhau, vỏ mực viền từng múi."""
    k = Khoi()
    for i in range(n):
        a = 2 * math.pi * (i + 0.5 * bam(khoa, i)) / n
        d = 0.35 + 0.65 * bam(khoa, "d", i)
        c = np.array([toa[0] * d * math.cos(a), toa[1] * d * math.sin(a), toa[2] * (bam(khoa, "z", i) - 0.35)])
        q = r * (0.55 + 0.55 * bam(khoa, "r", i))
        k.them(dich(bau(q, q, q * 0.92, 12, 8), c), mau[i % len(mau)], vien=1.2)
    return k


def bui_dat(khoa, n=4):
    """Bụi giậm chân: mây cuộn giấy cắt cỡ nhỏ dạt ra hai bên, cùng ngôn ngữ hình với mây trời. Mặt quay -Y."""
    k = Khoi()
    for i, (x, y, w) in enumerate([(-0.33, -0.04, 0.34), (0.35, -0.02, 0.38), (-0.17, 0.16, 0.24), (0.20, 0.17, 0.22)][:n]):
        than, bong, nets = may_cuon(f"{khoa}{i}", w)
        goc = np.array([x, y, 0.055 * w / 0.34])
        for vf, noi, m in [(mieng2(than), 0.0, "#f7e8c6"), (mieng2(bong), 0.002, "#dfc48d")] + [(huong_truoc(net(d, w * 0.020, phang_xz, 0)), 0.004, "#8d6a45") for d in nets] + [
                (huong_truoc(net(np.vstack([than, than[:1]]), w * 0.022, phang_xz, 0, False)), 0.005, MUC)]:
            V, F = vf
            k.them((np.asarray(V) + goc - [0, noi, 0], F), m, vien=0)
    return k


def vet_no(khoa="no"):
    """Vệt nổ: ba lớp sao gai giấy cắt, mặt quay về -Y."""
    k = Khoi()
    for i, (r1, r2, m, y) in enumerate([(2.06, 1.22, MUC, 0.06), (2.0, 1.17, SON, 0.04), (1.58, 0.95, NGHE, 0.02), (1.16, 0.70, "#fbe9a8", 0.0)]):
        V, F = mieng2(sao(17, r1, r2, 0.1, khoa) * [1.12, 0.92])
        k.them((V + [0, y, 0], F), m, vien=0)
    return k


def ngoi_sao(r=0.14, mau=NGHE):
    k = Khoi()
    k.them(dun(sao(5, r, r * 0.48), r * 0.38), mau, tron=False, vien=1.2)
    return k


def tia(khoa, n=22, r0=2.1, r1=3.3):
    """Vệt tốc độ toả tròn."""
    k = Khoi()
    for i in range(n):
        a = 2 * math.pi * (i + 0.6 * bam(khoa, i)) / n
        h, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        a0, a1 = r0 * (0.95 + 0.25 * bam(khoa, "a", i)), r1 * (0.85 + 0.3 * bam(khoa, "b", i))
        w = 0.030 + 0.030 * bam(khoa, "w", i)
        k.them(mieng2(np.array([h * a0, h * (a0 * 0.75 + a1 * 0.25) + t * w, h * a1, h * (a0 * 0.75 + a1 * 0.25) - t * w]) * [1.1, 0.92]), MUC, vien=0)
    return k


def to_giay(khoa):
    """Trang bí kíp bay, hơi cong, có nét vẽ trừu tượng."""
    k = Khoi()
    w, h, n = 0.095, 0.135, 6
    uon = 0.05 * (0.6 + bam(khoa))
    f = lambda u, v, noi=0: np.array([u, uon * (1 - (v / h) ** 2) - noi, v])
    luoi = [[f(-w + 2 * w * i / 2, -h + 2 * h * j / n) for i in range(3)] for j in range(n + 1)]
    V = np.array([p for hang in luoi for p in hang])
    F = [(j * 3 + i, j * 3 + i + 1, (j + 1) * 3 + i + 1, (j + 1) * 3 + i) for j in range(n) for i in range(2)]
    m = len(V)
    V2 = np.vstack([V, V + [0, 0.006, 0]])
    mep = [3 * j for j in range(n + 1)]
    bien = [0, 1, 2] + [3 * j + 2 for j in range(1, n + 1)] + [3 * n + 1, 3 * n] + [3 * j for j in range(n - 1, 0, -1)]
    F2 = F + [tuple(q + m for q in reversed(g)) for g in F] + [(bien[i], bien[i] + m, bien[(i + 1) % len(bien)] + m, bien[(i + 1) % len(bien)]) for i in range(len(bien))]
    k.them((V2, F2), "#f6eccf", vien=0.8)
    for u in (-0.045, 0.0, 0.045):
        k.them(net(cong([(u, 0.09), (u + 0.01, 0.02), (u - 0.005, -0.05 - 0.04 * bam(khoa, u))], 4), 0.012, f, 0.002), "#5d5560", vien=0)
    return k
