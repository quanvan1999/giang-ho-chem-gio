/** Luật chế độ Lắc Chén Nói Dóc: xúc xắc giấu dưới chén, hô cao dần, ai nghi thì bóc phốt. */
import type { KieuChet } from './kieu.ts';
import { CHET_MS, CHEN_HO_MS, CHEN_LAC_MS, CHEN_LUAT_MS, CHEN_MO_MS } from './nhip.ts';
import type { LuatTro } from './tro.ts';
import { LoiLuat, type NgauNhien } from './van.ts';

/** Mỗi người bắt đầu với chừng này viên. */
export const SO_XUC = 3;

/** "Cả bàn có ít nhất `so` con mặt `mat`." */
export interface LoiHo {
  ai: string;
  so: number;
  mat: number;
}
interface TayXuc {
  id: string;
  xuc: number[];
  con: boolean;
  /** Bị loại thứ mấy, từ 1; 0 là còn chơi. */
  thuTuLoai: number;
}
export type PhaChen =
  | { k: 'lac' }
  | { k: 'ho'; ho: LoiHo | null }
  /** `tay`: xúc xắc của cả bàn lúc lật chén. */
  | { k: 'mo'; ho: LoiHo; boc: string; dem: number; that: boolean; thua: string; tay: Record<string, number[]> }
  | { k: 'loai'; nguoi: string; kieu: KieuChet; hungThu: string[]; cau: number }
  | { k: 'het'; thang: string[] };
export interface TranChen {
  nguoi: TayXuc[];
  vong: number;
  luot: string;
  pha: PhaChen;
}
export type HanhDongChen = { k: 'ho'; so: number; mat: number } | { k: 'boc' };
export interface ChenNhin {
  tro: 'chen';
  nguoi: { id: string; so: number; con: boolean; thuTuLoai: number }[];
  vong: number;
  luot: string;
  pha: PhaChen;
  /** Xúc xắc dưới chén của mình. */
  xucToi: number[];
}

/** Hô sau phải cao hơn: nhiều con hơn, hoặc cùng số con mà mặt lớn hơn. */
export const hoDuoc = (cu: LoiHo | null, so: number, mat: number, tong: number) =>
  Number.isInteger(so) && Number.isInteger(mat) && so >= 1 && so <= tong && mat >= 1 && mat <= 6 && (!cu || so > cu.so || (so === cu.so && mat > cu.mat));
/** Lời hô nhỏ nhất còn hô được; null là chỉ còn nước bóc phốt. */
export function hoKe(cu: LoiHo | null, tong: number): { so: number; mat: number } | null {
  if (!cu) return { so: 1, mat: 1 };
  if (cu.mat < 6) return { so: cu.so, mat: cu.mat + 1 };
  return cu.so < tong ? { so: cu.so + 1, mat: 1 } : null;
}

const song = (n: TayXuc) => n.con && n.xuc.length > 0;
const conChoi = (t: TranChen) => t.nguoi.filter(song);
const tongXuc = (t: TranChen) => conChoi(t).reduce((s, n) => s + n.xuc.length, 0);

/** Người còn chơi, tính từ `id` trở đi. `ke`: bỏ qua chính người đó. */
function tuNguoi(t: TranChen, id: string, ke: boolean): string {
  const i = t.nguoi.findIndex((n) => n.id === id);
  for (let j = ke ? 1 : 0; j <= t.nguoi.length; j++) {
    const n = t.nguoi[(i + j) % t.nguoi.length]!;
    if (song(n)) return n.id;
  }
  return id;
}

function vongMoi(t: TranChen, dau: string, rng: NgauNhien): void {
  const con = conChoi(t);
  if (con.length < 2) {
    t.pha = { k: 'het', thang: con.map((n) => n.id) };
    return;
  }
  for (const n of con) n.xuc = n.xuc.map(() => 1 + Math.floor(rng() * 6));
  t.vong++;
  t.luot = tuNguoi(t, dau, false);
  t.pha = { k: 'lac' };
}

function loai(t: TranChen, n: TayXuc): void {
  n.thuTuLoai = 1 + Math.max(...t.nguoi.map((x) => x.thuTuLoai));
}

function ho(t: TranChen, id: string, so: number, mat: number): void {
  t.luot = tuNguoi(t, id, true);
  t.pha = { k: 'ho', ho: { ai: id, so, mat } };
}
function boc(t: TranChen, id: string, h: LoiHo): void {
  const tay = Object.fromEntries(conChoi(t).map((n) => [n.id, n.xuc]));
  const dem = Object.values(tay).flat().filter((x) => x === h.mat).length;
  const that = dem >= h.so;
  t.pha = { k: 'mo', ho: h, boc: id, dem, that, thua: that ? id : h.ai, tay };
}

/** Lật chén xong: người thua bỏ một viên, hết viên thì rời bàn. */
function phat(t: TranChen, p: Extract<PhaChen, { k: 'mo' }>, rng: NgauNhien): void {
  const n = t.nguoi.find((x) => x.id === p.thua)!;
  if (!song(n)) return vongMoi(t, n.id, rng); // vừa bỏ về trong lúc đang lật chén
  n.xuc = n.xuc.slice(1);
  if (n.xuc.length > 0) return vongMoi(t, n.id, rng);
  loai(t, n);
  const khac = conChoi(t).map((x) => x.id);
  const doi = p.that ? p.ho.ai : p.boc;
  const dongNguoi = khac.length > 1 && rng() < 0.3;
  const kieu: KieuChet = dongNguoi || !khac.includes(doi) ? 'hoi_dong' : p.that ? 'dau_kiem' : 'hoa_khi';
  t.pha = { k: 'loai', nguoi: n.id, kieu, hungThu: kieu === 'hoi_dong' ? khac : [doi], cau: Math.floor(rng() * 3) };
}

/** Xác suất có ít nhất `can` viên ra đúng một mặt trong `n` viên chưa biết. */
export function xacSuat(n: number, can: number): number {
  if (can <= 0) return 1;
  let p = 0;
  let to = 1; // tổ hợp chập i của n
  for (let i = 0; i <= n; i++) {
    if (i >= can) p += to * (1 / 6) ** i * (5 / 6) ** (n - i);
    to = (to * (n - i)) / (i + 1);
  }
  return p;
}

export const LAC_CHEN: LuatTro<TranChen, ChenNhin, HanhDongChen> = {
  luatMs: CHEN_LUAT_MS,
  tao(ids, rng) {
    const t: TranChen = { nguoi: ids.map((id) => ({ id, xuc: Array<number>(SO_XUC).fill(1), con: true, thuTuLoai: 0 })), vong: 0, luot: ids[0]!, pha: { k: 'lac' } };
    vongMoi(t, ids[Math.floor(rng() * ids.length)]!, rng);
    return t;
  },
  lam(t, id, hd) {
    if (t.pha.k !== 'ho') throw new LoiLuat('Đợi lắc xong đã.');
    if (t.luot !== id) throw new LoiLuat('Chưa tới lượt bạn.');
    if (hd.k === 'boc') {
      if (!t.pha.ho) throw new LoiLuat('Chưa ai hô gì để bóc.');
      return boc(t, id, t.pha.ho);
    }
    if (hd.k !== 'ho' || !hoDuoc(t.pha.ho, hd.so, hd.mat, tongXuc(t))) throw new LoiLuat('Phải hô cao hơn người trước.');
    ho(t, id, hd.so, hd.mat);
  },
  chonDu: () => false,
  hetGio(t, rng) {
    const { pha } = t;
    if (pha.k === 'lac') t.pha = { k: 'ho', ho: null };
    // Ngồi im thì coi như không tin người vừa hô; chưa ai hô thì hô đúng một viên đang có.
    else if (pha.k === 'ho') pha.ho ? boc(t, t.luot, pha.ho) : ho(t, t.luot, 1, t.nguoi.find((n) => n.id === t.luot)!.xuc[0]!);
    else if (pha.k === 'mo') phat(t, pha, rng);
    else if (pha.k === 'loai') vongMoi(t, pha.nguoi, rng);
  },
  roi(t, id, rng) {
    const n = t.nguoi.find((x) => x.id === id);
    if (!n?.con || t.pha.k === 'het') return;
    const dangChoi = song(n);
    n.con = false;
    if (!dangChoi) return;
    n.xuc = [];
    loai(t, n);
    // Mất xúc xắc của người này thì lời hô cũ hết nghĩa: lắc lại, không ai bị phạt.
    if (t.pha.k === 'lac' || t.pha.k === 'ho' || conChoi(t).length < 2) vongMoi(t, t.luot, rng);
  },
  nhin: (t, toi) => ({
    tro: 'chen',
    nguoi: t.nguoi.map(({ id, xuc, con, thuTuLoai }) => ({ id, so: xuc.length, con, thuTuLoai })),
    vong: t.vong, luot: t.luot, pha: t.pha,
    xucToi: t.nguoi.find((n) => n.id === toi)?.xuc ?? [],
  }),
  /** Người máy chỉ biết xúc xắc của nó, phần còn lại thì tính xác suất. */
  bot(t, toi, rng) {
    if (t.pha.k !== 'ho' || t.luot !== toi) return null;
    const cu = t.pha.ho;
    const tong = t.nguoi.reduce((s, n) => s + n.so, 0);
    const kha = (so: number, mat: number) => xacSuat(tong - t.xucToi.length, so - t.xucToi.filter((x) => x === mat).length);
    if (cu && kha(cu.so, cu.mat) < 0.2 + rng() * 0.2) return { k: 'boc' };
    const thap = cu?.so ?? 1;
    const ds = [thap, thap + 1].flatMap((so) => [1, 2, 3, 4, 5, 6].map((mat) => ({ so, mat }))).filter((x) => hoDuoc(cu, x.so, x.mat, tong));
    if (ds.length === 0) return { k: 'boc' };
    const cham = ds.map((x) => ({ ...x, diem: kha(x.so, x.mat) + rng() * 0.3 })).sort((a, b) => b.diem - a.diem)[0]!;
    return cu && cham.diem < 0.3 ? { k: 'boc' } : { k: 'ho', so: cham.so, mat: cham.mat };
  },
  nhip({ pha, luot }) {
    switch (pha.k) {
      case 'lac': return { ms: CHEN_LAC_MS };
      case 'ho': return { ms: CHEN_HO_MS, cho: luot };
      case 'mo': return { ms: CHEN_MO_MS, dien: true };
      case 'loai': return { ms: CHET_MS[pha.kieu], dien: true };
      case 'het': return null;
    }
  },
};
