/** Xưởng xem từng cảnh 3D mà không cần chơi đến đó. Mở bằng: pnpm dev:web rồi vào /tools/xem-canh/ */
import { Vector3 } from 'three';
import { PHAI, tenMau, type Gioi, type KieuChet, type SuKien } from '../../src/luat/kieu.ts';
import { NHAP_TIEC_MS, RA_MAT_MOI_NGUOI_MS } from '../../src/luat/nhip.ts';
import type { TrangThai } from '../../src/web/kho.ts';
import { SanKhau } from '../../src/web/san-khau/index.ts';
import { napMau } from '../../src/web/san-khau/mau.ts';

const q = new URLSearchParams(location.search);
const n = Number(q.get('n') ?? 5);
const nan = Number(q.get('nan') ?? 2);
const hung = Number(q.get('hung') ?? 1);
const dang = Number(q.get('dang') ?? 0);
const id = (i: number) => `n${i}`;
const thanhVien = Array.from({ length: n }, (_, i) => ({ id: id(i), ten: `Người ${i}`, phai: PHAI[i % 5]!, gioi: (q.get('gioi') === 'nu' ? 'nu' : 'nam') as Gioi, dang, khauNgu: '', may: false, ketNoi: true }));
const nguoi = thanhVien.map((t) => ({ id: t.id, soLa: 5, song: true }));
const trangThai = (giaiDoan: string, them: Partial<TrangThai> = {}): TrangThai =>
  ({
    noi: 'mo', toi: id(0), hanDen: null, khoaDen: 0, canh: null, loi: null,
    phong: { ma: 'XEMM', giaiDoan, chuPhong: id(0), thanhVien, daBoQua: [] },
    van: giaiDoan === 'cho' || giaiDoan === 'ra_mat' ? null : { toi: id(0), tay: [], nguoi, soTrang: 12, luot: id(2), soLuot: 1, pha: { k: 'ra_chieu' } },
    ...them,
  }) as unknown as TrangThai;

const mau = await napMau();
// Phái chưa có mẫu nữ thì mượn mẫu nam để xem trước chuyển động.
for (const phai of PHAI) if (!mau.nguoi.has(tenMau({ phai, gioi: 'nu' }))) mau.nguoi.set(tenMau({ phai, gioi: 'nu' }), mau.nguoi.get(phai)!);
const san = new SanKhau(document.querySelector('canvas')!, mau);
san.capNhat(trangThai('cho'));
const dien = (sk: SuKien) => {
  san.capNhat(trangThai('choi'));
  const tt = trangThai('choi', { canh: { sk, so: 1, den: 0 } });
  san.capNhat(tt);
  san.dien(sk, tt);
};
const chet = (kieu: KieuChet) => dien({ k: 'chet', nguoi: id(nan), kieu, hungThu: kieu === 'hoi_dong' ? thanhVien.map((t) => t.id).filter((x) => x !== id(nan)) : kieu === 'tau_hoa' ? [] : [id(hung)], cau: 0 } as SuKien);
const canh: Record<string, () => void> = {
  cho: () => san.capNhat(trangThai('cho')),
  ra_mat: () => san.capNhat(trangThai('ra_mat', { hanDen: performance.now() + n * RA_MAT_MOI_NGUOI_MS + NHAP_TIEC_MS })),
  nhap_tiec: () => san.capNhat(trangThai('ra_mat', { hanDen: performance.now() + NHAP_TIEC_MS })),
  choi: () => san.capNhat(trangThai('choi')),
  tau_hoa: () => chet('tau_hoa'), hoa_khi: () => chet('hoa_khi'), dau_kiem: () => chet('dau_kiem'), hoi_dong: () => chet('hoi_dong'),
  thang: () => {
    const t = trangThai('het');
    t.van!.pha = { k: 'het', thang: id(nan) };
    san.capNhat(t);
  },
  thoat_nan: () => dien({ k: 'trung_no', nguoi: id(nan), coDan: true, phat: false } as SuKien),
  ra_chieu: () => dien({ k: 'ra_chieu', nguoi: id(nan), chieu: 'liec', mucTieu: null } as SuKien),
};
for (const [ten, f] of Object.entries(canh)) {
  const b = document.createElement('button');
  b.textContent = ten;
  b.onclick = f;
  document.querySelector('nav')!.append(b);
}
/** Vị trí các xương chính của từng người đang hiện, để đo xem có ai đứng đơ không. */
const XUONG = ['dau', 'ban_tay_L', 'ban_tay_R', 'ban_chan_L', 'ban_chan_R', 'hong'];
const doXuong = () => {
  const ra: Record<string, number[]> = {};
  for (const [ma, v] of san['vai']) {
    if (!v.nv.goc.visible) continue;
    ra[ma] = XUONG.flatMap((x) => v.nv.goc.getObjectByName(x)?.getWorldPosition(new Vector3()).toArray() ?? []);
  }
  return ra;
};
Object.assign(window, { doXuong, xem: (ten: string) => canh[ten]!() });
