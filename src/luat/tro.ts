/** Khuôn chung cho các trò ngoài đánh bài. Phòng chơi chỉ biết khuôn này, không biết luật riêng của trò nào. */
import type { NgauNhien } from './van.ts';

/**
 * `T` là toàn bộ trận, chỉ máy chủ giữ. `N` là phần một người được thấy. `H` là việc một người được làm.
 * Mỗi lần sang bước mới thì `t.pha` phải là một đối tượng mới: phòng chơi dựa vào đó để đặt lại đồng hồ.
 */
export interface LuatTro<T extends { pha: { k: string } }, N, H> {
  /** Màn giải thích luật dài bao lâu. */
  luatMs: number;
  tao(ids: string[], rng: NgauNhien): T;
  /** Ném LoiLuat khi không hợp lệ. `hd` đến từ mạng nên phải tự kiểm từng trường. */
  lam(t: T, id: string, hd: H, rng: NgauNhien): void;
  /** Ai cần chọn cũng đã chọn: khỏi chờ hết giờ. `coMat`: người rớt mạng không giữ chân cả bàn. */
  chonDu(t: T, coMat: (id: string) => boolean): boolean;
  hetGio(t: T, rng: NgauNhien): void;
  roi(t: T, id: string, rng: NgauNhien): void;
  nhin(t: T, toi: string): N;
  /** Người máy chỉ được xem đúng phần người thật ở ghế đó được xem. */
  bot(t: N, toi: string, rng: NgauNhien): H | null;
  /** Bước này dài bao lâu, null là xong trận. `dien`: chỉ để xem nên bỏ qua được. `cho`: đang chờ đúng một người. */
  nhip(t: T): { ms: number; dien?: boolean; cho?: string } | null;
}
