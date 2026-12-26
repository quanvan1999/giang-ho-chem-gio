"""Mô phỏng luật chơi thử của Giang Hồ Chém Gió bằng bot đơn giản.

Mục đích: tìm lỗ hổng luật (chồng rút cạn, ván kẹt), ước lượng độ dài ván và
xem bốn kiểu chết xuất hiện với tỉ lệ nào. Bot chơi gần như ngẫu nhiên, nên số
liệu KHÔNG nói được game có vui hay không.

Chạy: python3 tools/mo_phong.py [số ván]
"""
import random
import sys
from collections import Counter

NO, GO, DOM = "no", "go", "dom"
CHIEU = {"chuon": 5, "moi": 4, "liec": 5, "lat": 3, "tay": 5}


class Van:
    def __init__(self, n, rng, p_doi, p_boc):
        self.rng, self.p_doi, self.p_boc = rng, p_doi, p_boc
        kho = [c for c, k in CHIEU.items() for _ in range(k)] + [DOM] * 10
        assert len(kho) == 32
        rng.shuffle(kho)
        self.tay = [[kho.pop() for _ in range(4)] + [GO] for _ in range(n)]
        self.chong = kho + [GO] + [NO] * (n - 1)  # cuối danh sách = trang trên cùng
        rng.shuffle(self.chong)
        self.song = list(range(n))
        self.chet = []  # (người, kiểu chết)
        self.rut_lan = self.so_boc = self.so_chieu = self.so_luot = 0

    def ke(self, p):
        q = p
        while True:
            q = (q + 1) % len(self.tay)
            if q in self.song:
                return q

    def rut(self, p, kieu):
        """Rút một trang. Trả về True nếu p còn sống."""
        assert self.chong, "chồng rút cạn khi ván chưa xong"
        self.rut_lan += 1
        la = self.chong.pop()
        if la != NO:
            self.tay[p].append(la)
            return True
        if GO in self.tay[p]:
            self.tay[p].remove(GO)
            self.chong.insert(self.rng.randint(0, len(self.chong)), NO)
            return True
        self.song.remove(p)
        self.tay[p] = []
        self.chet.append((p, kieu))
        return False

    def luot(self, p, bi_ep):
        """Đi một lượt. Trả về số lượt người kế phải đi, hoặc None nếu p còn nợ lượt."""
        self.so_luot += 1
        for _ in range(self.rng.choice([0, 1, 1, 2])):
            la_co = [c for c in self.tay[p] if c != GO]
            if not la_co:
                break
            that = [c for c in la_co if c in CHIEU]
            if that and self.rng.random() > self.p_doi:
                la = ho = self.rng.choice(that)
            else:
                la, ho = self.rng.choice(la_co), self.rng.choice(list(CHIEU))
            self.tay[p].remove(la)
            self.so_chieu += 1
            if self.rng.random() < self.p_boc:
                self.so_boc += 1
                q = self.rng.choice([x for x in self.song if x != p])
                if la != ho:
                    if not self.rut(p, "hoa_khi"):
                        return 1
                    continue
                self.rut(q, "dau_kiem")
                if len(self.song) == 1:
                    return 1
            if ho == "chuon":
                return None
            if ho == "moi":
                return 2
            if ho == "lat":
                self.rng.shuffle(self.chong)
            if ho == "tay":
                co = [x for x in self.song if x != p and self.tay[x]]
                if co:
                    q = self.rng.choice(co)
                    self.tay[p].append(self.tay[q].pop(self.rng.randrange(len(self.tay[q]))))
        return None if self.rut(p, "hoi_dong" if bi_ep else "tau_hoa") else 1

    def choi(self):
        p, no_luot, bi_ep = self.rng.choice(self.song), 1, False
        while len(self.song) > 1:
            assert self.so_luot < 2000, "ván bị kẹt"
            assert self.chong.count(NO) == len(self.song) - 1
            kq = self.luot(p, bi_ep)
            if len(self.song) == 1:
                break
            if kq is None:
                no_luot -= 1
                if no_luot > 0:
                    continue
                kq = 1
            p, no_luot, bi_ep = self.ke(p), kq, kq == 2
        return self


def main():
    so_van = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    print(f"{so_van} ván mỗi dòng\n")
    print("người  p_dối p_bóc | lượt  chiêu  bóc | tẩu hỏa  hỏa khí  đấu kiếm  hội đồng | ván đủ >=2 kiểu")
    for n in (3, 4, 5):
        for p_doi, p_boc in ((0.4, 0.15), (0.4, 0.3), (0.6, 0.3)):
            rng = random.Random(f"{n}-{p_doi}-{p_boc}")
            v = [Van(n, rng, p_doi, p_boc).choi() for _ in range(so_van)]
            k = Counter(x for van in v for _, x in van.chet)
            t = sum(k.values())
            tb = lambda f: sum(map(f, v)) / so_van
            da = sum(len({x for _, x in van.chet}) >= 2 for van in v) / so_van
            print(f"{n:>5}  {p_doi:>5} {p_boc:>5} | {tb(lambda a: a.so_luot):4.1f}  {tb(lambda a: a.so_chieu):5.1f} "
                  f"{tb(lambda a: a.so_boc):4.1f} | " + "  ".join(f"{k[x]/t:7.0%}" for x in
                  ("tau_hoa", "hoa_khi", "dau_kiem", "hoi_dong")) + f"  | {da:.0%}")


if __name__ == "__main__":
    main()
