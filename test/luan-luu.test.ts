import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import type { XuongWeb } from '../src/luat/giao-thuc.ts';
import { DIEM, hetGioBong, HUONG, lamBong, nhinTran, roiTran, SO_VONG, sutBong, taoTran, type Huong, type BongNhin } from '../src/luat/luan-luu.ts';
import { CHON_MS, HO_MS, SUT_MS } from '../src/luat/nhip.ts';
import { LoiLuat } from '../src/luat/van.ts';
import { Phong } from '../src/may-chu/phong.ts';

type CapNhat = Extract<XuongWeb, { t: 'cap_nhat' }>;
const HS = { ten: 'Hiệp', phai: 'rua-nui', gioi: 'nam', dang: 0, khauNgu: '' } as const;
beforeEach(() => void vi.useFakeTimers());
afterEach(() => void vi.useRealTimers());

const daSut = (ho: Huong, sut: Huong, bay: Huong, doan: boolean) => {
  const t = taoTran(['a', 'b', 'c']);
  const khan = ['a', 'b', 'c'].find((x) => x !== t.sut && x !== t.bat)!;
  lamBong(t, t.sut, { k: 'ho', huong: ho });
  lamBong(t, t.sut, { k: 'chon', huong: sut });
  lamBong(t, t.bat, { k: 'chon', huong: bay });
  lamBong(t, khan, { k: 'doan', that: doan });
  sutBong(t);
  const diem = (id: string) => t.nguoi.find((n) => n.id === id)!.diem;
  return [diem(t.sut), diem(t.bat), diem(khan)];
};

it('tính điểm: ghi bàn, ghi bàn đúng hướng đã hô, bắt được, đoán trúng', () => {
  expect(daSut('trai', 'phai', 'trai', false)).toEqual([DIEM.vao, 0, DIEM.doan]);
  expect(daSut('trai', 'trai', 'phai', true)).toEqual([DIEM.vaoThat, 0, DIEM.doan]);
  expect(daSut('trai', 'giua', 'giua', true)).toEqual([0, DIEM.bat, 0]);
});

it.each([2, 3, 4, 5])('%i người: ai cũng sút và bắt đúng ba quả, không ai tự bắt bóng của mình', (n) => {
  const t = taoTran(['a', 'b', 'c', 'd', 'e'].slice(0, n));
  const dem: Record<string, [number, number]> = {};
  while (t.pha.k !== 'het') {
    if (t.pha.k === 'ho') {
      expect(t.sut).not.toBe(t.bat);
      (dem[t.sut] ??= [0, 0])[0]++;
      (dem[t.bat] ??= [0, 0])[1]++;
    }
    hetGioBong(t, Math.random);
  }
  expect(Object.values(dem)).toEqual(Array(n).fill([SO_VONG, SO_VONG]));
});

it('đang chọn thì không ai thấy lựa chọn của người khác, chỉ thấy ai đã xong', () => {
  const t = taoTran(['a', 'b', 'c']);
  lamBong(t, 'a', { k: 'ho', huong: 'trai' });
  lamBong(t, 'a', { k: 'chon', huong: 'phai' });
  expect(nhinTran(t, t.bat)).toMatchObject({ pha: { k: 'chon', ho: 'trai' }, daChon: ['a'], toiChon: null });
  expect(JSON.stringify(nhinTran(t, t.bat))).not.toContain('"phai"');
  expect(nhinTran(t, 'a').toiChon).toBe('phai');
});

it('làm sai vai, chọn lại, hay gói tin méo đều bị từ chối', () => {
  const t = taoTran(['a', 'b', 'c']);
  expect(() => lamBong(t, 'b', { k: 'ho', huong: 'trai' })).toThrow(LoiLuat);
  expect(() => lamBong(t, 'a', { k: 'ho', huong: 'len_troi' as never })).toThrow(LoiLuat);
  lamBong(t, 'a', { k: 'ho', huong: 'trai' });
  lamBong(t, 'a', { k: 'chon', huong: 'trai' });
  expect(() => lamBong(t, 'a', { k: 'chon', huong: 'phai' })).toThrow('không đổi');
  for (const hd of [{ k: 'chon', huong: 'trai' }, { k: 'doan', that: 1 }, {}]) expect(() => lamBong(t, 'c', hd as never)).toThrow(LoiLuat);
});

it('bỏ về giữa chừng: người sút thì sang người kế, người bắt thì có người thay, còn một người thì xong trận', () => {
  const t = taoTran(['a', 'b', 'c', 'd']);
  const bat = t.bat;
  roiTran(t, bat);
  expect(t.sut).toBe('a');
  expect(t.bat).not.toBe(bat);
  roiTran(t, 'a');
  expect(t.sut).not.toBe('a');
  roiTran(t, t.sut);
  expect(t.pha.k).toBe('het');
});

function phong(n: number, may = 0) {
  const p = new Phong('TEST');
  const hop: XuongWeb[][] = [];
  const guis = Array.from({ length: n }, (_, i) => (m: XuongWeb) => void (hop[i] ??= []).push(structuredClone(m)));
  const ids = guis.map((g) => p.vao(HS, undefined, g));
  for (let i = 0; i < may; i++) p.nhan(ids[0]!, { t: 'them_may' });
  p.nhan(ids[0]!, { t: 'dat_che_do', cheDo: 'bong' });
  return { p, ids, hop, guis, cuoi: (i: number) => hop[i]!.findLast((m): m is CapNhat => m.t === 'cap_nhat')! };
}
const vaoTran = ({ p, ids }: ReturnType<typeof phong>) => {
  p.nhan(ids[0]!, { t: 'bat_dau' });
  for (const _ of [1, 2]) for (const id of ids) p.nhan(id, { t: 'bo_qua_canh' });
};

it('chỉ chủ bàn đổi được chế độ, và chỉ ở phòng chờ; trang chủ thấy bàn đang chơi gì', () => {
  const b = phong(3);
  expect(() => b.p.nhan(b.ids[1]!, { t: 'dat_che_do', cheDo: 'bai' })).toThrow(LoiLuat);
  expect(b.p.tomTat()?.cheDo).toBe('bong');
  vaoTran(b);
  expect(b.cuoi(1)).toMatchObject({ van: null, tran: { pha: { k: 'ho' } } });
  expect(() => b.p.nhan(b.ids[0]!, { t: 'dat_che_do', cheDo: 'bai' })).toThrow('phòng chờ');
  expect(() => b.p.nhan(b.ids[0]!, { t: 'hd', hd: { k: 'luyen' } })).toThrow(LoiLuat);
});

it('không ai bấm gì thì trận tự chạy tới hết, rồi đá lại và đổi chế độ được', () => {
  const b = phong(3);
  vaoTran(b);
  vi.advanceTimersByTime(3 * SO_VONG * (HO_MS + CHON_MS + SUT_MS) - 1);
  expect(b.p.giaiDoan).toBe('choi');
  vi.advanceTimersByTime(1);
  expect(b.p.giaiDoan).toBe('het');
  b.p.nhan(b.ids[0]!, { t: 'choi_lai' });
  expect((b.cuoi(0).tran as BongNhin).nguoi.every((n) => n.diem === 0)).toBe(true);
  vi.advanceTimersByTime(60 * 60_000);
  b.p.nhan(b.ids[0]!, { t: 've_phong' });
  b.p.nhan(b.ids[0]!, { t: 'dat_che_do', cheDo: 'bai' });
  vaoTran(b);
  expect(b.cuoi(0)).toMatchObject({ tran: null, van: { toi: b.ids[0] } });
});

it('một người thật với bốn máy đá trọn trận; đủ người chọn là sút ngay', () => {
  const b = phong(1, 4);
  vaoTran(b);
  b.p.nhan(b.ids[0]!, { t: 'tro', hd: { k: 'ho', huong: 'giua' } });
  b.p.nhan(b.ids[0]!, { t: 'tro', hd: { k: 'chon', huong: 'phai' } });
  vi.advanceTimersByTime(4000);
  expect(b.cuoi(0).tran!.pha).toMatchObject({ k: 'dien', ho: 'giua', sut: 'phai', that: false });
  vi.advanceTimersByTime(60 * 60_000);
  expect(b.p.giaiDoan).toBe('het');
});

it('người chưa chọn mà rớt mạng thì sút luôn; mọi người bỏ qua thì sang quả kế', () => {
  const b = phong(3);
  vaoTran(b);
  const { sut, bat } = b.cuoi(0).tran as BongNhin;
  const khan = b.ids.findIndex((x) => x !== sut && x !== bat);
  b.p.nhan(sut, { t: 'tro', hd: { k: 'ho', huong: HUONG[0] } });
  b.p.nhan(sut, { t: 'tro', hd: { k: 'chon', huong: HUONG[0] } });
  b.p.nhan(bat, { t: 'tro', hd: { k: 'chon', huong: HUONG[1] } });
  const xem = b.ids.indexOf(sut);
  expect(b.cuoi(xem).tran!.pha.k).toBe('chon');
  b.p.matKetNoi(b.ids[khan]!, b.guis[khan]!);
  expect(b.cuoi(xem).tran!.pha.k).toBe('dien');
  b.p.nhan(sut, { t: 'bo_qua_canh' });
  b.p.nhan(bat, { t: 'bo_qua_canh' });
  expect(b.cuoi(xem).tran!).toMatchObject({ luot: 2, pha: { k: 'ho' } });
});
