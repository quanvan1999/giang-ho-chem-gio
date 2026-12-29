/** Kết nối máy chủ, giữ trạng thái, và phát sự kiện theo đúng nhịp. */
import { useSyncExternalStore } from 'react';
import { docHoSo, type BanMo, type HoSo, type LenMayChu, type PhongNhin, type TroNhin, type XuongWeb } from '../luat/giao-thuc.ts';
import type { Phai, SuKien, VanNhin } from '../luat/kieu.ts';
import { thoiLuong } from '../luat/nhip.ts';
import { tieng } from './am-thanh.ts';
import { luuDai, luuTab } from './luu.ts';

/** Một câu đã nói. Giữ kèm tên và phái, vì người nói có thể rời bàn trước. */
export interface TinChat {
  so: number;
  ai: string;
  ten: string;
  phai: Phai;
  chu: string;
  /** Bong bóng tắt lúc nào, theo performance.now(). */
  den: number;
}
export const BONG_MS = 5000;
const CHAT_GIU = 100;

export interface TrangThai {
  noi: 'nghi' | 'dang' | 'mo' | 'mat';
  toi: string;
  phong: PhongNhin | null;
  van: VanNhin | null;
  /** Trận của trò khác, khi bàn không đánh bài. */
  tran: TroNhin | null;
  /** Mốc theo performance.now(). */
  hanDen: number | null;
  khoaDen: number;
  canh: { sk: SuKien; so: number; den: number } | null;
  loi: string | null;
  chat: TinChat[];
  /** Máy không dựng được 3D: vẽ bằng tranh cắt giấy. */
  khong3D: boolean;
  /** Phần sân khấu 3D đã tải về, 0 đến 1. */
  daTai: number;
  /** Phòng chờ: khoảng trống giữa hai bảng (px từ mép trên), để máy quay đặt nhân vật lọt vào đó. */
  khoangCho: { tren: number; duoi: number };
}
type CapNhat = Extract<XuongWeb, { t: 'cap_nhat' }>;

let tt: TrangThai = { noi: 'nghi', toi: '', phong: null, van: null, tran: null, hanDen: null, khoaDen: 0, canh: null, loi: null, chat: [], khong3D: false, daTai: 0, khoangCho: { tren: 0, duoi: 0 } };
const nghe = new Set<() => void>();
const ngheCanh = new Set<(sk: SuKien, tt: TrangThai) => void>();
export const lay = () => tt;
const dat = (moi: Partial<TrangThai>) => {
  tt = { ...tt, ...moi };
  for (const f of nghe) f();
};
export const baoKhong3D = (khong3D: boolean) => dat({ khong3D });
export const baoKhoangCho = (tren: number, duoi: number) => {
  if (tren !== tt.khoangCho.tren || duoi !== tt.khoangCho.duoi) dat({ khoangCho: { tren, duoi } });
};
export const baoDaTai = (daTai: number) => dat({ daTai });
export const dangKy = (f: () => void) => (nghe.add(f), () => void nghe.delete(f));
export const khiCoCanh = (f: (sk: SuKien, tt: TrangThai) => void) => (ngheCanh.add(f), () => void ngheCanh.delete(f));
/** Người đang phải làm gì đó: bình thường là người giữ lượt, còn lúc luyện (kể cả luyện phạt) là người đang rút trang. */
export function dangLam({ canh, van }: Pick<TrangThai, 'canh' | 'van'>): string {
  const sk = canh?.sk;
  return sk?.k === 'rut' || sk?.k === 'trung_no' ? sk.nguoi : (van?.luot ?? '');
}
export const useKho = () => useSyncExternalStore(dangKy, lay);

// ---- Hồ sơ và thẻ vào lại ----

export function docHoSoLuu(): HoSo | null {
  const s = luuDai.getItem('ghcg-ho-so');
  if (!s) return null;
  try {
    return docHoSo(JSON.parse(s));
  } catch {
    return null; // bản lưu hỏng thì coi như người mới
  }
}
export const luuHoSo = (h: HoSo) => luuDai.setItem('ghcg-ho-so', JSON.stringify(h));
// sessionStorage để mỗi tab là một người; localStorage để điện thoại tắt tab vẫn vào lại được.
const docThe = (ma: string) => luuTab.getItem(`ghcg-the-${ma}`) ?? luuDai.getItem(`ghcg-the-${ma}`) ?? undefined;
function luuThe(ma: string, the: string): void {
  luuTab.setItem(`ghcg-the-${ma}`, the);
  luuDai.setItem(`ghcg-the-${ma}`, the);
}

// ---- Mạng ----

let ws: WebSocket | null = null;
let hen: number | undefined;
let lanThu = 0;
let toiMoi = '';

/** Trả về false khi đang mất mạng, để nút bấm không tưởng là đã gửi. */
export function gui(m: LenMayChu): boolean {
  if (ws?.readyState !== WebSocket.OPEN) return false;
  ws.send(JSON.stringify(m));
  return true;
}

/** Web và máy chủ có thể ở hai nơi: bản đưa lên mạng ghi địa chỉ máy chủ lúc dựng, bản chạy tại nhà thì cùng một chỗ. */
const MAY_CHU = import.meta.env.VITE_MAY_CHU || `${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}`;
export async function taiDsBan(ngat: AbortSignal): Promise<BanMo[]> {
  const r = await fetch(`${MAY_CHU.replace(/^ws/, 'http')}/ds-ban`, { signal: ngat });
  if (!r.ok) throw new Error(`Danh sách bàn: ${r.status}`);
  return (await r.json()) as BanMo[];
}
/** Thư mục chứa trang, vì trang có thể không nằm ở gốc tên miền. */
const GOC = location.pathname.replace(/[^/]*$/, '');
/** Mã bàn nằm sau dấu #: nơi chứa web có thể chuyển hướng và làm rơi phần ?…, còn phần này trình duyệt tự giữ. */
const linkBan = (ma: string) => `${GOC}#${ma}`;
export const linkMoi = (ma: string) => location.origin + linkBan(ma);

/** `ma`: bàn muốn vào, để máy chủ đưa thẳng tới đúng bàn; bỏ trống là mở bàn mới. */
function noi(chao: () => LenMayChu, ma?: string): void {
  window.clearTimeout(hen);
  const cu = ws;
  dat({ noi: 'dang' });
  const w = new WebSocket(`${MAY_CHU}/ws${ma ? `?ban=${encodeURIComponent(ma)}` : ''}`);
  ws = w;
  w.onopen = () => (gui(chao()), cu?.close());
  w.onmessage = (e) => ws === w && nhan(JSON.parse(e.data as string) as XuongWeb);
  w.onclose = () => {
    if (ws !== w) return;
    ws = null;
    if (!tt.phong) {
      dat({ noi: 'nghi' });
      return baoLoi('Không nối được máy chủ. Thử lại nhé.');
    }
    dat({ noi: 'mat' });
    hen = window.setTimeout(noiLai, Math.min(5000, 500 * 2 ** lanThu++));
  };
}

/** Về lại đúng chỗ đang ngồi bằng một kết nối mới. */
function noiLai(): void {
  if (!tt.phong) return;
  const { ma } = tt.phong;
  noi(() => ({ t: 'vao', ma, hoSo: docHoSoLuu()!, the: docThe(ma), tiep: true }), ma);
}

/** Tải lại trang giữa chừng: tab này còn thẻ của bàn trên đường dẫn thì vào thẳng. */
export function tuVaoLai(): void {
  const ma = maTuLink();
  const hoSo = docHoSoLuu();
  const the = luuTab.getItem(`ghcg-the-${ma}`);
  if (hoSo && the) noi(() => ({ t: 'vao', ma, hoSo, the, tiep: true }), ma);
}

/** Vừa tải lại trang và đang nối về ghế cũ, chưa phải lúc hiện trang chủ. */
export const dangVeBan = () => tt.noi === 'dang' && !tt.phong && luuTab.getItem(`ghcg-the-${maTuLink()}`) !== null;

// Đổi mạng hay mở lại điện thoại: kết nối cũ có thể đã chết mà trình duyệt chưa hay, nên nối mới luôn.
const NGU_LAU_MS = 15_000;
let anTu = 0;
window.addEventListener('online', noiLai);
window.addEventListener('offline', () => {
  if (!tt.phong) return;
  const cu = ws;
  ws = null;
  cu?.close();
  dat({ noi: 'mat' });
});
document.addEventListener('visibilitychange', () => {
  if (document.hidden) anTu = Date.now();
  else if (Date.now() - anTu > NGU_LAU_MS) noiLai();
});
// Dán link bàn khác vào tab đang mở thì trình duyệt không tự tải lại trang.
window.addEventListener('hashchange', () => location.reload());
export const maTuLink = () => /^#([a-z]{4})$/i.exec(location.hash)?.[1]?.toUpperCase() ?? '';
export const taoBan = (hoSo: HoSo) => (luuHoSo(hoSo), noi(() => ({ t: 'tao', hoSo })));
export const vaoBan = (ma: string, hoSo: HoSo) => (luuHoSo(hoSo), noi(() => ({ t: 'vao', ma, hoSo, the: docThe(ma) }), ma));

export function roiBan(): void {
  gui({ t: 'roi' });
  if (tt.phong) {
    luuTab.removeItem(`ghcg-the-${tt.phong.ma}`);
    luuDai.removeItem(`ghcg-the-${tt.phong.ma}`);
  }
  const w = ws;
  ws = null;
  w?.close();
  boDien();
  history.replaceState(null, '', GOC);
  dat({ noi: 'nghi', phong: null, van: null, tran: null, canh: null, hanDen: null, khoaDen: 0, loi: null, chat: [] });
}

let henLoi: number | undefined;
export function baoLoi(loi: string): void {
  dat({ loi });
  window.clearTimeout(henLoi);
  henLoi = window.setTimeout(() => dat({ loi: null }), 3500);
}

let soTin = 0;
function ngheNoi({ ai, chu }: Extract<XuongWeb, { t: 'chat' }>): void {
  const n = tt.phong?.thanhVien.find((t) => t.id === ai);
  if (!n) return;
  if (ai !== tt.toi) tieng.tin();
  dat({ chat: [...tt.chat, { so: ++soTin, ai, ten: n.ten, phai: n.phai, chu, den: performance.now() + BONG_MS }].slice(-CHAT_GIU) });
}

function nhan(m: XuongWeb): void {
  if (m.t === 'nhip') return void gui(m);
  if (m.t === 'loi') {
    if (m.mat) {
      const w = ws;
      ws = null;
      w?.close();
      boDien();
      history.replaceState(null, '', GOC);
      dat({ noi: 'nghi', phong: null, van: null, tran: null, canh: null, hanDen: null, khoaDen: 0, chat: [] });
    }
    return baoLoi(m.loi);
  }
  if (m.t === 'chat') return ngheNoi(m);
  if (m.t === 'chao') {
    lanThu = 0;
    luuThe(m.ma, m.the);
    history.replaceState(null, '', linkBan(m.ma));
    toiMoi = m.toi;
    if (tt.phong && toiMoi !== tt.toi) boDien(); // mất ghế cũ, vào lại như người mới
    return dat({ noi: 'mo' });
  }
  const nay = performance.now();
  const khoaDen = nay + m.khoaMs;
  const hanDen = m.hanMs === null ? null : nay + m.hanMs;
  // Danh tính mới chỉ có hiệu lực cùng danh sách người có mình trong đó.
  if (toiMoi !== tt.toi) dat({ toi: toiMoi, phong: m.phong, van: m.van, tran: m.tran, canh: null, hanDen, khoaDen });
  if (m.suKien.length === 0) {
    // Máy chủ đã mở khóa mà máy này còn đang diễn: bỏ hết phần dở, nhảy tới trạng thái mới nhất.
    if (m.khoaMs === 0 && dangDien) {
      hang = [];
      nhay = true;
      cat?.();
    }
    // Không có gì để diễn: chỉ cập nhật ngay nếu không cắt ngang cảnh đang chạy.
    if (hang.length > 0 || dangDien) hang.push({ m, batDau: nay, hanDen, khoaDen });
    else dat({ phong: m.phong, van: m.van, tran: m.tran, hanDen, khoaDen });
    if (tt.phong) dat({ phong: { ...tt.phong, daBoQua: m.phong.daBoQua, thanhVien: m.phong.thanhVien }, khoaDen: Math.min(tt.khoaDen, khoaDen) });
    return;
  }
  hang.push({ m, batDau: nay, hanDen, khoaDen });
  void dien();
}

// ---- Diễn sự kiện ----

let hang: { m: CapNhat; batDau: number; hanDen: number | null; khoaDen: number }[] = [];
let dangDien = false;
let nhay = false;
/** Rời bàn hay đổi ghế là sang phiên mới: vòng diễn của phiên cũ tự dừng, không ghi đè trạng thái. */
let phien = 0;
function boDien(): void {
  phien++;
  hang = [];
  dangDien = nhay = false;
  cat?.();
}
let soCanh = 0;
let cat: (() => void) | null = null;

const ngu = (ms: number) =>
  new Promise<void>((xong) => {
    const h = window.setTimeout(xong, ms);
    cat = () => (window.clearTimeout(h), xong());
  });
/** Bỏ qua cảnh đang diễn ở máy này. */
export const catCanh = () => cat?.();

async function dien(): Promise<void> {
  if (dangDien) return;
  dangDien = true;
  const cuaToi = phien;
  for (let muc = hang.shift(); muc; muc = hang.shift()) {
    const { m, batDau, hanDen, khoaDen } = muc;
    nhay = false;
    // Lá vừa đánh phải rời tay ngay, còn các thay đổi khác chờ diễn xong.
    const ngay = m.suKien[0]?.k === 'ra_chieu' || m.suKien[0]?.k === 'chia';
    // Ván vừa kết thúc: giữ bàn chơi trên màn hình cho đến khi diễn xong cảnh cuối.
    const giaiDoan = m.phong.giaiDoan === 'het' ? 'choi' : m.phong.giaiDoan;
    dat({ phong: { ...m.phong, giaiDoan }, hanDen, khoaDen, ...(ngay || !tt.van ? { van: m.van } : {}) });
    let moc = batDau;
    for (const sk of m.suKien) {
      moc += thoiLuong(sk);
      const con = moc - performance.now();
      if (con <= 60) continue; // máy này bị trễ, đuổi cho kịp cả bàn
      dat({ canh: { sk, so: ++soCanh, den: moc } });
      for (const f of ngheCanh) f(sk, tt);
      await ngu(Math.min(con, thoiLuong(sk)));
      if (phien !== cuaToi) return;
      if (nhay) break;
      // Hết cảnh là thành oan hồn ngay, không ngồi lại bàn thêm một nhịp chờ các sự kiện sau.
      if (sk.k === 'chet' && tt.van) dat({ van: { ...tt.van, nguoi: tt.van.nguoi.map((n) => (n.id === sk.nguoi ? { ...n, soLa: 0, song: false } : n)) } });
    }
    dat({ canh: null, van: m.van, tran: m.tran, phong: m.phong, hanDen, khoaDen });
  }
  dangDien = false;
}
