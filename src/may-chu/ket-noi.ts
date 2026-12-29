/** Một kết nối của người chơi, dùng chung cho máy chủ Node (index.ts) và Cloudflare (cloudflare.ts). */
import { randomInt } from 'node:crypto';
import { docHoSo, type BanMo, type LenMayChu, type XuongWeb } from '../luat/giao-thuc.ts';
import { LoiLuat } from '../luat/van.ts';
import type { Phong } from './phong.ts';

const BO_HOANG_MS = 5 * 60_000;
export const GOI_TOI_DA = 4096;
const BAY_TOI_DA = 30;

export interface DuongDay {
  gui(m: XuongWeb): void;
  dong(ma: number, lyDo: string): void;
}
export interface SoPhong {
  /** Mở một bàn mới; ném LoiLuat khi hết chỗ. */
  tao(): Phong;
  tim(ma: string): Phong | undefined;
}

export function maMoi(): string {
  const CHU = 'ABCDEGHKLMNPQRSTUVXY';
  return Array.from({ length: 4 }, () => CHU[randomInt(CHU.length)]).join('');
}

/** Bàn không còn người thật nào ngồi, hoặc họ đã đi quá lâu. */
export const hetNguoi = (p: Phong) => p.nguoi.every((n) => n.may) || (p.trongTu !== null && Date.now() - p.trongTu > BO_HOANG_MS);

const THU_TU = { moi: 0, du: 1, dang_choi: 2 };
/** Bàn vào được đứng trước. */
export const xepBan = (ds: BanMo[]) => ds.toSorted((a, b) => THU_TU[a.tinhTrang] - THU_TU[b.tinhTrang]).slice(0, BAY_TOI_DA);

export function ketNoi(day: DuongDay, so: SoPhong): { nhan(chu: string): void; dut(): void } {
  let o: { phong: Phong; id: string } | null = null;
  let luot = 0;
  let moc = Date.now();
  const gui = (m: XuongWeb) => day.gui(m);
  return {
    nhan(chu) {
      if (Date.now() - moc > 1000) [moc, luot] = [Date.now(), 0];
      if (++luot > 30) return day.dong(1008, 'Gửi quá nhanh');
      let m: LenMayChu;
      try {
        m = JSON.parse(chu);
        if (typeof m !== 'object' || m === null) throw new Error();
      } catch {
        return day.dong(1007, 'Dữ liệu hỏng');
      }
      if (m.t === 'nhip') return;
      try {
        if (o) {
          if (m.t === 'ho_so') m.hoSo = docHoSo(m.hoSo);
          if ((m.t === 'hd' || m.t === 'tro') && (typeof m.hd !== 'object' || m.hd === null)) return;
          const { phong: p, id } = o;
          if (m.t === 'roi') o = null;
          p.nhan(id, m);
        } else if (m.t === 'tao') {
          const p = so.tao();
          o = { phong: p, id: p.vao(docHoSo(m.hoSo), undefined, gui) };
        } else if (m.t === 'vao') {
          const p = typeof m.ma === 'string' ? so.tim(m.ma.toUpperCase()) : undefined;
          if (!p) return gui({ t: 'loi', loi: m.tiep === true ? 'Bàn này đã giải tán.' : 'Không có bàn này. Kiểm tra lại mã nhé.', mat: true });
          o = { phong: p, id: p.vao(docHoSo(m.hoSo), typeof m.the === 'string' ? m.the : undefined, gui, m.tiep === true) };
        }
      } catch (e) {
        if (!(e instanceof LoiLuat)) {
          // Một gói tin lạ chỉ được làm hỏng kết nối của chính nó.
          console.error('Lệnh hỏng', m.t, e);
          return day.dong(1011, 'Lệnh hỏng');
        }
        gui({ t: 'loi', loi: e.message, mat: o === null });
      }
    },
    dut: () => o?.phong.matKetNoi(o.id, gui),
  };
}
