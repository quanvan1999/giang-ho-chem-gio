import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { docHoSo, type XuongWeb } from '../src/luat/giao-thuc.ts';
import { CHO_BOC_MS, LUAT_MS, LUOT_MS, MAT_KET_NOI_MS, NHAP_TIEC_MS, RA_MAT_MOI_NGUOI_MS } from '../src/luat/nhip.ts';
import { hanhDong, LoiLuat, taoVan } from '../src/luat/van.ts';
import { Phong } from '../src/may-chu/phong.ts';

type CapNhat = Extract<XuongWeb, { t: 'cap_nhat' }>;
beforeEach(() => void vi.useFakeTimers());
afterEach(() => void vi.useRealTimers());

const HS = { ten: 'Hiệp', phai: 'rua-nui', gioi: 'nam', dang: 0, khauNgu: '' } as const;

function ban(n: number) {
  const p = new Phong('TEST');
  const hop: XuongWeb[][] = [];
  const guis: ((m: XuongWeb) => void)[] = [];
  const ids = Array.from({ length: n }, (_, i) => {
    const h: XuongWeb[] = [];
    hop.push(h);
    guis.push((m) => h.push(structuredClone(m)));
    return p.vao(HS, undefined, guis[i]!);
  });
  const rot = (i: number) => p.matKetNoi(ids[i]!, guis[i]!);
  const the = (i: number) => hop[i]!.find((m) => m.t === 'chao')!.the;
  return { p, hop, ids, guis, rot, the, cuoi: (i: number) => hop[i]!.findLast((m): m is CapNhat => m.t === 'cap_nhat')! };
}

it('bỏ qua luật chỉ khi tất cả đồng ý, người rớt mạng không giữ chân cả bàn', () => {
  const { p, ids, rot, cuoi } = ban(3);
  p.nhan(ids[0]!, { t: 'bat_dau' });
  vi.advanceTimersByTime(3 * RA_MAT_MOI_NGUOI_MS + NHAP_TIEC_MS);
  expect(p.giaiDoan).toBe('luat');
  p.nhan(ids[0]!, { t: 'bo_qua_canh' });
  p.nhan(ids[1]!, { t: 'bo_qua_canh' });
  expect(p.giaiDoan).toBe('luat');
  expect(cuoi(0).phong.daBoQua).toHaveLength(2);
  rot(2);
  expect(p.giaiDoan).toBe('choi');
});

it('luật tự hết giờ; chỉ chủ phòng bắt đầu được; tên trùng được đánh số', () => {
  const { p, ids, cuoi } = ban(3);
  expect(cuoi(0).phong.thanhVien.map((t) => t.ten)).toEqual(['Hiệp', 'Hiệp 2', 'Hiệp 3']);
  expect(() => p.nhan(ids[1]!, { t: 'bat_dau' })).toThrow();
  p.nhan(ids[0]!, { t: 'bat_dau' });
  vi.advanceTimersByTime(3 * RA_MAT_MOI_NGUOI_MS + NHAP_TIEC_MS + LUAT_MS);
  expect(p.giaiDoan).toBe('choi');
});

it('không ai bấm gì, và một người rớt mạng: ván vẫn tự chạy đến hết', () => {
  const { p, ids, rot } = ban(4);
  p.nhan(ids[0]!, { t: 'bat_dau' });
  for (const id of ids) p.nhan(id, { t: 'bo_qua_canh' });
  for (const id of ids) p.nhan(id, { t: 'bo_qua_canh' });
  rot(3);
  vi.advanceTimersByTime(60 * 60_000);
  expect(p.giaiDoan).toBe('het');
});

it('một người thật với bốn bot chơi trọn ván, và phục thù được', () => {
  const { p, ids } = ban(1);
  for (let i = 0; i < 4; i++) p.nhan(ids[0]!, { t: 'them_may' });
  p.nhan(ids[0]!, { t: 'bat_dau' });
  vi.advanceTimersByTime(60 * 60_000);
  expect(p.giaiDoan).toBe('het');
  p.nhan(ids[0]!, { t: 'choi_lai' });
  expect(p.giaiDoan).toBe('choi');
});

it('vào lại bằng thẻ cũ thì về đúng chỗ, giữ bài', () => {
  const { p, ids, rot, the, cuoi } = ban(3);
  p.nhan(ids[0]!, { t: 'bat_dau' });
  for (let v = 0; v < 2; v++) for (const id of ids) p.nhan(id, { t: 'bo_qua_canh' });
  const tay = cuoi(1).van!.tay;
  rot(1);
  const h: XuongWeb[] = [];
  expect(p.vao(HS, the(1), (m) => h.push(m))).toBe(ids[1]);
  expect((h.at(-1) as CapNhat).van!.tay).toEqual(tay);
  expect(() => p.vao({ ten: 'Lạ', phai: 'tra-da', gioi: 'nam', dang: 0, khauNgu: '' }, undefined, () => {})).toThrow('chơi dở');
});

it('không máy nào nhận được bài của người khác', () => {
  const { p, hop, ids } = ban(3);
  p.nhan(ids[0]!, { t: 'bat_dau' });
  vi.advanceTimersByTime(60 * 60_000);
  for (const [i, h] of hop.entries())
    for (const m of h) {
      if (m.t !== 'cap_nhat') continue;
      for (const s of m.suKien) if ((s.k === 'rut' || s.k === 'liec') && s.nguoi !== ids[i]) expect(s.la).toBeNull();
      if (m.van) expect(Object.keys(m.van).sort()).toEqual(['biEp', 'liec', 'luot', 'nguoi', 'pha', 'soLuot', 'soTrang', 'tay', 'thongKe', 'toi']);
      if (m.van?.pha.k === 'cho_boc') expect(m.van.pha).not.toHaveProperty('la');
    }
});

it('đổi mạng giữa ván: tab cũ được thay kết nối ngay, đường cũ đứt sau không ảnh hưởng', () => {
  const { p, hop, ids, rot, the, cuoi } = ban(3);
  p.nhan(ids[0]!, { t: 'bat_dau' });
  const h: XuongWeb[] = [];
  expect(p.vao(HS, the(1), (m) => h.push(m), true)).toBe(ids[1]);
  expect(hop[1]!.at(-1)).toMatchObject({ t: 'loi', mat: true });
  rot(1);
  expect(cuoi(0).phong.thanhVien[1]!.ketNoi).toBe(true);
});

it('phòng chờ giữ chỗ cho người sang ứng dụng khác, nhưng nhường ghế khi bàn đầy', () => {
  const { p, ids, rot, the } = ban(5);
  rot(0);
  rot(1);
  vi.advanceTimersByTime(4 * 60_000);
  expect(p.vao(HS, the(1), () => {})).toBe(ids[1]);
  p.vao(HS, undefined, () => {});
  expect(p.nguoi.map((n) => n.id)).not.toContain(ids[0]);
  expect(() => p.vao(HS, undefined, () => {})).toThrow('đủ 5');
});

it('rời bàn lúc ra mắt mà không đủ 3 người: cả bàn về phòng chờ, không sập', () => {
  const { p, hop, ids, cuoi } = ban(3);
  p.nhan(ids[0]!, { t: 'bat_dau' });
  p.nhan(ids[1]!, { t: 'roi' });
  vi.advanceTimersByTime(60 * 60_000);
  expect(p.giaiDoan).toBe('cho');
  expect(cuoi(0).phong.thanhVien).toHaveLength(2);
  expect(hop[0]!.at(-1)).toMatchObject({ t: 'loi', loi: expect.stringContaining('bỏ về') });
});

it('rớt mạng giữa lượt rồi quay lại thì được trả lại đủ thời gian', () => {
  const { p, ids, rot, the, cuoi } = ban(3);
  p.nhan(ids[0]!, { t: 'bat_dau' });
  for (let v = 0; v < 2; v++) for (const id of ids) p.nhan(id, { t: 'bo_qua_canh' });
  vi.advanceTimersByTime(cuoi(0).khoaMs);
  const i = ids.indexOf(p.van!.luot);
  const khac = (i + 1) % 3;
  rot(i);
  expect(cuoi(khac).hanMs).toBeLessThanOrEqual(MAT_KET_NOI_MS);
  vi.advanceTimersByTime(2000);
  p.vao(HS, the(i), () => {}, true);
  expect(cuoi(khac).hanMs).toBe(LUOT_MS - 2000);
});

it('trang đã liếc còn nguyên khi vào lại, và chỉ người liếc thấy', () => {
  const { p, ids, rot, the, cuoi } = ban(3);
  p.nhan(ids[0]!, { t: 'bat_dau' });
  for (let v = 0; v < 2; v++) for (const id of ids) p.nhan(id, { t: 'bo_qua_canh' });
  vi.advanceTimersByTime(cuoi(0).khoaMs);
  const i = ids.indexOf(p.van!.luot);
  p.nhan(ids[i]!, { t: 'hd', hd: { k: 'ra_chieu', la: p.van!.nguoi[i]!.tay[0]!.id, chieu: 'liec' } });
  vi.advanceTimersByTime(cuoi(0).khoaMs + CHO_BOC_MS);
  rot(i);
  const h: XuongWeb[] = [];
  p.vao(HS, the(i), (m) => h.push(structuredClone(m)));
  expect((h.at(-1) as CapNhat).van!.liec).toHaveLength(3);
  expect(cuoi((i + 1) % 3).van!.liec).toBeNull();
});

it('gói tin méo mó chỉ bị từ chối', () => {
  const meo = { toString: 1, valueOf: 1 };
  expect(docHoSo({ ten: meo, phai: meo, gioi: meo, dang: meo, khauNgu: meo })).toMatchObject({ ten: 'Vô Danh', dang: 0 });
  const { van } = taoVan(['a', 'b', 'c'], Math.random);
  for (const hd of [{ k: 'xyz' }, { k: 'nhet', viTri: meo }, { k: 'ra_chieu', la: meo, chieu: meo }, {}]) expect(() => hanhDong(van, van.luot, hd as never, Math.random)).toThrow(LoiLuat);
});

it('bạn đến muộn: giữa ván thì không vào được, ván xong thì ngồi chờ và được chia bài ván sau', () => {
  const { p, ids, cuoi } = ban(3);
  const vao = () => p.vao({ ...HS, ten: 'Đến Muộn' }, undefined, (m) => hop.push(structuredClone(m)));
  const hop: XuongWeb[] = [];
  p.nhan(ids[0]!, { t: 'bat_dau' });
  expect(vao).toThrow('chơi dở');
  for (const _ of [1, 2]) for (const id of ids) p.nhan(id, { t: 'bo_qua_canh' });
  expect(vao).toThrow('chơi dở');
  vi.advanceTimersByTime(60 * 60_000);
  expect(p.giaiDoan).toBe('het');
  const id = vao();
  const thay = hop.findLast((m): m is CapNhat => m.t === 'cap_nhat')!;
  expect(thay.van?.tay).toEqual([]);
  expect(cuoi(0).phong.thanhVien.map((t) => t.ten)).toContain('Đến Muộn');
  p.nhan(ids[0]!, { t: 'choi_lai' });
  expect(p.van!.nguoi.map((n) => n.id)).toContain(id);
});

it('bàn kín không bày ở trang chủ nhưng ai có mã vẫn vào được; chỉ chủ bàn bật tắt được', () => {
  const { p, ids, guis, cuoi } = ban(2);
  expect(() => p.nhan(ids[1]!, { t: 'dat_kin', kin: true })).toThrow(LoiLuat);
  expect(p.tomTat()?.tinhTrang).toBe('moi');
  p.nhan(ids[0]!, { t: 'dat_kin', kin: true });
  expect(p.tomTat()).toBeNull();
  expect(cuoi(1).phong.kin).toBe(true);
  p.vao(HS, undefined, guis[1]!);
  expect(p.nguoi).toHaveLength(3);
  p.nhan(ids[0]!, { t: 'dat_kin', kin: false });
  expect(p.tomTat()?.nguoi).toHaveLength(3);
});

it('chủ bàn mời người ra: người đó bị báo, không vào lại được bằng thẻ cũ, ghế trống cho người khác', () => {
  const { p, hop, ids, guis, the } = ban(3);
  expect(() => p.nhan(ids[1]!, { t: 'moi_ra', id: ids[2]! })).toThrow(LoiLuat);
  p.nhan(ids[0]!, { t: 'moi_ra', id: ids[0]! }); // tự mời mình thì thôi
  expect(p.nguoi).toHaveLength(3);
  p.nhan(ids[0]!, { t: 'moi_ra', id: ids[1]! });
  expect(p.nguoi.map((n) => n.id)).toEqual([ids[0], ids[2]]);
  expect(hop[1]!.at(-1)).toMatchObject({ t: 'loi', mat: true });
  for (const tiep of [false, true]) expect(() => p.vao(HS, the(1), guis[1]!, tiep)).toThrow('mời bạn ra');
  p.vao(HS, undefined, guis[2]!);
  expect(p.nguoi).toHaveLength(3);
  p.nhan(ids[0]!, { t: 'bat_dau' });
  expect(() => p.nhan(ids[0]!, { t: 'moi_ra', id: ids[2]! })).toThrow('phòng chờ');
});
