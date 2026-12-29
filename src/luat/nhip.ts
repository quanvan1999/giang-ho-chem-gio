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

// Luân lưu
export const LUAT_BONG_MS = 24_000;
export const HO_MS = 15_000;
export const CHON_MS = 8000;
/** Chân chạm bóng, rồi bóng tới khung thành, tính từ lúc bắt đầu diễn. */
export const CHAM_BONG_MS = 1500;
export const BONG_BAY_MS = 520;
export const SUT_MS = 7000;

// Lắc chén
export const CHEN_LUAT_MS = 26_000;
export const CHEN_LAC_MS = 1900;
export const CHEN_HO_MS = 25_000;
/** Lật chén, đếm từng con, rồi mới phán ai sai. */
export const CHEN_MO_MS = 7000;
export const CHEN_DEM_MS = 2600;

// Nội gián
export const GIAN_LUAT_MS = 28_000;
export const TA_MS = 35_000;
export const BAU_MS = 25_000;
export const LO_MS = 5500;
export const DOAN_MS = 15_000;
export const KET_HIEP_MS = 8500;

// Lôi đài
export const DAI_LUAT_MS = 28_000;
export const DAI_CHON_MS = 14_000;
/** Mọi người lộ thế, rồi từng đòn một, rồi người gục văng khỏi đài. */
export const DAI_LO_MS = 1100;
export const DON_MS = 1500;
/** Trong một đòn, chân chạm người ở mốc này. */
export const DON_CHAM_MS = 640;
export const DAI_LOAI_MS = 1900;
export const daiDienMs = (soDon: number, coLoai: boolean) => DAI_LO_MS + soDon * DON_MS + (coLoai ? DAI_LOAI_MS : 0) + 700;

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
