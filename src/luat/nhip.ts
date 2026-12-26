/** Nhịp ván. Máy chủ và web dùng chung để cửa sổ bóc phốt mở cùng lúc ở mọi máy. */
import type { KieuChet, SuKien } from './kieu.ts';

export const CHO_BOC_MS = 8000;
export const HOI_HOP_MS = 1300;
/** Lá lật mất nửa giây, rồi lặng một nhịp trước khi mọi người kịp hiểu đó là trang gì. */
export const LANG_MS = 820;
export const LUOT_MS = 45_000;
export const NHET_MS = 15_000;
export const MAT_KET_NOI_MS = 15_000;
export const RA_MAT_MOI_NGUOI_MS = 3600;
export const NHAP_TIEC_MS = 5800;
export const LUAT_MS = 44_000;

/** Cảnh chết dài theo dàn cảnh: đấu kiếm có rượt đuổi, hội đồng có cú đá bay ra sân. */
export const CHET_MS: Record<KieuChet, number> = { tau_hoa: 6000, hoa_khi: 6700, hoi_dong: 7300, dau_kiem: 9700 };

/** Thời lượng diễn của một sự kiện. Chỉ phụ thuộc điều cả bàn đều thấy, để không lộ bài. */
export function thoiLuong(sk: SuKien): number {
  switch (sk.k) {
    case 'chia': return 1800;
    case 'luot': return 450;
    case 'ra_chieu': return 700;
    case 'khong_boc': return 250;
    case 'boc': return 4400; // lật 1 giây, đóng dấu, rồi gần 3 giây đọc ai sai và bị phạt gì
    case 'thoat': return 800;
    case 'liec': return 700;
    case 'tron': return 1000;
    case 'lay': return 1000;
    case 'hut': return 900;
    // Hai trường hợp mở đầu giống hệt nhau: trang được nhấc lên chậm rãi trong HOI_HOP_MS.
    case 'rut': return HOI_HOP_MS + (sk.phat ? 1400 : 500); // luyện phạt thì nán lại cho thấy lá rơi vào tay
    case 'trung_no': return HOI_HOP_MS + LANG_MS + (sk.coDan ? 1900 : 750);
    case 'nhet_xong': return 700;
    case 'chet': return CHET_MS[sk.kieu];
    case 'roi': return 900;
    case 'het': return 1200;
  }
}

export const tongThoiLuong = (ds: SuKien[]) => ds.reduce((t, s) => t + thoiLuong(s), 0);
