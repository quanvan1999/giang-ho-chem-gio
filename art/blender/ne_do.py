"""Đồ cầm tay tự né người cầm. Đo clip bằng lưới thật (do_xuyen.py), chỗ nào chìm thì đẩy bàn tay và xoay cổ tay vừa đủ để ra
(đồ treo dưới dây, như cân Đồng Nát: không xoay cổ tay mà cho dây dạt ra, như cái đĩa tựa vào người), rồi vuốt cả đường bù cho mượt. Kết quả nướng vào `ne_do.json`; lúc xuất glb chỉ việc cộng vào.

<python của Blender> -B ne_do.py nam|nu [phái,phái] [clip,clip]     giải lại (chạy sau khi sửa dáng, thân hay đồ cầm)
    Mục nào còn đúng thì giữ. Xoá ne_do.json nếu muốn giải lại từ đầu.
"""
import functools
import json
import math
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import do_xuyen as dx  # đặt trước numpy: nó khoá số luồng
import numpy as np

import dong_tac as dt
import xo_xat as xx
from khoi import quay
from xuong import DAU, TAY1, TAY2, giai

TEP = Path(__file__).resolve().parent / "ne_do.json"
VUA = 0.012    # mét: giải tới khi đồ chìm không quá chừng này (phép kiểm cho 0,020)
XOAY = 3.2     # radian mỗi mét: xoay cổ tay rẻ hơn dời tay bao nhiêu
SAN = 0.01     # mét: đồ được quệt đất chừng này (còn cộng VUA, viền mực 8 mm và tỉ lệ 1,08 của nữ; phép kiểm glb cho 45 mm), hoặc như cho_dat nói (sàn đục, không thấy)

BANG = json.loads(TEP.read_text()) if TEP.exists() else {}  # {"nam/rua/dam": {"L": [[x, y, z, rx, ry, rz] mỗi khung], "R": ...}}


def mu(w):
    """Véc tơ quay (radian) -> ma trận."""
    a = float(np.linalg.norm(w))
    if a < 1e-9:
        return np.eye(3)
    x, y, z = np.asarray(w) / a
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


class Ne:
    """Một clip cộng thêm đường bù cho tay. Mọi thứ khác hỏi thẳng clip gốc."""

    def __init__(self, goc, n, lap, bu, treo=()):
        self.goc_, self.n_, self.lap_, self.bu, self.treo, self.nho = goc, n, lap, bu, treo, {}  # treo: tay cầm đồ có dây

    def __getattr__(self, a):
        return getattr(self.__dict__["goc_"], a)

    def o(self, t, b):
        return np.array([np.interp(t, range(self.n_ + 1), self.bu[b][:, i]) for i in range(6)])

    def day_lac(self, t):
        """{tay: ma trận xoay thêm quanh chỗ buộc dây, trong không gian nhân vật}; dong_tac.lay_mau cộng vào sau dư âm."""
        return {b: mu(self.o(t, b)[3:]) for b in self.treo if b in self.bu}

    def lay(self, t):
        if t not in self.nho:
            self.nho[t] = self.goc_.lay(t)
        p = dict(self.nho[t])
        for b in self.bu:
            o = self.o(t, b)
            p["tay" + b] = tuple(voi(np.array(p["tay" + b]) + o[:3], b))
            if b not in self.treo and np.abs(o[3:]).max() > 1e-6:
                p["vat" + b] = xx.goc_euler(mu(o[3:]) @ quay(*p["vat" + b]))
        return p


def voi(d, b):
    """Bàn tay không với xa hơn cánh tay."""
    vai = DAU["tay_tren_" + b]
    r = float(np.linalg.norm(d - vai))
    return d if r <= (TAY1 + TAY2) * 0.995 else vai + (d - vai) / r * (TAY1 + TAY2) * 0.995


def treo(ma):
    """Những tay cầm đồ treo dưới dây."""
    return tuple(b for b, x in dx.diem_do(ma).items() if x[0].startswith("lac"))


def boc(gioi, ma, ten, clip):
    """Cộng đường bù đã nướng vào clip, nếu có."""
    x = BANG.get(f"{gioi}/{ma}/{ten}")
    return (Ne(clip[0], clip[1], clip[2], {b: np.array(v) for b, v in x.items()}, treo(ma)), *clip[1:]) if x else clip


# ---------- mọi clip của một người, đúng như web chọn ----------

def rieng_nam(ma):
    """{tên: hàm trả về clip} của các clip nằm trong glb nam."""
    ra = {"ra_mat": dt.c_ra_mat, "ra_mat_2": dt.c_ra_mat_2, "ra_mat_3": dt.c_ra_mat_3, "ngoi_xuong": dt.c_ngoi_xuong, "dung_tho": dt.c_dung_tho, "ngoi_tho": dt.c_ngoi_tho,
          "trung_dan": dt.c_trung_dan, "khinh_cong": dt.c_khinh_cong, "dau_kiem_thua": lambda m: dt.c_dau_kiem(m, False), **{k: xx.CLIP[k] for k in xx.RIENG[ma]}}
    return them_ne("nam", ma, {k: (lambda h=h: h(ma)) for k, h in ra.items()})


def them_ne(gioi, ma, ds):
    """Bọc đường bù; clip chung nào có đường bù cho người này thì thành clip riêng."""
    for k in BANG:
        g, m, ten = k.split("/")
        if (g, m) == (gioi, ma) and ten not in ds:
            ds[ten] = lambda ten=ten: CHUNG[ten](ma)
    return {k: (lambda k=k, h=h: boc(gioi, ma, k, h())) for k, h in ds.items()}


CHUNG = {**dt.CLIP_CHUNG, **xx.CLIP}


def la_lap(ten):
    """Clip này có lặp vòng không."""
    return ten in CHUNG and CHUNG[ten]("chung")[2]


def nguoi(gioi, ma):
    """(các clip riêng, hàm lấy mẫu clip riêng (clip, tên)). Nữ phải chạy ở tiến trình đã import xuat_nu."""
    if gioi == "nam":
        return rieng_nam(ma), lambda c, ten: dt.lay_mau(c)
    import dong_tac_nu as dn
    import xuat_nu

    return xuat_nu.tat_ca(ma), lambda c, ten: dn.lay_mau(c, ma, ten)


def mau_web(gioi, ma, ten):
    """(có phải clip riêng, mẫu từng khung) mà web diễn cho người này."""
    ds, lay = nguoi(gioi, ma)
    return (True, lay(ds[ten](), ten)) if ten in ds else (False, dt.lay_mau(CHUNG[ten]("chung")))


# ---------- giải ----------

CANH = {b: {"tay_tren_" + b, "tay_duoi_" + b} for b in "LR"}
# khung mà bàn tay phải tới đúng chỗ (đập bài, đấm, phủi tay): ở đó chỉ xoay cổ tay, gần như không dời tay
MOC = {"ra_chieu": {"R": (10,)}, "dam": {"R": (3, 21), "L": (9,)}, "phui_tay": {"R": (10, 16), "L": (10, 16)}}


# Khung mà kiếm, súng phải ở đúng chỗ, không được bù gì: ghì kiếm, đâm luồn nách, ngắm bắn; và khung đầu nối từ clip trước.
KHOA = {"rut_kiem": {0}, "dau_a": {0, *range(50, 61), *range(67, 84)}, "dau_b": {0, *range(50, 61)}, "ban_tai_ban": set(range(13, 25))}
# Khung hai lưỡi chạm nhau: tay được dời, lưỡi được nghiêng, miễn là vẫn đi qua đúng điểm chạm.
QUA = {"dau_a": {t: np.array(c) for t, c in xx.GAP if t < 50}, "dau_b": {t: np.array(xx.CUA_B(c)) for t, c in xx.GAP if t < 50}}


def vuot(muc, trong, cung, n, lap, neo, cat=(), mep=()):
    """Đường mượt đi gần các mức cần tới: cực tiểu độ cong. muc (n+1, k), trong (n+1): nặng nhẹ từng khung; cung (n+1): độ cứng từng khung; neo {khung: giá trị};
    cat: khung mà đường được phép gãy (đúng lúc đổi đồ trong tay); mep: khung đầu, cuối nên về 0, kẻo nhu cầu ở giữa clip kéo thẳng ra tới mép và đồ vung một cái lúc nối clip."""
    m = n if lap else n + 1
    D = np.zeros((m, m))
    for i in range(m):
        if lap:
            D[i, [(i - 1) % m, i, (i + 1) % m]] += (1, -2, 1)
        elif 0 < i < m - 1 and not any(i - 1 < c <= i + 1 for c in cat):
            D[i, [i - 1, i, i + 1]] = (1, -2, 1)
    W = np.diag(trong[:m].copy())
    A = D.T @ (cung[:m, None] * D) + W + 0.004 * np.eye(m)
    A[list(mep), list(mep)] += 1e3
    b = W @ muc[:m]
    for f, v in neo.items():
        A[f, f] += 1e5
        b[f] += 1e5 * np.asarray(v)
    x = np.linalg.solve(A, b)
    return np.vstack([x, x[:1]]) if lap else x


def thay_tay(that, clip, cu):
    """Mẫu gần đúng sau khi đổi đường bù: lấy bản thật gần nhất (đã có dư âm lò xo), chỉ tính lại hai cánh tay và đồ cầm.
    `cu`: đường bù lúc lấy bản thật ấy."""
    d, n, lap = clip
    ra = []
    for f, (L, lech, R0, _) in enumerate(that):
        R, _, L1, _ = giai(d.lay(f % n if lap else f))
        L = dict(L)
        for b in "LR":
            for x in ("tay_tren_", "tay_duoi_", "ban_tay_", "vat_"):
                L[x + b] = L1[x + b]
            doi = R[f"vat_{b}"] @ R0[f"vat_{b}"].T
            if b in d.treo:
                L["lac_" + b] = R[f"vat_{b}"].T @ mu(d.bu[b][f, 3:]) @ mu(cu[b][f, 3:]).T @ R0["lac_" + b]
                continue
            L["lac_" + b] = R[f"vat_{b}"].T @ quay(0, 0, math.degrees(math.atan2(doi[1, 0], doi[0, 0]))) @ R0["lac_" + b]  # đồ treo vẫn rủ, chỉ quay theo quanh dây
        ra.append((L, lech, R, None))
    return ra


@functools.cache
def dich_thu(ten):
    """[(tâm đầu, hông, vai) từng khung] của người kia lúc đấu kiếm, trong hệ trục người này."""
    M = dt.lay_mau(xx.CLIP[ten]("chung"))
    q = lambda m, x, z: np.array([-1, -1, 1]) * (m[3][x] + m[2][x] @ np.array([0, 0, z])) - [0, xx.CACH, 0]
    return [(q(m, "dau", 0.23), q(m, "than", 0.0), q(m, "than", 0.30)) for m in M]


def vuong(ma, ten, M, san=None, khung=None):
    """Mọi chỗ phải né, dạng như do_xuyen.xuyen_do: người cầm, mặt đất, và người kia khi đấu kiếm."""
    ra = dx.xuyen_do(ma, ten, M, san=san, khung=khung, ca_nam=True)
    if ten in ("dau_a", "dau_b"):
        D = dich_thu("dau_b" if ten == "dau_a" else "dau_a")
        for f in range(len(M)) if khung is None else khung:
            if f in KHOA[ten] or f > (110 if ten == "dau_a" else 86):
                continue
            A, P = xx.ma_tran(M[f][0], M[f][1])
            h, tay = A["vat_R"][:, 2], P["vat_R"]
            s = np.linspace(0.06, 0.65, 40)[:, None]
            X = tay + s * h
            dau, hong, vai = D[f]
            t = np.clip((X - hong) @ (vai - hong) / ((vai - hong) @ (vai - hong)), 0, 1)[:, None]
            ne = [(np.broadcast_to(dau, X.shape), 0.262), (hong + t * (vai - hong), 0.222)]
            if ten == "dau_a" and f == dx.KIEM_HIEN[ten][1]:  # đúng khung tra kiếm: mon() đã tính là gậy, nhưng kiếm vừa mới khuất
                ne.append((np.broadcast_to(P["dau"] + A["dau"] @ [0, 0, 0.23], X.shape), 0.25))
            for tam, bk in ne:
                r = np.linalg.norm(X - tam, axis=1)
                i = int(r.argmin())
                if r[i] < bk:
                    ra.append((f, "R", float(bk - r[i]), (X[i] - tam[i]) / r[i] * (bk - r[i]), "đầu", X[i]))
    return ra


# Bắt đầu từ chỗ khác khi đi thẳng thì kẹt: (ra ngoài, ra trước, lên cao) mét, và dây văng ra ngoài, ra trước (radian).
THU = ((0, 0, 0, 0, 0), (0, 0, 0.10, 0, 0), (0.10, 0, 0, 0, 0), (0, 0.10, 0.05, 0, 0), (0.08, 0, 0.12, 0, 0), (0.05, 0, 0.05, 0.6, 0), (0, 0.05, 0.05, 0, 0.6), (-0.08, 0.10, 0.08, 0, 0))


NHAN = 1.34    # điểm xấu tới mức này thì nhận: chìm 1,6 cm, giật đúng GIAT, hay xoay VAN
DOI = 0.30     # mét: tay không dời xa dáng gốc quá chừng này
VAN = 2.4      # radian: cổ tay (hay dây treo) không bẻ đi quá chừng này


def mep_sach(ma, ten, goc, san, lap, neo=None):
    """{tay: khung đầu, khung cuối mà bản chưa bù đã sạch}: đường bù phải về gần 0 ở đó để nối được với clip trước, clip sau."""
    if lap:
        return {"L": [], "R": []}
    n = len(goc) - 1
    ban = {(x[0], x[1]) for x in vuong(ma, ten, goc, san, (0, n)) if x[2] > VUA}
    return {b: [f for f in (0, n) if dx.hien(ten, b, f) and (f, b) not in ban and f not in (neo or {}).get(b, {})] for b in "LR"}


def lech_mep(bu, sach):
    """Đường bù còn thừa ở các khung mép sạch, so với mức cho phép (1 là vừa đúng mức)."""
    return max((max(np.linalg.norm(np.array(x)[f, :3]) / dx.MEP, np.linalg.norm(np.array(x)[f, 3:]) / dx.MEP_XOAY) for b, x in bu.items() for f in sach[b]), default=0.0)


def diem_xau(sau, bu, ten, lap, sach=None):
    """Nhỏ thì tốt; 1 là không cần sửa nữa."""
    gx = [(dx.giat(x, ten, b, lap), max(np.linalg.norm(x[:, 3:], axis=1).max() / VAN, np.linalg.norm(x[:, :3], axis=1).max() / DOI)) for b, x in bu.items()]
    return max([sau / VUA] + [NHAN * max(g.max() / dx.GIAT, q.max() / dx.GIAT_XOAY, v) for (g, q), v in gx] + [NHAN * lech_mep(bu, sach) if sach else 0.0])


def nen(gioi, ma, ten):
    """(clip chưa cộng đường bù, số khung, có lặp không, hàm lấy mẫu)."""
    ds, lay = nguoi(gioi, ma)
    if ten in ds:
        d, n, lap = ds[ten]()
    else:
        d, n, lap = CHUNG[ten](ma)
        if gioi == "nu":
            import dong_tac_nu as dn
            lay = lambda c, ten: dn.lay_mau(c, ma, ten)
    if isinstance(d, Ne):
        d = d.goc_
    return d, n, lap, lambda c: lay(c, ten)


def cho_dat(ma, ten, M):
    """{tay: [đồ được ăn xuống đất bao nhiêu, từng khung]}, tính từ mẫu chưa bù. Clip vốn chìm nông (dưới 45 mm) thì không
    được hưởng gì thêm; chìm sâu hơn là dáng cố ý (đầu gậy của Rùa dưới sàn) nên để nguyên."""
    return {t: [max(SAN, x) if max(ds) > 0.045 else SAN for x in ds] for t, ds in dx.chim_dat(ma, ten, M).items()}


def giai_ne(gioi, ma, ten, neo=None):
    """Trả về ({tay: đường bù}, chìm sâu nhất còn lại)."""
    d, n, lap, lay = nen(gioi, ma, ten)
    tot = (9e9, None, 9.0)
    for thu in THU:
        x = mot_lan(ma, ten, lay, d, n, lap, neo or {}, thu)
        tot = min(tot, x, key=lambda q: q[0])
        if tot[0] <= NHAN:
            break
    return tot[1], tot[2]


def sau_nhat(ds, neo):
    """Chỗ chìm sâu nhất. Khung bị ghim để nối clip không tự sửa được nên cho thêm 4 mm, vẫn dưới NGUONG."""
    return max((x[2] - 0.004 * any(x[0] in v for v in neo.values()) for x in ds), default=0.0)


def mot_lan(ma, ten, lay, d, n, lap, neo, thu, vong=54):
    """Một lần giải từ một chỗ bắt đầu: (điểm xấu, đường bù, chìm sâu nhất)."""
    tay = sorted({b for f in range(n + 1) for b in dx.mon(ma, ten, f)})
    bu, can = {b: np.zeros((n + 1, 6)) for b in tay}, {b: np.zeros((n + 1, 6)) for b in tay}
    nang, cung = {b: np.zeros(n + 1) for b in tay}, {b: np.full((2, n + 1), 9.0) for b in tay}
    chup = lambda: {b: x.copy() for b, x in bu.items()}
    clip = Ne(d, n, lap, bu, treo(ma))

    def lam_muot():
        for b in tay:
            if not nang[b].any():
                continue
            khoa = dict.fromkeys(KHOA.get(ten, ()) if b == "R" else (), np.zeros(3))
            ng = {f: np.asarray(v) for f, v in neo.get(b, {}).items()}
            for lan in range(4):  # chỗ nào giật thì là phẳng thêm đúng chỗ ấy
                bu[b][:, :3] = vuot(can[b][:, :3], nang[b], cung[b][0], n, lap, {**khoa, **{f: v[:3] for f, v in ng.items()}}, mep=sach[b])
                bu[b][:, 3:] = vuot(can[b][:, 3:], nang[b], cung[b][1], n, lap, {**khoa, **({} if b in clip.treo else {f: v[3:] for f, v in ng.items()})}, dx.CAT.get(ten, ()) if b == "R" else (), sach[b])
                xong = True
                for k, (g, han) in enumerate(zip(dx.giat(bu[b], ten, b, lap), (dx.GIAT, dx.GIAT_XOAY))):
                    m = g > 0.85 * han
                    xong &= not m.any()
                    cung[b][k][m] = np.minimum(1e5, cung[b][k][m] * 2.0)
                if xong:
                    break

    tot, X, xem = (9e9, None, 9.0), {}, range(n + 1)
    M, bu_that = lay((clip, n, lap)), chup()
    that = M
    san = cho_dat(ma, ten, that)
    sach = mep_sach(ma, ten, that, san, lap, neo)
    if any(thu):
        for f, t, s, *_ in vuong(ma, ten, M, san):
            if s > VUA:
                h = 1 if t == "L" else -1
                can[t][f] = (h * thu[0], -thu[1], thu[2], *((thu[4], -h * thu[3], 0) if t in clip.treo else (0, 0, 0)))
                nang[t][f] = 1.0
        lam_muot()
        M, bu_that = lay((clip, n, lap)), chup()
        that = M
    phia = {b: {} for b in tay}  # {khung: [(chỗ trên món đồ, hướng đã chọn để ra)]}: vật mỏng như chòm râu thì ra phía nào cũng gần, đã chọn thì theo tới cùng
    qua = QUA.get(ten, {}) if "R" in bu else {}
    for f in qua:
        nang["R"][f] = 1e5
    la_that = True
    for v in range(vong + 1):
        if v and v % 9 == 0 or v == vong:
            M, bu_that = lay((clip, n, lap)), chup()
            that = M
            la_that, xem = True, range(n + 1)
        for lan in range(2):
            for f in xem:
                X[f] = []
            for x in vuong(ma, ten, M, san, xem):
                X[x[0]].append(x)
            xau = sau_nhat((x for ds_ in X.values() for x in ds_), neo)
            if la_that or xau > VUA:
                break
            M, bu_that = lay((clip, n, lap)), chup()  # bản gần đúng đã sạch: đo lại cho đủ trên bản thật rồi mới tin
            that = M
            la_that, xem = True, range(n + 1)
        if la_that:
            tot = min(tot, (diem_xau(xau, bu, ten, lap, sach), chup(), xau), key=lambda q: q[0])
            if tot[0] <= 1.0 or v >= 18 and tot[0] <= NHAN:
                break
        cu = chup()
        hong = {b: set() for b in tay}
        for f, ds_ in X.items():
            for b in tay:
                diem_qua = qua.get(f) if b == "R" else None
                ds_b = [x for x in ds_ if x[1] == b and x[2] > VUA * 0.4]
                if diem_qua is None and (not ds_b or max(x[2] for x in ds_b) < VUA * 0.7):
                    continue
                hong[b].add(f)
                A, P = xx.ma_tran(M[f][0], M[f][1])
                goc_x = P[("lac_" if b in clip.treo else "vat_") + b]
                J, dich = [], []
                for _, _, s, ra, x, diem in ds_b:  # mọi chỗ chìm cùng lúc, kẻo né đầu thì lại đâm vào đùi
                    r, h = diem - goc_x, ra / max(float(np.linalg.norm(ra)), 1e-9)
                    cho = A["vat_" + b].T @ r
                    cu_h = min((q for g in (f, f - 1, f + 1) for q in phia[b].get(g, ())), key=lambda q: np.linalg.norm(q[0] - cho), default=None)
                    if cu_h is None or np.linalg.norm(cu_h[0] - cho) > 0.08:
                        phia[b].setdefault(f, []).append((cho, h))
                    elif s < 0.05 and h @ cu_h[1] < -0.3:
                        h, s = cu_h[1], s + 0.02
                    J.append(np.r_[h * (x not in CANH[b]), np.cross(r, h)])  # chìm vào chính cánh tay cầm nó: dời tay thì cánh tay đi theo, chỉ xoay mới ăn
                    dich.append(max(0.0, s - 0.5 * VUA) * 1.05)
                sai = [0.02] * len(J)
                if diem_qua is not None:
                    h = A["vat_R"][:, 2]
                    lech = diem_qua - goc_x - h * ((diem_qua - goc_x) @ h)  # điểm chạm cách trục lưỡi bấy nhiêu
                    for u in (np.cross(h, [1, 0, 0]), np.cross(h, [0, 0.6, 0.8])):
                        J.append(np.r_[u, np.cross(h * ((diem_qua - goc_x) @ h), u)])
                        dich.append(float(u @ lech))
                        sai.append(1e-5)
                J = np.array(J)
                c = 0.05 if f in MOC.get(ten, {}).get(b, ()) else 1.0  # dời tay đắt ở mốc chạm
                C = np.diag(np.r_[np.full(3, c * (0.3 if b in clip.treo else 1.0)), np.full(3, XOAY**2)])
                buoc = C @ J.T @ np.linalg.solve(J @ C @ J.T + np.diag(sai), np.array(dich))
                buoc *= min(1.0, 0.45 / max(1e-9, float(np.linalg.norm(buoc[3:]))), 0.08 / max(1e-9, float(np.linalg.norm(buoc[:3]))))
                Rt = A["than"] / np.linalg.norm(A["than"], axis=0)
                can[b][f] = bu[b][f] + np.r_[Rt.T @ buoc[:3], buoc[3:]]
                nang[b][f] = 1e5 if diem_qua is not None else min(1e3, max(nang[b][f], 1.0) * 1.8)
                if lap and f in (0, n):
                    for g in (0, n):
                        can[b][g], nang[b][g] = can[b][f], nang[b][f]
                        hong[b].add(g)
        for b in tay:
            xong = [f for f in range(n + 1) if nang[b][f] > 0 and f not in hong[b]]
            can[b][xong] = bu[b][xong]
            nang[b][xong] = np.maximum(0.3, nang[b][xong] * 0.8)  # đã ra ngoài thì buông dần cho đường tự giãn
        lam_muot()
        doi = np.max([np.abs(bu[b] - cu[b]).max(1) for b in tay], axis=0)
        doi = np.max([np.roll(doi, k) for k in range(3)], axis=0)  # đồ treo còn đung đưa thêm vài khung
        xem = [f for f in range(n + 1) if la_that or doi[f] > 0.0015 or f in set().union(*hong.values())]
        M, la_that = thay_tay(that, (clip, n, lap), bu_that), False
    return tot


def viec(a):
    gioi, ma, ten, neo = a
    if gioi == "nu":
        nap_nu()
    khoa = f"{gioi}/{ma}/{ten}"
    d, n, lap, lay = nen(gioi, ma, ten)
    goc = lay((d, n, lap))
    san = cho_dat(ma, ten, goc)
    do = lambda M: sau_nhat(vuong(ma, ten, M, san), neo)
    if khoa in BANG:  # đã giải rồi và còn đúng thì giữ
        s, x = do(mau_web(gioi, ma, ten)[1]), BANG[khoa]
        if diem_xau(s, {b: np.array(v) for b, v in x.items()}, ten, lap, mep_sach(ma, ten, goc, san, lap, neo)) <= NHAN * 1.02 and all(np.abs(np.array(x[b][f]) - v)[: 3 if b in treo(ma) else 6].max() < 0.02 for b, ds in neo.items() if b in x for f, v in ds.items()):  # dây treo đang đung đưa khác nhau nên chỉ nối chỗ tay cầm
            return a, None, s, x
        BANG.pop(khoa)
    truoc = do(mau_web(gioi, ma, ten)[1])  # chưa có đường bù thì web diễn bản này
    if truoc <= 0.017 and not any(np.any(v) for ds in neo.values() for v in ds.values()):
        return a, truoc, truoc, None
    bu, sau = giai_ne(gioi, ma, ten, neo)
    x = {b: np.round(x, 4).tolist() for b, x in bu.items() if np.abs(x).max() > 1e-4}
    x = x or {b: np.zeros_like(v).tolist() for b, v in bu.items()}  # dáng riêng của phái là đủ sạch: vẫn ghi để clip ấy thành bản riêng
    ghi(khoa, x)
    return a, truoc, sau, x


def ghi(khoa, x):
    """Thay một mục trong bảng ngay khi giải xong; nhiều tiến trình cùng ghi được."""
    import fcntl

    with open(TEP.with_suffix(".khoa"), "w") as k:
        fcntl.flock(k, fcntl.LOCK_EX)
        cu = json.loads(TEP.read_text()) if TEP.exists() else {}
        cu.pop(khoa, None)
        if x:
            cu[khoa] = x
        tam = TEP.with_suffix(".tam")
        tam.write_text("{\n" + ",\n".join(f'"{q}": {json.dumps(cu[q], separators=(",", ":"))}' for q in sorted(cu)) + "\n}\n")
        os.replace(tam, TEP)


def nap_nu():
    if "bpy" not in sys.modules:  # chỉ cần bảng clip, không cần Blender
        sys.modules["bpy"] = type(sys)("bpy")
    import xuat_nu  # noqa: F401  (nạp dáng nữ và thân nữ)


def noi(gioi, ma, ten, sau):
    """{tay: {khung cuối của `ten`: đường bù ở khung đầu của clip `sau`}}; clip sau không bù thì ghim về 0."""
    x = BANG.get(f"{gioi}/{ma}/{sau}", {})
    return {b: {CHUNG[ten]("chung")[1]: x[b][0] if b in x else [0.0] * 6} for b in "LR"}


GHEP = {"bat_chay": "chay", "rut_kiem": "dau_b"}  # khung cuối nối thẳng vào khung đầu clip kia


def main(gioi, chon_ma, chon_clip):
    from concurrent.futures import ProcessPoolExecutor, as_completed

    if set(chon_ma) - set(xx.RIENG) or set(chon_clip) - set(dx.WEB):
        print("STAGE_FAILED ne_do: không có phái hay clip", set(chon_ma) - set(xx.RIENG), set(chon_clip) - set(dx.WEB))
        return False
    MA = [m for m in xx.RIENG if not chon_ma or m in chon_ma]
    TEN = [t for t in dx.WEB if (not chon_clip or t in chon_clip) and t != ("khinh_cong" if gioi == "nu" else "khinh_cong_nu")]
    con = 0.0
    for dot in ([t for t in TEN if t not in GHEP], [t for t in TEN if t in GHEP]):
        ds = [(gioi, m, t, noi(gioi, m, t, GHEP[t]) if t in GHEP else {}) for m in MA for t in dot]
        with ProcessPoolExecutor(int(os.environ.get("MAY", "4"))) as ex:
            for v in as_completed([ex.submit(viec, a) for a in ds]):
                (g, m, t, _), a, s, x = v.result()
                BANG.pop(f"{g}/{m}/{t}", None)
                if x:
                    BANG[f"{g}/{m}/{t}"] = x
                    xoay = max(math.degrees(max(np.linalg.norm(np.array(q)[:, 3:], axis=1))) for q in x.values())
                    doi = max(max(np.linalg.norm(np.array(q)[:, :3], axis=1)) for q in x.values())
                    muot = diem_xau(0, {b: np.array(v) for b, v in x.items()}, t, la_lap(t)) / NHAN
                    print(f"NE {g} {m:9s} {t:15s} {'giữ' if a is None else f'{a * 100:.1f}':>5s} -> {s * 100:4.1f} cm | tay dời {doi * 100:.0f} cm, {'dây dạt' if treo(m) else 'cổ tay xoay'} {xoay:.0f} độ, giật {muot:.2f}{'   CÒN LẸM' if s > dx.NGUONG else ''}{'   GIẬT hay VẶN' if muot > 1.03 else ''}", flush=True)
                    con = max(con, 0.0 if muot <= 1.03 else 9.0)
                con = max(con, s)
    TEP.with_suffix(".khoa").unlink(missing_ok=True)
    print("STAGE_DONE ne_do" if con <= dx.NGUONG else "STAGE_FAILED ne_do: còn chỗ lẹm hoặc giật, xem các dòng trên")
    return con <= dx.NGUONG


if __name__ == "__main__":
    import ne_do  # tiến trình con phải thấy đúng một bản của mô đun này: xuat_nu cũng import nó

    a = sys.argv[1:] + ["", ""]
    sys.exit(0 if ne_do.main(a[0], a[1].split(",") if a[1] else [], a[2].split(",") if a[2] else []) else 1)
