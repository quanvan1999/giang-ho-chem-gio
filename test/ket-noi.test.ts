import { afterEach, expect, it, vi } from 'vitest';
import type { XuongWeb } from '../src/luat/giao-thuc.ts';
import { hetNguoi, ketNoi, maMoi, xepBan } from '../src/may-chu/ket-noi.ts';
import { Phong } from '../src/may-chu/phong.ts';

const HS = { ten: 'Hiệp', phai: 'rua-nui', gioi: 'nam', dang: 0, khauNgu: '' };
afterEach(() => void vi.restoreAllMocks());

function choi() {
  const phong = new Map<string, Phong>();
  const so = {
    tao: () => {
      const p = new Phong(maMoi());
      phong.set(p.ma, p);
      return p;
    },
    tim: (ma: string) => phong.get(ma),
  };
  const noi = () => {
    const hop: XuongWeb[] = [];
    const dong: number[] = [];
    const k = ketNoi({ gui: (m) => void hop.push(m), dong: (ma) => void dong.push(ma) }, so);
    return { hop, dong, dut: k.dut, tho: k.nhan, gui: (m: object) => k.nhan(JSON.stringify(m)) };
  };
  return { phong, noi };
}

it('mở bàn, vào bằng mã viết thường, rớt hết người thì bàn được dọn', () => {
  const { phong, noi } = choi();
  const a = noi();
  a.gui({ t: 'tao', hoSo: HS });
  const chao = a.hop[0]!;
  if (chao.t !== 'chao') throw new Error('không được chào');
  const b = noi();
  b.gui({ t: 'vao', ma: chao.ma.toLowerCase(), hoSo: HS });
  const p = phong.get(chao.ma)!;
  expect(p.nguoi.map((n) => n.ten)).toEqual(['Hiệp', 'Hiệp 2']);
  a.gui({ t: 'roi' });
  expect(hetNguoi(p)).toBe(false);
  b.gui({ t: 'roi' });
  expect(hetNguoi(p)).toBe(true);
});

it('mã không có, gói hỏng và gửi dồn dập chỉ làm hỏng kết nối của chính nó', () => {
  const { noi } = choi();
  const a = noi();
  a.gui({ t: 'vao', ma: 'ZZZZ', hoSo: HS });
  expect(a.hop).toEqual([{ t: 'loi', loi: 'Không có bàn này. Kiểm tra lại mã nhé.', mat: true }]);
  a.tho('{{{');
  expect(a.dong).toEqual([1007]);
  const b = noi();
  for (let i = 0; i < 31; i++) b.gui({ t: 'nhip' });
  expect(b.dong).toEqual([1008]);
  expect(b.hop).toEqual([]);
});

it('danh sách bàn: bày bàn có người thật, bàn vào được đứng trước, đủ hay đang chơi thì nói rõ', () => {
  const { phong, noi } = choi();
  const mo = (ten: string) => {
    const k = noi();
    k.gui({ t: 'tao', hoSo: { ...HS, ten } });
    return k;
  };
  const xem = () => xepBan([...phong.values()].map((p) => p.tomTat()).filter((b) => b !== null)).map((b) => [b.chu, b.nguoi.length, b.tinhTrang]);
  const a = mo('Ất');
  const b = mo('Bính');
  const c = mo('Canh');
  for (let i = 0; i < 2; i++) a.gui({ t: 'them_may' });
  a.gui({ t: 'bat_dau' });
  for (let i = 0; i < 4; i++) b.gui({ t: 'them_may' });
  expect(xem()).toEqual([['Canh', 1, 'moi'], ['Bính', 5, 'du'], ['Ất', 3, 'dang_choi']]);
  expect([...phong.values()][0]!.tomTat()!.nguoi.map((n) => n.may)).toEqual([false, true, true]);
  c.dut();
  expect(xem().map(([ten]) => ten)).toEqual(['Bính', 'Ất']);
  a.gui({ t: 'roi' });
  b.gui({ t: 'roi' });
  expect(xem()).toEqual([]);
});

it('trò chuyện: cả bàn nghe, bàn khác và người vào sau thì không, nói dồn dập bị chặn', () => {
  const { phong, noi } = choi();
  const [a, b, c, d] = [noi(), noi(), noi(), noi()];
  a.gui({ t: 'tao', hoSo: HS });
  c.gui({ t: 'tao', hoSo: HS });
  const { ma, nguoi } = [...phong.values()][0]!;
  b.gui({ t: 'vao', ma, hoSo: HS });
  const nghe = (k: typeof a) => k.hop.filter((m) => m.t === 'chat');
  a.gui({ t: 'chat', chu: '  Hàng\n\u202Ethật  ' });
  for (const chu of ['   ', 7, null]) a.gui({ t: 'chat', chu });
  expect(nghe(b)).toEqual([{ t: 'chat', ai: nguoi[0]!.id, chu: 'Hàng thật' }]);
  expect(nghe(a)).toEqual(nghe(b));
  expect(nghe(c)).toEqual([]);
  d.gui({ t: 'vao', ma, hoSo: HS });
  expect(nghe(d)).toEqual([]);
  d.gui({ t: 'chat', chu: 'x'.repeat(500) });
  expect(nghe(b)[1]).toMatchObject({ chu: 'x'.repeat(120) });
  for (let i = 0; i < 6; i++) a.gui({ t: 'chat', chu: `câu ${i}` });
  expect(nghe(b)).toHaveLength(6);
  expect(a.hop.at(-1)).toMatchObject({ t: 'loi', mat: false });
  expect(a.dong).toEqual([]);
});
