import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { moTran, TRO } from '../src/luat/cac-tro.ts';
import { CHE_DO, docHoSo, O_BAN_TRA, type XuongWeb } from '../src/luat/giao-thuc.ts';
import { hoDuoc, hoKe, LAC_CHEN, SO_XUC, xacSuat, type HanhDongChen, type TranChen } from '../src/luat/lac-chen.ts';
import { HIEP_TOI_DA, KHI_TOI_DA, LOI_DAI, SINH_DAU, type Chieu, type TranDai } from '../src/luat/loi-dai.ts';
import { DIEM_GIAN, lotTu, NOI_GIAN, SO_LAN_TA, type TranGian } from '../src/luat/noi-gian.ts';
import { CAP_TU, TA_CHUNG } from '../src/luat/tu-bi-mat.ts';
import { LOI_TA_TOI_DA } from '../src/luat/giao-thuc.ts';
import { LoiLuat } from '../src/luat/van.ts';
import { Phong } from '../src/may-chu/phong.ts';

/** Ngẫu nhiên có hạt giống, để hỏng ván nào thì chạy lại đúng ván đó. */
const hat = (s: number) => () => {
  s = (s + 0x6d2b79f5) | 0;
  let t = Math.imul(s ^ (s >>> 15), 1 | s);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 2 ** 32;
};
const TEN = Object.keys(TRO) as (keyof typeof TRO)[];

it.each(TEN)('%s: 300 trận ngẫu nhiên, có người bỏ về và lệnh bậy, trận nào cũng tới hết', (ten) => {
  for (let h = 0; h < 300; h++) {
    const r = hat(h);
    const ids = ['a', 'b', 'c', 'd', 'e'].slice(0, 3 + (h % 3));
    const t = moTran(ten, ids, r);
    let buoc = 0;
    for (; t.nhip(); buoc++) {
      expect(buoc, `trận ${h} không dứt`).toBeLessThan(2000);
      expect(t.nhip()!.ms).toBeGreaterThan(0);
      const id = ids[Math.floor(r() * ids.length)]!;
      const x = r();
      if (x < 0.01) t.roi(id);
      else if (x < 0.1) {
        for (const hd of [{}, { k: 'ho', so: 99, mat: 1 }, { k: 'ho', so: 1.5, mat: 'x' }, { k: 'danh', nguoi: id }, { k: 'tuyet' }, { k: 'bau', nguoi: id }, { k: 'ta', chu: 3 }, { k: 'doan', tu: 'x' }, { k: 'chon', huong: 'len' }])
          expect(() => t.lam(id, hd)).toThrow(LoiLuat);
      } else if (t.nhip()!.dien || x > 0.95) t.hetGio();
      else {
        for (const i of ids) t.may(i);
        if (t.chonDu(() => true) || t.pha().k === 'lac') t.hetGio();
      }
    }
    const pha = t.nhin('a').pha as { k: string; thang: string[] };
    expect(pha.k).toBe('het');
    for (const id of pha.thang) expect(ids).toContain(id);
  }
});

// ---- Lắc chén ----

const chen = (tay: Record<string, number[]>, luot = 'a'): TranChen => ({ nguoi: Object.entries(tay).map(([id, xuc]) => ({ id, xuc, con: true, thuTuLoai: 0 })), vong: 1, luot, pha: { k: 'ho', ho: null } });
const r0 = () => 0.5;

it('lắc chén: lời hô phải cao hơn, và chỉ người tới lượt mới hô hay bóc', () => {
  const t = chen({ a: [2, 2, 5], b: [2, 3, 4], c: [6, 6, 1] });
  const lam = (id: string, hd: HanhDongChen) => LAC_CHEN.lam(t, id, hd, r0);
  expect(() => lam('b', { k: 'ho', so: 1, mat: 1 })).toThrow('lượt');
  expect(() => lam('a', { k: 'boc' })).toThrow('Chưa ai hô');
  lam('a', { k: 'ho', so: 2, mat: 3 });
  expect(t.luot).toBe('b');
  for (const [so, mat] of [[2, 3], [1, 6], [10, 1], [3, 7]] as const) expect(() => lam('b', { k: 'ho', so, mat })).toThrow('cao hơn');
  lam('b', { k: 'ho', so: 2, mat: 4 });
  expect(hoDuoc({ ai: '', so: 9, mat: 6 }, 9, 6, 9)).toBe(false);
  expect(hoKe({ ai: '', so: 9, mat: 6 }, 9)).toBe(null);
  expect(hoKe({ ai: '', so: 2, mat: 6 }, 9)).toEqual({ so: 3, mat: 1 });
});

it('lắc chén: hô thật thì người bóc mất một viên, hô xạo thì người hô mất, hết viên là bị loại', () => {
  const that = chen({ a: [2, 2, 5], b: [2, 3], c: [6] });
  LAC_CHEN.lam(that, 'a', { k: 'ho', so: 3, mat: 2 }, r0);
  LAC_CHEN.lam(that, 'b', { k: 'boc' }, r0);
  expect(that.pha).toMatchObject({ k: 'mo', dem: 3, that: true, thua: 'b' });
  LAC_CHEN.hetGio(that, r0);
  expect(that.nguoi.map((n) => n.xuc.length)).toEqual([3, 1, 1]);
  expect(that).toMatchObject({ luot: 'b', pha: { k: 'lac' } });

  const xao = chen({ a: [2, 2, 5], b: [2, 3], c: [6] }, 'c');
  LAC_CHEN.lam(xao, 'c', { k: 'ho', so: 2, mat: 6 }, r0);
  LAC_CHEN.lam(xao, 'a', { k: 'boc' }, r0);
  expect(xao.pha).toMatchObject({ that: false, thua: 'c' });
  LAC_CHEN.hetGio(xao, r0);
  expect(xao.pha).toMatchObject({ k: 'loai', nguoi: 'c', kieu: 'hoa_khi', hungThu: ['a'] });
  LAC_CHEN.hetGio(xao, r0);
  expect(xao).toMatchObject({ luot: 'a', pha: { k: 'lac' } });
});

it('lắc chén: không ai thấy xúc xắc của người khác cho tới lúc lật chén', () => {
  const t = LAC_CHEN.tao(['a', 'b', 'c'], hat(4));
  LAC_CHEN.hetGio(t, r0);
  const n = LAC_CHEN.nhin(t, 'a');
  expect(n.xucToi).toHaveLength(SO_XUC);
  expect(JSON.stringify({ ...n, xucToi: [] })).not.toContain('xuc":[');
  expect(LAC_CHEN.nhin(t, 'khach').xucToi).toEqual([]);
});

it('xác suất khớp đếm tay', () => {
  expect(xacSuat(1, 1)).toBeCloseTo(1 / 6);
  expect(xacSuat(3, 1)).toBeCloseTo(1 - (5 / 6) ** 3);
  expect(xacSuat(3, 4)).toBe(0);
  expect(xacSuat(3, 0)).toBe(1);
});

// ---- Lôi đài ----

const dai = (chinh: Record<string, Partial<TranDai['nguoi'][number]>>): TranDai => {
  const t = LOI_DAI.tao(Object.keys(chinh), r0);
  for (const n of t.nguoi) Object.assign(n, { sinh: 3 }, chinh[n.id]);
  return t;
};
const ra = (t: TranDai, chon: Record<string, Chieu>) => {
  for (const [id, c] of Object.entries(chon)) LOI_DAI.lam(t, id, c, r0);
  LOI_DAI.hetGio(t, r0);
  return Object.fromEntries(t.nguoi.map((n) => [n.id, [n.sinh, n.khi]]));
};

it('lôi đài: đánh tốn khí, đỡ được thì thêm khí, đánh trúng nhau thì huề', () => {
  expect(ra(dai({ a: {}, b: {}, c: {} }), { a: { k: 'danh', nguoi: 'b' }, b: { k: 'van' }, c: { k: 'do' } })).toEqual({ a: [3, 0], b: [2, 2], c: [3, 1] });
  expect(ra(dai({ a: {}, b: {}, c: {} }), { a: { k: 'danh', nguoi: 'b' }, b: { k: 'do' }, c: { k: 'danh', nguoi: 'b' } })).toEqual({ a: [3, 0], b: [3, 3], c: [3, 0] });
  const t = dai({ a: {}, b: {}, c: {} });
  expect(ra(t, { a: { k: 'danh', nguoi: 'b' }, b: { k: 'danh', nguoi: 'a' }, c: { k: 'van' } })).toEqual({ a: [3, 0], b: [3, 0], c: [3, 2] });
  expect(t.pha).toMatchObject({ k: 'dien', don: [{ kq: 'cham' }] });
});

it('lôi đài: tuyệt chiêu tốn 3 khí, đỡ rồi vẫn mất 1; vừa đỡ thì không đỡ tiếp; không đủ khí thì không đánh', () => {
  const t = dai({ a: { khi: 3 }, b: {}, c: { khi: 0 } });
  expect(() => LOI_DAI.lam(t, 'c', { k: 'danh', nguoi: 'a' }, r0)).toThrow('khí');
  expect(() => LOI_DAI.lam(t, 'a', { k: 'danh', nguoi: 'a' }, r0)).toThrow(LoiLuat);
  expect(ra(t, { a: { k: 'tuyet', nguoi: 'b' }, b: { k: 'do' }, c: { k: 'van' } })).toEqual({ a: [3, 0], b: [2, 1], c: [3, 1] });
  LOI_DAI.hetGio(t, r0);
  expect(() => LOI_DAI.lam(t, 'b', { k: 'do' }, r0)).toThrow('Vừa đỡ');
});

it('lôi đài: cùng gục trong một hiệp thì cùng thắng; đủ số hiệp thì ai nhiều máu nhất thắng', () => {
  const t = dai({ a: { sinh: 1, khi: 3 }, b: { sinh: 1, khi: 3 }, c: { sinh: 0 } });
  ra(t, { a: { k: 'tuyet', nguoi: 'b' }, b: { k: 'tuyet', nguoi: 'a' } });
  LOI_DAI.hetGio(t, r0);
  expect(t.pha).toEqual({ k: 'het', thang: ['a', 'b'] });
  const dai_ = dai({ a: {}, b: { sinh: 2 }, c: {} });
  for (let i = 0; i < HIEP_TOI_DA * 2; i++) LOI_DAI.hetGio(dai_, r0);
  expect(dai_.pha).toEqual({ k: 'het', thang: ['a', 'c'] });
  expect(dai_.nguoi.every((n) => n.khi <= KHI_TOI_DA && n.sinh <= SINH_DAU)).toBe(true);
});

it('lôi đài: trong lúc chọn chỉ thấy ai đã chọn; người bị nhắm bỏ về thì được chọn lại', () => {
  const t = dai({ a: {}, b: {}, c: {}, d: {} });
  LOI_DAI.lam(t, 'a', { k: 'danh', nguoi: 'b' }, r0);
  expect(LOI_DAI.nhin(t, 'b')).toMatchObject({ daChon: ['a'], toiChon: null, pha: { k: 'chon' } });
  expect(JSON.stringify(LOI_DAI.nhin(t, 'b'))).not.toContain('danh');
  LOI_DAI.roi(t, 'b', r0);
  expect(LOI_DAI.nhin(t, 'a').toiChon).toBe(null);
});

// ---- Nội gián ----

const taHet = (t: TranGian) => {
  for (let i = 0; t.pha.k === 'ta'; i++) NOI_GIAN.lam(t, t.pha.ai, { k: 'ta', chu: `câu số ${i}` }, r0);
};
it('nội gián: mỗi người tả đủ lần rồi bầu; không được nói thẳng từ của mình hay nhắc lại câu cũ', () => {
  const t = NOI_GIAN.tao(['a', 'b', 'c'], hat(2));
  const ai = t.pha.k === 'ta' ? t.pha.ai : '';
  const tu = NOI_GIAN.nhin(t, ai).tuToi!;
  expect(() => NOI_GIAN.lam(t, ai, { k: 'ta', chu: `là ${tu.toUpperCase()} đó` }, r0)).toThrow('nói thẳng');
  expect(() => NOI_GIAN.lam(t, ai, { k: 'ta', chu: '   ' }, r0)).toThrow(LoiLuat);
  NOI_GIAN.lam(t, ai, { k: 'ta', chu: 'Quen lắm' }, r0);
  expect(() => NOI_GIAN.lam(t, t.pha.k === 'ta' ? t.pha.ai : '', { k: 'ta', chu: 'quen LẮM!' }, r0)).toThrow('có người nói');
  taHet(t);
  expect(t.loi).toHaveLength(3 * SO_LAN_TA);
  expect(t.pha.k).toBe('bau');
});

it('nội gián: chỉ một người khác từ, và không ai biết ai là nội gián trước lúc mở phiếu', () => {
  const t = NOI_GIAN.tao(['a', 'b', 'c', 'd'], hat(5));
  const tu = ['a', 'b', 'c', 'd'].map((id) => NOI_GIAN.nhin(t, id).tuToi);
  expect(new Set(tu).size).toBe(2);
  expect(tu.filter((x) => x === NOI_GIAN.nhin(t, t.gian).tuToi)).toHaveLength(1);
  for (const id of ['a', 'b', 'c', 'd', 'khach']) expect(Object.keys(NOI_GIAN.nhin(t, id))).not.toContain('gian');
  taHet(t);
  NOI_GIAN.lam(t, 'a', { k: 'bau', nguoi: 'b' }, r0);
  expect(NOI_GIAN.nhin(t, 'c')).toMatchObject({ daBau: ['a'], toiBau: null });
  expect(NOI_GIAN.nhin(t, 'khach')).toMatchObject({ tuToi: null, goiY: [] });
});

it('nội gián: bầu trúng thì người bầu có điểm, nội gián còn một cơ hội đoán từ; phiếu ngang thì nội gián thoát', () => {
  const t = NOI_GIAN.tao(['a', 'b', 'c', 'd'], hat(7));
  const dan = ['a', 'b', 'c', 'd'].filter((x) => x !== t.gian);
  taHet(t);
  for (const id of dan) NOI_GIAN.lam(t, id, { k: 'bau', nguoi: t.gian }, r0);
  NOI_GIAN.lam(t, t.gian, { k: 'bau', nguoi: dan[0]! }, r0);
  NOI_GIAN.hetGio(t, r0);
  expect(t.pha).toMatchObject({ k: 'lo', bi: t.gian });
  NOI_GIAN.hetGio(t, hat(1));
  const chung = NOI_GIAN.nhin(t, dan[0]!).tuToi!;
  expect(t.pha.k === 'doan' && new Set(t.pha.luaChon).size === 4 && t.pha.luaChon.includes(chung)).toBe(true);
  expect(() => NOI_GIAN.lam(t, dan[0]!, { k: 'doan', tu: chung }, r0)).toThrow(LoiLuat);
  NOI_GIAN.lam(t, t.gian, { k: 'doan', tu: chung }, r0);
  expect(t.pha).toMatchObject({ k: 'ket', trung: true, cong: { [t.gian]: DIEM_GIAN.doanTrung, [dan[0]!]: DIEM_GIAN.bauTrung } });

  const h = NOI_GIAN.tao(['a', 'b', 'c'], hat(9));
  taHet(h);
  NOI_GIAN.hetGio(h, r0);
  NOI_GIAN.hetGio(h, r0);
  expect(h.pha).toMatchObject({ k: 'ket', bi: null, cong: { [h.gian]: DIEM_GIAN.thoat } });
});

it('lộ từ: viết hoa, bỏ dấu, dính liền đều bị bắt, còn chữ chỉ na ná thì không', () => {
  for (const x of ['PHỞ bò', 'an pho di', 'phở!']) expect(lotTu(x, 'Phở'), x).toBe(true);
  for (const x of ['ngoài phố', 'phổ thông', 'phong cách']) expect(lotTu(x, 'Phở'), x).toBe(false);
  for (const x of ['trada', 'uống trà đá', 'tra da']) expect(lotTu(x, 'Trà đá'), x).toBe(true);
  expect(lotTu('trà thì nóng, đá thì lạnh', 'Trà đá')).toBe(false);
});

it('các cặp từ: không trùng, lời tả vừa ô và không để lộ từ', () => {
  const tu = CAP_TU.flatMap((c) => c.hai.map((h) => h.tu));
  expect(new Set(tu).size).toBe(tu.length);
  for (const n of new Set(CAP_TU.map((c) => c.nhom))) expect(CAP_TU.filter((c) => c.nhom === n).length).toBeGreaterThan(3);
  for (const c of CAP_TU) {
    const cau = [...c.chung, ...c.hai.flatMap((h) => h.rieng), ...TA_CHUNG];
    expect(new Set(cau).size).toBe(cau.length);
    for (const x of cau) {
      expect(x.length).toBeLessThanOrEqual(LOI_TA_TOI_DA);
      for (const h of c.hai) expect(lotTu(x, h.tu), `"${x}" lộ "${h.tu}"`).toBe(false);
    }
  }
});

// ---- Trong phòng chơi ----

beforeEach(() => void vi.useFakeTimers());
afterEach(() => void vi.useRealTimers());
type CapNhat = Extract<XuongWeb, { t: 'cap_nhat' }>;
function phong(cheDo: (typeof CHE_DO)[number], n: number, may = 0) {
  const p = new Phong('TEST', hat(3));
  const hop: XuongWeb[][] = [];
  const guis = Array.from({ length: n }, (_, i) => (m: XuongWeb) => void (hop[i] ??= []).push(structuredClone(m)));
  const ids = guis.map((g) => p.vao(docHoSo({ ten: 'Tèo' }), undefined, g));
  for (let i = 0; i < may; i++) p.nhan(ids[0]!, { t: 'them_may' });
  p.nhan(ids[0]!, { t: 'dat_che_do', cheDo });
  p.nhan(ids[0]!, { t: 'bat_dau' });
  for (const _ of [1, 2]) for (const id of ids) p.nhan(id, { t: 'bo_qua_canh' });
  return { p, ids, guis, cuoi: (i: number) => hop[i]!.findLast((m): m is CapNhat => m.t === 'cap_nhat')! };
}

it.each(TEN)('%s: một người bỏ máy ngồi đó với bốn người máy, trận vẫn xong và chơi lại được', (cheDo) => {
  const b = phong(cheDo, 1, 4);
  expect(b.cuoi(0).tran).toMatchObject({ tro: cheDo });
  vi.advanceTimersByTime(2 * 60 * 60_000);
  expect(b.p.giaiDoan).toBe('het');
  b.p.nhan(b.ids[0]!, { t: 'choi_lai' });
  expect(b.p.giaiDoan).toBe('choi');
});

it('đang chờ đúng người vừa rớt mạng thì không bắt cả bàn chờ hết giờ', () => {
  const b = phong('gian', 3);
  const t = b.cuoi(0).tran!;
  const ai = b.ids.indexOf(t.pha.k === 'ta' ? t.pha.ai : '');
  b.p.matKetNoi(b.ids[ai]!, b.guis[ai]!);
  expect(b.cuoi((ai + 1) % 3).hanMs).toBe(15_000);
  vi.advanceTimersByTime(15_000);
  expect(b.cuoi((ai + 1) % 3).tran).toMatchObject({ loi: [{ ai: b.ids[ai], chu: '' }] });
});

it('mọi chế độ đều khai chỗ ngồi', () => expect(Object.keys(O_BAN_TRA).sort()).toEqual([...CHE_DO].sort()));
