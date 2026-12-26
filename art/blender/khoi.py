"""Khối hình cơ bản, thuần numpy. Không đụng tới bpy nên thử riêng được.

Mọi hàm tạo hình trả về (V, F): V là mảng (n, 3), F là danh sách bộ chỉ số, pháp tuyến hướng ra ngoài.
"""
import hashlib
import math

import numpy as np

MUC, GIAY, SON, NGHE, LUC, LAM = "#1d1a26", "#f3e6c8", "#c8352b", "#e9a52b", "#3f7f5c", "#2f5d8a"


def tuyen_tinh(hex_mau):
    """'#rrggbb' (sRGB) -> RGBA tuyến tính."""
    c = [int(hex_mau[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def pha(a, b, t):
    """Pha hai màu hex, t=0 ra a, t=1 ra b."""
    x = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
    y = [int(b[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(p + (q - p) * t):02x}" for p, q in zip(x, y))


def bam(*khoa):
    """Số 0..1 suy ra từ khoá. Thêm bớt một vật không làm xê dịch vật khác."""
    h = hashlib.blake2b("|".join(map(str, khoa)).encode(), digest_size=8).digest()
    return int.from_bytes(h, "big") / 2**64


def muot(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


CHI_TIET = 1  # 1: bản cho web · 2: bản render, mặt cong mịn gấp đôi


def so_canh(n):
    return n * CHI_TIET if n >= 6 else n


def day_canh(poly, m=3):
    """Chèn điểm dọc các cạnh để miếng dán bám mặt cong."""
    p = np.asarray(poly, float)
    return np.vstack([p[i] + (p[(i + 1) % len(p)] - p[i]) * np.arange(m)[:, None] / m for i in range(len(p))])


# ---------- phép quay ----------

def quay(rx=0, ry=0, rz=0):
    """Độ. Áp X trước, rồi Y, rồi Z (trục đứng yên)."""
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def don_vi(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def quay_giua(a, b):
    """Phép quay ngắn nhất đưa hướng a về hướng b."""
    a, b = don_vi(a), don_vi(b)
    v, c = np.cross(a, b), float(a @ b)
    if c < -0.9999:
        t = don_vi(np.cross(a, [1, 0, 0] if abs(a[0]) < 0.9 else [0, 1, 0]))
        return 2 * np.outer(t, t) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def dich(vf, tam=(0, 0, 0), R=None, co=1.0):
    V, F = vf
    V = np.asarray(V, float) * co
    if R is not None:
        V = V @ R.T
    return V + np.asarray(tam, float), F


# ---------- khối ----------

def luoi_kin(vong, cuc_duoi, cuc_tren):
    """Khối kín từ các vòng cùng số đỉnh (ngược chiều kim đồng hồ khi nhìn từ trên), hai đầu là cực."""
    n = len(vong[0])
    V = [np.asarray(cuc_duoi, float)[None]] + [np.asarray(v, float) for v in vong] + [np.asarray(cuc_tren, float)[None]]
    V = np.vstack(V)
    F = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for k in range(len(vong) - 1):
        a, b = 1 + k * n, 1 + (k + 1) * n
        F += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    dinh, a = len(V) - 1, 1 + (len(vong) - 1) * n
    F += [(a + i, a + (i + 1) % n, dinh) for i in range(n)]
    return V, F


def tien(ho_so, canh=20, doc=1.0, goc=False):
    """Tiện tròn quanh trục Z. ho_so: [(r, z), ...] từ dưới lên; doc: co theo trục Y; goc: giữ nguyên số vòng."""
    canh = so_canh(canh)
    if CHI_TIET > 1 and len(ho_so) >= 6 and not goc:
        ho_so = [(max(r, 0.001), z) for r, z in cong(ho_so, 3)]
    g = np.arange(canh) * 2 * math.pi / canh
    cs, sn = np.cos(g), np.sin(g) * doc
    vong = [np.c_[r * cs, r * sn, np.full(canh, z)] for r, z in ho_so]
    return luoi_kin(vong, (0, 0, ho_so[0][1]), (0, 0, ho_so[-1][1]))


def bau(rx, ry=None, rz=None, canh=16, tang=10):
    """Khối bầu dục."""
    ry, rz = ry or rx, rz or rx
    canh, tang = so_canh(canh), so_canh(tang)
    g = np.arange(canh) * 2 * math.pi / canh
    vong = []
    for k in range(1, tang):
        e = -math.pi / 2 + math.pi * k / tang
        vong.append(np.c_[rx * math.cos(e) * np.cos(g), ry * math.cos(e) * np.sin(g), np.full(canh, rz * math.sin(e))])
    return luoi_kin(vong, (0, 0, -rz), (0, 0, rz))


def ong(diem, ban_kinh, canh=10, dep=1.0, min_=True):
    """Ống dọc theo đường gấp khúc, hai đầu bịt. dep < 1 thì tiết diện dẹt."""
    P = np.asarray(diem, float)
    r = np.broadcast_to(np.asarray(ban_kinh, float), (len(P),))
    if canh >= 6 and CHI_TIET > 1:
        canh = so_canh(canh)
        if len(P) > 2 and min_:
            Q = cong(np.c_[P, r], 2)
            P, r = Q[:, :3], np.maximum(Q[:, 3], 0.001)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    u = np.cross(T[0], [0, 0, 1] if abs(T[0][2]) < 0.9 else [0, 1, 0])
    u = don_vi(u)
    g = np.arange(canh) * 2 * math.pi / canh
    vong = []
    for i in range(len(P)):
        if i:
            u = don_vi(quay_giua(T[i - 1], T[i]) @ u)
        w = np.cross(T[i], u)
        vong.append(P[i] + r[i] * (np.cos(g)[:, None] * u + dep * np.sin(g)[:, None] * w))
    return luoi_kin(vong, P[0], P[-1])


def hop(sx, sy, sz):
    x, y, z = sx / 2, sy / 2, sz / 2
    V = np.array([[a * x, b * y, c * z] for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def dien_tich(poly):
    p = np.asarray(poly, float)
    x, y = p[:, 0], p[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def dun(poly, day):
    """Đùn hình phẳng trong mặt XZ thành tấm dày theo Y, mặt trước quay về -Y."""
    p = np.asarray(poly, float)
    if dien_tich(p) < 0:
        p = p[::-1]
    n = len(p)
    V = np.vstack([np.c_[p[:, 0], np.full(n, -day / 2), p[:, 1]], np.c_[p[:, 0], np.full(n, day / 2), p[:, 1]]])
    F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    F += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return V, F


# ---------- hình 2D ----------

def elip(cx, cy, rx, ry, n=24, nghieng=0):
    g = np.arange(n) * 2 * math.pi / n
    x, y, a = rx * np.cos(g), ry * np.sin(g), math.radians(nghieng)
    return np.c_[cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)]


def sao(n, r1, r2, lech=0.0, khoa=None):
    """Hình sao n cánh. Có khoa thì cánh dài ngắn không đều."""
    p = []
    for i in range(2 * n):
        r = (r1 if i % 2 == 0 else r2) * (1 if khoa is None else 0.82 + 0.36 * bam(khoa, i))
        a = math.pi / 2 + lech + math.pi * i / n
        p.append((r * math.cos(a), r * math.sin(a)))
    return np.array(p)


def cong(diem, buoc=8):  # số điểm nội suy giữa hai mốc
    """Đường cong Catmull-Rom qua các điểm (chiều nào cũng được)."""
    P = np.asarray(diem, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    ra = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1 : i + 3]
        for t in np.arange(buoc) / buoc:
            ra.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    ra.append(P[-2])
    return np.array(ra)


# ---------- dán lên mặt cong ----------

def mieng(poly, mat, noi=0.004, vong=3):
    """Miếng phẳng hình sao dán lên mặt cong. mat(u, v, noi) -> điểm 3D."""
    p = np.asarray(poly, float)
    if dien_tich(p) < 0:
        p = p[::-1]
    n, tam = len(p), p.mean(0)
    V, F = [mat(*tam, noi)], []
    for k in range(1, vong + 1):
        V += [mat(*(tam + (q - tam) * k / vong), noi) for q in p]
    F += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(vong - 1):
        a, b = 1 + k * n, 1 + (k + 1) * n
        F += [(a + i, b + i, b + (i + 1) % n, a + (i + 1) % n) for i in range(n)]
    return np.array(V), F


def net(diem, rong, mat, noi=0.005, vuot=True):
    """Nét bút dọc theo đường 2D. vuot=True thì hai đầu thon lại như nét cọ."""
    P = np.asarray(diem, float)
    T = np.gradient(P, axis=0)
    N = np.c_[-T[:, 1], T[:, 0]] / np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
    t = np.linspace(0, 1, len(P))
    w = np.broadcast_to(np.asarray(rong, float), (len(P),)) / 2
    if vuot:
        w = w * (0.25 + 0.75 * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.6)
    V = [mat(*q, noi) for q in P - N * w[:, None]] + [mat(*q, noi) for q in P + N * w[:, None]]
    m = len(P)
    return np.array(V), [(i, i + 1, i + 1 + m, i + m) for i in range(m - 1)]


# ---------- gom khối ----------

class Khoi:
    """Gom nhiều phần thành một lưới, kèm màu theo mặt, trọng số xương và độ dày viền theo đỉnh."""

    def __init__(self):
        self.V, self.F, self.C, self.W, self.day, self.tron, self.vl = [], [], [], [], [], [], []

    def them(self, vf, mau, xuong=None, tron=True, vien=1.0, vl=0):
        """mau: hex hoặc hàm(tâm mặt) -> hex. xuong: tên hoặc hàm(điểm) -> {tên: trọng số}."""
        V, F = vf
        goc = len(self.V)
        for v in V:
            self.V.append(tuple(map(float, v)))
            self.W.append(None if xuong is None else {xuong: 1.0} if isinstance(xuong, str) else xuong(v))
            self.day.append(vien)
        for f in F:
            self.F.append(tuple(goc + i for i in f))
            self.C.append(mau if isinstance(mau, str) else mau(np.mean([V[i] for i in f], axis=0)))
            self.tron.append(tron)
            self.vl.append(vl)
        return self

    def tam_giac(self):
        return sum(len(f) - 2 for f in self.F)
