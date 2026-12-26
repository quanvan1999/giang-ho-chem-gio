/** Luật Giang Hồ Chém Gió. Thuần dữ liệu: không đồng hồ, không mạng. Xem docs/luat-choi.md. */
import {
  CHIEU,
  type Chieu,
  type HanhDong,
  type KieuChet,
  type La,
  type LoaiLa,
  type NguoiChoi,
  type Sau,
  type SuKien,
  type Van,
  type VanNhin,
} from './kieu.ts';

export const SO_LA: Record<Exclude<LoaiLa, 'no' | 'dan'>, number> = { chuon: 5, moi: 4, liec: 5, lat: 3, tay: 5, dom: 10 };
export const SO_CAU_CHET = 3;
export type NgauNhien = () => number;

/** Người chơi làm điều luật không cho phép. Máy chủ báo lại cho đúng người đó. */
export class LoiLuat extends Error {}

const nguyen = (rng: NgauNhien, n: number) => Math.floor(rng() * n);

function xao<T>(ds: T[], rng: NgauNhien): void {
  for (let i = ds.length - 1; i > 0; i--) {
    const j = nguyen(rng, i + 1);
    [ds[i], ds[j]] = [ds[j]!, ds[i]!];
  }
}

export function taoVan(ids: string[], rng: NgauNhien): { van: Van; suKien: SuKien[] } {
  if (ids.length < 3 || ids.length > 5 || new Set(ids).size !== ids.length) throw new LoiLuat('Cần 3 đến 5 người.');
  // Số hiệu lá là ngẫu nhiên: nếu đánh số theo loại thì nhìn số hiệu là biết lá.
  const soHieu = Array.from({ length: 42 }, (_, i) => `la${i}`);
  xao(soHieu, rng);
  const tao = (loai: LoaiLa): La => ({ id: soHieu.pop()!, loai });

  const kho = Object.entries(SO_LA).flatMap(([loai, n]) => Array.from({ length: n }, () => tao(loai as LoaiLa)));
  xao(kho, rng);
  const nguoi: NguoiChoi[] = ids.map((id) => ({ id, song: true, tay: [...kho.splice(-4), tao('dan')] }));
  const chong = [...kho, tao('dan'), ...ids.slice(1).map(() => tao('no'))];
  xao(chong, rng);

  const luot = ids[nguyen(rng, ids.length)]!;
  const trong = () => ({ chemGio: 0, biBoc: 0, thoatTot: 0, bocTrung: 0, bocTrat: 0, dan: 0 });
  const van: Van = {
    nguoi,
    chong,
    liec: null,
    luot,
    soLuot: 1,
    biEp: false,
    pha: { k: 'ra_chieu' },
    thongKe: Object.fromEntries(ids.map((id) => [id, trong()])),
  };
  return { van, suKien: [{ k: 'chia' }, { k: 'luot', nguoi: luot, so: 1, biEp: false }] };
}

export const conSong = (van: Van) => van.nguoi.filter((n) => n.song);

function lay(van: Van, id: string): NguoiChoi {
  const n = van.nguoi.find((x) => x.id === id);
  if (!n) throw new LoiLuat('Người này không có trong ván.');
  return n;
}

function nguoiKe(van: Van, id: string): string {
  const i = van.nguoi.findIndex((n) => n.id === id);
  for (let b = 1; b <= van.nguoi.length; b++) {
    const n = van.nguoi[(i + b) % van.nguoi.length]!;
    if (n.song) return n.id;
  }
  throw new Error('Không còn ai sống');
}

function toiLuot(van: Van, id: string, so: number, biEp: boolean, sk: SuKien[]): void {
  van.luot = id;
  van.soLuot = so;
  van.biEp = biEp;
  van.pha = { k: 'ra_chieu' };
  sk.push({ k: 'luot', nguoi: id, so, biEp });
}

function xongMotLuot(van: Van, sk: SuKien[]): void {
  if (van.soLuot > 1) toiLuot(van, van.luot, van.soLuot - 1, van.biEp, sk);
  else toiLuot(van, nguoiKe(van, van.luot), 1, false, sk);
}

/** Loại một người. Trả về true nếu ván đã xong. */
function loai(van: Van, id: string, sk: SuKien[]): boolean {
  const n = lay(van, id);
  n.song = false;
  n.tay = [];
  const con = conSong(van);
  if (con.length > 1) return false;
  van.pha = { k: 'het', thang: con[0]!.id };
  sk.push({ k: 'het', thang: con[0]!.id });
  return true;
}

function lamTiep(van: Van, sau: Sau, rng: NgauNhien, sk: SuKien[]): void {
  // Người đang đi có thể vừa nổ vì luyện phạt: lượt hết, người kế đi như thường.
  if (!lay(van, van.luot).song) return toiLuot(van, nguoiKe(van, van.luot), 1, false, sk);
  if (sau.k === 'ket_luot') return xongMotLuot(van, sk);
  if (sau.k === 'tiep') {
    van.pha = { k: 'ra_chieu' };
    return;
  }
  tacDung(van, sau.chieu, sau.mucTieu, rng, sk);
}

function tacDung(van: Van, chieu: Chieu, mucTieu: string | null, rng: NgauNhien, sk: SuKien[]): void {
  const p = van.luot;
  van.pha = { k: 'ra_chieu' };
  switch (chieu) {
    case 'chuon':
      sk.push({ k: 'thoat', nguoi: p, chieu });
      return xongMotLuot(van, sk);
    case 'moi':
      sk.push({ k: 'thoat', nguoi: p, chieu });
      return toiLuot(van, nguoiKe(van, p), 2, true, sk);
    case 'liec':
      van.liec = { nguoi: p, la: van.chong.slice(-3).reverse() };
      sk.push({ k: 'liec', ...van.liec });
      return;
    case 'lat':
      xao(van.chong, rng);
      van.liec = null;
      sk.push({ k: 'tron', nguoi: p });
      return;
    case 'tay': {
      const q = van.nguoi.find((n) => n.id === mucTieu);
      // Mục tiêu có thể vừa nổ hoặc vừa hết bài khi bóc phốt trật.
      if (!q?.song || q.tay.length === 0) {
        sk.push({ k: 'hut', nguoi: p, chieu });
        return;
      }
      const la = q.tay.splice(nguyen(rng, q.tay.length), 1)[0]!;
      lay(van, p).tay.push(la);
      sk.push({ k: 'lay', nguoi: p, tu: q.id, la });
    }
  }
}

function luyen(van: Van, id: string, phat: boolean, chet: { kieu: KieuChet; hungThu: string[] }, sau: Sau, rng: NgauNhien, sk: SuKien[]): void {
  const n = lay(van, id);
  const la = van.chong.pop();
  van.liec = null;
  if (!la) throw new Error('Bí kíp cạn khi ván chưa xong');
  if (la.loai !== 'no') {
    n.tay.push(la);
    sk.push({ k: 'rut', nguoi: id, phat, la });
    return lamTiep(van, sau, rng, sk);
  }
  const dan = n.tay.findIndex((x) => x.loai === 'dan');
  sk.push({ k: 'trung_no', nguoi: id, phat, coDan: dan >= 0 });
  if (dan >= 0) {
    n.tay.splice(dan, 1);
    van.thongKe[id]!.dan++;
    van.pha = { k: 'nhet', nguoi: id, la, sau };
    return;
  }
  sk.push({ k: 'chet', nguoi: id, ...chet, cau: nguyen(rng, SO_CAU_CHET) });
  if (!loai(van, id, sk)) lamTiep(van, sau, rng, sk);
}

export function hanhDong(van: Van, id: string, hd: HanhDong, rng: NgauNhien): SuKien[] {
  const sk: SuKien[] = [];
  const n = lay(van, id);
  if (!n.song) throw new LoiLuat('Oan hồn chỉ được đứng xem.');
  const pha = van.pha;

  switch (hd.k) {
    case 'ra_chieu': {
      if (pha.k !== 'ra_chieu' || van.luot !== id) throw new LoiLuat('Chưa đến lượt bạn.');
      if (!CHIEU.includes(hd.chieu)) throw new LoiLuat('Không có chiêu này.');
      const i = n.tay.findIndex((l) => l.id === hd.la);
      if (i < 0) throw new LoiLuat('Bạn không có lá này.');
      let mucTieu: string | null = null;
      if (hd.chieu === 'tay') {
        const q = van.nguoi.find((x) => x.id === hd.mucTieu);
        if (!q?.song || q.id === id || q.tay.length === 0) throw new LoiLuat('Chọn một người còn bài.');
        mucTieu = q.id;
      }
      const la = n.tay.splice(i, 1)[0]!;
      if (la.loai !== hd.chieu) van.thongKe[id]!.chemGio++;
      van.pha = { k: 'cho_boc', la, chieu: hd.chieu, mucTieu, daBo: [] };
      sk.push({ k: 'ra_chieu', nguoi: id, chieu: hd.chieu, mucTieu });
      return sk;
    }
    case 'bo_qua': {
      if (pha.k !== 'cho_boc' || van.luot === id) throw new LoiLuat('Không có gì để bỏ qua.');
      if (!pha.daBo.includes(id)) pha.daBo.push(id);
      return sk;
    }
    case 'boc': {
      if (pha.k !== 'cho_boc') throw new LoiLuat('Chậm tay mất rồi.');
      if (van.luot === id) throw new LoiLuat('Không ai tự bóc phốt mình.');
      const bi = van.luot;
      const that = pha.la.loai === pha.chieu;
      sk.push({ k: 'boc', nguoi: id, bi, chieu: pha.chieu, la: pha.la.loai, that });
      if (that) {
        van.thongKe[id]!.bocTrat++;
        luyen(van, id, true, { kieu: 'dau_kiem', hungThu: [bi] }, { k: 'tac_dung', chieu: pha.chieu, mucTieu: pha.mucTieu }, rng, sk);
      } else {
        van.thongKe[id]!.bocTrung++;
        van.thongKe[bi]!.biBoc++;
        luyen(van, bi, true, { kieu: 'hoa_khi', hungThu: [id] }, { k: 'tiep' }, rng, sk);
      }
      return sk;
    }
    case 'luyen': {
      if (pha.k !== 'ra_chieu' || van.luot !== id) throw new LoiLuat('Chưa đến lượt bạn.');
      const khac = van.nguoi.filter((x) => x.song && x.id !== id).map((x) => x.id);
      luyen(van, id, false, van.biEp ? { kieu: 'hoi_dong', hungThu: khac } : { kieu: 'tau_hoa', hungThu: [] }, { k: 'ket_luot' }, rng, sk);
      return sk;
    }
    case 'nhet': {
      if (pha.k !== 'nhet' || pha.nguoi !== id) throw new LoiLuat('Bạn không cầm trang sai nào.');
      if (!Number.isInteger(hd.viTri) || hd.viTri < 0 || hd.viTri > van.chong.length) throw new LoiLuat('Vị trí không hợp lệ.');
      // viTri 0 là trang trên cùng.
      van.chong.splice(van.chong.length - hd.viTri, 0, pha.la);
      van.liec = null;
      sk.push({ k: 'nhet_xong', nguoi: id });
      lamTiep(van, pha.sau, rng, sk);
      return sk;
    }
    default:
      throw new LoiLuat('Không có nước đi này.');
  }
}

/** Hết giờ mà không ai bóc: chiêu có tác dụng, lá úp bỏ đi không cho xem. */
export function khongAiBoc(van: Van, rng: NgauNhien): SuKien[] {
  const pha = van.pha;
  if (pha.k !== 'cho_boc') throw new LoiLuat('Không có chiêu nào đang chờ.');
  if (pha.la.loai !== pha.chieu) van.thongKe[van.luot]!.thoatTot++;
  const sk: SuKien[] = [{ k: 'khong_boc', nguoi: van.luot, chieu: pha.chieu }];
  tacDung(van, pha.chieu, pha.mucTieu, rng, sk);
  return sk;
}

/** Một người bỏ ván hẳn. Bớt một trang sai để số trang sai luôn bằng số người sống trừ 1. */
export function roiVan(van: Van, id: string, rng: NgauNhien): SuKien[] {
  const n = lay(van, id);
  const sk: SuKien[] = [];
  if (!n.song || van.pha.k === 'het') return sk;
  sk.push({ k: 'roi', nguoi: id });
  const pha = van.pha;
  if (pha.k === 'nhet' && pha.nguoi === id) {
    // Trang sai trên tay người đó rời ván cùng họ.
    if (!loai(van, id, sk)) lamTiep(van, pha.sau, rng, sk);
    return sk;
  }
  const i = van.chong.findLastIndex((l) => l.loai === 'no');
  van.liec = null;
  if (i >= 0) van.chong.splice(i, 1);
  else if (pha.k !== 'nhet') throw new Error('Thiếu trang sai trong bí kíp');
  if (loai(van, id, sk)) return sk;
  if (pha.k === 'cho_boc') pha.daBo = pha.daBo.filter((x) => x !== id);
  if (van.luot === id && pha.k !== 'nhet') toiLuot(van, nguoiKe(van, id), 1, false, sk);
  return sk;
}

export function nhinVan(van: Van, toi: string): VanNhin {
  const p = van.pha;
  return {
    toi,
    tay: van.nguoi.find((n) => n.id === toi)?.tay ?? [],
    liec: van.liec?.nguoi === toi ? van.liec.la : null,
    nguoi: van.nguoi.map((n) => ({ id: n.id, soLa: n.tay.length, song: n.song })),
    soTrang: van.chong.length,
    luot: van.luot,
    soLuot: van.soLuot,
    biEp: van.biEp,
    pha:
      p.k === 'cho_boc'
        ? { k: p.k, nguoi: van.luot, chieu: p.chieu, mucTieu: p.mucTieu, daBo: p.daBo }
        : p.k === 'nhet'
          ? { k: p.k, nguoi: p.nguoi }
          : p,
    thongKe: p.k === 'het' ? van.thongKe : null,
  };
}

/** Che những gì người này không được biết. */
export function nhinSuKien(sk: SuKien, toi: string): SuKien {
  switch (sk.k) {
    case 'liec':
    case 'rut':
      return sk.nguoi === toi ? sk : { ...sk, la: null };
    case 'lay':
      return sk.nguoi === toi || sk.tu === toi ? sk : { ...sk, la: null };
    default:
      return sk;
  }
}
