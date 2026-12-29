/** Thông điệp giữa web và máy chủ. */
import type { ChenNhin, HanhDongChen } from './lac-chen.ts';
import type { DaiNhin, HanhDongDai } from './loi-dai.ts';
import type { BongNhin, HanhDongBong } from './luan-luu.ts';
import type { GianNhin, HanhDongGian } from './noi-gian.ts';
import { PHAI, PHAI_CO_NU, type Gioi, type HanhDong, type Phai, type SuKien, type VanNhin } from './kieu.ts';

export const TEN_TOI_DA = 16;
export const KHAU_NGU_TOI_DA = 50;
export const SO_DANG = 3;
export const CHAT_TOI_DA = 120;
export const LOI_TA_TOI_DA = 48;

export interface HoSo {
  ten: string;
  phai: Phai;
  gioi: Gioi;
  dang: number;
  khauNgu: string;
}
export interface ThanhVien extends HoSo {
  id: string;
  may: boolean;
  ketNoi: boolean;
}
/** `bai`: bí kíp và bóc phốt. `bong`: luân lưu. `chen`: lắc chén nói dóc. `gian`: nội gián trà quán. `dai`: lôi đài tỷ võ. */
export const CHE_DO = ['bai', 'chen', 'gian', 'dai', 'bong'] as const;
export type CheDo = (typeof CHE_DO)[number];
/** Trò nào ngồi quanh bàn trà; còn lại thì diễn ngoài sân. */
export const O_BAN_TRA: Record<CheDo, boolean> = { bai: true, chen: true, gian: true, dai: false, bong: false };
/** Phần một người được thấy của trận đang chơi, phân biệt bằng `tro`. */
export type TroNhin = BongNhin | ChenNhin | GianNhin | DaiNhin;
export type HanhDongTro = HanhDongBong | HanhDongChen | HanhDongGian | HanhDongDai;
export type GiaiDoan = 'cho' | 'ra_mat' | 'luat' | 'choi' | 'het';
export interface PhongNhin {
  ma: string;
  giaiDoan: GiaiDoan;
  chuPhong: string;
  /** Bàn kín không hiện ở trang chủ; ai có mã vẫn vào được. */
  kin: boolean;
  cheDo: CheDo;
  thanhVien: ThanhVien[];
  daBoQua: string[];
}

/** Một bàn trong danh sách ở trang chủ. */
export interface BanMo {
  ma: string;
  /** Tên chủ bàn. */
  chu: string;
  cheDo: CheDo;
  nguoi: Pick<ThanhVien, 'phai' | 'gioi' | 'may'>[];
  tinhTrang: 'moi' | 'du' | 'dang_choi';
}

export type LenMayChu =
  | { t: 'tao'; hoSo: HoSo }
  /** `tiep`: chính tab này đang ngồi ở bàn, thẻ được quyền thay kết nối cũ kể cả khi máy chủ tưởng nó còn sống. */
  | { t: 'vao'; ma: string; hoSo: HoSo; the?: string; tiep?: boolean }
  | { t: 'ho_so'; hoSo: HoSo }
  | { t: 'them_may' }
  | { t: 'bot_may'; id: string }
  | { t: 'moi_ra'; id: string }
  | { t: 'dat_kin'; kin: boolean }
  | { t: 'dat_che_do'; cheDo: CheDo }
  | { t: 'bat_dau' }
  | { t: 'bo_qua_canh' }
  | { t: 'hd'; hd: HanhDong }
  | { t: 'tro'; hd: HanhDongTro }
  | { t: 'choi_lai' }
  | { t: 've_phong' }
  | { t: 'chat'; chu: string }
  | { t: 'roi' }
  | { t: 'nhip' };

export type XuongWeb =
  | { t: 'chao'; toi: string; the: string; ma: string }
  /** `khoaMs`: còn bao lâu nữa mới được thao tác. `hanMs`: còn bao lâu nữa thì hết giờ. */
  | { t: 'cap_nhat'; phong: PhongNhin; van: VanNhin | null; tran: TroNhin | null; suKien: SuKien[]; khoaMs: number; hanMs: number | null }
  | { t: 'loi'; loi: string; mat?: boolean }
  /** Lời nói trong bàn. Máy chủ chuyển đi rồi quên, người vào sau không thấy. */
  | { t: 'chat'; ai: string; chu: string }
  /** Máy chủ hỏi còn đó không; web trả lại đúng như vậy. */
  | { t: 'nhip' };

const sach = (s: unknown, dai: number) =>
  typeof s === 'string' ? [...s.normalize('NFC').replace(/[\p{C}\s]+/gu, ' ').trim()].slice(0, dai).join('').trim() : '';

export const docChat = (chu: unknown) => sach(chu, CHAT_TOI_DA);
export const docLoiTa = (chu: unknown) => sach(chu, LOI_TA_TOI_DA);

/** Hồ sơ đến từ mạng: cắt gọn, bỏ ký tự điều khiển, luôn trả về giá trị dùng được. */
export function docHoSo(x: unknown): HoSo {
  const o = (typeof x === 'object' && x !== null ? x : {}) as Record<string, unknown>;
  const dang = typeof o.dang === 'number' ? o.dang : 0;
  const phai = PHAI.find((p) => p === o.phai) ?? PHAI[0];
  return {
    ten: sach(o.ten, TEN_TOI_DA) || 'Vô Danh',
    phai,
    gioi: o.gioi === 'nu' && PHAI_CO_NU.includes(phai) ? 'nu' : 'nam',
    dang: Number.isInteger(dang) && dang >= 0 && dang < SO_DANG ? dang : 0,
    khauNgu: sach(o.khauNgu, KHAU_NGU_TOI_DA),
  };
}
