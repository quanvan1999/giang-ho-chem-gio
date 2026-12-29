/** Xưởng xem từng cảnh 3D mà không cần chơi đến đó. Mở bằng: pnpm dev:web rồi vào /tools/xem-canh/ */
import { Vector3 } from 'three';
import { PHAI, tenMau, type Gioi, type KieuChet, type SuKien } from '../../src/luat/kieu.ts';
import type { CheDo, TroNhin } from '../../src/luat/giao-thuc.ts';
import type { PhaChen } from '../../src/luat/lac-chen.ts';
import type { PhaDai } from '../../src/luat/loi-dai.ts';
import type { Huong, PhaBong } from '../../src/luat/luan-luu.ts';
import type { PhaGian } from '../../src/luat/noi-gian.ts';
import { daiDienMs, SUT_MS, NHAP_TIEC_MS, RA_MAT_MOI_NGUOI_MS } from '../../src/luat/nhip.ts';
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
    phong: { ma: 'XEMM', giaiDoan, chuPhong: id(0), cheDo: 'bai', thanhVien, daBoQua: [] },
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
let luotBong = 0;
const bong = (pha: PhaBong, luot = ++luotBong) => {
  const tt = trangThai('choi', { hanDen: performance.now() + SUT_MS });
  Object.assign(tt.phong!, { cheDo: 'bong' });
  const cauThu = thanhVien.map((t) => ({ id: t.id, diem: 0, con: true, vao: 0, bat: 0, doan: 0 }));
  san.capNhat({ ...tt, van: null, tran: { tro: 'bong', nguoi: cauThu, vong: 0, luot, sut: id(hung), bat: id(nan), pha, daChon: [], toiChon: null } });
};
const sut = (huong: Huong, bay: Huong) => bong({ k: 'dien', ho: huong, sut: huong, bay, vao: huong !== bay, that: true, doan: { [id(0)]: true, [id(3)]: false }, cong: {} });
let buocTro = 0;
const tro = (tran: Record<string, unknown> & { pha: { k: string } }, ms: number) => {
  const tt = trangThai('choi', { hanDen: performance.now() + ms, khoaDen: performance.now() + ms });
  const cheDo = tran.tro as CheDo;
  Object.assign(tt.phong!, { cheDo });
  if (tran.pha.k === 'het') tt.phong!.giaiDoan = 'het';
  san.capNhat({ ...tt, van: null, tran: tran as unknown as TroNhin });
};
const tay = Object.fromEntries(thanhVien.map((t, i) => [t.id, [1 + (i % 6), 5, 1 + ((i * 2) % 6)]]));
const chen = (pha: PhaChen, ms = 7000) => tro({ tro: 'chen', nguoi: thanhVien.map((t) => ({ id: t.id, so: pha.k === 'loai' && t.id === id(nan) ? 0 : 3, con: true, thuTuLoai: 0 })), vong: ++buocTro, luot: id(nan), pha, xucToi: [1, 2, 3] }, ms);
const gian = (pha: PhaGian, ms = 8500) => tro({ tro: 'gian', nguoi: thanhVien.map((t) => ({ id: t.id, diem: 0, con: true, soi: 0, thoat: 0 })), hiep: ++buocTro, loi: [{ ai: id(nan), chu: 'Có nước dùng' }], tuToi: 'Phở', goiY: [], daBau: [], toiBau: null, conTa: 3, pha }, ms);
const vo = (pha: PhaDai, ms = 9000) => tro({ tro: 'dai', nguoi: thanhVien.map((t) => ({ id: t.id, sinh: pha.k === 'dien' && pha.loai.includes(t.id) ? 0 : 3, khi: 1, con: true, vuaDo: false, gay: 0 })), hiep: ++buocTro, pha, daChon: [], toiChon: null }, ms);
const hoMau = { ai: id(hung), so: 4, mat: 5 };
const canh: Record<string, () => void> = {
  chen_lac: () => chen({ k: 'lac' }), chen_ho: () => chen({ k: 'ho', ho: hoMau }),
  chen_mo: () => chen({ k: 'mo', ho: hoMau, boc: id(nan), dem: 5, that: true, thua: id(nan), tay }),
  chen_loai: () => chen({ k: 'loai', nguoi: id(nan), kieu: 'hoa_khi', hungThu: [id(hung)], cau: 0 }, 6700),
  chen_het: () => chen({ k: 'het', thang: [id(hung)] }),
  gian_ta: () => gian({ k: 'ta', ai: id(nan) }), gian_bau: () => gian({ k: 'bau' }),
  gian_lo: () => gian({ k: 'lo', phieu: { [id(0)]: id(nan) }, bi: id(nan), gian: id(nan) }, 5500),
  gian_thoat: () => gian({ k: 'ket', gian: id(nan), bi: null, doan: null, trung: false, chung: 'a', la: 'b', cong: {} }),
  gian_bat: () => gian({ k: 'ket', gian: id(nan), bi: id(nan), doan: null, trung: false, chung: 'a', la: 'b', cong: {} }),
  dai_chon: () => vo({ k: 'chon' }),
  dai_dien: () => vo({ k: 'dien', truoc: {}, loai: [id(nan)], chon: { [id(0)]: { k: 'danh', nguoi: id(nan) }, [id(1)]: { k: 'danh', nguoi: id(3) }, [id(2)]: { k: 'van' }, [id(3)]: { k: 'danh', nguoi: id(1) }, [id(4)]: { k: 'do' } }, don: [{ tu: id(1), den: id(3), k: 'danh', kq: 'cham', mat: 0 }, { tu: id(0), den: id(4), k: 'danh', kq: 'do', mat: 0 }, { tu: id(0), den: id(nan), k: 'tuyet', kq: 'trung', mat: 2 }] }, daiDienMs(3, true)),
  dai_het: () => vo({ k: 'het', thang: [id(0), id(1)] }),
  bong_ho: () => bong({ k: 'ho' }),
  bong_chon: () => (bong({ k: 'ho' }), bong({ k: 'chon', ho: 'trai' }, luotBong)),
  bong_vao: () => sut('trai', 'phai'), bong_bat: () => sut('phai', 'phai'), bong_giua: () => sut('giua', 'giua'), bong_vao_giua: () => sut('giua', 'trai'),
  bong_het: () => bong({ k: 'het', thang: [id(0)] }),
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
