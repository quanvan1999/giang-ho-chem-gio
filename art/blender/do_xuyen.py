"""Đo xuyên khối bằng lưới thật, thuần numpy: đồ cầm tay chìm vào người cầm sâu bao nhiêu mét, và hai cái đầu (kể cả vành nón, nồi) có chạm nhau không.

Người = nhiều khối kín lồng nhau (đầu, tóc, áo, tay, đồ đeo). Một điểm nằm trong khối nào thì số vòng quấn quanh nó của khối ấy gần 1.
Chiều sâu = quãng ngắn nhất để điểm ấy ra khỏi MỌI khối, nên tóc dày hay áo hai lớp không làm số nhỏ đi.
"""
import functools
import math
import os

for _x in ("VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):  # đã chạy nhiều tiến trình thì đừng để numpy đẻ thêm luồng
    os.environ.setdefault(_x, "1")

import numpy as np

import dong_tac as dt
import nhan_vat
import xo_xat as xx
from xuong import DAU, XUONG

GIAT = 0.030    # mét mỗi khung bình phương: đường bù của tay không được đổi vận tốc nhanh hơn
MEP, MEP_XOAY = 0.06, 0.50  # mét, radian: ở khung đầu, khung cuối mà dáng gốc vốn sạch, đường bù không được quá chừng này
GIAT_XOAY = 0.40  # radian mỗi khung bình phương: góc bù của cổ tay (hay của dây treo) cũng vậy
CAT = {"rut_kiem": (7,), "dau_a": (110,), "ban_tai_ban": (8, 66)}  # khung đổi đồ ở tay phải: góc bù được phép gãy vì món cũ vừa bị giấu
NGUONG = 0.020  # mét: đồ cầm tay được phép chìm vào người cầm nhiều nhất chừng này
THUA = 0.013    # mét: bán kính phủ của các điểm đo thưa
BUOC = 0.018    # mét: đồ cầm tay được chia thành các điểm cách nhau không quá chừng này
B_SO = {b: i for i, b in enumerate(XUONG)}
DAU_M = np.array([DAU[b] for b in XUONG])


def tam_giac(F):
    return np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)], int)


def rai_diem(V, F, buoc=BUOC):
    """Điểm rải đều trên mặt: chia đôi cạnh dài nhất tới khi mọi cạnh ngắn hơn `buoc`."""
    T, ra = V[tam_giac(F)], [V]
    while len(T):
        canh = np.linalg.norm(T - np.roll(T, -1, 1), axis=2)
        dai = canh.max(1) > buoc
        T, i = T[dai], canh[dai].argmax(1)
        if not len(T):
            break
        n = np.arange(len(T))
        a, b, c = T[n, i], T[n, (i + 1) % 3], T[n, (i + 2) % 3]
        m = (a + b) / 2
        ra.append(m)
        T = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)])
    P = np.concatenate(ra)
    return P[np.unique(np.round(P / 1e-3).astype(int), axis=0, return_index=True)[1]]


def chon_thua(P):
    """Chỉ số các điểm sao cho mọi điểm khác cách một điểm được chọn không quá THUA."""
    con, ra = np.arange(len(P)), []
    while len(con):
        ra.append(con[0])
        con = con[((P[con] - P[con[0]]) ** 2).sum(1) > THUA**2]
    return np.array(ra)


class Khung:
    """Lưới của một người: đỉnh, trọng số, và các khối rời."""

    def __init__(self, k):
        self.V = np.array(k.V, float)
        self.W = np.zeros((len(self.V), len(XUONG)))
        for i, w in enumerate(k.W):
            for b, t in w.items():
                if t > 0.004:
                    self.W[i, B_SO[b]] = t
        self.W /= self.W.sum(1, keepdims=True)
        T = tam_giac(k.F)
        _, han = np.unique(np.round(self.V / 1e-5).astype(int), axis=0, return_inverse=True)  # đỉnh trùng chỗ coi là một
        han = han.reshape(-1)
        cha = list(range(han.max() + 1))

        def goc(a):
            while cha[a] != a:
                cha[a] = cha[cha[a]]
                a = cha[a]
            return a

        for a, b, c in han[T]:
            cha[goc(b)] = goc(a)
            cha[goc(c)] = goc(a)
        nhom = np.array([goc(a) for a in han[T[:, 0]]])
        chinh = self.W.argmax(1)
        self.khoi = []  # (tam giác, xương chính của từng tam giác)
        for g in np.unique(nhom):
            t = T[nhom == g]
            c = np.sort(han[np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])], axis=1)
            _, so = np.unique(c, axis=0, return_counts=True)
            if (so == 1).mean() < 0.15 and len(t) >= 8:  # kín, hoặc chỉ hở một vành nhỏ khuất trong khối khác
                self.khoi.append((t, chinh[t[:, 0]]))

    def dat(self, L, lech):
        """Đỉnh sau khi da bám theo xương."""
        A, P = xx.ma_tran(L, lech)
        A, P = np.array([A[b] for b in XUONG]), np.array([P[b] for b in XUONG])
        doi = P - np.einsum("bij,bj->bi", A, DAU_M)
        return np.einsum("vb,bij,vj->vi", self.W, A, self.V, optimize=True) + self.W @ doi


def _cheo(a, b):
    """Tích có hướng theo từng thành phần: nhanh gấp mấy lần np.cross với mảng nhỏ."""
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def _cham(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def quan(P, T):
    """Số vòng quấn của lưới tam giác T (m,3,3) quanh từng điểm P (n,3)."""
    ra, T = np.empty(len(P)), T.transpose(1, 2, 0)[:, :, None]  # (đỉnh, trục, 1, m)
    for i in range(0, len(P), 128):
        D = T - P[i : i + 128].T[None, :, :, None]
        a, b, c = D
        x, y, z = np.sqrt(_cham(a, a)), np.sqrt(_cham(b, b)), np.sqrt(_cham(c, c))
        ra[i : i + 128] = np.arctan2(_cham(a, _cheo(b, c)), x * y * z + _cham(a, b) * z + _cham(b, c) * x + _cham(c, a) * y).sum(1) / (2 * math.pi)
    return np.abs(ra)


def gan_nhat(p, T):
    """Điểm gần p nhất trên từng tam giác."""
    a, b, c = T.transpose(1, 2, 0)
    q = p[:, None]
    ab, ac, ap = b - a, c - a, q - a
    d1, d2, d3, d4, d5 = _cham(ab, ab), _cham(ab, ac), _cham(ac, ac), _cham(ap, ab), _cham(ap, ac)
    mau = np.maximum(d1 * d3 - d2 * d2, 1e-18)
    v, w = (d3 * d4 - d2 * d5) / mau, (d1 * d5 - d2 * d4) / mau
    ngoai = np.flatnonzero((v < 0) | (w < 0) | (v + w > 1))
    ra = a + v * ab + w * ac
    if len(ngoai):
        A, B, C = a[:, ngoai], b[:, ngoai], c[:, ngoai]
        tot = np.full(len(ngoai), np.inf)
        moi = np.empty((3, len(ngoai)))
        for x, y in ((A, B), (B, C), (C, A)):
            d = y - x
            e = x + np.clip(_cham(q - x, d) / np.maximum(_cham(d, d), 1e-18), 0, 1) * d
            r = _cham(q - e, q - e)
            k = r < tot
            moi[:, k], tot[k] = e[:, k], r[k]
        ra[:, ngoai] = moi
    return ra.T


class DatXong:
    """Một người ở một khung: các khối đã đặt, sẵn sàng để hỏi điểm nào nằm trong."""

    def __init__(self, khung, L, lech, chon=None):
        V = khung.dat(L, lech)
        self.khoi = [(V[t], x) for t, x in khung.khoi if chon is None or chon(x)]
        self.hop = [(T.min((0, 1)), T.max((0, 1))) for T, _ in self.khoi]

    def trong(self, P, bo=frozenset()):
        """(n, số khối) đúng/sai: điểm nào nằm trong khối nào. Chỗ thuộc xương trong `bo` thì không tính."""
        ra = np.zeros((len(P), len(self.khoi)), bool)
        for j, ((T, x), (a, b)) in enumerate(zip(self.khoi, self.hop)):
            i = np.flatnonzero(((P > a) & (P < b)).all(1))
            if len(i):
                i = i[quan(P[i], T) > 0.5]
            if len(i) and bo and np.isin(x, list(bo)).any():
                i = i[[int(x[((gan_nhat(p, T) - p) ** 2).sum(1).argmin()]) not in bo for p in P[i]]]
            ra[i, j] = True
        return ra

    def ra_ngoai(self, p, X):
        """(chiều sâu, véc tơ đưa ra, xương) của một điểm đang chìm; X: nó nằm trong những khối nào."""
        rieng = max(float(((gan_nhat(p, self.khoi[j][0]) - p) ** 2).sum(1).min()) for j in np.flatnonzero(X)) ** 0.5  # sâu ít nhất chừng này
        for tam in (rieng + 0.05, rieng + 0.15, 9.0):  # chỉ xét mặt ở gần, không thấy lối ra thì nới
            gan = [j for j, (a, b) in enumerate(self.hop) if ((p > a - tam) & (p < b + tam)).all()]
            T = np.concatenate([self.khoi[j][0] for j in gan])
            x = np.concatenate([self.khoi[j][1] for j in gan])
            Q = gan_nhat(p, T)
            r = np.sqrt(((Q - p) ** 2).sum(1))
            thu = np.flatnonzero((r >= rieng - 1e-6) & (r < tam))
            thu = thu[np.argsort(r[thu])]
            if len(thu):
                thu = thu[np.r_[True, np.diff(r[thu]) > 1e-7]]
            for m in range(0, len(thu), 16):  # mặt gần nhất mà bước qua là ra khỏi mọi khối
                n = thu[m : m + 16]
                ok = np.flatnonzero(~self.trong(Q[n] + (Q[n] - p) / np.maximum(r[n], 1e-6)[:, None] * 0.0015).any(1))
                if len(ok):
                    q = n[ok[0]]
                    return float(r[q]), Q[q] - p, list(XUONG)[x[q]]
        return rieng, np.zeros(3), "?"

    def sau(self, P, thua, bo=frozenset(), cach=0.10):
        """[(chiều sâu, điểm, véc tơ đưa ra, xương)] sâu trước nông sau; các điểm cách nhau ít nhất `cach` mét. Rỗng nếu không điểm nào chìm.
        `thua`: chỉ số vài điểm rải thưa, mọi điểm của P cách một điểm thưa không quá THUA. Chiều sâu đổi không nhanh hơn quãng đường,
        nên chỗ sâu quá THUA thế nào cũng lộ ra ở điểm thưa; tìm được rồi mới xét kỹ quanh đó."""
        ds, xet = [], thua
        for lan in range(2):
            X = self.trong(P[xet], bo)
            i = np.flatnonzero(X.any(1))
            if not len(i):
                break
            so = np.array([max(float(((gan_nhat(P[xet[k]], self.khoi[j][0]) - P[xet[k]]) ** 2).sum(1).min()) for j in np.flatnonzero(X[k])) for k in i])
            thu, them = i[np.argsort(so)[::-1]], []
            for k in (*thu[:6], *thu[6:]) if lan == 0 else thu[:6]:
                p = P[xet[k]]
                if len(them) >= 6 and (len(them) >= 9 or min(np.linalg.norm(p - q[1]) for q in them) < cach):
                    continue
                d, v, x = self.ra_ngoai(p, X[k])
                them.append((d, p, v, x))
            ds = sorted(ds + them, key=lambda q: -q[0])
            xet = np.flatnonzero(((P - ds[0][1]) ** 2).sum(1) < THUA**2)
        ra = []
        for q in ds:
            if all(np.linalg.norm(q[1] - r[1]) >= cach for r in ra):
                ra.append(q)
        return ra


# ---------- đồ cầm tay với người cầm ----------

WEB = ("dung_tho", "ngoi_tho", "ngoi_xuong", "ra_mat", "ra_mat_2", "ra_mat_3", "khinh_cong", "khinh_cong_nu", "ra_chieu", "giat_minh", "cuoi", "mo_hoi", "tau_hoa", "phi_cuoc", "bi_da", "an_don", "dam", "bi_ha",
       "phui_tay", "ban_tai_ban", "trung_dan_ngoi", "bat_chay", "chay", "chay_duoi", "rut_kiem", "dau_a", "dau_b", "dau_kiem_thua", "trung_dan", "di_bo")
KIEM_HIEN = {"rut_kiem": (7, 99), "dau_a": (0, 110), "dau_b": (0, 999), "dau_kiem_thua": (0, 999)}  # khung có kiếm trong tay thay cho do_R
SUNG_HIEN = {"ban_tai_ban": (7, 66)}  # khung có súng: web giấu cả do_L lẫn do_R


def hien(ten, tay, f):
    """Đồ ở tay này có đang hiện trên web ở khung f không."""
    if ten in SUNG_HIEN:
        return not SUNG_HIEN[ten][0] < f < SUNG_HIEN[ten][1]
    a, b = KIEM_HIEN.get(ten, (1, 0))
    return tay == "L" or not a <= f < b


@functools.cache
def khung_nguoi(ma):
    return Khung(nhan_vat.dung_nhan_vat(ma)["than"])


@functools.cache
def diem_do(ma):
    """{'L'/'R': (xương, điểm rải trên đồ cầm, chỉ số các điểm đo thưa)}."""
    ra = {}
    for x, k in nhan_vat.dung_nhan_vat(ma).items():
        if x.startswith("do_"):
            P = rai_diem(np.array(k.V, float), k.F)
            ra[x[-1]] = max(k.W[0], key=k.W[0].get), P, chon_thua(P)
    return ra


@functools.cache
def vu_khi():
    """{'kiem'/'sung': (xương, điểm rải, chỉ số điểm thưa)}: web treo gốc đạo cụ vào đúng gốc xương vat_R."""
    ra = {}
    for x in ("kiem", "sung"):
        k = getattr(nhan_vat, x)()
        P = rai_diem(np.array(k.V, float) + DAU["vat_R"], k.F)
        ra[x] = "vat_R", P, chon_thua(P)
    return ra


def mon(ma, ten, f):
    """{tay: (xương, điểm, chỉ số điểm thưa)} của mọi món đang hiện trong tay ở khung f, kể cả kiếm và súng."""
    ra = {t: x for t, x in diem_do(ma).items() if hien(ten, t, f)}
    if ten in KIEM_HIEN and KIEM_HIEN[ten][0] <= f < KIEM_HIEN[ten][1]:
        ra["R"] = vu_khi()["kiem"]
    if ten in SUNG_HIEN and SUNG_HIEN[ten][0] < f < SUNG_HIEN[ten][1]:
        ra["R"] = vu_khi()["sung"]
    return ra


def bo_tay(b):
    """Bàn tay, ống tay đang cầm thì được chạm."""
    return frozenset(B_SO[x + b] for x in ("ban_tay_", "tay_duoi_", "tay_ao_"))


def nam_dat(ma, L, lech):
    """Người đã nằm xuống đất: thân đổ quá 60 độ và lưng, ngực hay đầu đang chạm đất."""
    A, P = xx.ma_tran(L, lech)
    return A["than"][2, 2] < 0.5 * np.linalg.norm(A["than"][:, 2]) and min(float((P[b] + (v - DAU[b]) @ A[b].T)[:, 2].min()) for b, v in xx.diem_bien(ma).items() if b in ("than", "dau", "mu", "lung", "lung2")) < 0.05


def chim_dat(ma, ten, M):
    """{tay: [món đang cầm ăn xuống dưới mặt đất bao nhiêu mét, từng khung]}."""
    ra = {t: [0.0] * len(M) for t in "LR"}
    for f, (L, lech, *_) in enumerate(M):
        A, P = xx.ma_tran(L, lech)
        for t, (b, v, _) in mon(ma, ten, f).items():
            ra[t][f] = max(0.0, -float((P[b] + (v - DAU[b]) @ A[b].T)[:, 2].min()))
    return ra


def xuyen_do(ma, ten, M, san=None, khung=None, ca_nam=False):
    """[(khung, tay, sâu, véc tơ đưa ra, xương bị xuyên, điểm)] cho mọi khung mà đồ đang hiện và chìm vào người.
    `san` {tay: [mét mỗi khung]}: coi cả mặt đất là chỗ không được chìm, sau khi đã cho phép ăn xuống chừng ấy.
    `ca_nam`: xét cả lúc đã nằm đất, nhưng chỉ chỗ chọc vào đầu và nới cho 1,2 cm."""
    ra, kh = [], khung_nguoi(ma)
    for f in range(len(M)) if khung is None else khung:
        L, lech = M[f][0], M[f][1]
        do = mon(ma, ten, f)
        nam = bool(do) and nam_dat(ma, L, lech)
        if not do or nam and not ca_nam:
            continue
        A, P = xx.ma_tran(L, lech)
        nguoi = DatXong(kh, L, lech)
        for t, (b, v, thua) in do.items():
            X = P[b] + (v - DAU[b]) @ A[b].T
            s = nguoi.sau(X, thua, bo_tay(t))
            ra += [(f, t, d - 0.012 * nam, v, x, p) for d, p, v, x in s[:4] if d > 0.012 * nam and (not nam or x in ("dau", "mu", "rau", "rau2"))]
            if san is not None and X[:, 2].min() < -san[t][f]:
                i = int(X[:, 2].argmin())
                ra.append((f, t, float(-san[t][f] - X[i, 2]), np.array([0, 0, -san[t][f] - X[i, 2]]), "đất", X[i]))
    return ra


def giat(x, ten="", tay="", lap=False):
    """(đổi vận tốc dời tay, đổi vận tốc góc) lớn nhất từng khung của một đường bù (n+1, 6)."""
    x = np.vstack([x[-2:-1], x, x[1:2]]) if lap else np.vstack([x[:1], x, x[-1:]])
    a = np.diff(x, 2, axis=0)
    g, q = np.linalg.norm(a[:, :3], axis=1), np.linalg.norm(a[:, 3:], axis=1)
    if not lap:
        g[[0, -1]] = q[[0, -1]] = 0
    for c in CAT.get(ten, ()) if tay == "R" else ():
        q[max(0, c - 1) : c + 1] = 0
    return g, q


def kiem_nguoi(gioi, ma, chon=()):
    """Kiểm mọi clip web dùng cho một người: đồ cầm tay chìm không quá NGUONG ở mọi khung, trừ lúc đã nằm đất;
    đường bù của ne_do không giật. In từng clip, trả về danh sách lỗi."""
    import ne_do

    if gioi == "nu":
        import nu

        co = nu.CO_NU  # ma trận tính ở cỡ nam; ra glb người nữ phóng to chừng này, đồ chìm cũng sâu thêm chừng ấy
    else:
        co = 1.0
    loi = []
    goi = lambda X: "kiếm" if X[1] == "R" and ten in KIEM_HIEN and not hien(ten, "R", X[0]) else "súng" if X[1] == "R" and ten in SUNG_HIEN and not hien(ten, "R", X[0]) else f"do_{X[1]}"
    for ten in WEB:
        if ten == ("khinh_cong" if gioi == "nu" else "khinh_cong_nu") or chon and ten not in chon:
            continue
        rieng, M = ne_do.mau_web(gioi, ma, ten)
        X = max(xuyen_do(ma, ten, M), key=lambda x: x[2], default=(0, "-", 0.0, None, "-"))
        sau = X[2] * co
        dat = sau <= NGUONG
        print(f"SAU {gioi} {ma:9s} {ten:15s} {'riêng' if rieng else 'chung'} đồ chìm sâu nhất {sau * 100:.1f} cm ({goi(X)} vào {X[4]}, khung {X[0]})", "đạt" if dat else "HỎNG")
        if not dat:
            loi.append(f"{gioi} {ma} {ten} khung {X[0]}: {goi(X)} chìm {sau * 100:.1f} cm vào {X[4]}")
        bu = ne_do.BANG.get(f"{gioi}/{ma}/{ten}", {})
        if bu and not ne_do.la_lap(ten):
            d, n, lap, lay = ne_do.nen(gioi, ma, ten)
            goc = lay((d, n, lap))
            neo = ne_do.noi(gioi, ma, ten, ne_do.GHEP[ten]) if ten in ne_do.GHEP else None
            m = ne_do.lech_mep(bu, ne_do.mep_sach(ma, ten, goc, ne_do.cho_dat(ma, ten, goc), lap, neo))
            if m > 1.03:
                loi.append(f"{gioi} {ma} {ten}: đường bù còn thừa ở mép clip gấp {m:.1f} lần mức cho phép, nối clip sẽ vung đồ")
        for tay, x in bu.items():
            x = np.array(x)
            if len(x) != len(M):
                loi.append(f"{gioi} {ma} {ten}: bảng ne_do.json dài {len(x)} khung, clip dài {len(M)}: chạy lại ne_do.py")
                continue
            g, q = giat(x, ten, tay, ne_do.la_lap(ten))
            if g.max() > GIAT or q.max() > GIAT_XOAY:
                loi.append(f"{gioi} {ma} {ten} tay {tay}: đường bù giật {g.max() * 100:.1f} cm (khung {int(g.argmax())}), {math.degrees(q.max()):.0f} độ (khung {int(q.argmax())}) mỗi khung bình phương")
    return loi


# ---------- hai cái đầu khi đấu kiếm ----------

XUONG_DAU = [B_SO[b] for b in ("dau", "mu")]  # sọ, tóc, búi, nón, nồi, quai


@functools.cache
def dau_nguoi(ma):
    """(Khung, các khối thuộc đầu, điểm rải dọc mọi cạnh của chúng: hai đỉnh và tỉ lệ). Vành nón, vành nồi là đỉnh lưới thật."""
    kh = khung_nguoi(ma)
    khoi = [t for t, x in kh.khoi if np.isin(x, XUONG_DAU).mean() > 0.5]
    T = np.concatenate(khoi)
    ra = []
    for a, b in {(int(min(p, q)), int(max(p, q))) for t in T for p, q in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}:
        n = max(1, math.ceil(np.linalg.norm(kh.V[a] - kh.V[b]) / 0.025))  # cách nhau không quá 2,5 cm: vành nón nào cũng có đủ điểm
        ra += [(a, b, i / n) for i in range(n + 1)]
    ra = np.array(ra)
    return kh, khoi, ra[:, 0].astype(int), ra[:, 1].astype(int), ra[:, 2:3]


class Dau:
    """Cái đầu của một người ở một khung, trong toạ độ sân đấu: người A ở gốc, người B cách CACH, quay ngược lại."""

    def __init__(self, ma, m, co=1.0, la_b=False):
        kh, khoi, a, b, s = dau_nguoi(ma)
        V = kh.dat(m[0], m[1]) * co
        if la_b:
            V = V * [-1, -1, 1] + [0, -xx.CACH, 0]
        self.khoi = [V[t] for t in khoi]
        self.P = V[a] * (1 - s) + V[b] * s
        self.a, self.b = self.P.min(0), self.P.max(0)


def ho_dau(A, B, can=0.05):
    """Khe hở giữa hai cái đầu, mét; âm là đang chìm vào nhau bấy nhiêu. Khe rộng hơn `can` thì chỉ biết là rộng hơn."""
    khe = float(np.maximum(A.a - B.b, B.a - A.b).max())
    if khe > can:
        return can
    sau, gan = 0.0, can
    for X, Y in ((A, B), (B, A)):
        P = X.P[((X.P > Y.a - can) & (X.P < Y.b + can)).all(1)]
        if len(P):
            P = P[np.unique(np.round(P / 0.012).astype(int), axis=0, return_index=True)[1]]
        for T in Y.khoi if len(P) else ():
            a, b = T.min((0, 1)), T.max((0, 1))
            p = P[((P > a - gan) & (P < b + gan)).all(1)]
            if not len(p):
                continue
            ben = p[((p > a) & (p < b)).all(1)]
            ben = ben[quan(ben, T) > 0.5] if len(ben) else ben
            for q in ben:
                sau = max(sau, float(((gan_nhat(q, T) - q) ** 2).sum(1).min()) ** 0.5)
            if sau == 0:
                giua = T.mean(1)
                d = ((p[:, None] - giua[None]) ** 2).sum(2).min(1)
                for q in p[np.argsort(d)[:8]]:
                    gan = min(gan, float(((gan_nhat(q, T) - q) ** 2).sum(1).min()) ** 0.5)
    return -sau if sau > 0 else gan


KHUNG_GHI = tuple(range(43, 67))   # áp vào, ghì, bật ra
KHUNG_DAU = tuple(sorted({*range(0, 111, 3), *KHUNG_GHI, *range(67, 90, 2)}))
HO = 0.010                         # mét: hai cái đầu, kể cả vành nón và nồi, luôn cách nhau ít nhất chừng này


def mau_dau(a):
    """(giới, phái) -> {(giới, phái, clip): {khung: (L, lệch, R, P)}}. Mỗi giới phải ở tiến trình riêng vì bản nữ thay bảng dáng."""
    import ne_do

    gioi, ma = a
    if gioi == "nu":
        ne_do.nap_nu()
    ra = {}
    for ten in ("dau_a", "dau_b"):
        M = ne_do.mau_web(gioi, ma, ten)[1]
        ra[(gioi, ma, ten)] = {f: M[f] for f in KHUNG_DAU}
    return ra


def hang_dau(a):
    """Một người A với mọi người B: {(A, B): [khe từng khung của KHUNG_DAU]}."""
    import nu

    A, ds, M = a
    goc = getattr(nu, "_nam", None) or nhan_vat.dung_nhan_vat
    nu._nam = goc
    nhan_vat.dung_nhan_vat = lambda x: nu.dung_nu(x[3:]) if x.startswith("nu/") else goc(x[4:])
    try:
        co = {"nam": 1.0, "nu": nu.CO_NU}
        X = {f: Dau("/".join(A), M[(*A, "dau_a")][f], co[A[0]]) for f in KHUNG_DAU}
        return {(A, B): [ho_dau(X[f], Dau("/".join(B), M[(*B, "dau_b")][f], co[B[0]], True)) for f in KHUNG_DAU] for B in ds}
    finally:
        nhan_vat.dung_nhan_vat = goc


def moi_cap(tien_trinh=4):
    """Đủ 10 x 10 cặp đấu kiếm. Trả về ({(A, B): [khe]}, mẫu clip)."""
    from concurrent.futures import ProcessPoolExecutor

    ma = tuple(nhan_vat.PHAI)
    M = {}
    for gioi in ("nam", "nu"):
        with ProcessPoolExecutor(tien_trinh) as ex:
            for x in ex.map(mau_dau, [(gioi, m) for m in ma]):
                M |= x
    N, R = [(g, m) for g in ("nam", "nu") for m in ma], {}
    with ProcessPoolExecutor(tien_trinh) as ex:
        for x in ex.map(hang_dau, [(A, N, {k: v for k, v in M.items() if k[2] == "dau_b" or k[:2] == A}) for A in N]):
            R |= x
    return R, M
