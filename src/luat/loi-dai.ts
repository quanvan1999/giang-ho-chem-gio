/** Luật chế độ Lôi Đài Tỷ Võ: mọi người chọn chiêu kín rồi ra đòn cùng lúc. */
import { DAI_CHON_MS, DAI_LUAT_MS, daiDienMs } from './nhip.ts';
import type { LuatTro } from './tro.ts';
import { LoiLuat } from './van.ts';

export const SINH_DAU = 4;
export const KHI_DAU = 1;
export const KHI_TOI_DA = 3;
export const GIA = { danh: 1, tuyet: 3 } as const;
/** Quá chừng này hiệp thì ai còn nhiều máu nhất thắng. */
export const HIEP_TOI_DA = 12;

export type Chieu = { k: 'van' } | { k: 'do' } | { k: 'danh' | 'tuyet'; nguoi: string };
/** `cham`: hai người đánh trúng nhau, hai đòn triệt tiêu. */
export interface Don {
  tu: string;
  den: string;
  k: 'danh' | 'tuyet';
  kq: 'trung' | 'do' | 'cham';
  mat: number;
}
export interface VoSi {
  id: string;
  sinh: number;
  khi: number;
  con: boolean;
  /** Hiệp trước vừa đỡ nên hiệp này không đỡ được. */
  vuaDo: boolean;
  /** Số máu đã lấy của người khác. */
  gay: number;
}
export type PhaDai =
  | { k: 'chon' }
  | { k: 'dien'; chon: Record<string, Chieu>; don: Don[]; loai: string[]; truoc: Record<string, { sinh: number; khi: number }> }
  | { k: 'het'; thang: string[] };
export interface TranDai {
  nguoi: VoSi[];
  hiep: number;
  pha: PhaDai;
  chon: Record<string, Chieu>;
}
export type HanhDongDai = Chieu;
export interface DaiNhin {
  tro: 'dai';
  nguoi: VoSi[];
  hiep: number;
  pha: PhaDai;
  daChon: string[];
  toiChon: Chieu | null;
}

const song = (n: VoSi) => n.con && n.sinh > 0;
const conDau = (t: { nguoi: VoSi[] }) => t.nguoi.filter(song);

function hiepMoi(t: TranDai): void {
  const con = conDau(t);
  if (con.length < 2 || t.hiep === HIEP_TOI_DA) {
    // Cùng gục trong hiệp cuối thì cùng thắng.
    const xet = con.length > 0 ? con : t.nguoi.filter((n) => n.con && t.pha.k === 'dien' && t.pha.loai.includes(n.id));
    const cao = Math.max(...xet.map((n) => n.sinh));
    t.pha = { k: 'het', thang: xet.filter((n) => n.sinh === cao).map((n) => n.id) };
    return;
  }
  t.hiep++;
  t.chon = {};
  t.pha = { k: 'chon' };
}

function raDon(t: TranDai): void {
  const con = conDau(t);
  const chon: Record<string, Chieu> = Object.fromEntries(con.map((n) => [n.id, t.chon[n.id] ?? { k: n.vuaDo ? 'van' : 'do' }]));
  const truoc = Object.fromEntries(con.map((n) => [n.id, { sinh: n.sinh, khi: n.khi }]));
  const tim = (id: string) => t.nguoi.find((n) => n.id === id)!;
  const don: Don[] = [];
  for (const n of con) {
    const c = chon[n.id]!;
    if (c.k === 'van') n.khi = Math.min(KHI_TOI_DA, n.khi + 1);
    n.vuaDo = c.k === 'do';
    if (c.k !== 'danh' && c.k !== 'tuyet') continue;
    n.khi -= GIA[c.k];
    const kia = chon[c.nguoi]!;
    if (c.k === 'danh' && kia.k === 'danh' && kia.nguoi === n.id) {
      if (!don.some((d) => d.tu === c.nguoi && d.kq === 'cham')) don.push({ tu: n.id, den: c.nguoi, k: 'danh', kq: 'cham', mat: 0 });
      continue;
    }
    const do_ = kia.k === 'do';
    don.push({ tu: n.id, den: c.nguoi, k: c.k, kq: do_ ? 'do' : 'trung', mat: c.k === 'danh' ? (do_ ? 0 : 1) : do_ ? 1 : 2 });
  }
  const THU_TU = { cham: 0, do: 1, trung: 2 };
  don.sort((a, b) => Number(a.k === 'tuyet') - Number(b.k === 'tuyet') || THU_TU[a.kq] - THU_TU[b.kq]);
  for (const d of don) {
    const [tu, den] = [tim(d.tu), tim(d.den)];
    d.mat = Math.min(d.mat, den.sinh);
    den.sinh -= d.mat;
    tu.gay += d.mat;
    if (d.kq === 'do' && d.k === 'danh') den.khi = Math.min(KHI_TOI_DA, den.khi + 1); // đọc trúng đòn thì được khí
  }
  t.pha = { k: 'dien', chon, don, loai: con.filter((n) => n.sinh === 0).map((n) => n.id), truoc };
}

export const LOI_DAI: LuatTro<TranDai, DaiNhin, HanhDongDai> = {
  luatMs: DAI_LUAT_MS,
  tao: (ids) => ({ nguoi: ids.map((id) => ({ id, sinh: SINH_DAU, khi: KHI_DAU, con: true, vuaDo: false, gay: 0 })), hiep: 1, pha: { k: 'chon' }, chon: {} }),
  lam(t, id, hd) {
    const n = t.nguoi.find((x) => x.id === id);
    if (!n || !song(n)) throw new LoiLuat('Bạn không còn trên lôi đài.');
    if (t.pha.k !== 'chon') throw new LoiLuat('Đợi ra đòn xong đã.');
    if (t.chon[id]) throw new LoiLuat('Chọn rồi, không đổi được nữa.');
    switch (hd.k) {
      case 'van':
        t.chon[id] = { k: 'van' };
        return;
      case 'do':
        if (n.vuaDo) throw new LoiLuat('Vừa đỡ xong, chưa đỡ tiếp được.');
        t.chon[id] = { k: 'do' };
        return;
      case 'danh':
      case 'tuyet':
        if (n.khi < GIA[hd.k]) throw new LoiLuat('Không đủ khí.');
        if (hd.nguoi === id || !conDau(t).some((x) => x.id === hd.nguoi)) throw new LoiLuat('Không đánh được người này.');
        t.chon[id] = { k: hd.k, nguoi: hd.nguoi };
        return;
      default:
        throw new LoiLuat('Không có chiêu đó.');
    }
  },
  chonDu(t, coMat) {
    const can = conDau(t).filter((n) => coMat(n.id));
    return t.pha.k === 'chon' && can.length > 0 && can.every((n) => t.chon[n.id]);
  },
  hetGio(t) {
    if (t.pha.k === 'chon') raDon(t);
    else if (t.pha.k === 'dien') hiepMoi(t);
  },
  roi(t, id) {
    const n = t.nguoi.find((x) => x.id === id);
    if (!n?.con || t.pha.k === 'het') return;
    const dangDau = song(n);
    n.con = false;
    if (!dangDau || t.pha.k !== 'chon') return;
    delete t.chon[id];
    // Ai đang nhắm người vừa bỏ về thì được chọn lại.
    for (const [ai, c] of Object.entries(t.chon)) if ('nguoi' in c && c.nguoi === id) delete t.chon[ai];
    if (conDau(t).length < 2) hiepMoi(t);
  },
  nhin: (t, toi) => ({ tro: 'dai', nguoi: t.nguoi, hiep: t.hiep, pha: t.pha, daChon: Object.keys(t.chon), toiChon: t.chon[toi] ?? null }),
  bot(t, toi, rng) {
    const n = t.nguoi.find((x) => x.id === toi);
    if (!n || !song(n) || t.pha.k !== 'chon' || t.daChon.includes(toi)) return null;
    const khac = conDau(t).filter((x) => x.id !== toi);
    // Hay nhắm người yếu máu hoặc sắp đủ khí tung tuyệt chiêu, nhưng không phải lúc nào cũng vậy.
    const dich = khac.map((x) => ({ id: x.id, diem: rng() * 2.5 - x.sinh * 0.5 + x.khi * 0.3 })).sort((a, b) => b.diem - a.diem)[0]!.id;
    if (n.khi >= GIA.tuyet && rng() < 0.65) return { k: 'tuyet', nguoi: dich };
    if (n.khi >= GIA.danh && rng() < 0.5) return { k: 'danh', nguoi: dich };
    if (!n.vuaDo && khac.some((x) => x.khi > 0) && rng() < 0.4) return { k: 'do' };
    return n.khi < KHI_TOI_DA ? { k: 'van' } : { k: 'tuyet', nguoi: dich };
  },
  nhip({ pha }) {
    if (pha.k === 'chon') return { ms: DAI_CHON_MS };
    return pha.k === 'dien' ? { ms: daiDienMs(pha.don.length, pha.loai.length > 0), dien: true } : null;
  },
};
