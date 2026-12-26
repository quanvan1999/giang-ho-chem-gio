/** Một đại hiệp: mẫu 3D có xương, lớp mặt đổi được, và cách chuyển giữa các động tác. */
import * as THREE from 'three';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { tenMau, type Gioi, type Phai } from '../../luat/kieu.ts';
import { veMau, vlHaoQuang, type Mau } from './mau.ts';

type Mat = 'thuong' | 'nham' | 'giat_minh' | 'cuoi' | 'lem_muoi';
type Nen = 'dung_tho' | 'ngoi_tho';
interface CachDien { tu?: number; tocDo?: number; lap?: boolean; hoa?: number; giu?: boolean; mat?: Mat }

const MAT_CLIP: Record<string, Mat> = { cuoi: 'cuoi', giat_minh: 'giat_minh', mo_hoi: 'giat_minh', trung_dan: 'giat_minh', tau_hoa: 'giat_minh', dau_kiem_thua: 'giat_minh' };
/** Clip lặp nhưng chỉ dùng như một phản ứng: diễn bấy nhiêu giây rồi về tư thế nền. */
const PHAN_UNG: Record<string, number> = { cuoi: 1.9, mo_hoi: 2 };
/** Nét mặt đổi theo giờ trong các dáng ra mắt: [từ giây, đến giây, mặt]. */
const MAT_RA_MAT: Record<string, Record<string, [number, number, Mat][]>> = {
  'rua-nui': { ra_mat_2: [[1.5, 2.1, 'nham'], [2.8, 99, 'nham']] },
  'lang-vuon': { ra_mat_2: [[1.3, 99, 'nham']], ra_mat_3: [[1.7, 99, 'giat_minh']] },
  'rua-nui-nu': { ra_mat_2: [[1.17, 2.83, 'nham']], ra_mat_3: [[0.75, 1.83, 'nham'], [2.25, 2.67, 'nham'], [2.67, 2.88, 'giat_minh']] },
  'dong-nat-nu': { ra_mat: [[1.83, 2.5, 'cuoi']], ra_mat_2: [[1, 1.42, 'nham']], ra_mat_3: [[1.17, 2.08, 'cuoi'], [2.75, 2.92, 'nham']] },
  'lang-vuon-nu': { ra_mat: [[1.33, 2.25, 'nham'], [2.92, 99, 'nham']], ra_mat_2: [[1.42, 2.08, 'nham'], [2.63, 3.08, 'nham']], ra_mat_3: [[1.17, 1.54, 'nham'], [2.17, 2.58, 'cuoi'], [2.79, 3.17, 'giat_minh']] },
  'tra-da-nu': { ra_mat: [[1.25, 2.5, 'nham']], ra_mat_2: [[1.92, 2.67, 'cuoi']], ra_mat_3: [[1.17, 1.92, 'cuoi'], [2.5, 2.88, 'cuoi']] },
  'giao-nham-nu': { ra_mat: [[1.67, 2.33, 'cuoi']], ra_mat_2: [[2.08, 2.67, 'giat_minh']], ra_mat_3: [[0.75, 1.33, 'nham'], [1.33, 1.92, 'cuoi']] },
};
/** Đai lưng cho người thứ hai, ba… trùng phái. */
const DAI = ['', '#e9a52b', '#fbf5e6', '#1d1a26', '#7a4b9a'];

export class NhanVat {
  readonly goc = new THREE.Group();
  private readonly than: THREE.Object3D;
  private readonly dangRaMat: number;
  private readonly dau: THREE.Object3D;
  private readonly tron: THREE.AnimationMixer;
  private readonly clip = new Map<string, THREE.AnimationClip>();
  private readonly vl;
  private readonly mat = new Map<string, THREE.Object3D>();
  private nen: Nen = 'dung_tho';
  private dang: THREE.AnimationAction | null = null;
  private tenDang = '';
  private con = Infinity;
  private t = Math.random() * 9;
  private chop = 2 + Math.random() * 3;
  private matNay: Mat = 'thuong';
  private laHon = false;
  private lemMuoi = false;
  private doMo = 1;
  private lonGoc = 0;
  /** Độ nghiêng do ăn đòn, và vận tốc của nó: một lò xo tắt dần chồng lên mọi clip. */
  private readonly nga = new THREE.Vector2();
  private readonly ngaV = new THREE.Vector2();
  private readonly matRaMat: Record<string, [number, number, Mat][]>;
  private quang: { day: { value: number }; vo: THREE.Mesh[] } | null = null;
  private doCam: { o: THREE.Object3D; an: THREE.Object3D[] } | null = null;
  /** Quay đầu về phía ai đó khi đang rảnh tay rảnh chân: góc hiện tại và góc muốn tới. */
  private ngoai = 0;
  private nhinVe: THREE.Vector3 | null = null;

  constructor(mau: Mau, ai: { phai: Phai; gioi: Gioi }, trung: number, dangRaMat: number) {
    this.dangRaMat = dangRaMat;
    this.matRaMat = MAT_RA_MAT[tenMau(ai)] ?? {};
    const g = mau.nguoi.get(tenMau(ai))!;
    this.than = SkeletonUtils.clone(g.scene);
    this.goc.add(this.than);
    this.vl = veMau(this.than);
    this.than.traverse((o) => {
      o.frustumCulled = false;
      if (o.name.startsWith('mat_')) this.mat.set(o.name.slice(4), o);
    });
    const dai = this.vl.get('dai_lung');
    if (dai && trung > 0) dai.color.set(DAI[trung % DAI.length]!);
    if (dai) dai.userData.goc = dai.color.clone();
    for (const c of [...mau.clip, ...g.animations]) this.clip.set(c.name, c); // clip riêng của phái đè lên clip chung
    // Clip chung có bản cho nữ thì nữ dùng bản đó.
    if (ai.gioi === 'nu') for (const [ten, c] of [...this.clip]) if (ten.endsWith('_nu')) this.clip.set(ten.slice(0, -3), c);
    const quyen = this.clip.get('trung_dan');
    if (quyen) this.clip.set('mua_quyen', THREE.AnimationUtils.subclip(quyen, 'mua_quyen', 3, 24, 24));
    this.tron = new THREE.AnimationMixer(this.than);
    this.dau = this.than.getObjectByName('dau')!;
    this.doiMat('thuong');
    this.dien('dung_tho');
  }

  doiMat(m: Mat): void {
    this.matNay = m;
    for (const [ten, o] of this.mat) o.visible = ten === m;
  }

  /** Clip không lặp diễn xong thì tự về tư thế nền, trừ khi `giu`. */
  dien(ten: string, o: CachDien = {}): void {
    if (ten === 'dung_tho' || ten === 'ngoi_tho') this.nen = ten;
    if (ten === 'ngoi_xuong') this.nen = 'ngoi_tho';
    if (ten === 'ra_mat') ten = this.clip.has(`ra_mat_${this.dangRaMat + 1}`) ? `ra_mat_${this.dangRaMat + 1}` : 'ra_mat';
    const c = this.clip.get(ten);
    if (!c) return;
    const nen = ten === 'dung_tho' || ten === 'ngoi_tho';
    if (nen && this.tenDang === ten) return;
    const phanUng = PHAN_UNG[ten];
    const lap = o.lap ?? (nen || phanUng !== undefined || ten === 'di_bo' || ten === 'mua_quyen');
    const a = this.tron.clipAction(c);
    const cu = this.dang;
    a.reset().setEffectiveTimeScale(o.tocDo ?? 1).setEffectiveWeight(1).setLoop(lap ? THREE.LoopRepeat : THREE.LoopOnce, Infinity);
    a.clampWhenFinished = true;
    a.time = o.tu ?? (nen ? Math.random() * c.duration : 0);
    a.play();
    if (cu && cu !== a) cu.crossFadeTo(a, o.hoa ?? 0.16, false);
    this.dang = a;
    this.tenDang = ten;
    this.con = o.giu ? Infinity : (phanUng ?? (lap ? Infinity : (c.duration - a.time) / (o.tocDo ?? 1)));
    this.doiMat(this.lemMuoi ? 'lem_muoi' : (o.mat ?? MAT_CLIP[ten] ?? 'thuong'));
  }

  capNhat(dt: number): void {
    this.t += dt;
    const theoGio = this.matRaMat[this.tenDang];
    if (theoGio && this.dang) this.doiMat(theoGio.find(([a, b]) => this.dang!.time >= a && this.dang!.time < b)?.[2] ?? 'thuong');
    this.con -= dt;
    if (this.con <= 0) this.dien(this.nen, { hoa: 0.28 });
    this.tron.update(dt);
    if (!theoGio && (this.matNay === 'thuong' || this.matNay === 'nham')) {
      this.chop -= dt;
      if (this.chop < 0) {
        this.doiMat(this.matNay === 'thuong' ? 'nham' : 'thuong');
        this.chop = this.matNay === 'nham' ? 0.11 : 2 + Math.random() * 4;
      }
    }
    this.quayDau(dt);
    // Chia nhỏ bước để lò xo không bung khi máy giật khung.
    for (let con = Math.min(dt, 0.1); con > 0; con -= 1 / 120) {
      const h = Math.min(con, 1 / 120);
      this.ngaV.addScaledVector(this.nga, -190 * h).multiplyScalar(Math.exp(-9 * h));
      this.nga.addScaledVector(this.ngaV, h);
    }
    // Lộn vòng quanh bụng chứ không quanh gót chân.
    this.than.rotation.x = this.lonGoc + this.nga.y;
    this.than.position.set(this.nga.x * 0.3, 0.6 - 0.6 * Math.cos(this.lonGoc), -0.6 * Math.sin(this.lonGoc) + this.nga.y * 0.3);
    if (this.laHon) this.than.position.y += 0.2 + Math.sin(this.t * 1.7) * 0.06;
    this.than.rotation.z = (this.laHon ? Math.sin(this.t * 0.9) * 0.05 : 0) - this.nga.x;
  }

  nhin(diem: THREE.Vector3 | null): void {
    this.nhinVe = diem;
  }
  private quayDau(dt: number): void {
    let dich = 0;
    if (this.nhinVe && this.tenDang === this.nen) {
      const d = Math.atan2(this.nhinVe.x - this.goc.position.x, this.nhinVe.z - this.goc.position.z) - this.goc.rotation.y;
      dich = THREE.MathUtils.clamp(Math.atan2(Math.sin(d), Math.cos(d)), -0.95, 0.95);
    }
    this.ngoai += (dich - this.ngoai) * (1 - Math.exp(-7 * dt));
    if (Math.abs(this.ngoai) < 0.002) return;
    // Xoay quanh trục đứng của sân khấu, chồng lên động tác thở đang chạy.
    const cha = this.dau.parent!.getWorldQuaternion(new THREE.Quaternion());
    const xoay = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), this.ngoai);
    this.dau.quaternion.premultiply(cha.clone().invert().multiply(xoay).multiply(cha));
  }

  lem(co: boolean): void {
    this.lemMuoi = co;
    this.nhuom();
    this.doiMat(co ? 'lem_muoi' : 'thuong');
  }
  hon(co: boolean, doMo = 1): void {
    this.laHon = co;
    this.doMo = doMo;
    this.nhuom();
  }
  /** Viền sáng quanh người đang tới lượt; 0 là tắt. */
  haoQuang(day: number): void {
    if (day > 0 && !this.quang) {
      this.quang = { day: { value: day }, vo: [] };
      const vl = vlHaoQuang(this.quang.day);
      const vien: THREE.Mesh[] = [];
      this.than.traverse((o) => void ((o as THREE.Mesh).isMesh && ((o as THREE.Mesh).material as THREE.Material).name === 'vien' && vien.push(o as THREE.Mesh)));
      for (const m of vien) {
        const da = m as THREE.SkinnedMesh;
        const vo = da.isSkinnedMesh ? new THREE.SkinnedMesh(m.geometry, vl) : new THREE.Mesh(m.geometry, vl);
        if (vo instanceof THREE.SkinnedMesh) vo.bind(da.skeleton, da.bindMatrix);
        vo.frustumCulled = false;
        m.add(vo);
        this.quang.vo.push(vo);
      }
    }
    if (!this.quang) return;
    this.quang.day.value = day;
    for (const v of this.quang.vo) v.visible = day > 0;
  }
  /** Ăn một cú đẩy về phía `huong` (hướng trong sân khấu). `luc` 1 là một cú đấm, 0.3 là giật mình. */
  anDon(huong: THREE.Vector3, luc: number): void {
    const g = Math.atan2(huong.x, huong.z) - this.goc.rotation.y;
    this.ngaV.x += Math.sin(g) * luc * 5;
    this.ngaV.y += Math.cos(g) * luc * 5;
  }
  lon(goc: number): void {
    this.lonGoc = goc;
  }
  private nhuom(): void {
    for (const [ten, m] of this.vl) {
      const goc = m.userData.goc as THREE.Color;
      m.color.copy(goc);
      if (ten === 'vien') m.color.set(this.laHon ? '#3d5f86' : '#1d1a26');
      else if (this.laHon) m.color.lerp(new THREE.Color('#9fd0ff'), 0.65);
      else if (this.lemMuoi) m.color.multiplyScalar(0.36);
      if (m.transparent !== this.laHon) m.needsUpdate = true;
      m.transparent = this.laHon;
      m.opacity = this.laHon ? (ten === 'vien' ? 0.5 : 0.62) * this.doMo : 1;
    }
    this.than.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh && (m.material as THREE.Material).name !== 'vien' && !this.quang?.vo.includes(m)) m.castShadow = !this.laHon;
    });
  }

  /** Đưa đạo cụ vào tay phải, tạm giấu đồ đang cầm. Gốc đạo cụ là chỗ nắm. `trongTay`: giấu cả đồ ở tay trái. */
  camDo(o: THREE.Object3D | null, trongTay = false): void {
    if (this.doCam) {
      this.doCam.o.removeFromParent();
      for (const x of this.doCam.an) x.visible = true;
      this.doCam = null;
    }
    if (!o) return;
    let da: THREE.SkinnedMesh | undefined;
    this.than.traverse((x) => ((x as THREE.SkinnedMesh).isSkinnedMesh ? (da ??= x as THREE.SkinnedMesh) : undefined));
    const i = da?.skeleton.bones.findIndex((b) => b.name === 'vat_R') ?? -1;
    if (!da || i < 0) return;
    // Đạo cụ dựng thẳng theo dáng gốc của mẫu, nên bù ngược hướng gốc của xương.
    const q = new THREE.Quaternion();
    da.skeleton.boneInverses[i]!.decompose(new THREE.Vector3(), q, new THREE.Vector3());
    o.quaternion.copy(q);
    o.position.set(0, 0, 0);
    da.skeleton.bones[i]!.add(o);
    const an = (trongTay ? ['do_R', 'do_L'] : ['do_R']).map((ten) => this.than.getObjectByName(ten)).filter((x) => x !== undefined);
    for (const x of an) x.visible = false;
    this.doCam = { o, an };
  }
  /** Vị trí đạo cụ đang cầm, trong không gian sân khấu. */
  dauDo(lech: THREE.Vector3): THREE.Vector3 {
    return this.doCam ? this.doCam.o.localToWorld(lech.clone()) : this.goc.position.clone().setY(0.8);
  }
  /** Điểm ngay trên đỉnh đầu, để treo bảng tên. */
  dinhDau(ra: THREE.Vector3): void {
    this.dau.getWorldPosition(ra).y += 0.66;
  }
  huong(v: THREE.Vector3): void {
    this.goc.rotation.y = Math.atan2(v.x - this.goc.position.x, v.z - this.goc.position.z);
  }
  co(ten: string): boolean {
    return this.clip.has(ten);
  }
  huy(): void {
    this.tron.stopAllAction();
    this.goc.removeFromParent();
    for (const m of this.vl.values()) m.dispose();
    (this.quang?.vo[0]?.material as THREE.Material | undefined)?.dispose();
  }
}
