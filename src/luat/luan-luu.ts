/** Luật chế độ Luân Lưu Chém Gió: hô hướng sút, chọn kín, rồi sút. Không biết gì về giờ hay mạng. */
import { CHON_MS, HO_MS, LUAT_BONG_MS, SUT_MS } from './nhip.ts';
import type { LuatTro } from './tro.ts';
import { LoiLuat, type NgauNhien } from './van.ts';

/** Nhìn từ sau lưng người sút, cũng là góc nhìn của cả bàn. */
export const HUONG = ['trai', 'giua', 'phai'] as const;
export type Huong = (typeof HUONG)[number];
/** Mỗi người sút bấy nhiêu quả. */
export const SO_VONG = 3;
export const DIEM = { vao: 2, vaoThat: 3, bat: 2, doan: 1 } as const;

export interface CauThu {
  id: string;
  diem: number;
  /** Còn trên sân, chưa bỏ về. */
  con: boolean;
  vao: number;
  bat: number;
  doan: number;
}
export interface KetQua {
  ho: Huong;
  sut: Huong;
  bay: Huong;
  vao: boolean;
  /** Sút đúng hướng đã hô. */
  that: boolean;
  /** Khán giả đoán thật (true) hay xạo (false); ai không đoán thì không có tên. */
  doan: Record<string, boolean>;
  /** Điểm vừa được cộng. */
  cong: Record<string, number>;
}
export type PhaBong = { k: 'ho' } | { k: 'chon'; ho: Huong } | ({ k: 'dien' } & KetQua) | { k: 'het'; thang: string[] };

export interface TranBong {
  nguoi: CauThu[];
  /** Vòng sút, từ 0. */
  vong: number;
  /** Tăng mỗi khi có người bước lên sút, để web biết đã sang quả khác. */
  luot: number;
  sut: string;
  bat: string;
  pha: PhaBong;
  chon: { sut: Huong | null; bay: Huong | null; doan: Record<string, boolean> };
}

export type HanhDongBong = { k: 'ho'; huong: Huong } | { k: 'chon'; huong: Huong } | { k: 'doan'; that: boolean };

/** Những gì một người được biết: trong lúc chọn chỉ thấy ai đã chọn xong, không thấy chọn gì. */
export interface BongNhin {
  tro: 'bong';
  nguoi: CauThu[];
  vong: number;
  luot: number;
  sut: string;
  bat: string;
  pha: PhaBong;
  daChon: string[];
  toiChon: Huong | boolean | null;
}

export function taoTran(ids: string[]): TranBong {
  const t: TranBong = {
    nguoi: ids.map((id) => ({ id, diem: 0, con: true, vao: 0, bat: 0, doan: 0 })),
    vong: 0, luot: 0, sut: '', bat: '', pha: { k: 'ho' }, chon: { sut: null, bay: null, doan: {} },
  };
  vaoLuot(t, ids[0]!);
  return t;
}

/** Người bắt đổi theo vòng, nên sau đủ vòng thì ai cũng bắt nhiều như nhau. */
function vaoLuot(t: TranBong, sut: string): void {
  const con = t.nguoi.filter((n) => n.con);
  const i = con.findIndex((n) => n.id === sut);
  t.sut = sut;
  t.bat = con[(i + 1 + (t.vong % (con.length - 1))) % con.length]!.id;
  t.luot++;
  t.pha = { k: 'ho' };
  t.chon = { sut: null, bay: null, doan: {} };
}

function luotKe(t: TranBong): void {
  if (t.nguoi.filter((n) => n.con).length < 2) return ketThuc(t);
  let i = t.nguoi.findIndex((n) => n.id === t.sut);
  do {
    if (++i === t.nguoi.length) {
      i = 0;
      if (++t.vong === SO_VONG) return ketThuc(t);
    }
  } while (!t.nguoi[i]!.con);
  vaoLuot(t, t.nguoi[i]!.id);
}

function ketThuc(t: TranBong): void {
  t.vong = Math.min(t.vong, SO_VONG - 1);
  const con = t.nguoi.filter((n) => n.con);
  const cao = Math.max(...con.map((n) => n.diem));
  t.pha = { k: 'het', thang: con.filter((n) => n.diem === cao).map((n) => n.id) };
}

const daChon = (t: TranBong): string[] =>
  t.pha.k !== 'chon' ? [] : [...(t.chon.sut ? [t.sut] : []), ...(t.chon.bay ? [t.bat] : []), ...Object.keys(t.chon.doan)];

export function lamBong(t: TranBong, id: string, hd: HanhDongBong): void {
  const huong = () => {
    const h = HUONG.find((x) => x === (hd as { huong?: unknown }).huong);
    if (!h) throw new LoiLuat('Không có hướng đó.');
    return h;
  };
  if (!t.nguoi.find((n) => n.id === id)?.con) throw new LoiLuat('Bạn không ở trên sân.');
  if (hd.k === 'ho') {
    if (t.pha.k !== 'ho' || id !== t.sut) throw new LoiLuat('Chưa tới lượt bạn hô.');
    t.pha = { k: 'chon', ho: huong() };
    return;
  }
  if (t.pha.k !== 'chon') throw new LoiLuat('Chưa tới lúc chọn.');
  if (daChon(t).includes(id)) throw new LoiLuat('Chọn rồi, không đổi được nữa.');
  if (hd.k === 'chon' && id === t.sut) t.chon.sut = huong();
  else if (hd.k === 'chon' && id === t.bat) t.chon.bay = huong();
  else if (hd.k === 'doan' && id !== t.sut && id !== t.bat && typeof hd.that === 'boolean') t.chon.doan[id] = hd.that;
  else throw new LoiLuat('Lựa chọn này không phải của bạn.');
}

/** `coMat`: người rớt mạng không giữ chân cả sân. */
export function chonDu(t: TranBong, coMat: (id: string) => boolean): boolean {
  const da = daChon(t);
  const can = t.nguoi.filter((n) => n.con && coMat(n.id));
  return t.pha.k === 'chon' && can.length > 0 && can.every((n) => da.includes(n.id));
}

/** Cú sút diễn ra. Người sút chưa chọn thì sút đúng như đã hô; người bắt chưa chọn thì đứng giữa. */
export function sutBong(t: TranBong): void {
  if (t.pha.k !== 'chon') return;
  const { ho } = t.pha;
  const sut = t.chon.sut ?? ho;
  const bay = t.chon.bay ?? 'giua';
  const [vao, that] = [sut !== bay, sut === ho];
  const cong: Record<string, number> = {};
  const ghi = (id: string, diem: number, muc: 'vao' | 'bat' | 'doan') => {
    const n = t.nguoi.find((x) => x.id === id)!;
    n.diem += diem;
    n[muc]++;
    cong[id] = diem;
  };
  if (vao) ghi(t.sut, that ? DIEM.vaoThat : DIEM.vao, 'vao');
  else ghi(t.bat, DIEM.bat, 'bat');
  for (const [id, d] of Object.entries(t.chon.doan)) if (d === that) ghi(id, DIEM.doan, 'doan');
  t.pha = { k: 'dien', ho, sut, bay, vao, that, doan: t.chon.doan, cong };
}

/** Hết giờ của pha hiện tại. */
export function hetGioBong(t: TranBong, rng: NgauNhien): void {
  if (t.pha.k === 'ho') t.pha = { k: 'chon', ho: HUONG[Math.floor(rng() * 3)]! };
  else if (t.pha.k === 'chon') sutBong(t);
  else if (t.pha.k === 'dien') luotKe(t);
}

export function roiTran(t: TranBong, id: string): void {
  const n = t.nguoi.find((x) => x.id === id);
  if (!n?.con || t.pha.k === 'het') return;
  n.con = false;
  delete t.chon.doan[id];
  if (t.nguoi.filter((x) => x.con).length < 2) return ketThuc(t);
  if (t.pha.k === 'dien') return; // quả này đã sút rồi, cứ diễn nốt
  if (id === t.sut) luotKe(t);
  else if (id === t.bat) vaoLuot(t, t.sut); // có người bắt mới thì hô lại từ đầu
}

export function nhinTran(t: TranBong, toi: string): BongNhin {
  const { nguoi, vong, luot, sut, bat, pha, chon } = t;
  return { tro: 'bong', nguoi, vong, luot, sut, bat, pha, daChon: daChon(t), toiChon: toi === sut ? chon.sut : toi === bat ? chon.bay : (chon.doan[toi] ?? null) };
}

/** Người máy chỉ biết điều cả sân đều biết: hướng vừa hô. */
export function botBong(t: BongNhin, toi: string, rng: NgauNhien): HanhDongBong | null {
  const bua = () => HUONG[Math.floor(rng() * 3)]!;
  if (t.pha.k === 'ho') return toi === t.sut ? { k: 'ho', huong: bua() } : null;
  if (t.pha.k !== 'chon' || t.daChon.includes(toi) || !t.nguoi.some((n) => n.id === toi && n.con)) return null;
  if (toi === t.sut || toi === t.bat) return { k: 'chon', huong: rng() < 0.15 ? t.pha.ho : bua() };
  return { k: 'doan', that: rng() < 0.45 };
}

export const LUAN_LUU: LuatTro<TranBong, BongNhin, HanhDongBong> = {
  luatMs: LUAT_BONG_MS,
  tao: taoTran,
  lam: lamBong,
  chonDu,
  hetGio: hetGioBong,
  roi: roiTran,
  nhin: nhinTran,
  bot: botBong,
  nhip({ pha, sut }) {
    switch (pha.k) {
      case 'ho': return { ms: HO_MS, cho: sut };
      case 'chon': return { ms: CHON_MS };
      case 'dien': return { ms: SUT_MS, dien: true };
      case 'het': return null;
    }
  },
};
