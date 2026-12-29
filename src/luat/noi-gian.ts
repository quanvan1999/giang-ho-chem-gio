/** Luật chế độ Nội Gián Trà Quán: ai cũng nhận một từ bí mật, riêng một người nhận từ hơi khác mà không hay biết. */
import { docLoiTa } from './giao-thuc.ts';
import { BAU_MS, DOAN_MS, GIAN_LUAT_MS, KET_HIEP_MS, LO_MS, TA_MS } from './nhip.ts';
import type { LuatTro } from './tro.ts';
import { CAP_TU, TA_CHUNG } from './tu-bi-mat.ts';
import { LoiLuat, type NgauNhien } from './van.ts';

export const SO_HIEP = 3;
/** Mỗi hiệp mỗi người tả chừng này lần. */
export const SO_LAN_TA = 2;
export const DIEM_GIAN = { bauTrung: 2, thoat: 3, doanTrung: 2 } as const;

export interface TraKhach {
  id: string;
  diem: number;
  con: boolean;
  /** Số lần bầu trúng nội gián, và số lần làm nội gián mà thoát. */
  soi: number;
  thoat: number;
}
export type PhaGian =
  | { k: 'ta'; ai: string }
  | { k: 'bau' }
  /** Mở phiếu: ai bị nhiều phiếu nhất, và ai mới thật là nội gián. `bi` null khi phiếu ngang nhau. */
  | { k: 'lo'; phieu: Record<string, string>; bi: string | null; gian: string }
  | { k: 'doan'; gian: string; luaChon: string[] }
  | { k: 'ket'; gian: string; bi: string | null; doan: string | null; trung: boolean; chung: string; la: string; cong: Record<string, number> }
  | { k: 'het'; thang: string[] };
export interface TranGian {
  nguoi: TraKhach[];
  hiep: number;
  daDung: number[];
  cap: number;
  /** Từ của số đông là từ thứ mấy trong cặp. */
  ben: 0 | 1;
  gian: string;
  /** Thứ tự tả của hiệp này. */
  thuTu: string[];
  /** Lời tả theo thứ tự nói; `chu` rỗng là hết giờ không nói gì. */
  loi: { ai: string; chu: string }[];
  phieu: Record<string, string>;
  pha: PhaGian;
}
export type HanhDongGian = { k: 'ta'; chu: string } | { k: 'bau'; nguoi: string } | { k: 'doan'; tu: string };
export interface GianNhin {
  tro: 'gian';
  nguoi: TraKhach[];
  hiep: number;
  loi: { ai: string; chu: string }[];
  /** Từ của mình; null khi chỉ ngồi xem. Không ai được báo mình là nội gián. */
  tuToi: string | null;
  goiY: string[];
  daBau: string[];
  toiBau: string | null;
  /** Còn bao nhiêu lời tả nữa thì bầu. */
  conTa: number;
  pha: PhaGian;
}

const gonChu = (s: string) => s.normalize('NFC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
const boDau = (s: string) => s.normalize('NFD').replace(/\p{M}/gu, '').replace(/đ/g, 'd');
const tron = (s: string) => boDau(gonChu(s));
/** Lời tả có nói thẳng từ bí mật không: viết đúng dấu, viết không dấu, hay viết dính liền đều tính. "Phố" thì không phải "phở". */
export function lotTu(loi: string, tu: string): boolean {
  const [l, t] = [gonChu(loi).split(' '), gonChu(tu).split(' ')];
  const lien = (ds: string[]) => ds.join('');
  return l.some((_, i) => t.every((x, j) => l[i + j] === x || l[i + j] === boDau(x))) || l.some((x) => x === lien(t) || x === boDau(lien(t)));
}

const con = (t: TranGian) => t.nguoi.filter((n) => n.con);
const tuCua = (t: TranGian, id: string) => CAP_TU[t.cap]!.hai[id === t.gian ? 1 - t.ben : t.ben]!;
const boc = <T>(ds: readonly T[], rng: NgauNhien): T => ds[Math.floor(rng() * ds.length)]!;

function chiaTu(t: TranGian, rng: NgauNhien): void {
  const ds = con(t);
  let chua = CAP_TU.map((_, i) => i).filter((i) => !t.daDung.includes(i));
  if (chua.length === 0) [chua, t.daDung] = [CAP_TU.map((_, i) => i), []];
  t.cap = boc(chua, rng);
  t.daDung.push(t.cap);
  t.ben = rng() < 0.5 ? 0 : 1;
  // Bốc độc lập từng hiệp, nếu xoay vòng thì hiệp cuối ai cũng đoán ra.
  t.gian = boc(ds, rng).id;
  const dau = Math.floor(rng() * ds.length);
  t.thuTu = ds.map((_, i) => ds[(dau + i) % ds.length]!.id);
  t.loi = [];
  t.phieu = {};
  t.pha = { k: 'ta', ai: t.thuTu[0]! };
}
function hetTran(t: TranGian): void {
  const cao = Math.max(...con(t).map((n) => n.diem));
  t.pha = { k: 'het', thang: con(t).filter((n) => n.diem === cao).map((n) => n.id) };
}

/** Người tả kế tiếp: lần lượt từng vòng, đủ số lần thì sang bầu. */
function taKe(t: TranGian): void {
  const dem = (id: string) => t.loi.filter((l) => l.ai === id).length;
  const thieu = t.thuTu.filter((id) => dem(id) < SO_LAN_TA);
  if (thieu.length === 0) {
    t.pha = { k: 'bau' };
    return;
  }
  const it = Math.min(...thieu.map(dem));
  t.pha = { k: 'ta', ai: thieu.find((id) => dem(id) === it)! };
}

function moPhieu(t: TranGian): void {
  const so = new Map<string, number>();
  for (const id of Object.values(t.phieu)) so.set(id, (so.get(id) ?? 0) + 1);
  const cao = Math.max(0, ...so.values());
  const dau = [...so].filter(([, n]) => n === cao);
  t.pha = { k: 'lo', phieu: t.phieu, bi: dau.length === 1 ? dau[0]![0] : null, gian: t.gian };
}
function ketHiep(t: TranGian, bi: string | null, doan: string | null): void {
  const cong: Record<string, number> = {};
  const ghi = (id: string, diem: number) => {
    const n = t.nguoi.find((x) => x.id === id)!;
    if (!n.con) return;
    n.diem += diem;
    cong[id] = (cong[id] ?? 0) + diem;
  };
  const chung = CAP_TU[t.cap]!.hai[t.ben]!.tu;
  const trung = doan === chung;
  for (const [ai, id] of Object.entries(t.phieu)) {
    if (id !== t.gian) continue;
    ghi(ai, DIEM_GIAN.bauTrung);
    t.nguoi.find((n) => n.id === ai)!.soi++;
  }
  if (bi !== t.gian) {
    ghi(t.gian, DIEM_GIAN.thoat);
    t.nguoi.find((n) => n.id === t.gian)!.thoat++;
  } else if (trung) ghi(t.gian, DIEM_GIAN.doanTrung);
  t.pha = { k: 'ket', gian: t.gian, bi, doan, trung, chung, la: CAP_TU[t.cap]!.hai[1 - t.ben]!.tu, cong };
}

export const NOI_GIAN: LuatTro<TranGian, GianNhin, HanhDongGian> = {
  luatMs: GIAN_LUAT_MS,
  tao(ids, rng) {
    const t: TranGian = { nguoi: ids.map((id) => ({ id, diem: 0, con: true, soi: 0, thoat: 0 })), hiep: 1, daDung: [], cap: 0, ben: 0, gian: '', thuTu: [], loi: [], phieu: {}, pha: { k: 'bau' } };
    chiaTu(t, rng);
    return t;
  },
  lam(t, id, hd) {
    if (!t.nguoi.find((n) => n.id === id)?.con) throw new LoiLuat('Bạn không ngồi ở bàn này.');
    if (hd.k === 'ta') {
      if (t.pha.k !== 'ta' || t.pha.ai !== id) throw new LoiLuat('Chưa tới lượt bạn tả.');
      const chu = docLoiTa(hd.chu);
      if (!chu) throw new LoiLuat('Tả một câu đi.');
      if (lotTu(chu, tuCua(t, id).tu)) throw new LoiLuat('Không được nói thẳng từ của mình.');
      if (t.loi.some((l) => tron(l.chu) === tron(chu))) throw new LoiLuat('Câu này có người nói rồi.');
      t.loi.push({ ai: id, chu });
      return taKe(t);
    }
    if (hd.k === 'bau') {
      if (t.pha.k !== 'bau') throw new LoiLuat('Chưa tới lúc bầu.');
      if (t.phieu[id]) throw new LoiLuat('Bầu rồi, không đổi được nữa.');
      if (hd.nguoi === id || !con(t).some((n) => n.id === hd.nguoi)) throw new LoiLuat('Không bầu được người này.');
      t.phieu[id] = hd.nguoi;
      return;
    }
    if (hd.k === 'doan') {
      if (t.pha.k !== 'doan' || t.pha.gian !== id) throw new LoiLuat('Bạn không phải người đoán.');
      if (!t.pha.luaChon.includes(hd.tu)) throw new LoiLuat('Không có từ đó.');
      return ketHiep(t, t.gian, hd.tu);
    }
    throw new LoiLuat('Không làm vậy được.');
  },
  chonDu(t, coMat) {
    const can = con(t).filter((n) => coMat(n.id));
    return t.pha.k === 'bau' && can.length > 0 && can.every((n) => t.phieu[n.id]);
  },
  hetGio(t, rng) {
    const { pha } = t;
    if (pha.k === 'ta') {
      t.loi.push({ ai: pha.ai, chu: '' });
      taKe(t);
    } else if (pha.k === 'bau') moPhieu(t);
    else if (pha.k === 'lo') {
      if (pha.bi !== t.gian || !con(t).some((n) => n.id === t.gian)) return ketHiep(t, pha.bi, null);
      const { nhom, hai } = CAP_TU[t.cap]!;
      const nhieu = CAP_TU.filter((c) => c.nhom === nhom && c !== CAP_TU[t.cap]).flatMap((c) => c.hai.map((h) => h.tu));
      const luaChon = [hai[t.ben]!.tu];
      while (luaChon.length < 4) luaChon.push(...[boc(nhieu, rng)].filter((x) => !luaChon.includes(x)));
      t.pha = { k: 'doan', gian: t.gian, luaChon: luaChon.map((x) => ({ x, r: rng() })).sort((a, b) => a.r - b.r).map(({ x }) => x) };
    } else if (pha.k === 'doan') ketHiep(t, t.gian, null);
    else if (pha.k === 'ket') {
      if (t.hiep === SO_HIEP || con(t).length < 3) return hetTran(t);
      t.hiep++;
      chiaTu(t, rng);
    }
  },
  roi(t, id, rng) {
    const n = t.nguoi.find((x) => x.id === id);
    if (!n?.con || t.pha.k === 'het') return;
    n.con = false;
    if (con(t).length < 3) return hetTran(t); // hai người thì biết ngay ai là nội gián
    if (t.pha.k === 'lo' || t.pha.k === 'ket') return;
    if (id === t.gian) return chiaTu(t, rng); // nội gián bỏ về thì chia từ khác, hiệp này làm lại
    t.thuTu = t.thuTu.filter((x) => x !== id);
    delete t.phieu[id];
    for (const [ai, ve] of Object.entries(t.phieu)) if (ve === id) delete t.phieu[ai];
    if (t.pha.k === 'ta' && t.pha.ai === id) taKe(t);
  },
  nhin(t, toi) {
    const trong = t.nguoi.some((n) => n.id === toi && n.con);
    const tu = tuCua(t, toi);
    return {
      tro: 'gian', nguoi: t.nguoi, hiep: t.hiep, loi: t.loi,
      tuToi: trong ? tu.tu : null,
      goiY: trong ? [...tu.rieng, ...CAP_TU[t.cap]!.chung] : [],
      daBau: Object.keys(t.phieu), toiBau: t.phieu[toi] ?? null,
      conTa: t.thuTu.length * SO_LAN_TA - t.loi.filter((l) => t.thuTu.includes(l.ai)).length,
      pha: t.pha,
    };
  },
  bot(t, toi, rng) {
    const co = (c: string) => t.loi.some((l) => tron(l.chu) === tron(c));
    if (t.pha.k === 'ta' && t.pha.ai === toi) {
      const con_ = t.goiY.filter((c) => !co(c));
      const chu = boc(con_.length > 0 ? con_ : TA_CHUNG.filter((c) => !co(c)), rng);
      return chu ? { k: 'ta', chu } : null;
    }
    if (t.pha.k === 'bau' && t.tuToi !== null && !t.daBau.includes(toi)) {
      // Nghi người nói câu không hợp với từ của nó. Câu người thật tự nghĩ thì nó chỉ hơi ngờ ngợ.
      const cuaTuKhac = new Set(CAP_TU.flatMap((c) => [...c.chung, ...c.hai.flatMap((h) => h.rieng)]).map(tron));
      const nghi = (id: string) => t.loi.filter((l) => l.ai === id).reduce((s, l) => s + (t.goiY.some((g) => tron(g) === tron(l.chu)) ? 0 : !l.chu ? 0.6 : cuaTuKhac.has(tron(l.chu)) ? 1 : 0.35), rng() * 2.2);
      const ds = t.nguoi.filter((n) => n.con && n.id !== toi).map((n) => ({ id: n.id, d: nghi(n.id) })).sort((a, b) => b.d - a.d);
      return ds[0] ? { k: 'bau', nguoi: ds[0].id } : null;
    }
    if (t.pha.k === 'doan' && t.pha.gian === toi) return { k: 'doan', tu: boc(t.pha.luaChon, rng) };
    return null;
  },
  nhip({ pha }) {
    switch (pha.k) {
      case 'ta': return { ms: TA_MS, cho: pha.ai };
      case 'bau': return { ms: BAU_MS };
      case 'lo': return { ms: LO_MS, dien: true };
      case 'doan': return { ms: DOAN_MS, cho: pha.gian };
      case 'ket': return { ms: KET_HIEP_MS, dien: true };
      case 'het': return null;
    }
  },
};
