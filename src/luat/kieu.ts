/** Kiểu dữ liệu dùng chung cho máy chủ và web. */

export const CHIEU = ['chuon', 'moi', 'liec', 'lat', 'tay'] as const;
export type Chieu = (typeof CHIEU)[number];
export type LoaiLa = Chieu | 'dom' | 'dan' | 'no';
export interface La {
  id: string;
  loai: LoaiLa;
}

export const PHAI = ['rua-nui', 'dong-nat', 'lang-vuon', 'tra-da', 'giao-nham'] as const;
export type Phai = (typeof PHAI)[number];
export type Gioi = 'nam' | 'nu';
/** Phái đã dựng xong mẫu nữ. Test đối chiếu danh sách này với file mẫu và ảnh có thật. */
export const PHAI_CO_NU: readonly Phai[] = PHAI;
/** Tên file mẫu 3D và ảnh của một đại hiệp. */
export const tenMau = (x: { phai: Phai; gioi: Gioi }): string => (x.gioi === 'nu' ? `${x.phai}-nu` : x.phai);

export const KIEU_CHET = ['tau_hoa', 'hoa_khi', 'dau_kiem', 'hoi_dong'] as const;
export type KieuChet = (typeof KIEU_CHET)[number];

/** Việc phải làm tiếp sau khi một lần luyện phạt đã giải quyết xong. */
export type Sau =
  | { k: 'ket_luot' }
  | { k: 'tiep' }
  | { k: 'tac_dung'; chieu: Chieu; mucTieu: string | null };

export type Pha =
  | { k: 'ra_chieu' }
  | { k: 'cho_boc'; la: La; chieu: Chieu; mucTieu: string | null; daBo: string[] }
  | { k: 'nhet'; nguoi: string; la: La; sau: Sau }
  | { k: 'het'; thang: string };

export interface NguoiChoi {
  id: string;
  tay: La[];
  song: boolean;
}

export interface ThongKe {
  chemGio: number;
  biBoc: number;
  thoatTot: number;
  bocTrung: number;
  bocTrat: number;
  dan: number;
}

export interface Van {
  nguoi: NguoiChoi[];
  chong: La[]; // phần tử cuối là trang trên cùng
  /** Ba trang vừa bị liếc; xoá ngay khi bí kíp thay đổi. */
  liec: { nguoi: string; la: La[] } | null;
  luot: string;
  soLuot: number;
  biEp: boolean;
  pha: Pha;
  thongKe: Record<string, ThongKe>;
}

export type SuKien =
  | { k: 'chia' }
  | { k: 'luot'; nguoi: string; so: number; biEp: boolean }
  | { k: 'ra_chieu'; nguoi: string; chieu: Chieu; mucTieu: string | null }
  | { k: 'khong_boc'; nguoi: string; chieu: Chieu }
  | { k: 'boc'; nguoi: string; bi: string; chieu: Chieu; la: LoaiLa; that: boolean }
  | { k: 'thoat'; nguoi: string; chieu: 'chuon' | 'moi' }
  | { k: 'liec'; nguoi: string; la: La[] | null }
  | { k: 'tron'; nguoi: string }
  | { k: 'lay'; nguoi: string; tu: string; la: La | null }
  | { k: 'hut'; nguoi: string; chieu: Chieu }
  | { k: 'rut'; nguoi: string; phat: boolean; la: La | null }
  | { k: 'trung_no'; nguoi: string; phat: boolean; coDan: boolean }
  | { k: 'nhet_xong'; nguoi: string }
  | { k: 'chet'; nguoi: string; kieu: KieuChet; hungThu: string[]; cau: number }
  | { k: 'roi'; nguoi: string }
  | { k: 'het'; thang: string };

export type HanhDong =
  | { k: 'ra_chieu'; la: string; chieu: Chieu; mucTieu?: string | null }
  | { k: 'boc' }
  | { k: 'bo_qua' }
  | { k: 'luyen' }
  | { k: 'nhet'; viTri: number };

/** Những gì một người chơi được phép biết về ván. */
export interface VanNhin {
  toi: string;
  tay: La[];
  /** Những trang mình đã liếc và còn đúng. */
  liec: La[] | null;
  nguoi: { id: string; soLa: number; song: boolean }[];
  soTrang: number;
  luot: string;
  soLuot: number;
  biEp: boolean;
  pha:
    | { k: 'ra_chieu' }
    | { k: 'cho_boc'; nguoi: string; chieu: Chieu; mucTieu: string | null; daBo: string[] }
    | { k: 'nhet'; nguoi: string }
    | { k: 'het'; thang: string };
  thongKe: Record<string, ThongKe> | null;
}
