/** Đạo diễn: đặt nhân vật, máy quay và diễn từng sự kiện của ván trên một sân khấu duy nhất. */
import * as THREE from 'three';
import { O_BAN_TRA } from '../../luat/giao-thuc.ts';
import { tenMau, type Gioi, type Phai, type SuKien } from '../../luat/kieu.ts';
import { HOI_HOP_MS, LANG_MS, NHAP_TIEC_MS, RA_MAT_MOI_NGUOI_MS } from '../../luat/nhip.ts';
import { imLang, rung, tieng } from '../am-thanh.ts';
import { dangKy, dangLam, khiCoCanh, lay, type TrangThai, baoKhong3D } from '../kho.ts';
import { bong, nhan } from '../nhan.ts';
import { dungCanh, HANG, MAT_BAN, R_GHE, R_NGOI, SAN, type CanhVat } from './canh-vat.ts';
import type { DoNghe, Khuon, SanNgoai } from './do-nghe.ts';
import { HieuUng } from './hat.ts';
import { hopVien, napMau, type Mau } from './mau.ts';
import { NhanVat } from './nhan-vat.ts';
import { SanBong } from './san-bong.ts';
import { SanDai } from './san-dai.ts';
import { dangCanhNo, TroBan } from './tro-ban.ts';
import { em, LichDien, type Em } from './nhip-dien.ts';

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const FOV = 34;
/** Người cao nhất kể cả mũ, thêm chút hở trên dưới. */
const CAO_CA_NGUOI = 1.6;

export function batDauSanKhau(canvas: HTMLCanvasElement): () => void {
  let dung = false;
  let don = () => {};
  const bang = document.documentElement.classList;
  bang.add('dang-nap');
  napMau()
    .then((mau) => {
      if (dung) return;
      const san = new SanKhau(canvas, mau);
      baoKhong3D(false);
      const bo = [dangKy(() => san.capNhat(lay())), khiCoCanh((sk, tt) => san.dien(sk, tt))];
      san.capNhat(lay());
      don = () => {
        for (const f of bo) f();
        san.huy();
      };
    })
    .catch((e: unknown) => {
      if (dung) return;
      // Máy không có WebGL, hoặc mạng rớt lúc tải mẫu: vẫn chơi được bằng tranh 2D.
      console.error('Không dựng được sân khấu 3D', e);
      bang.add('khong-3d');
      baoKhong3D(true);
    })
    .finally(() => dung || bang.remove('dang-nap'));
  return () => {
    dung = true;
    don();
    bang.remove('khong-3d', 'dang-nap');
  };
}

interface Vai { nv: NhanVat; phai: Phai; gioi: Gioi; dang: number; trung: number; khoa: string; ghe: THREE.Vector3; hang: THREE.Vector3; song: boolean }
const TAM = V(0, 0, 0);
const CAO_DAU = V(0, 1.05, 0);

/** Hai hàng chữ của dòng trạng thái trên màn dọc, kèm khe hở (px). */
const CAO_TRANG_THAI = 50;
/** Hai nút tròn ở một góc màn hình, tính cả mép (px). */
const CHO_NUT = 114;

export class SanKhau {
  private readonly ve: THREE.WebGLRenderer;
  private readonly canh = new THREE.Scene();
  private readonly may = new THREE.PerspectiveCamera(FOV, 1, 0.1, 400);
  private readonly mau: Mau;
  private readonly vat: CanhVat;
  private readonly hu = new HieuUng();
  private readonly lich = new LichDien();
  private readonly vai = new Map<string, Vai>();
  private readonly itDong = window.matchMedia('(prefers-reduced-motion: reduce)');
  private readonly doCo = new ResizeObserver(() => this.chinhCo());
  private khuon: Khuon = { nhin: V(0, 0.8, 0), huong: V(0, 0.5, 1), rong: 5, cao: 3 };
  private readonly mat = { o: V(0, 3, 9), nhin: V(0, 0.8, 0), lx: 0, ly: 0 };
  private readonly sanNgoai: Record<'bong' | 'dai', SanNgoai>;
  /** Sân đang diễn ngoài bàn trà; null là đang ở bàn trà, phòng chờ hay ra mắt. */
  private ngoai: SanNgoai | null = null;
  private readonly troBan: TroBan;
  private rungMay = 0;
  private giaiDoan = '';
  private coCanh = false;
  private truoc = performance.now();
  private gio = 0;
  private toi = '';
  private readonly laUp = hopVien(0.15, 0.007, 0.21, '#c8352b', 0.005);
  private readonly trang = hopVien(0.21, 0.004, 0.28, '#fbf5e6', 0.005);
  private readonly chop: THREE.Mesh;
  private readonly nayChen = [0, 0, 0, 0, 0];
  private tyLe = 1;
  /** Độ nét, tự hạ dần khi máy vẽ không kịp. */
  private net = Math.min(window.devicePixelRatio, 2);
  private netToiDa = this.net;
  private cham = 0;
  private nhanh = 0;
  private daNang = false;
  private readonly nhipVe: number[] = [];

  constructor(canvas: HTMLCanvasElement, mau: Mau) {
    this.mau = mau;
    this.vat = dungCanh(mau);
    this.canh.background = new THREE.Color('#9a7143'); // màu vách đất, cho góc máy lọt ra ngoài mép sân
    this.ve = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.ve.shadowMap.enabled = true;
    // Kiểu mặc định nhờ card đồ hoạ so độ sâu, Safari iOS có máy trả sai làm cả sân tối om. Kiểu này tự so trong shader, lại nhẹ hơn.
    this.ve.shadowMap.type = THREE.BasicShadowMap;
    this.ve.setPixelRatio(this.net);
    this.laUp.visible = this.trang.visible = false;
    // Vệt chém và chớp nổ: một mặt phẳng trắng trước máy quay.
    this.chop = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: '#fffaf0', transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false }));
    this.chop.position.z = -0.5;
    this.chop.renderOrder = 99;
    this.may.add(this.chop);
    this.canh.add(this.vat.nhom, this.vat.anh, this.hu.nhom, this.laUp, this.trang, this.may);
    const doNghe: DoNghe = {
      canh: this.canh, lich: this.lich, hu: this.hu,
      nguoi: (id) => this.vai.get(id)?.nv,
      quay: (k, dai, tre, e) => this.quay(k, dai, { nhom: 'may', ...(tre && { tre }), ...(e && { em: e }) }),
      lac: (luc) => this.lac(luc),
      doc: () => this.doc,
      thap: () => this.thap,
    };
    this.sanNgoai = { bong: new SanBong(doNghe), dai: new SanDai(doNghe) };
    for (const san of Object.values(this.sanNgoai)) san.hien(false);
    this.troBan = new TroBan({
      ...doNghe,
      ghe: (id) => this.vai.get(id)?.ghe ?? TAM,
      khuonBan: () => this.khuonBan(),
      veBan: (dai) => this.veBan(dai),
      can: (id, dai, tre, rong) => {
        const v = this.vai.get(id);
        if (!v) return;
        this.coCan = true;
        this.goc(() => this.can(v, rong, 2.1), dai, tre, [v]);
      },
      dien: (sk, tt) => this.dien(sk, tt),
    });
    this.doCo.observe(canvas);
    this.chinhCo();
    this.ve.setAnimationLoop(() => this.khungHinh());
  }

  // ---- Máy quay ----

  private chinhCo(): void {
    const c = this.ve.domElement;
    const [w, h] = [c.clientWidth || 1, c.clientHeight || 1];
    this.ve.setSize(w, h, false);
    this.tyLe = w / h;
    this.may.aspect = this.tyLe;
    this.may.updateProjectionMatrix();
    this.chop.scale.set(4 * this.tyLe, 4, 1);
    if (!this.coCanh && this.giaiDoan !== 'ra_mat') {
      // Khuôn tính theo cỡ cửa sổ, nên kéo cửa sổ hay xoay máy là phải tính lại.
      if (this.giaiDoan === 'cho') this.khuon = this.khuonCho();
      if (this.ngoai) this.khuon = this.ngoai.khuon();
      else if (this.giaiDoan === 'choi') this.khuon = this.khuonBan();
      this.lich.huy('may-chay');
      const v = this.tinhKhuon(this.khuon);
      this.datMat(v, v, 1);
    }
  }
  private get doc(): boolean {
    return this.tyLe < 0.9;
  }
  /** Điện thoại xoay ngang: phải chừa một dải phía trên đầu cho bảng tên. */
  private get thap(): boolean {
    return !this.doc && this.ve.domElement.clientHeight < 520;
  }
  private tinhKhuon(k: Khuon): { o: THREE.Vector3; nhin: THREE.Vector3; lx: number; ly: number } {
    const tv = Math.tan((FOV * Math.PI) / 360);
    const d = Math.max(k.rong / (2 * tv * this.tyLe), k.cao / (2 * tv));
    const h = k.huong.clone().normalize();
    const [lx, ly] = k.lech ?? [0, 0];
    return { o: k.nhin.clone().addScaledVector(h, d), nhin: k.nhin.clone(), lx, ly };
  }
  private datMat(tu: SanKhau['mat'], den: SanKhau['mat'], t: number): void {
    this.mat.o.lerpVectors(tu.o, den.o, t);
    this.mat.nhin.lerpVectors(tu.nhin, den.nhin, t);
    this.mat.lx = tu.lx + (den.lx - tu.lx) * t;
    this.mat.ly = tu.ly + (den.ly - tu.ly) * t;
  }
  /** Đưa máy tới khuôn hình mới. dai = 0 là cắt thẳng. */
  private quay(khuon: Khuon | (() => Khuon), dai: number, o: { nhom?: string; tre?: number; em?: Em; vong?: number } = {}): void {
    this.lich.sau(o.nhom ?? 'may', o.tre ?? 0, () => {
      this.lich.huy('may-chay');
      const k = typeof khuon === 'function' ? khuon() : khuon;
      this.khuon = k;
      const den = this.tinhKhuon(k);
      if (dai === 0 || this.itDong.matches) {
        this.datMat(den, den, 1);
        return;
      }
      const tu = { ...this.mat, o: this.mat.o.clone(), nhin: this.mat.nhin.clone() };
      this.lich.chay('may-chay', 0, dai, (t) => {
        this.datMat(tu, den, t);
        this.mat.o.y += (o.vong ?? 0) * Math.sin(Math.PI * t);
      }, o.em ?? em.vaoRa);
    });
  }
  private lac(luc: number): void {
    if (!this.itDong.matches) this.rungMay = Math.max(this.rungMay, luc);
  }
  private loe(manh = 0.9, dai = 0.35): void {
    const m = this.chop.material as THREE.MeshBasicMaterial;
    this.lich.chay('canh', 0, dai, (t) => (m.opacity = (this.itDong.matches ? 0.3 : manh) * (1 - t)), em.ra);
  }

  private khuonBan(): Khuon {
    // Màn dọc: nâng máy lên để năm ghế không chen nhau.
    return this.doc
      ? { nhin: V(0, 0.6, -0.1), huong: V(0, 0.62, 1), rong: [2.65, 2.65, 2.65, 2.65, 2.8][this.vai.size] ?? 3.05, cao: 3.2, lech: [0, 0.1] }
      : { nhin: V(0, 0.62, -0.1), huong: V(0, 0.42, 1), rong: 4.2, cao: this.thap ? 3.05 : 2.75, lech: [0, this.thap ? 0.065 : 0.1] };
  }
  /** Khuôn hình cận một người, nhìn từ phía mặt họ. */
  private can(v: Vai, rong = 1.6, cao = 1.75, o: { cheo?: number; lech?: [number, number] } = {}): Khuon {
    const a = v.nv.goc.rotation.y + (o.cheo ?? 0.35);
    return { nhin: v.nv.goc.position.clone().add(V(0, 0.68, 0)), huong: V(Math.sin(a), 0.2, Math.cos(a)), rong, cao, lech: o.lech ?? [0, 0.05] };
  }

  // ---- Đồng bộ với trạng thái ----

  capNhat(tt: TrangThai): void {
    if (!tt.phong) return;
    this.duoiGio();
    this.toi = tt.toi;
    const { giaiDoan, thanhVien } = tt.phong;
    const choi = giaiDoan !== 'cho' && O_BAN_TRA[tt.phong.cheDo] ? banDangChoi(tt) : null;
    const idTrongVan = choi?.ids ?? thanhVien.map((t) => t.id);
    const ds = idTrongVan.map((id) => thanhVien.find((t) => t.id === id)).filter((t) => t !== undefined);
    const iToi = Math.max(0, ds.findIndex((t) => t.id === tt.toi));

    for (const [id, v] of this.vai) if (!ds.some((t) => t.id === id)) (v.nv.huy(), this.vai.delete(id));
    ds.forEach((t, i) => {
      const trung = ds.slice(0, i).filter((x) => tenMau(x) === tenMau(t)).length;
      const khoa = `${tenMau(t)}-${t.dang}-${trung}`;
      let v = this.vai.get(t.id);
      const moi = !v || v.khoa !== khoa;
      if (moi) {
        const nv = new NhanVat(this.mau, t, trung, t.dang);
        v?.nv.huy();
        this.canh.add(nv.goc);
        v = { nv, phai: t.phai, gioi: t.gioi, dang: t.dang, trung, khoa, ghe: V(0, 0, 0), hang: V(0, 0, 0), song: true };
        this.vai.set(t.id, v);
      }
      // Ghế của người xem luôn gần máy quay nhất; lượt đi theo chiều kim đồng hồ.
      const a = (-(i - iToi) * 2 * Math.PI) / ds.length;
      v!.ghe.set(Math.sin(a) * R_NGOI, 0, Math.cos(a) * R_NGOI);
      v!.hang.copy(HANG[i]!);
      if (giaiDoan === 'cho') {
        v!.nv.goc.position.copy(v!.hang);
        v!.nv.goc.rotation.y = 0;
        if (moi && t.id === tt.toi) v!.nv.dien('ra_mat');
      }
      const song = choi?.song(t.id) ?? true;
      if (song !== v!.song) {
        v!.song = song;
        v!.nv.hon(!song);
      }
    });
    const oSan = giaiDoan !== 'cho' && giaiDoan !== 'ra_mat';
    const { cheDo } = tt.phong;
    const ngoai = oSan && (cheDo === 'bong' || cheDo === 'dai') ? this.sanNgoai[cheDo] : null;
    if (ngoai !== this.ngoai) {
      this.ngoai?.hien(false);
      this.ngoai = ngoai;
      ngoai?.hien(true);
    }
    this.vat.bay(ngoai ? 'san' : oSan && cheDo !== 'bai' ? 'tro' : 'bai');
    if (ngoai) {
      this.giaiDoan = giaiDoan;
      this.vat.den.visible = false;
      this.luot = '';
      return ngoai.capNhat(tt);
    }
    this.vat.ghe.forEach((g, i) => {
      const v = this.vai.get(ds[i]?.id ?? '');
      if (!v || giaiDoan === 'cho') g.visible = !!v; // trong ván thì veGhe quyết định
      if (v) {
        g.position.copy(v.ghe).setLength(R_GHE);
        g.rotation.y = Math.atan2(-v.ghe.x, -v.ghe.z);
      }
    });
    this.vat.chen.forEach((c, i) => {
      const v = this.vai.get(ds[i]?.id ?? '');
      c.visible = !!v && !(oSan && cheDo !== 'bai');
      if (v) c.position.copy(v.ghe).setLength(0.5).setY(MAT_BAN);
    });

    const doiGiaiDoan = giaiDoan !== this.giaiDoan;
    const coCanh = !!tt.canh || dangCanhNo(tt);
    const hetCanh = this.coCanh && !coCanh;
    this.coCanh = coCanh;
    this.giaiDoan = giaiDoan;
    if (doiGiaiDoan && !(giaiDoan === 'het' && this.dangMung)) this.vaoGiaiDoan(tt);
    else if (giaiDoan === 'cho') this.quay(this.khuonCho(), 0.6);
    if (hetCanh && giaiDoan === 'choi') this.donCanh(tt);
    const thang = choi?.thang;
    if (giaiDoan === 'het' && !tt.canh && thang && (doiGiaiDoan || hetCanh) && !this.dangMung) this.mungThang(thang);
    this.datDen(tt);
    const cho = giaiDoan === 'choi' && !tt.canh && (tt.van?.pha.k === 'cho_boc' || (tt.tran?.tro === 'gian' && tt.tran.pha.k === 'bau'));
    if (cho !== this.choBoc) (this.choBoc = cho, this.choTu = this.gio, this.nhipLiec = -1);
    this.luot = giaiDoan === 'choi' ? (choi?.luot ?? '') : '';
    if (giaiDoan === 'choi' && tt.tran) {
      // Vừa cận mặt ai đó thì trả lại ghế, rồi mới sang bước kế.
      const buoc = tt.tran.pha.k;
      if (buoc !== this.buocTro && this.coCan && !coCanh) this.donCan();
      this.buocTro = buoc;
      this.troBan.capNhat(tt);
    } else this.troBan.tat();
  }
  private buocTro = '';
  /** Đã ẩn hiện người để quay cận mặt, cần dọn lại. */
  private coCan = false;
  private donCan(): void {
    this.coCan = false;
    this.lich.huy('canh');
    this.lich.huy('may');
    this.veGhe(false);
    this.veBan(0.7);
  }
  private choBoc = false;
  private choTu = 0;
  private nhipLiec = -1;
  private luot = '';

  /**
   * Ngồi chờ thì liếc nhau: bình thường ai cũng ngó người đang đi; lúc chờ bóc phốt thì liếc qua liếc lại, có người toát mồ hôi.
   * Lịch này chỉ theo giờ và chỗ ngồi, giống hệt nhau dù lá thật hay dỏm.
   */
  private liecNhau(): void {
    const ds = [...this.vai.values()].filter((v) => v.song);
    const chinh = this.vai.get(this.luot);
    if (!chinh || this.canhNang || ds.length < 2) return void this.vai.forEach((v) => v.nv.nhin(null));
    const nhip = this.choBoc ? Math.floor((this.gio - this.choTu) / 1.15) : 0;
    ds.forEach((v, i) => {
      const ke = ds[(i + 1 + (nhip % (ds.length - 1))) % ds.length]!;
      const ngoLoi = v === chinh ? nhip % 2 === 0 : (i * 2 + nhip) % 3 === 0;
      v.nv.nhin(v === chinh ? (this.choBoc && !ngoLoi ? ke.ghe : null) : ngoLoi && this.choBoc && ke !== v ? ke.ghe : chinh.ghe);
    });
    if (!this.choBoc || nhip === this.nhipLiec) return;
    this.nhipLiec = nhip;
    const nghe = ds.filter((v) => v !== chinh);
    if (nhip === 2) chinh.nv.dien('mo_hoi');
    else if (nhip > 0) nghe[nhip % nghe.length]!.nv.dien(nhip % 4 === 1 ? 'mo_hoi' : 'cuoi');
  }

  private khuonCho(): Khuon {
    const nhin = (this.vai.get(this.toi)?.hang ?? SAN).clone().add(V(0, 0.62, 0));
    const huong = V(0.16, 0.06, 1);
    if (this.tyLe < 1) {
      // Bảng trên và bảng dưới chừa lại bao nhiêu thì cả người, từ mũ tới chân, đứng lọt bấy nhiêu.
      const H = this.ve.domElement.clientHeight || 1;
      const { tren, duoi } = lay().khoangCho;
      const trong = Math.max(80, duoi - tren);
      return { nhin: nhin.setY(0.71), huong, rong: 1.5, cao: (CAO_CA_NGUOI * H) / trong, lech: [0, 0.5 - (tren + duoi) / 2 / H] };
    }
    // Đứng giữa khoảng trống còn lại giữa bảng tên (trái, hết ở 272 px) và khung chỉnh sửa (phải, rộng 456 px).
    const W = this.ve.domElement.clientWidth || 1280;
    const trong = Math.max(200, W - 272 - 456);
    return { nhin, huong, rong: Math.max(3.4, (0.85 * W) / trong), cao: 1.85, lech: [(272 - 456) / 2 / W, 0] };
  }

  private datDen(tt: TrangThai): void {
    const luot = tt.phong?.giaiDoan === 'choi' ? (banDangChoi(tt)?.luot ?? '') : '';
    const v = this.vai.get(luot);
    this.vat.den.visible = !!v && v.song && luot !== tt.toi; // lượt mình thì tay bài sáng lên, khỏi cần vòng
    if (v) this.vat.den.position.copy(v.ghe).setLength(R_GHE).setY(0.012);
  }

  private vaoGiaiDoan(tt: TrangThai): void {
    for (const n of ['canh', 'may', 'may-chay']) this.lich.huy(n);
    this.hu.xoa();
    this.vat.dat(0);
    this.dangMung = false;
    const ds = [...this.vai.values()];
    switch (tt.phong!.giaiDoan) {
      case 'cho':
        for (const v of ds) {
          v.nv.goc.visible = true;
          v.nv.goc.position.copy(v.hang);
          v.nv.goc.rotation.y = 0;
          v.nv.camDo(null);
          v.nv.lem(false);
          v.nv.hon(false);
          v.nv.dien('dung_tho');
        }
        this.quay(this.khuonCho(), 0);
        return;
      case 'ra_mat':
        return this.raMat(tt);
      case 'luat': {
        this.veGhe(true);
        const k = this.khuonBan();
        this.quay({ ...k, huong: V(0.4, 0.5, 1), lech: [0, 0.17] }, 1.2);
        this.quay({ ...k, huong: V(-0.4, 0.42, 1), lech: [0, 0.17] }, 28, { tre: 1.25, em: em.deu });
        return;
      }
      case 'choi':
      case 'het':
        this.veGhe(false);
        if (tt.phong!.giaiDoan === 'choi') this.veBan(1.1);
    }
  }

  private raMat(tt: TrangThai): void {
    const tv = tt.phong!.thanhVien;
    const R = RA_MAT_MOI_NGUOI_MS / 1000;
    const nhapTiec = O_BAN_TRA[tt.phong!.cheDo] ? NHAP_TIEC_MS / 1000 : 0;
    const tong = tv.length * R + nhapTiec;
    const da = tong - Math.max(0, ((tt.hanDen ?? 0) - performance.now()) / 1000);
    tv.forEach((t, i) => {
      const v = this.vai.get(t.id);
      if (!v) return;
      v.nv.goc.position.copy(v.hang);
      v.nv.goc.rotation.y = 0;
      const tre = i * R - da;
      v.nv.goc.visible = tre < -0.5;
      if (tre < -0.5) return;
      const ben = i % 2 ? 1 : -1; // tên nằm bên nào thì nhân vật đứng bên kia
      const nhin = v.hang.clone().add(V(0, 0.64, 0));
      const k = (huong: THREE.Vector3, he: number): Khuon =>
        this.doc ? { nhin, huong, rong: 1.5 * he, cao: 2.9 * he, lech: [0, 0.1] } : { nhin, huong, rong: 3.5 * he, cao: 1.8 * he, lech: [-ben * 0.2, 0.01] };
      this.quay(k(V(ben * 0.55, 0, 1), 1.14), i === 0 ? 0 : 0.7, { tre });
      this.quay(k(V(ben * 0.14, 0.07, 1), 0.95), 2.9, { tre: tre + 0.72, em: em.ra });
      this.lich.sau('canh', tre + 0.2, () => {
        v.nv.goc.visible = true;
        v.nv.dien('ra_mat', { giu: true, hoa: 0 });
        tieng.gio();
      });
      // Từ trên trời rơi xuống, đáp đất tung bụi.
      this.lich.chay('canh', tre + 0.2, 0.3, (h) => (v.nv.goc.position.y = 2.4 * (1 - h)), em.vao);
      this.lich.sau('canh', tre + 0.5, () => {
        this.hu.phunKhoi(v.hang.clone().add(V(0, 0.05, 0.1)), 16, { luc: 1.8, len: 0.1, co: 0.085 });
        this.lac(0.06);
        tieng.upBai();
      });
      this.lich.sau('canh', tre + 1.15, () => tieng.hoChieu());
      // Máy đã sang người này thì người trước lui khỏi hình, kẻo to hơn nhân vật chính.
      const cu = this.vai.get(tv[i - 1]?.id ?? '');
      if (cu) this.lich.sau('canh', tre + 0.45, () => (cu.nv.goc.visible = false));
    });
    if (nhapTiec === 0) return;
    // Máy lia sang bàn trà, các đại hiệp tung mình khinh công theo sau, không cắt cảnh.
    const T = tv.length * R - da;
    const k = this.khuonBan();
    this.quay({ nhin: V(-3.3, 1, 0), huong: V(0.25, 0.16, 1), rong: this.doc ? 4.2 : 7.2, cao: 3.8 }, 0.75, { tre: T });
    this.quay({ ...k, nhin: V(-0.9, this.doc ? 1 : 1.35, 0), huong: V(-0.35, 0.24, 1), rong: this.doc ? 3.8 : 6, cao: this.doc ? 3.8 : 4.9 }, 1.5, { tre: T + 1, em: em.vaoRa });
    this.quay(k, 1.8, { tre: T + 3.35 });
    const thuTu = [...tv].reverse(); // người gần bàn bay trước
    thuTu.forEach((t, i) => {
      const v = this.vai.get(t.id);
      if (!v) return;
      this.lich.sau('canh', T + 0.25, () => {
        v.nv.goc.visible = true;
        if (v.nv.goc.position.y > 0) v.nv.goc.position.y = 0;
      });
      (v.gioi === 'nu' ? this.khinhCongNu : this.khinhCong).call(this, v, T + 0.45 + i * 0.42);
    });
  }

  /** Nữ đi khinh công kiểu uyển chuyển: nhón chân, lướt một đường vòng, xoay trọn một vòng rồi đáp êm. */
  private khinhCongNu(v: Vai, tre: number): void {
    const [tu, den] = [v.hang, v.ghe];
    const BAY = 1.5;
    const tocDo = 1.21 / BAY; // clip rời đất ở giây 0,25 và chạm mũi chân ở giây 1,46
    const NHON = 0.25 / tocDo;
    const di = den.clone().sub(tu);
    const ngang = V(di.z, 0, -di.x).normalize().multiplyScalar(tu.x < 0 ? -0.8 : 0.8);
    const giua = tu.clone().lerp(den, 0.5).add(ngang);
    const duong = new THREE.QuadraticBezierCurve3(tu.clone(), giua, den.clone());
    const huongDi = Math.atan2(giua.x - tu.x, giua.z - tu.z);
    const huongNgoi = Math.atan2(-den.x, -den.z);
    const chieu = tu.x < 0 ? 1 : -1;
    this.lich.sau('canh', tre, () => v.nv.dien('khinh_cong', { giu: true, tocDo }));
    this.lich.chay('canh', tre, NHON, (h) => (v.nv.goc.rotation.y = gocGan(0, huongDi, h)));
    this.lich.sau('canh', tre + NHON, () => tieng.gio());
    this.lich.chay('canh', tre + NHON, BAY, (h) => {
      duong.getPoint(em.vaoRa(h), v.nv.goc.position);
      v.nv.goc.position.y = 1.45 * Math.sin(Math.PI * h) ** 1.3;
      v.nv.goc.rotation.y = gocGan(huongDi, huongNgoi, THREE.MathUtils.smoothstep(h, 0.4, 1)) + chieu * Math.PI * 2 * THREE.MathUtils.smootherstep(h, 0.15, 0.9);
    }, em.deu);
    for (let i = 1; i < 9; i++) {
      this.lich.sau('canh', tre + NHON + (BAY * i) / 10, () => this.hu.raiHoa(v.nv.goc.position.clone().add(V(0, 0.4, 0)), 3));
    }
    this.lich.sau('canh', tre + NHON + BAY, () => this.bui(den, 4, 0.6));
    this.lich.sau('canh', tre + NHON + BAY + 0.12, () => v.nv.dien('ngoi_xuong', { hoa: 0.3 }));
  }

  /** Nam đi khinh công kiểu mạnh mẽ: giậm bật, đạp đất giữa đường một cái, rồi lao qua bàn và nện xuống ghế. */
  private khinhCong(v: Vai, tre: number): void {
    const [tu, den] = [v.hang, v.ghe];
    const giua = tu.clone().lerp(den, 0.42);
    const dap = giua.length() > 1.7; // quá gần bàn thì bay thẳng một mạch
    const LAY_DA = 0.25;
    const B1 = dap ? 0.46 : 0;
    const B2 = dap ? 0.62 : 0.78;
    const huongDi = Math.atan2(den.x - tu.x, den.z - tu.z);
    const huongNgoi = Math.atan2(-den.x, -den.z);
    // Tiêu Cục Giao Nhầm bay lố nửa mét rồi phải lùi lại.
    const lo = v.phai === 'giao-nham' ? den.clone().sub(tu).setY(0).normalize().multiplyScalar(0.55) : V(0, 0, 0);
    const dich = den.clone().add(lo);
    const buiChan = (o: THREE.Vector3, n: number, luc: number) => this.hu.phunKhoi(o.clone().setY(0.05), n, { luc, len: 0.12, co: 0.085, doi: 0.7 });
    const cung = (batDau: number, dai: number, a: THREE.Vector3, b: THREE.Vector3, cao: number, cuoi: boolean) =>
      this.lich.chay('canh', batDau, dai, (h) => {
        v.nv.goc.position.lerpVectors(a, b, h).y = 4 * cao * h * (1 - h);
        if (!cuoi) return;
        v.nv.goc.rotation.y = gocGan(huongDi, huongNgoi, THREE.MathUtils.smoothstep(h, 0.55, 1)) + (v.phai === 'rua-nui' ? em.ra(h) * Math.PI * 4 : 0);
        if (v.phai === 'dong-nat' || v.phai === 'tra-da') v.nv.lon(THREE.MathUtils.smoothstep(h, 0.1, 0.85) * Math.PI * 2);
      }, em.deu);
    this.lich.sau('canh', tre, () => (v.nv.co('khinh_cong') ? v.nv.dien('khinh_cong', { giu: true, tocDo: 1.8 / (LAY_DA + B1 + B2 + 0.35) }) : v.nv.dien('nhao_vao', { giu: true, tocDo: 0.75 })));
    this.lich.chay('canh', tre, LAY_DA, (h) => (v.nv.goc.rotation.y = gocGan(0, huongDi, h)));
    const T1 = tre + LAY_DA;
    this.lich.sau('canh', T1, () => (tieng.gio(), buiChan(tu, 12, 2)));
    if (dap) {
      cung(T1, B1, tu, giua, 0.75, false);
      this.lich.sau('canh', T1 + B1, () => (tieng.nhac(), tieng.gio(), buiChan(giua, 9, 1.6)));
    }
    cung(T1 + B1, B2, dap ? giua : tu, dich, 1.4, true);
    const T2 = T1 + B1 + B2;
    this.lich.sau('canh', T2, () => {
      v.nv.lon(0);
      const nang = v.phai === 'rua-nui';
      tieng.upBai();
      this.lac(nang ? 0.2 : 0.07);
      buiChan(dich, nang ? 20 : 11, nang ? 2.6 : 1.7);
      for (let i = 0; i < 5; i++) this.nayChen[i] = nang ? 2.2 : 0.9;
      if (lo.lengthSq() > 0) v.nv.dien('di_bo', { tocDo: 1.4 });
      else v.nv.dien('ngoi_xuong');
    });
    if (lo.lengthSq() > 0) {
      this.lich.chay('canh', T2 + 0.15, 0.6, (h) => v.nv.goc.position.lerpVectors(dich, den, h), em.deu);
      this.lich.sau('canh', T2 + 0.75, () => v.nv.dien('ngoi_xuong'));
    }
  }

  private veGhe(hienToi: boolean): void {
    // Lúc chơi, mắt người xem ở ngay ghế của mình, nên ẩn cả người lẫn ghế cho thoáng bàn.
    [...this.vai.keys()].forEach((id, i) => {
      const g = this.vat.ghe[i];
      if (g) g.visible = hienToi || id !== this.toi;
    });
    for (const [id, v] of this.vai) {
      v.nv.goc.position.copy(v.ghe);
      v.nv.goc.rotation.set(0, 0, 0);
      v.nv.huong(TAM);
      v.nv.goc.visible = hienToi || id !== this.toi;
      v.nv.camDo(null);
      v.nv.lon(0);
      v.nv.lem(false);
      v.nv.hon(!v.song);
      v.nv.dien('ngoi_tho');
    }
    this.bong?.huy();
    this.bong = null;
    this.laUp.visible = this.trang.visible = false;
    (this.chop.material as THREE.MeshBasicMaterial).opacity = 0;
  }

  private donCanh(tt: TrangThai): void {
    this.coCan = false;
    const nang = this.canhNang;
    this.canhNang = false;
    this.lich.huy('canh');
    this.lich.huy('may');
    if (nang) {
      this.vat.dat(0);
      this.veGhe(false);
    }
    this.laUp.visible = tt.van?.pha.k === 'cho_boc';
    this.trang.visible = false;
    this.vat.sach.position.copy(this.vat.sachGoc);
    this.vat.sach.rotation.set(0, 0, 0);
    this.veBan(nang ? 0.9 : 0.6);
  }
  /** Đưa máy về bàn trà. Đang ở tận ngoài sân thì cắt thẳng, kẻo lỡ mất chuyện ở bàn. */
  private veBan(dai: number): void {
    this.quay(this.khuonBan(), Math.hypot(this.mat.nhin.x, this.mat.nhin.z) > 1.3 ? 0 : dai);
  }
  private canhNang = false;
  private dangMung = false;

  private mungThang(id: string): void {
    const v = this.vai.get(id);
    if (!v) return;
    this.dangMung = true;
    this.veGhe(true);
    this.lich.huy('may');
    v.nv.goc.position.copy(SAN);
    v.nv.goc.rotation.y = 0;
    v.nv.dien('dung_tho');
    v.nv.dien('ra_mat', { giu: true });
    const nhin = SAN.clone().add(V(0, 0.64, 0));
    this.quay(this.doc ? { nhin, huong: V(0.2, 0.06, 1), rong: 1.6, cao: 4.4, lech: [0, 0.29] } : { nhin, huong: V(0.2, 0.06, 1), rong: 3.4, cao: 1.9, lech: [this.thap ? -0.32 : -0.22, 0] }, 0);
    this.quay(this.doc ? { nhin, huong: V(-0.1, 0.1, 1), rong: 1.4, cao: 4, lech: [0, 0.29] } : { nhin, huong: V(-0.1, 0.1, 1), rong: 3.1, cao: 1.75, lech: [this.thap ? -0.32 : -0.22, 0] }, 7, { em: em.ra, tre: 0.02 });
    for (let i = 0; i < 6; i++) this.lich.sau('canh', 0.45 + i * 0.7, () => this.hu.tungSao(SAN.clone().add(V((Math.random() - 0.5) * 1.6, 1.6, -0.2)), 12, { luc: 2.4, co: 0.06 }));
  }

  // ---- Diễn sự kiện ----

  dien(sk: SuKien, tt: TrangThai): void {
    this.duoiGio();
    this.coCanh = true;
    this.toi = tt.toi;
    // Cảnh trước còn dở (bỏ qua, hoặc máy bị trễ) thì dọn sạch trước khi vào cảnh mới.
    if (this.canhNang) {
      this.canhNang = false;
      this.lich.huy('canh');
      this.lich.huy('may');
      this.vat.dat(0);
      this.veGhe(false);
      this.veBan(0.5);
    }
    const vai = (id: string) => this.vai.get(id);
    const khac = (...tru: string[]) => [...this.vai.entries()].filter(([id, v]) => v.song && !tru.includes(id)).map(([, v]) => v);
    switch (sk.k) {
      case 'chia':
        for (let i = 0; i < 8; i++) this.lich.sau('canh', i * 0.17, () => tieng.nhac());
        return;
      case 'luot':
        if (sk.nguoi === tt.toi) (tieng.toiLuot(), rung(25));
        return;
      case 'ra_chieu': {
        const v = vai(sk.nguoi);
        if (!v) return;
        v.nv.dien('ra_chieu');
        const tu = v.ghe.clone().multiplyScalar(0.8).setY(0.95);
        const den = v.ghe.clone().setLength(0.36).setY(MAT_BAN + 0.008);
        this.laUp.visible = true;
        this.laUp.position.copy(tu);
        this.lich.chay('canh', 0.2, 0.2, (k) => {
          this.laUp.position.lerpVectors(tu, den, k);
          this.laUp.position.y += 0.12 * Math.sin(Math.PI * k);
          this.laUp.rotation.set(0, Math.atan2(v.ghe.x, v.ghe.z) + (1 - k) * 5, (1 - k) * 0.7);
        }, em.vao);
        this.lich.sau('canh', 0.4, () => {
          tieng.upBai();
          this.lac(0.05);
          this.hu.phunKhoi(den, 7, { luc: 0.8, co: 0.03, len: 0.1 });
          for (let i = 0; i < 5; i++) this.nayChen[i] = 1 + Math.random() * 0.5;
        });
        this.lich.sau('canh', 0.45, () => tieng.hoChieu());
        return;
      }
      case 'khong_boc':
        this.laUp.visible = false;
        return;
      case 'boc': {
        const b = vai(sk.nguoi);
        const bi = vai(sk.bi);
        b?.nv.dien('ra_chieu');
        this.quay({ nhin: this.laUp.position.clone(), huong: V(0, 0.8, 1), rong: 0.95, cao: 1 }, 0.45, { em: em.ra, nhom: 'may' });
        this.lich.sau('canh', 0.3, () => bi?.nv.dien('mo_hoi'));
        this.lich.sau('canh', 0.95, () => {
          this.laUp.visible = false;
          this.quay(this.khuonBan(), 0.9);
        });
        // Lá lật xong, dấu đóng xuống rồi mọi người mới phản ứng.
        this.lich.sau('canh', 1.45, () => {
          if (sk.that) {
            b?.nv.dien('giat_minh');
            bi?.nv.dien('ra_chieu');
            for (const v of khac(sk.nguoi, sk.bi)) v.nv.dien('cuoi');
          } else {
            bi?.nv.dien('giat_minh');
            for (const v of khac(sk.bi)) v.nv.dien('cuoi');
          }
        });
        return;
      }
      case 'thoat': {
        const v = vai(sk.nguoi);
        if (!v) return;
        tieng.gio();
        this.hu.phunKhoi(v.ghe.clone().add(V(0, 0.4, 0)), 12, { luc: 1.4, co: 0.08 });
        v.nv.dien('cuoi');
        return;
      }
      case 'liec':
        vai(sk.nguoi)?.nv.dien('ra_chieu');
        tieng.nhac();
        return;
      case 'tron': {
        tieng.gio();
        this.lich.chay('canh', 0, 0.9, (k) => {
          this.vat.sach.rotation.y = k * Math.PI * 4;
          this.vat.sach.position.y = this.vat.sachGoc.y + Math.sin(Math.PI * k) * 0.4;
        });
        for (const v of khac()) this.lich.sau('canh', 0.25, () => v.nv.dien('giat_minh'));
        return;
      }
      case 'lay': {
        const v = vai(sk.nguoi);
        const q = vai(sk.tu);
        v?.nv.dien('ra_chieu');
        this.lich.sau('canh', 0.4, () => q?.nv.dien('giat_minh'));
        return;
      }
      case 'hut':
        vai(sk.nguoi)?.nv.dien('mo_hoi');
        return;
      case 'rut':
      case 'trung_no':
        return this.luyen(sk);
      case 'nhet_xong':
        vai(sk.nguoi)?.nv.dien('ra_chieu');
        tieng.nhac();
        this.trang.visible = false;
        return;
      case 'chet':
        return this.chet(sk);
      case 'roi': {
        const v = vai(sk.nguoi);
        if (v) this.hu.phunKhoi(v.ghe.clone().add(V(0, 0.7, 0)), 22, { luc: 1.3 });
        return;
      }
      case 'het':
        return this.mungThang(sk.thang);
    }
  }

  private luyen(sk: Extract<SuKien, { k: 'rut' | 'trung_no' }>): void {
    const v = this.vai.get(sk.nguoi);
    if (!v) return;
    const H = HOI_HOP_MS / 1000;
    const goc = this.vat.sachGoc.clone().add(V(0, 0.07, 0));
    const len = goc.clone().add(V(0, 0.42, 0));
    const vat = this.trang.material.color.set('#fbf5e6');
    this.trang.visible = sk.nguoi !== this.toi; // trang của mình thì đã có lá bài lớn trên màn hình
    const k0 = this.khuonBan();
    this.quay({ ...k0, nhin: k0.nhin.clone().lerp(v.ghe.clone().setY(0.7), 0.35), rong: k0.rong * 0.8, cao: k0.cao * 0.8 }, H + 0.3, { em: em.vaoRa });
    // Trang nhấc lên, khựng, rồi mới rời hẳn. Giống hệt nhau dù lành hay sai.
    this.lich.chay('canh', 0, H, (k) => {
      const kh = k < 0.6 ? 0.35 * em.ra(k / 0.6) : 0.35 + 0.65 * em.vaoRa((k - 0.6) / 0.4);
      this.trang.position.lerpVectors(goc, len, kh);
      this.trang.rotation.set(0.9 * kh, 0.12, Math.sin(k * 24) * 0.05 * k);
    }, em.deu);
    this.lich.sau('canh', H * 0.45, () => {
      for (const [id, x] of this.vai) if (x.song && id !== sk.nguoi) x.nv.dien('mo_hoi');
    });
    if (sk.k === 'rut') {
      const ve = v.ghe.clone().multiplyScalar(0.85).setY(0.7);
      this.lich.chay('canh', H, 0.35, (k) => (this.trang.position.lerpVectors(len, ve, k), this.trang.scale.setScalar(1 - 0.7 * k)), em.vao);
      this.lich.sau('canh', H + 0.36, () => ((this.trang.visible = false), this.trang.scale.setScalar(1)));
      return;
    }
    this.lich.sau('canh', H, () => {
      vat.set('#c8352b');
      // Trang bay về phía máy rồi nhường chỗ cho lá bài 2D bung ra cùng lúc.
      const o = this.trang.position.clone();
      this.lich.chay('canh', 0, 0.16, (k) => (this.trang.position.lerpVectors(o, this.may.position, k * 0.45), k === 1 && (this.trang.visible = false)), em.vao);
    });
    this.lich.sau('canh', H + LANG_MS / 1000, () => {
      this.lac(0.12);
      for (const [id, x] of this.vai) if (x.song && id !== sk.nguoi) x.nv.dien('giat_minh');
      if (sk.coDan) v.nv.dien('tau_hoa', { tu: 0.85 });
    });
    if (sk.coDan) {
      this.lich.sau('canh', H + LANG_MS / 1000 + 0.6, () => {
        // Đang phồng tới đỉnh thì xì hơi, chưa kịp nổ.
        v.nv.dien('mo_hoi', { hoa: 0.3 });
        this.hu.phunKhoi(v.ghe.clone().add(V(0, 0.95, 0.1)), 18, { luc: 1.3, co: 0.07, mau: ['#dff0e4', '#fbf5e6', '#bcd9c6'] });
      });
    }
  }

  // ---- Bốn kiểu chết. Mỗi cảnh dài 6,5 giây. ----

  private chet(sk: Extract<SuKien, { k: 'chet' }>): void {
    const n = this.vai.get(sk.nguoi);
    if (!n) return;
    this.canhNang = true;
    this.lich.huy('canh');
    this.lich.huy('may');
    this.trang.visible = this.laUp.visible = this.vat.den.visible = false;
    [...this.vai.values()].forEach((v, i) => {
      v.nv.goc.visible = true;
      const g = this.vat.ghe[i];
      if (g) g.visible = true;
    });
    const ht = sk.hungThu.map((id) => this.vai.get(id)).filter((v) => v !== undefined);
    const h = ht[0];
    if (sk.kieu === 'hoa_khi' && h) this.hoaKhi(n, h);
    else if (sk.kieu === 'dau_kiem' && h) this.dauKiem(n, h);
    else if (sk.kieu === 'hoi_dong') this.hoiDong(n, ht.length > 1 ? ht : [...this.vai.values()].filter((v) => v !== n));
    else this.tauHoa(n);
  }

  /**
   * Ẩn những người (và ghế) đứng chắn giữa máy quay và diễn viên chính. Gọi mỗi lần đổi góc máy.
   * `giu` là các diễn viên của cảnh, không bao giờ bị ẩn.
   */
  private thoang(k: Khuon, giu: Vai[]): void {
    const { o, nhin } = this.tinhKhuon(k);
    const doan = nhin.clone().sub(o).setY(0);
    const L2 = Math.max(1e-6, doan.lengthSq());
    [...this.vai.values()].forEach((v, i) => {
      const p = v.nv.goc.position.clone().sub(o).setY(0);
      const t = THREE.MathUtils.clamp(p.dot(doan) / L2, 0, 0.9);
      const chan = !giu.includes(v) && p.distanceTo(doan.clone().multiplyScalar(t)) < 0.62;
      v.nv.goc.visible = !chan;
      const g = this.vat.ghe[i];
      if (g) g.visible = !chan;
    });
  }
  /** Đổi góc máy kèm dọn chỗ. dai = 0 là cắt thẳng. */
  private goc(k: () => Khuon, dai: number, tre: number, giu: Vai[], e: Em = em.vaoRa): void {
    this.lich.sau('canh', tre, () => {
      const khuon = k();
      this.thoang(khuon, giu);
      this.quay(khuon, dai, { em: e });
    });
  }
  /** Cung bay từ a tới b, đỉnh cao `cao` mét so với đường thẳng nối hai điểm. */
  private bay(v: Vai, tre: number, dai: number, a: () => THREE.Vector3, b: THREE.Vector3, cao: number, e: Em = em.deu): void {
    let tu: THREE.Vector3 | null = null;
    this.lich.chay('canh', tre, dai, (k) => {
      tu ??= a().clone();
      v.nv.goc.position.lerpVectors(tu, b, k).y += 4 * cao * k * (1 - k);
    }, e);
  }
  private xoay(v: Vai, tre: number, dai: number, toi: () => THREE.Vector3): void {
    let tu: number | null = null;
    let den = 0;
    this.lich.chay('canh', tre, dai, (k) => {
      if (tu === null) {
        tu = v.nv.goc.rotation.y;
        const d = toi().clone().sub(v.nv.goc.position);
        den = Math.atan2(d.x, d.z);
      }
      v.nv.goc.rotation.y = gocGan(tu, den, k);
    });
  }
  private bui(o: THREE.Vector3, n = 12, luc = 1.5): void {
    this.hu.phunKhoi(o.clone().setY(o.y + 0.06), n, { luc, co: 0.085, len: 0.12 });
  }

  /** Hồn bay lên từ xác. Xác vẫn nằm đó tới hết cảnh. `lech` là chỗ bụng của xác so với gốc. */
  private xuatHon(n: Vai, tre: number, lech: () => THREE.Vector3 = () => V(0, 0, 0)): void {
    this.lich.sau('canh', tre, () => {
      const o = n.nv.goc.position.clone().add(lech());
      this.hu.phunKhoi(o.clone().add(V(0, 0.3, 0)), 12, { mau: ['#dff1ff', '#ffffff'], luc: 0.7, co: 0.09 });
      const bong = new NhanVat(this.mau, n, n.trung, n.dang);
      this.bong?.huy();
      this.bong = bong;
      bong.goc.position.copy(o);
      bong.goc.rotation.y = n.nv.goc.rotation.y;
      bong.hon(true, 0);
      this.canh.add(bong.goc);
      this.lich.chay('canh', 0.12, 0.7, (k) => {
        bong.hon(true, k);
        bong.goc.position.y = o.y - 0.25 + 0.5 * k;
      }, em.ra);
    });
  }
  private bong: NhanVat | null = null;

  /** Bị ngay tại bàn. Nổ một tiếng gọn, không làm cháy cả màn hình. */
  private tauHoa(n: Vai): void {
    const o = n.ghe.clone();
    const dau = () => o.clone().add(CAO_DAU);
    const BUM = 2.63; // clip tau_hoa nổ ở giây 2,083
    const khac = [...this.vai.values()].filter((v) => v !== n && v.song);
    this.goc(() => this.can(n, 1.9, 2.4), 0.5, 0, [n]);
    this.quay(this.can(n, 1.15, 1.95, { cheo: 0.12 }), BUM - 0.6, { tre: 0.52, em: em.vao });
    this.lich.sau('canh', 0.55, () => n.nv.dien('tau_hoa', { giu: true }));
    // Người cùng bàn thấy ấm nước sắp sôi thì toát mồ hôi, mỗi người nhận ra một lúc.
    khac.forEach((v, i) => this.lich.sau('canh', 0.85 + i * 0.17, () => (v.nv.dien('mo_hoi'), v.nv.anDon(v.ghe.clone().sub(o), 0.35))));
    for (let i = 0; i < 6; i++) {
      this.lich.sau('canh', 0.75 + i * 0.3, () => {
        const a = n.nv.goc.rotation.y;
        for (const x of [-0.27, 0.27]) this.hu.phunKhoi(dau().add(V(Math.cos(a) * x, 0, -Math.sin(a) * x)), 1 + Math.floor(i / 2), { luc: 0.5 + i * 0.1, co: 0.032 + i * 0.004, len: 0.35, trai: 0.05 });
        tieng.xiHoi();
      });
    }
    this.lich.sau('canh', BUM, () => {
      tieng.no();
      rung([60, 30, 90]);
      this.loe(0.4, 0.22);
      this.lac(0.12);
      n.nv.lem(true);
      const g = o.clone().add(V(0, 0.65, 0));
      this.lich.chay('canh', 0, 0.14, (k) => this.hu.tiaNo(g.clone().add(V(0, 0.2, 0)), this.may, 1, k), em.ra);
      this.hu.phunKhoi(g, 9, { mau: ['#4a4038', '#6b5f52', '#e9a52b'], luc: 2.6, co: 0.15, trai: 0.3, doi: 0.45 });
      this.hu.tungSao(g, 14, { luc: 3.2, co: 0.06 });
      for (let i = 0; i < 5; i++) this.nayChen[i] = 1.5;
      for (const v of khac) (v.nv.dien('giat_minh'), v.nv.anDon(v.nv.goc.position.clone().sub(o), 0.6));
      this.quay(this.can(n, 2.6, 2.5, { cheo: 0.5 }), 0.4, { em: em.ra });
    });
    for (let i = 0; i < 6; i++) this.lich.sau('canh', BUM + 0.9 + i * 0.32, () => this.hu.phunKhoi(dau().add(V(0, 0.25, 0)), 1, { mau: ['#4a4038', '#6b5f52'], luc: 0.2, co: 0.045, len: 0.5, trai: 0.06 }));
    this.quay(this.can(n, 1.8, 2.3, { cheo: 0.25 }), 1.4, { tre: BUM + 0.75 });
    this.lich.sau('canh', 4.45, () => {
      const k = this.can(n, 2.4, 2.75, { cheo: 0.25 });
      this.quay({ ...k, nhin: k.nhin.add(V(0, 0.38, 0)) }, 0.8); // nới khung đón hồn
    });
    this.xuatHon(n, 4.7);
  }

  /** Ngay tại bàn: một người đang khoe võ, người kia thò tay xuống gầm bàn. */
  private hoaKhi(n: Vai, h: Vai): void {
    const RUT = 1.35;
    const NO = RUT + 1; // clip ban_tai_ban bắn ở giây 1
    const DAT = NO + 1.9; // clip trung_dan_ngoi: lưng chạm đất ở giây 1,9
    const khac = [...this.vai.values()].filter((v) => v !== n && v !== h && v.song);
    const xac = () => V(0, 0, -0.75).applyAxisAngle(V(0, 1, 0), n.nv.goc.rotation.y);
    // Nhìn ngang hông nạn nhân thì mới thấy trọn cú ngã ngửa. Trong các góc đó, lấy góc không bị ai chắn cả người lẫn xác.
    let gocNga: number | null = null;
    const nhinNga = (): number =>
      (gocNga ??= [1.15, -1.15, 1.55, -1.55, 1.95, -1.95]
        .map((cheo) => {
          const { o } = this.tinhKhuon(this.can(n, 3.2, 2.8, { cheo }));
          const ho = [n.ghe, n.ghe.clone().add(xac())].flatMap((dich) => [...this.vai.values()].filter((v) => v !== n).map((v) => new THREE.Line3(o.clone().setY(0), dich).closestPointToPoint(v.ghe, true, V(0, 0, 0)).distanceTo(v.ghe)));
          return { cheo, diem: Math.min(0.75, ...ho) * 2 + Math.cos(n.nv.goc.rotation.y + cheo) * 0.6 };
        })
        .reduce((a, b) => (b.diem > a.diem ? b : a)).cheo);
    const ben = Math.cos(n.nv.goc.rotation.y + 1.15) > Math.cos(n.nv.goc.rotation.y - 1.15) ? 1 : -1;
    const benH = Math.cos(h.nv.goc.rotation.y + 0.75) > Math.cos(h.nv.goc.rotation.y - 0.75) ? 1 : -1;
    this.goc(() => this.can(n, 1.9, 2, { cheo: ben * 0.35 }), 0.45, 0, [n, h]);
    // Khoe hai chiêu, vỗ bàn chan chát.
    for (const t of [0.1, 0.78]) this.lich.sau('canh', t, () => (n.nv.dien('ra_chieu', { tocDo: 1.5 }), tieng.gio()));
    this.xoay(h, 0.9, 0.3, () => n.ghe);
    this.xoay(n, RUT + 0.35, 0.25, () => h.ghe);
    this.lich.sau('canh', RUT + 0.4, () => n.nv.dien('giat_minh'));
    this.lich.sau('canh', RUT, () => {
      h.nv.dien('ban_tai_ban', { hoa: 0.1 });
    });
    // Tay thò xuống gầm bàn rồi mới có súng; thổi khói, quay súng xong thì cất lại chỗ cũ.
    this.lich.sau('canh', RUT + 0.29, () => (tieng.nhac(), h.nv.camDo(this.mau.sung.clone(), true)));
    this.lich.sau('canh', RUT + 2.75, () => h.nv.camDo(null));
    this.goc(() => this.can(h, 1.7, 1.7, { cheo: benH * 0.75 }), 0, RUT + 0.02, [h]);
    this.goc(() => this.can(h, 1.3, 1.4, { cheo: benH * 0.6 }), 0.85, RUT + 0.05, [h], em.deu);
    this.lich.sau('canh', NO, () => {
      tieng.sung();
      rung(120);
      this.loe(0.7, 0.2);
      this.lac(0.14);
      this.hu.phunKhoi(h.nv.dauDo(V(0, 0.054, 0.34)), 16, { mau: ['#fbf5e6', '#cfc7b8', '#e9a52b'], luc: 1.6, co: 0.065, trai: 0.04 });
      n.nv.dien('trung_dan_ngoi', { giu: true, hoa: 0.05, mat: 'giat_minh' });
      for (const v of khac) (v.nv.dien('giat_minh'), v.nv.anDon(v.ghe, 0.4));
      for (let i = 0; i < 5; i++) this.nayChen[i] = 1.2;
    });
    // Màn dọc hẹp: dời khung về phía người bắn để cả hai cùng lọt vào hình.
    const veH = (k: Khuon): Khuon => (this.doc ? { ...k, nhin: k.nhin.clone().lerp(h.ghe.clone().setY(k.nhin.y), 0.4), rong: 3.1 } : k);
    this.goc(() => veH(this.can(n, 2.6, 2.2, { cheo: nhinNga() })), 0, NO + 0.24, [n, h]);
    this.lich.sau('canh', NO + 0.26, () => this.hu.tungSao(n.ghe.clone().add(V(0, 0.75, 0)), 8, { luc: 1.6, co: 0.05 }));
    this.lich.sau('canh', DAT, () => {
      tieng.upBai();
      this.lac(0.09);
      this.bui(n.ghe.clone().add(xac()), 16);
    });
    this.goc(() => {
      const k = this.can(n, 3.2, 2.8, { cheo: nhinNga() });
      return veH({ ...k, nhin: k.nhin.add(xac().multiplyScalar(0.6)).add(V(0, 0.25, 0)) });
    }, 0.9, DAT + 0.1, [n, h]);
    this.xuatHon(n, DAT + 0.95, xac);
  }

  /** Người bị nghi oan nổi giận: rượt từ bàn trà ra tận sân đấu, đánh một trận ra trò rồi mới phân thắng bại. */
  private dauKiem(n: Vai, h: Vai): void {
    const c = SAN.clone().add(V(0.1, 0, 0.1));
    const [a, b] = [c.clone().add(V(0.55, 0, 0)), c.clone().add(V(-0.55, 0, 0))]; // h bên phải, n bên trái, cách nhau 1,1 m
    const duong = (g: THREE.Vector3, den: THREE.Vector3) => {
      // Vòng ra ngoài mép bàn: ghế phía sau thì chạy đường sau, còn lại chạy phía trước.
      const giua = g.z < -0.3 ? V(-1.4, 0, -2.6) : V(g.x * 0.6 - 0.4, 0, 3.4);
      return new THREE.QuadraticBezierCurve3(g.clone(), giua, den.clone());
    };
    const chayTheo = (v: Vai, tre: number, dai: number, den: THREE.Vector3, clip: string) => {
      const d = duong(v.ghe, den);
      const vong = d.getLength() / dai / 2; // clip chạy đúng nhịp chân ở 2 m/giây
      this.lich.sau('canh', tre - 0.3, () => v.nv.dien('bat_chay', { hoa: 0.08, giu: true, tocDo: 1.6, mat: v === n ? 'giat_minh' : undefined }));
      this.lich.sau('canh', tre, () => (tieng.gio(), this.bui(v.ghe, 10), v.nv.dien(clip, { hoa: 0.08, lap: true, tocDo: vong, mat: v === n ? 'giat_minh' : undefined })));
      const truoc = v.nv.goc.rotation.y;
      this.lich.chay('canh', tre, dai, (k) => {
        d.getPointAt(k, v.nv.goc.position);
        const t = d.getTangentAt(k);
        v.nv.goc.rotation.y = gocGan(truoc, Math.atan2(t.x, t.z), Math.min(1, k * 6));
      }, em.deu);
      for (let t = 0.2; t < dai; t += 0.2) this.lich.sau('canh', tre + t, () => this.hu.phunKhoi(v.nv.goc.position.clone().setY(0.05), 3, { luc: 0.6, co: 0.06, len: 0.1 }));
      this.lich.sau('canh', tre + dai, () => (this.bui(den, 14, 1.8), tieng.nhac()));
    };
    const CHAY = 0.75;
    const TOI = CHAY + 1.7;
    const DUOI = 1.15;
    const TOI_H = DUOI + 1.65;
    const RUT = TOI_H + 0.1;
    const D = RUT + 0.7; // bắt đầu clip đấu đôi
    const DAT = D + 4.29;
    this.goc(() => this.khuonBan(), 0.4, 0, [n, h]);
    this.lich.sau('canh', 0.08, () => n.nv.dien('giat_minh', { tocDo: 1.6 }));
    this.xoay(h, 0.05, 0.25, () => n.ghe);
    chayTheo(n, CHAY, TOI - CHAY, b, 'chay');
    chayTheo(h, DUOI, TOI_H - DUOI, a, 'chay_duoi');
    this.lich.sau('canh', CHAY - 0.2, () => {
      const k = this.khuonBan();
      this.quay({ ...k, nhin: k.nhin.clone().add(V(-1.5, 0.05, 0.2)), rong: k.rong * 1.25, cao: k.cao * 1.12 }, 1.1);
    });
    // Cắt sang sân đấu dưới trăng, đón hai người lao vào khung.
    const CAT = 1.85;
    const nhin = c.clone().add(V(0, 0.62, 0));
    const ngang: Khuon = { nhin, huong: V(0, 0.07, 1), rong: this.doc ? 2.3 : 3.5, cao: 2.2, lech: [0, 0.03] };
    this.lich.sau('canh', CAT, () => {
      this.vat.dat(1);
      this.vat.trang.scale.setScalar(this.doc ? 0.62 : 0.95);
      for (const v of this.vai.values()) v.nv.goc.visible = v === n || v === h;
      this.quay({ ...ngang, huong: V(-0.75, 0.22, 1), rong: ngang.rong * 1.25, cao: 2.5 }, 0);
      this.quay(ngang, 1.5, { tre: 0.03 });
    });
    for (const [v, den, luc] of [[n, a, TOI], [h, b, TOI_H]] as const) {
      this.xoay(v, luc, 0.22, () => den);
      this.lich.sau('canh', RUT, () => v.nv.dien('rut_kiem', { giu: true, hoa: 0.12 }));
      this.lich.sau('canh', RUT + 0.29, () => (v.nv.camDo(this.mau.kiem.clone()), tieng.nhac()));
    }
    this.lich.sau('canh', TOI, () => n.nv.dien('dung_tho', { hoa: 0.15, mat: 'giat_minh' }));
    this.lich.sau('canh', D, () => {
      h.nv.dien('dau_a', { giu: true, hoa: 0.08 });
      n.nv.dien('dau_b', { giu: true, hoa: 0.08 });
    });
    // Mỗi lần kiếm chạm là một tiếng, một chùm lửa, máy quay nghiêng qua lại theo thế trận.
    // Mốc và chỗ hai lưỡi giao nhau lấy từ clip: [giây, lệch ngang, cao, cách người thắng].
    ([[0.42, 0, 0.98, 0.62], [0.79, 0.12, 0.72, 0.46], [1.17, 0, 0.66, 0.62], [1.5, 0.02, 0.98, 0.64], [1.79, 0.1, 0.8, 0.62], [2.08, 0, 0.93, 0.55]] as const).forEach(([t, x, y, z], i) => {
      this.lich.sau('canh', D + t, () => {
        tieng.kiem();
        this.lac(i === 5 ? 0.12 : 0.05);
        rung(i === 5 ? 60 : 20);
        this.hu.tungSao(a.clone().add(V(-z, y, x)), i === 5 ? 12 : 7, { mau: ['#fbf5e6', '#cfe0ff', '#ffd27a'], luc: 2.6, co: 0.045 });
      });
    });
    this.lich.sau('canh', D + 4.58, () => (tieng.nhac(), h.nv.camDo(null)));
    this.quay({ ...ngang, huong: V(0.5, 0.12, 1), rong: ngang.rong * 0.86, cao: 1.95 }, 0.9, { tre: D + 0.25 });
    this.quay({ ...ngang, huong: V(-0.4, 0.1, 1), rong: ngang.rong * 0.86, cao: 1.95 }, 0.9, { tre: D + 1.15 });
    this.quay({ ...ngang, rong: this.doc ? 1.5 : 2.2, cao: 1.6 }, 0.45, { tre: D + 2.05, em: em.ra }); // ghì kiếm, mặt sát mặt
    this.quay(ngang, 0.18, { tre: D + 2.72, em: em.ra });
    this.lich.sau('canh', D + 2.83, () => {
      n.nv.doiMat('giat_minh');
      tieng.gio();
      tieng.kiem();
      this.loe(0.55, 0.22);
      this.lac(0.1);
      rung(90);
    });
    const xac = V(n.phai === 'rua-nui' ? 0.45 : -0.55, 0, 0);
    this.quay({ ...ngang, nhin: nhin.clone().add(V(this.doc ? -0.4 : -0.15, 0.22, 0)), rong: this.doc ? 2.8 : 4.4, cao: 2.8 }, 0.9, { tre: D + 3.65 });
    this.lich.sau('canh', DAT, () => {
      tieng.upBai();
      this.lac(0.08);
      this.hu.phunKhoi(n.nv.goc.position.clone().add(xac).setY(0.06), 14, { mau: ['#8f9ac4', '#c5cdea'], co: 0.08 });
    });
    this.xuatHon(n, DAT + 0.6, () => xac);
  }

  /** Một người đại diện phóng qua bàn đá nạn nhân bay ra chỗ trống. Cả bọn khinh công theo, rồi mới hội đồng. */
  private hoiDong(n: Vai, ds: Vai[]): void {
    const g = n.ghe;
    // Chỗ trống gần ghế nhất: ghế trước thì bay thẳng ra trước, ghế bên nào thì chéo ra bên đó.
    const o = Math.abs(g.x) < 0.3 ? V(0, 0, 2.75) : V(Math.sign(g.x) * 1.9, 0, 2.35);
    const di = o.clone().sub(g).setY(0).normalize();
    // Người đá là người ngồi xa nạn nhân nhất, để có đà bay qua bàn.
    const da = [...ds].sort((x, y) => y.ghe.distanceTo(g) - x.ghe.distanceTo(g))[0]!;
    const DA = 0.4;
    const TRUNG = DA + 0.54; // clip phi_cuoc chạm ở giây 0,54
    const NHIP = 0.2; // clip an_don và dam: bốn cú mỗi giây, chạy nhanh 1,25 lần
    const DAM = TRUNG + 1.5;
    const SO_CU = 8;
    const GUC = DAM + SO_CU * NHIP;
    const DAT = GUC + 0.75;
    const rongBay: Khuon = { nhin: V(o.x * 0.5, 0.75, 1), huong: V(o.x === 0 ? 0.75 : Math.sign(o.x) * -0.2, 0.32, 1), rong: this.doc ? 2.8 : 5, cao: this.doc ? 3.1 : 3.6, lech: [0, 0.07] };
    this.goc(() => this.khuonBan(), 0.35, 0, [n, da, ...ds]);
    this.lich.sau('canh', 0.1, () => n.nv.dien('mo_hoi'));
    // Cú đá: chân chạm khi gốc cách nạn nhân 0,7 m, rồi theo đà lướt qua.
    const cham = g.clone().addScaledVector(di, -0.7);
    const quaBan = Math.hypot(cham.x, cham.z) < 0.95 ? MAT_BAN + 0.12 : 0;
    const dapDat = g.clone().addScaledVector(di, 0.75);
    this.xoay(da, 0.1, 0.25, () => g);
    this.lich.sau('canh', DA, () => (tieng.gio(), da.nv.dien('phi_cuoc', { giu: true, hoa: 0.08 }), this.bui(da.ghe, 10)));
    this.bay(da, DA + 0.25, 0.3, () => da.ghe, cham.clone().setY(quaBan), 0.55);
    this.lich.chay('canh', DA + 0.25, 0.3, () => da.nv.huong(g), em.deu);
    this.bay(da, TRUNG, 0.4, () => cham.clone().setY(quaBan), dapDat, 0.15);
    this.lich.sau('canh', DA + 0.95, () => this.bui(dapDat, 10));
    this.goc(() => rongBay, 0.5, DA + 0.1, [n, ...ds]);
    this.lich.sau('canh', TRUNG, () => {
      tieng.no();
      rung(80);
      this.loe(0.35, 0.15);
      this.lac(0.16);
      this.hu.tungSao(g.clone().add(V(0, 0.7, 0)), 12, { luc: 3, co: 0.06 });
      n.nv.goc.rotation.y = Math.atan2(-di.x, -di.z); // bay ngửa: lưng hướng về chỗ trống
      n.nv.dien('bi_da', { giu: true, hoa: 0.05, mat: 'giat_minh' });
      for (let i = 0; i < 5; i++) this.nayChen[i] = 2;
    });
    const roi = o.clone().addScaledVector(di, -0.45);
    this.bay(n, TRUNG, 0.7, () => g, roi, 0.75);
    this.lich.sau('canh', TRUNG + 0.7, () => (tieng.upBai(), this.lac(0.12), this.bui(roi, 18, 2)));
    this.lich.chay('canh', TRUNG + 0.7, 0.4, (k) => n.nv.goc.position.lerpVectors(roi, o, k), em.ra);
    // Cả bọn đáp xuống thành vòng cung phía bàn, chừa mặt trước cho máy quay.
    ds.forEach((v, i) => {
      const goc = Math.PI + (ds.length > 1 ? (i / (ds.length - 1) - 0.5) * 3.5 : 0.9);
      const huong = V(Math.sin(goc), 0, Math.cos(goc));
      const gan = o.clone().add(V(huong.x * 0.6, 0, huong.z * 0.54));
      const sau = o.clone().add(V(huong.x * 1.5, 0, -0.75 + huong.z * 0.2));
      const cat = v === da ? TRUNG + 0.75 : TRUNG + 0.1 + i * 0.09;
      const T = v === da ? 0.55 : 1.21; // khinh_cong: rời đất 0,25, chạm đất 1,46
      if (v !== da) {
        this.xoay(v, cat, 0.2, () => o);
        this.lich.sau('canh', cat, () => (tieng.gio(), v.nv.dien('khinh_cong', { giu: true, hoa: 0.1, tocDo: 1.25 })));
      }
      const bat = v === da ? cat : cat + 0.2;
      const dai = v === da ? T : T / 1.25;
      this.bay(v, bat, dai, () => v.nv.goc.position, gan, v === da ? 0.25 : 1.1);
      this.lich.sau('canh', bat + dai, () => {
        this.bui(gan, 8);
        v.nv.huong(o);
        v.nv.dien('dam', { lap: true, tocDo: 0.25 / NHIP, hoa: 0.1, tu: (i * 0.25) % 1 });
      });
      this.lich.sau('canh', GUC, () => v.nv.dien('phui_tay', { hoa: 0.15 }));
      this.lich.chay('canh', GUC, 0.4, (k) => {
        v.nv.goc.position.lerpVectors(gan, sau, k).y = 0.14 * Math.sin(Math.PI * k);
        v.nv.huong(o);
      }, em.ra);
      this.lich.sau('canh', DAT, () => v.nv.anDon(huong, 0.3));
    });
    const HUONG_NGA = -Math.PI / 2; // mặt quay sang trái, ngã ngửa sang phải: máy thấy trọn cú ngã
    this.goc(() => ({ nhin: o.clone().add(V(0, 0.62, 0)), huong: V(0.2, 0.22, 1), rong: this.doc ? 2.3 : 3.6, cao: 2.5, lech: [0, 0.04] }), 0.7, TRUNG + 0.75, [n, ...ds]);
    this.lich.sau('canh', DAM - 0.1, () => (tieng.dam(), rung([40, 60, 40, 60, 40, 60, 40]), n.nv.dien('an_don', { lap: true, tocDo: 0.25 / NHIP, hoa: 0.12, mat: 'giat_minh' })));
    let quayTu: number | null = null;
    this.lich.chay('canh', DAM, GUC - DAM, (k) => {
      quayTu ??= n.nv.goc.rotation.y;
      n.nv.goc.rotation.y = quayTu + (gocGan(quayTu, HUONG_NGA, 1) - quayTu - Math.PI * 2) * k;
    }, em.deu);
    for (let j = 0; j < SO_CU; j++) {
      this.lich.sau('canh', DAM + j * NHIP, () => {
        const v = ds[j % ds.length]!;
        const vao = o.clone().sub(v.nv.goc.position).setY(0).normalize();
        n.nv.anDon(vao, 0.8);
        this.hu.tungSao(o.clone().addScaledVector(vao, -0.2).setY(0.45 + Math.random() * 0.6), 4, { luc: 2.8, co: 0.065 });
        this.hu.phunKhoi(o.clone().add(V((Math.random() - 0.5) * 1.4, 0.12, 0.3)), 7, { luc: 1, co: 0.13, trai: 0.25, doi: 0.6, mau: ['#ead9b3', '#f3e6c8', '#d9c290'] });
        this.lac(0.05);
      });
    }
    this.lich.sau('canh', GUC, () => {
      n.nv.dien('bi_ha', { giu: true, hoa: 0.08, mat: 'giat_minh' });
      tieng.upBai();
      this.lac(0.12);
      this.hu.tungSao(o.clone().add(V(0, 1.1, 0)), 14, { luc: 3, co: 0.065 });
    });
    this.lich.sau('canh', DAT, () => (tieng.upBai(), this.lac(0.1), this.bui(o.clone().add(V(0.3, 0, 0)), 18)));
    this.quay({ nhin: o.clone().add(V(0, 0.95, 0)), huong: V(-0.12, 0.24, 1), rong: this.doc ? 2.4 : 3.9, cao: 3, lech: [0, 0.03] }, 0.9, { tre: DAT + 0.1 });
    this.xuatHon(n, DAT + 0.7, () => V(0.6, 0, 0));
  }

  // ---- Mỗi khung hình ----

  /**
   * Đồng hồ sân khấu luôn khớp giờ thật, vì cả bàn diễn theo cùng một nhịp. Máy yếu hay vừa bị che thì chia phần đã lỡ
   * thành bước nhỏ mà chạy bù, chứ không diễn chậm lại rồi bị cắt cụt cảnh.
   */
  private duoiGio(): void {
    const nay = performance.now();
    const tre = Math.min(20, (nay - this.truoc) / 1000);
    this.truoc = nay;
    const buoc = () => {
      for (let con = tre; con > 0; con -= 0.05) {
        const dt = Math.min(0.05, con);
        this.gio += dt;
        this.lich.buoc(dt);
        this.hu.buoc(dt);
        this.rungMay *= Math.exp(-7 * dt);
        if (!this.ngoai) this.liecNhau();
        for (const v of this.vai.values()) v.nv.capNhat(dt);
        this.bong?.capNhat(dt);
        for (let i = 0; i < this.nayChen.length; i++) this.nayChen[i] = Math.max(0, this.nayChen[i]! - dt * 2.4);
      }
    };
    if (tre > 0.5) imLang(buoc);
    else buoc();
  }
  /**
   * Vẽ dưới 30 hình/giây suốt hai đợt đo thì hạ độ nét một nấc: mờ đi chút còn hơn giật. Máy chỉ bận nhất thời thì sau đó
   * nâng lại; nâng mà lại giật thì thôi, giữ nấc thấp.
   */
  private giuNhip(): void {
    this.nhipVe.push(this.truoc);
    if (this.nhipVe.length <= 40) return;
    const dai = this.nhipVe.slice(1).map((t, i) => t - this.nhipVe[i]!).sort((a, b) => a - b)[20]!;
    this.nhipVe.length = 0;
    this.cham = dai > 34 ? this.cham + 1 : 0;
    this.nhanh = dai < 19 ? this.nhanh + 1 : 0;
    const san = Math.min(1, this.netToiDa);
    if (this.cham >= 2 && this.net > san) {
      if (this.daNang) this.netToiDa = this.net * 0.75;
      this.datNet(Math.max(san, this.net * 0.75));
    } else if (this.nhanh >= 8 && this.net < this.netToiDa) {
      this.daNang = true;
      this.datNet(Math.min(this.netToiDa, this.net / 0.75));
    }
  }
  private datNet(net: number): void {
    this.net = net;
    this.cham = this.nhanh = 0;
    this.ve.setPixelRatio(net);
  }

  private khungHinh(): void {
    this.duoiGio();
    this.giuNhip();
    this.vat.buoc(this.gio);
    this.may.position.copy(this.mat.o);
    this.may.lookAt(this.mat.nhin);
    this.vat.choThoang(this.mat.o, this.mat.nhin);
    if (this.rungMay > 0.001) {
      const r = this.rungMay;
      this.may.position.add(V(Math.sin(this.gio * 71) * r * 0.5, Math.sin(this.gio * 83 + 1) * r * 0.5, 0));
      this.may.rotateZ(Math.sin(this.gio * 59) * r * 0.08);
    }
    // Dời khung bằng ống kính trượt, không dời máy: chừa chỗ cho chữ mà máy không chui xuống đất.
    this.may.updateProjectionMatrix();
    this.may.projectionMatrix.elements[8] = -2 * this.mat.lx;
    this.may.projectionMatrix.elements[9] = -2 * this.mat.ly;
    this.may.projectionMatrixInverse.copy(this.may.projectionMatrix).invert();
    this.vat.chen.forEach((c, i) => {
      const n = this.nayChen[i]!;
      c.position.y = MAT_BAN + Math.abs(Math.sin((1 - Math.min(1, n)) * 9)) * n * 0.05;
      c.rotation.z = Math.sin(this.gio * 31 + i) * 0.16 * Math.min(1, n);
    });
    (this.vat.den.material as THREE.MeshBasicMaterial).opacity = 0.6 + 0.3 * Math.sin(this.gio * 4);
    const nhip = this.itDong.matches ? 0 : Math.sin(this.gio * 5);
    for (const [id, v] of this.vai) v.nv.haoQuang(this.vat.den.visible && id === this.luot && !this.canhNang ? 0.027 + 0.006 * nhip : 0);
    this.datNhan();
    this.ve.render(this.canh, this.may);
  }

  private readonly tam = new THREE.Vector3();
  private datNhan(): void {
    const c = this.ve.domElement;
    const [W, H] = [c.clientWidth, c.clientHeight];
    // Dòng trạng thái mọc lên từ đáy cố định, dài nhất hai hàng chữ: bảng tên treo dưới ghế phải dừng ở trên đó.
    const tt = document.querySelector<HTMLElement>('.trang-thai');
    const day = document.querySelector<HTMLElement>('.day-man');
    // Màn ngang hẹp không đủ chỗ xếp bảng tên giữa hai cụm nút góc: treo hẳn xuống dưới hàng nút.
    const tranTren = H < 520 && !this.doc ? (day && W < 760 ? 58 : 44) : 62;
    const tran = day ? day.offsetTop - 4 : tt ? tt.offsetTop + tt.offsetHeight - CAO_TRANG_THAI : H;
    const o: { el: HTMLElement; duoi: boolean; dau: number; x: number; y: number; w: number; h: number }[] = [];
    for (const [id, el] of nhan) {
      const v = this.vai.get(id);
      if (!v) continue;
      // Màn dọc: hai người ngồi gần máy treo bảng dưới ghế, khỏi che mặt người ngồi sau.
      const duoi = this.ngoai ? this.ngoai.nhanDuoi?.(id) === true : this.doc && this.vai.size > 3 && v.ghe.z > -0.05;
      el.toggleAttribute('data-duoi', duoi);
      if (duoi) this.tam.copy(v.nv.goc.position).setY(-0.02);
      else v.nv.dinhDau(this.tam);
      this.tam.project(this.may);
      const [w, h] = [el.offsetWidth, el.offsetHeight];
      const cao = ((1 - this.tam.y) / 2) * H;
      const y = duoi ? Math.min(cao, tran - h) : cao - h;
      const dau = ((this.tam.x + 1) / 2) * W;
      o.push({ el, duoi, dau, x: dau - w / 2, y: Math.max(tranTren, y), w, h });
    }
    // Bảng bên dưới cao gần chạm nóc thì không còn chỗ treo: giấu đi, tên ai đã có sẵn trong bảng đó.
    const chat = day !== null && o.some((b) => !b.duoi && b.y + b.h > tran + 4);
    for (const b of o) b.el.toggleAttribute('data-khuat', chat || (day !== null && b.duoi && tran < tranTren + 2 * b.h));
    // Đẩy các bảng chồng nhau ra hai bên, rồi kéo cả dãy vào trong màn.
    for (let i = o.length - 1; i >= 0; i--) if (o[i]!.el.hasAttribute('data-khuat')) o.splice(i, 1);
    o.sort((a, b) => a.x - b.x);
    const cham = (a: (typeof o)[number], b: (typeof o)[number]) => Math.abs(a.y - b.y) < Math.max(a.h, b.h) + 2;
    const HO = 6;
    // Hàng trên cùng chừa chỗ cho hai nút tròn ở mỗi góc.
    const le = (b: (typeof o)[number]) => (b.y < 56 ? CHO_NUT : HO);
    for (let i = 0; i < o.length; i++) {
      o[i]!.x = Math.max(le(o[i]!), o[i]!.x);
      for (let j = 0; j < i; j++) if (cham(o[j]!, o[i]!)) o[i]!.x = Math.max(o[i]!.x, o[j]!.x + o[j]!.w + HO);
    }
    for (let i = o.length - 1; i >= 0; i--) {
      o[i]!.x = Math.min(o[i]!.x, W - le(o[i]!) - o[i]!.w);
      for (let j = i + 1; j < o.length; j++) if (cham(o[j]!, o[i]!)) o[i]!.x = Math.min(o[i]!.x, o[j]!.x - HO - o[i]!.w);
    }
    for (const b of o) {
      b.el.style.transform = `translate(${b.x.toFixed(1)}px, ${b.y.toFixed(1)}px)`;
      // Bảng bị đẩy lệch thì mũi tên vẫn chỉ đúng đầu người ngồi đó.
      b.el.style.setProperty('--tro', `${THREE.MathUtils.clamp(b.dau - b.x, 14, b.w - 14).toFixed(1)}px`);
    }
    for (const [id, el] of bong) {
      const v = this.vai.get(id);
      if (!v) continue;
      v.nv.dinhDau(this.tam);
      this.tam.project(this.may);
      const [w, h] = [el.offsetWidth, el.offsetHeight];
      const dau = ((this.tam.x + 1) / 2) * W;
      const x = THREE.MathUtils.clamp(dau - w / 2, HO, W - w - HO);
      const y = Math.max(tranTren, ((1 - this.tam.y) / 2) * H - h - 8);
      el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      el.style.setProperty('--tro', `${THREE.MathUtils.clamp(dau - x, 16, w - 16).toFixed(1)}px`);
    }
  }

  huy(): void {
    this.ve.setAnimationLoop(null);
    this.doCo.disconnect();
    this.vat.dat(0);
    for (const v of this.vai.values()) v.nv.huy();
    this.canh.traverse((o) => {
      const m = o as THREE.Mesh;
      m.geometry?.dispose();
      for (const x of [m.material].flat()) x?.dispose();
    });
    this.ve.dispose();
  }
}

/** Ai ngồi quanh bàn trà, còn sống không, tới lượt ai, ai thắng: giống nhau cho đánh bài, lắc chén và nội gián. */
function banDangChoi(tt: TrangThai): { ids: string[]; song(id: string): boolean; luot: string; thang: string | undefined } | null {
  const { van, tran } = tt;
  if (van) return { ids: van.nguoi.map((n) => n.id), song: (id) => van.nguoi.find((n) => n.id === id)?.song ?? true, luot: van.pha.k === 'het' ? '' : dangLam(tt), thang: van.pha.k === 'het' ? van.pha.thang : undefined };
  if (tran?.tro !== 'chen' && tran?.tro !== 'gian') return null;
  const thang = tran.pha.k === 'het' ? tran.pha.thang[0] : undefined;
  const ids = tran.nguoi.map((n) => n.id);
  if (tran.tro === 'gian') {
    const { pha } = tran;
    return { ids, song: (id) => tran.nguoi.find((n) => n.id === id)?.con ?? true, luot: pha.k === 'ta' ? pha.ai : pha.k === 'doan' ? pha.gian : '', thang };
  }
  const { pha } = tran;
  const conXuc = (id: string) => tran.nguoi.some((n) => n.id === id && n.so > 0) || (pha.k === 'loai' && pha.nguoi === id);
  return { ids, song: conXuc, luot: pha.k === 'ho' ? tran.luot : '', thang };
}

/** Xoay từ góc a sang b theo đường ngắn nhất. */
function gocGan(a: number, b: number, k: number): number {
  const d = THREE.MathUtils.euclideanModulo(b - a + Math.PI, Math.PI * 2) - Math.PI;
  return a + d * k;
}
