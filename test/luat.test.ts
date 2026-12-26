import { describe, expect, it } from 'vitest';
import { botNghi } from '../src/luat/bot.ts';
import { CHIEU, type HanhDong, type La, type LoaiLa, type SuKien, type Van } from '../src/luat/kieu.ts';
import { conSong, hanhDong, khongAiBoc, LoiLuat, nhinSuKien, nhinVan, roiVan, taoVan } from '../src/luat/van.ts';

function hat(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
let so = 0;
const la = (loai: LoaiLa): La => ({ id: `t${so++}`, loai });
/** Ván dựng tay: `tay` theo thứ tự a, b, c...; `chong` viết từ trang trên cùng xuống. */
function dung(tay: LoaiLa[][], chong: LoaiLa[]): Van {
  const ids = ['a', 'b', 'c', 'd', 'e'].slice(0, tay.length);
  const { van } = taoVan(ids, hat(1));
  van.nguoi.forEach((n, i) => (n.tay = tay[i]!.map(la)));
  van.chong = chong.map(la).reverse();
  van.luot = 'a';
  return van;
}
const ra = (van: Van, chieu: (typeof CHIEU)[number], mucTieu?: string): HanhDong => ({ k: 'ra_chieu', la: van.nguoi.find((n) => n.id === van.luot)!.tay[0]!.id, chieu, mucTieu });
const r = hat(7);
const co = (sk: SuKien[], k: SuKien['k']) => sk.filter((s) => s.k === k);

describe('chia bài', () => {
  it.each([3, 4, 5])('%i người: mỗi người 5 lá, đúng một Hộ Tâm Đan, chồng rút đúng công thức', (n) => {
    const { van } = taoVan(['a', 'b', 'c', 'd', 'e'].slice(0, n), hat(n));
    for (const p of van.nguoi) {
      expect(p.tay).toHaveLength(5);
      expect(p.tay.filter((l) => l.loai === 'dan')).toHaveLength(1);
      expect(p.tay.some((l) => l.loai === 'no')).toBe(false);
    }
    expect(van.chong).toHaveLength(32 - 4 * n + 1 + n - 1);
    expect(van.chong.filter((l) => l.loai === 'no')).toHaveLength(n - 1);
  });
});

describe('chém gió và bóc phốt', () => {
  it('không ai bóc: lá dỏm vẫn có tác dụng, và không ai được biết đó là lá dỏm', () => {
    const v = dung([['dom'], ['liec'], ['liec']], ['tay', 'no', 'no']);
    const sk = [...hanhDong(v, 'a', ra(v, 'chuon'), r), ...khongAiBoc(v, r)];
    expect(v.luot).toBe('b');
    expect(JSON.stringify([sk.map((s) => nhinSuKien(s, 'b')), nhinVan(v, 'b')])).not.toContain('dom');
  });
  it('bóc trúng: người chém gió luyện phạt, chiêu hỏng, đi tiếp lượt', () => {
    const v = dung([['dom'], ['liec'], ['liec']], ['tay', 'no', 'no']);
    hanhDong(v, 'a', ra(v, 'chuon'), r);
    const sk = hanhDong(v, 'b', { k: 'boc' }, r);
    expect(co(sk, 'rut')[0]).toMatchObject({ nguoi: 'a', phat: true });
    expect(v).toMatchObject({ luot: 'a', pha: { k: 'ra_chieu' } });
  });
  it('bóc trật: người bóc luyện phạt rồi chiêu vẫn có tác dụng', () => {
    const v = dung([['chuon'], ['liec'], ['liec']], ['tay', 'no', 'no']);
    hanhDong(v, 'a', ra(v, 'chuon'), r);
    const sk = hanhDong(v, 'c', { k: 'boc' }, r);
    expect(co(sk, 'rut')[0]).toMatchObject({ nguoi: 'c', phat: true });
    expect(v.luot).toBe('b');
  });
});

describe('bốn kiểu chết', () => {
  const chet = (sk: SuKien[]) => co(sk, 'chet')[0];
  it('tự luyện trúng: tẩu hỏa', () => {
    const v = dung([['dom'], ['dom'], ['dom']], ['no', 'no', 'tay']);
    expect(chet(hanhDong(v, 'a', { k: 'luyen' }, r))).toMatchObject({ kieu: 'tau_hoa', hungThu: [] });
    expect(v.luot).toBe('b');
  });
  it('chém gió bị bóc rồi nổ: hỏa khí, người bóc là hung thủ', () => {
    const v = dung([['dom'], ['dom'], ['dom']], ['no', 'no', 'tay']);
    hanhDong(v, 'a', ra(v, 'liec'), r);
    expect(chet(hanhDong(v, 'c', { k: 'boc' }, r))).toMatchObject({ nguoi: 'a', kieu: 'hoa_khi', hungThu: ['c'] });
    expect(v).toMatchObject({ luot: 'b', soLuot: 1 });
  });
  it('bóc trật rồi nổ: đấu kiếm với người bị nghi oan, chiêu vẫn có tác dụng', () => {
    const v = dung([['moi'], ['dom'], ['dom']], ['no', 'no', 'tay']);
    hanhDong(v, 'a', ra(v, 'moi'), r);
    expect(chet(hanhDong(v, 'b', { k: 'boc' }, r))).toMatchObject({ nguoi: 'b', kieu: 'dau_kiem', hungThu: ['a'] });
    expect(v).toMatchObject({ luot: 'c', soLuot: 2 });
  });
  it('bị ép 2 lượt rồi nổ: hội đồng', () => {
    const v = dung([['moi'], ['dom'], ['dom']], ['no', 'no', 'tay']);
    hanhDong(v, 'a', ra(v, 'moi'), r);
    khongAiBoc(v, r);
    expect(chet(hanhDong(v, 'b', { k: 'luyen' }, r))).toMatchObject({ kieu: 'hoi_dong', hungThu: ['a', 'c'] });
  });
});

describe('Hộ Tâm Đan', () => {
  it('nhét lại đúng chỗ và không ai khác biết chỗ đó', () => {
    const v = dung([['dan'], ['dom'], ['dom']], ['no', 'tay', 'no']);
    hanhDong(v, 'a', { k: 'luyen' }, r);
    expect(nhinVan(v, 'b').pha).toEqual({ k: 'nhet', nguoi: 'a' });
    const sk = hanhDong(v, 'a', { k: 'nhet', viTri: 1 }, r);
    expect([...v.chong].reverse().map((l) => l.loai)).toEqual(['tay', 'no', 'no']);
    expect(co(sk, 'nhet_xong')[0]).toEqual({ k: 'nhet_xong', nguoi: 'a' });
    expect(v.luot).toBe('b');
  });
  it('vị trí 0 là trang trên cùng, vị trí cuối là đáy; ngoài khoảng thì từ chối', () => {
    for (const [viTri, mong] of [[0, 'no,tay,lat'], [2, 'tay,lat,no']] as const) {
      const v = dung([['dan'], ['dom'], ['dom']], ['no', 'tay', 'lat']);
      hanhDong(v, 'a', { k: 'luyen' }, r);
      expect(() => hanhDong(v, 'a', { k: 'nhet', viTri: 9 }, r)).toThrow(LoiLuat);
      hanhDong(v, 'a', { k: 'nhet', viTri }, r);
      expect([...v.chong].reverse().map((l) => l.loai).join()).toBe(mong);
    }
  });
});

describe('đi 2 lượt', () => {
  it('Chuồn chỉ thoát 1 lượt, Mời thoát hết và không cộng dồn', () => {
    const v = dung([['moi'], ['chuon', 'moi'], ['dom']], ['tay', 'no', 'no']);
    hanhDong(v, 'a', ra(v, 'moi'), r);
    khongAiBoc(v, r);
    expect(v).toMatchObject({ luot: 'b', soLuot: 2 });
    hanhDong(v, 'b', ra(v, 'chuon'), r);
    khongAiBoc(v, r);
    expect(v).toMatchObject({ luot: 'b', soLuot: 1, biEp: true });
    hanhDong(v, 'b', ra(v, 'moi'), r);
    khongAiBoc(v, r);
    expect(v).toMatchObject({ luot: 'c', soLuot: 2 });
  });
});

describe('chặn gian lận', () => {
  it('sai lượt, lá không có, chọn chính mình, tự bóc mình, oan hồn ra tay', () => {
    const v = dung([['dom'], ['dom'], []], ['tay', 'no', 'no']);
    for (const [id, hd] of [
      ['b', { k: 'luyen' }], ['a', { k: 'ra_chieu', la: 'x', chieu: 'liec' }], ['a', ra(v, 'tay', 'a')], ['a', ra(v, 'tay', 'c')],
      ['a', { ...ra(v, 'liec'), chieu: 'dan' }], ['b', { k: 'boc' }], ['a', { k: 'nhet', viTri: 0 }],
    ] as [string, HanhDong][]) expect(() => hanhDong(v, id, hd, r)).toThrow(LoiLuat);
    hanhDong(v, 'a', ra(v, 'liec'), r);
    expect(() => hanhDong(v, 'a', { k: 'boc' }, r)).toThrow(LoiLuat);
    v.nguoi[1]!.song = false;
    expect(() => hanhDong(v, 'b', { k: 'boc' }, r)).toThrow(LoiLuat);
  });
  it('chỉ người trong cuộc thấy lá vừa rút, vừa liếc, vừa bị lấy', () => {
    const x = la('dan');
    expect(nhinSuKien({ k: 'rut', nguoi: 'a', phat: false, la: x }, 'b')).toMatchObject({ la: null });
    expect(nhinSuKien({ k: 'liec', nguoi: 'a', la: [x] }, 'b')).toMatchObject({ la: null });
    expect(nhinSuKien({ k: 'lay', nguoi: 'a', tu: 'b', la: x }, 'c')).toMatchObject({ la: null });
    expect(nhinSuKien({ k: 'lay', nguoi: 'a', tu: 'b', la: x }, 'b')).toMatchObject({ la: x });
  });
});

it('3.000 ván bot có người bỏ ván giữa chừng: không kẹt, không cạn, luôn đủ trang sai', () => {
  for (let i = 0; i < 3000; i++) {
    const rng = hat(i);
    const { van } = taoVan(['a', 'b', 'c', 'd', 'e'].slice(0, 3 + (i % 3)), rng);
    let buoc = 0;
    let daRa = 0;
    while (van.pha.k !== 'het') {
      if (++buoc > 1500) throw new Error(`ván ${i} bị kẹt`);
      const giu = van.pha.k === 'nhet' ? 1 : 0;
      // So thẳng thay vì expect(): vòng này chạy hàng trăm nghìn lần.
      const trangSai = van.chong.filter((l) => l.loai === 'no').length + giu;
      if (trangSai !== conSong(van).length - 1) throw new Error(`ván ${i} bước ${buoc}: ${trangSai} trang sai cho ${conSong(van).length} người`);
      if (rng() < 0.004) {
        const s = conSong(van);
        roiVan(van, s[Math.floor(rng() * s.length)]!.id, rng);
        continue;
      }
      const luot = van.luot;
      const pha = van.pha.k;
      const hd = conSong(van).map((n) => [n.id, botNghi(nhinVan(van, n.id), [], daRa, rng)] as const).filter((x) => x[1]);
      if (pha === 'cho_boc') {
        const b = hd.find((x) => x[1]!.k === 'boc');
        if (b) hanhDong(van, b[0], b[1]!, rng);
        else khongAiBoc(van, rng);
      } else {
        if (hd.length !== 1) throw new Error(`ván ${i} bước ${buoc}: ${hd.length} người đòi đi`);
        if (hd[0]![1]!.k === 'ra_chieu') daRa++;
        hanhDong(van, hd[0]![0], hd[0]![1]!, rng);
      }
      if (van.luot !== luot) daRa = 0;
    }
    expect(conSong(van)).toHaveLength(1);
  }
});
