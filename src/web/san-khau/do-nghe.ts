/** Những gì SanKhau cho các trò mượn: lịch diễn, hạt, nhân vật, máy quay. */
import * as THREE from 'three';
import type { SuKien } from '../../luat/kieu.ts';
import type { TrangThai } from '../kho.ts';
import type { HieuUng } from './hat.ts';
import type { NhanVat } from './nhan-vat.ts';
import type { Em, LichDien } from './nhip-dien.ts';

/** Một khuôn hình: nhìn vào đâu, từ hướng nào, phải lọt bao nhiêu mét ngang và dọc. */
export interface Khuon { nhin: THREE.Vector3; huong: THREE.Vector3; rong: number; cao: number; lech?: [number, number] }
export interface DoNghe {
  canh: THREE.Scene;
  lich: LichDien;
  hu: HieuUng;
  nguoi(id: string): NhanVat | undefined;
  quay(k: () => Khuon, dai: number, tre?: number, e?: Em): void;
  lac(luc: number): void;
  doc(): boolean;
  thap(): boolean;
}
/** Thêm phần chỉ có khi ngồi quanh bàn trà. */
export interface DoNgheBan extends DoNghe {
  /** Chỗ ngồi của người này; hướng nhìn vào tâm bàn là ngược lại vị trí. */
  ghe(id: string): THREE.Vector3;
  khuonBan(): Khuon;
  /** Cận một người và dọn ai đứng chắn. Người đang xem bình thường bị ẩn, trong cảnh này thì hiện ra. */
  can(id: string, dai: number, tre: number, rong?: number): void;
  veBan(dai: number): void;
  /** Diễn một sự kiện của ván bài, để mượn lại cảnh nổ. */
  dien(sk: SuKien, tt: TrangThai): void;
}
/** Sân diễn ngoài bàn trà. */
export interface SanNgoai {
  hien(co: boolean): void;
  khuon(): Khuon;
  capNhat(tt: TrangThai): void;
  nhanDuoi?(id: string): boolean;
}
