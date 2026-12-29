/** Hai trò chơi quanh bàn trà: lắc chén và nội gián. Người, ghế và cảnh nổ là của SanKhau. */
import * as THREE from 'three';
import type { ChenNhin } from '../../luat/lac-chen.ts';
import type { GianNhin } from '../../luat/noi-gian.ts';
import { CHEN_DEM_MS, CHET_MS } from '../../luat/nhip.ts';
import { rung, tieng } from '../am-thanh.ts';
import type { TrangThai } from '../kho.ts';
import { MAT_BAN } from './canh-vat.ts';
import type { DoNgheBan } from './do-nghe.ts';
import { phang } from './mau.ts';
import { em } from './nhip-dien.ts';

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const CO = 0.062;
const R_CHEN = 0.42;
const DEM = CHEN_DEM_MS / 1000;

/** Bước đang là một cảnh nổ mượn của ván bài: máy quay và người do cảnh đó điều khiển tới hết bước. */
export function dangCanhNo(tt: TrangThai): boolean {
  const t = tt.tran;
  if (tt.phong?.giaiDoan !== 'choi') return false;
  return (t?.tro === 'chen' && t.pha.k === 'loai') || (t?.tro === 'gian' && t.pha.k === 'ket' && t.pha.bi === t.pha.gian && !t.pha.trung);
}

export class TroBan {
  private readonly do: DoNgheBan;
  private readonly nhom = new THREE.Group();
  private readonly chen = Array.from({ length: 5 }, chenUp);
  /** Theo chỗ ngồi, mỗi chỗ ba viên. */
  private readonly xuc = Array.from({ length: 15 }, () => new XucXac());
  private dangO = '';
  private soLoi = 0;

  constructor(doNghe: DoNgheBan) {
    this.do = doNghe;
    this.nhom.add(...this.chen, ...this.xuc.map((x) => x.nhom));
    this.nhom.visible = false;
    doNghe.canh.add(this.nhom);
  }
  tat(): void {
    this.nhom.visible = false;
    this.dangO = '';
  }

  capNhat(tt: TrangThai): void {
    const t = tt.tran;
    if (t?.tro !== 'chen' && t?.tro !== 'gian') return this.tat();
    this.nhom.visible = t.tro === 'chen';
    if (t.tro === 'chen') this.lacChen(t, tt);
    else this.noiGian(t, tt);
  }
  /** Còn bao nhiêu giây của bước này. Vào lại giữa cảnh thì đừng diễn từ đầu. */
  private con = (tt: TrangThai) => ((tt.hanDen ?? 0) - performance.now()) / 1000;
  private doi(o: string): boolean {
    if (o === this.dangO) return false;
    this.dangO = o;
    return true;
  }

  // ---- Lắc chén ----

  private cho(t: ChenNhin): { id: string; o: THREE.Vector3; i: number }[] {
    return t.nguoi.map((n, i) => ({ id: n.id, i, o: this.do.ghe(n.id).clone().setLength(R_CHEN).setY(MAT_BAN) }));
  }
  private upChen(t: ChenNhin): void {
    for (const x of this.xuc) x.nhom.visible = false;
    this.chen.forEach((c) => (c.visible = false));
    for (const { i, o } of this.cho(t)) {
      const c = this.chen[i]!;
      c.visible = t.nguoi[i]!.con && t.nguoi[i]!.so > 0;
      c.position.copy(o);
      c.rotation.set(0, 0, 0);
    }
  }

  private lacChen(t: ChenNhin, tt: TrangThai): void {
    const { pha } = t;
    if (!this.doi(`${t.vong}-${pha.k}-${pha.k === 'ho' && pha.ho ? `${pha.ho.so}-${pha.ho.mat}` : ''}`)) return;
    const { lich } = this.do;
    switch (pha.k) {
      case 'lac':
        lich.huy('canh');
        this.upChen(t);
        this.do.veBan(0.7);
        for (const { id, i, o } of this.cho(t)) {
          if (!this.chen[i]!.visible) continue;
          const tre = 0.1 + i * 0.09;
          lich.sau('canh', tre, () => this.do.nguoi(id)?.dien('ra_chieu'));
          lich.chay('canh', tre, 1.15, (k) => {
            const manh = Math.sin(Math.PI * k);
            this.chen[i]!.position.set(o.x + Math.sin(k * 46) * 0.035 * manh, o.y + Math.abs(Math.sin(k * 30)) * 0.05 * manh, o.z + Math.cos(k * 39) * 0.03 * manh);
          }, em.deu);
        }
        lich.sau('canh', 0.15, () => tieng.lacXuc());
        lich.sau('canh', 1.35, () => (tieng.upBai(), this.do.lac(0.05)));
        return;
      case 'ho':
        this.upChen(t);
        if (pha.ho) (this.do.nguoi(pha.ho.ai)?.dien('ra_chieu'), tieng.hoChieu());
        if (t.luot === tt.toi) (tieng.toiLuot(), rung(25));
        return;
      case 'mo':
        return this.moChen(t, pha);
      case 'loai':
        this.nhom.visible = false;
        if (this.con(tt) > CHET_MS[pha.kieu] / 1000 - 1) this.do.dien({ k: 'chet', nguoi: pha.nguoi, kieu: pha.kieu, hungThu: pha.hungThu, cau: pha.cau }, tt);
        return;
      case 'het':
        this.nhom.visible = false;
    }
  }

  private moChen(t: ChenNhin, p: Extract<ChenNhin['pha'], { k: 'mo' }>): void {
    const { lich, hu } = this.do;
    this.upChen(t);
    this.do.nguoi(p.boc)?.dien('ra_chieu');
    tieng.bocPhot();
    this.do.quay(() => {
      const k = this.do.khuonBan();
      return { ...k, nhin: V(0, MAT_BAN + 0.1, 0), huong: V(0, 0.95, 1), rong: this.do.doc() ? 1.5 : 2.5, cao: this.do.doc() ? 2.9 : 1.75, lech: [0, this.do.doc() ? 0.19 : 0.14] };
    }, 0.7, 0.1);
    lich.sau('canh', 0.3, () => this.do.nguoi(p.ho.ai)?.dien('mo_hoi'));
    const trung: { x: XucXac; o: THREE.Vector3 }[] = [];
    this.cho(t).forEach(({ id, i, o }) => {
      const tay = p.tay[id];
      if (!tay) return;
      const ngang = V(o.z, 0, -o.x).normalize();
      tay.forEach((mat, j) => {
        const x = this.xuc[i * 3 + j]!;
        const cho = o.clone().addScaledVector(ngang, (j - (tay.length - 1) / 2) * CO * 1.45).setY(MAT_BAN + CO / 2);
        x.dat(mat, cho, Math.atan2(o.x, o.z) + (j - 1) * 0.22);
        if (mat === p.ho.mat) trung.push({ x, o: cho });
      });
      const c = this.chen[i]!;
      const ra = o.clone().setLength(R_CHEN + 0.02).addScaledVector(ngang, 0.23);
      lich.chay('canh', 0.75 + i * 0.05, 0.45, (k) => {
        c.position.lerpVectors(o, ra, k).y = MAT_BAN + 0.2 * Math.sin(Math.PI * k);
        c.rotation.z = 0.5 * Math.sin(Math.PI * k);
      });
    });
    lich.sau('canh', 0.75, () => tieng.nhac());
    // Đếm từng viên trúng mặt, nhịp dồn đều tới lúc phán.
    trung.forEach(({ x, o }, n) => {
      const luc = 1.35 + (n * (DEM - 1.5)) / Math.max(1, trung.length);
      lich.sau('canh', luc, () => (x.sang(true), tieng.dem(n)));
      lich.chay('canh', luc, 0.26, (k) => (x.nhom.position.y = o.y + 0.1 * Math.sin(Math.PI * k)), em.deu);
    });
    lich.sau('canh', DEM, () => {
      if (p.that) tieng.latThat();
      else tieng.latDom();
      this.do.lac(0.06);
      this.do.nguoi(p.thua)?.dien('giat_minh');
      for (const n of t.nguoi) if (n.id !== p.thua && p.tay[n.id]) this.do.nguoi(n.id)?.dien('cuoi');
    });
    // Người thua bị hất văng một viên.
    const cua = this.cho(t).find((c) => c.id === p.thua);
    const vien = cua && this.xuc[cua.i * 3]!;
    if (cua && vien) {
      const tu = vien.nhom.position.clone();
      const roi = cua.o.clone().setLength(1.5).setY(CO / 2);
      lich.sau('canh', DEM + 1.1, () => (tieng.nhac(), hu.phunKhoi(tu, 5, { luc: 0.8, co: 0.03 })));
      lich.chay('canh', DEM + 1.1, 0.75, (k) => {
        vien.nhom.position.lerpVectors(tu, roi, k).y += 0.75 * 4 * k * (1 - k);
        vien.nhom.rotation.set(k * 11, k * 5, 0);
      }, em.deu);
      lich.sau('canh', DEM + 1.85, () => tieng.cham());
    }
    this.do.quay(() => this.do.khuonBan(), 0.9, DEM + 1.2);
  }

  // ---- Nội gián ----

  private noiGian(t: GianNhin, tt: TrangThai): void {
    const { lich, hu } = this.do;
    const { pha } = t;
    // Ai vừa tả xong thì đập bàn một cái cho cả bọn biết.
    if (t.loi.length > this.soLoi) {
      const l = t.loi.at(-1)!;
      this.do.nguoi(l.ai)?.dien(l.chu ? 'ra_chieu' : 'mo_hoi');
      if (l.chu) tieng.hoChieu();
    }
    this.soLoi = t.loi.length;
    if (!this.doi(`${t.hiep}-${pha.k}-${pha.k === 'ta' ? t.loi.length : ''}`)) return;
    switch (pha.k) {
      case 'ta':
        if (t.loi.length === 0) (this.do.veBan(0.7), tieng.nhac());
        if (pha.ai === tt.toi) (tieng.toiLuot(), rung(25));
        return;
      case 'bau':
        tieng.bocPhot();
        return;
      case 'lo': {
        const v = pha.bi ?? pha.gian;
        this.do.can(v, 0.8, 0.3, 1.9);
        lich.sau('canh', 0.4, () => this.do.nguoi(v)?.dien('mo_hoi'));
        lich.sau('canh', 2.6, () => {
          const trung = pha.bi === pha.gian;
          if (trung) tieng.latDom();
          else tieng.latThat();
          this.do.lac(0.07);
          this.do.nguoi(v)?.dien(trung || pha.bi ? 'giat_minh' : 'cuoi');
        });
        return;
      }
      case 'doan':
        this.do.veBan(0.7);
        this.do.nguoi(pha.gian)?.dien('mo_hoi');
        if (pha.gian === tt.toi) (tieng.toiLuot(), rung([40, 40, 40]));
        return;
      case 'ket': {
        if (this.con(tt) < 6) return;
        if (dangCanhNo(tt)) return this.do.dien({ k: 'chet', nguoi: pha.gian, kieu: 'hoi_dong', hungThu: t.nguoi.filter((n) => n.con && n.id !== pha.gian).map((n) => n.id), cau: 0 }, tt);
        this.do.can(pha.gian, 0.7, 0, 2);
        const o = this.do.ghe(pha.gian).clone().setY(1.5);
        lich.sau('canh', 0.5, () => (this.do.nguoi(pha.gian)?.dien('cuoi'), tieng.thang()));
        for (let i = 0; i < 3; i++) lich.sau('canh', 0.7 + i * 0.7, () => (hu.tungSao(o, 9, { luc: 2, co: 0.05 }), this.do.nguoi(pha.gian)?.dien('cuoi')));
      }
    }
  }
}

/** Chén úp, có viền mực và một vạch men. */
function chenUp(): THREE.Group {
  const dang = (day: number) => new THREE.CylinderGeometry(0.075 + day, 0.125 + day, 0.105 + day, 22);
  const than = new THREE.Mesh(dang(0), phang('#fbf5e6'));
  than.castShadow = true;
  than.position.y = 0.053;
  const vien = new THREE.Mesh(dang(0.012), new THREE.MeshBasicMaterial({ color: '#1d1a26', side: THREE.BackSide }));
  vien.position.y = 0.053;
  const men = new THREE.Mesh(new THREE.CylinderGeometry(0.111, 0.117, 0.014, 22), phang('#2f5d8a'));
  men.position.y = 0.032;
  const de = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.05, 0.018, 18), phang('#d9c9a4'));
  de.position.y = 0.113;
  return new THREE.Group().add(than, vien, men, de);
}

/** Chấm của từng mặt trên lưới 3 × 3. */
export const CHAM: Record<number, [number, number][]> = {
  1: [[1, 1]], 2: [[0, 0], [2, 2]], 3: [[0, 0], [1, 1], [2, 2]], 4: [[0, 0], [2, 0], [0, 2], [2, 2]],
  5: [[0, 0], [2, 0], [1, 1], [0, 2], [2, 2]], 6: [[0, 0], [2, 0], [0, 1], [2, 1], [0, 2], [2, 2]],
};
function vlMat(mat: number): THREE.MeshBasicMaterial {
  const o = document.createElement('canvas');
  o.width = o.height = 96;
  const v = o.getContext('2d')!;
  v.fillStyle = '#ffffff';
  v.fillRect(0, 0, 96, 96);
  v.fillStyle = mat === 1 || mat === 4 ? '#c8352b' : '#1d1a26';
  for (const [x, y] of CHAM[mat]!) {
    v.beginPath();
    v.arc(22 + x * 26, 22 + y * 26, mat === 1 ? 17 : 11, 0, Math.PI * 2);
    v.fill();
  }
  const t = new THREE.CanvasTexture(o);
  t.colorSpace = THREE.SRGBColorSpace;
  return new THREE.MeshBasicMaterial({ map: t });
}
class XucXac {
  readonly nhom = new THREE.Group();
  private readonly than: THREE.Mesh<THREE.BoxGeometry, THREE.MeshBasicMaterial[]>;
  private readonly mat = [1, 2, 3, 4, 5, 6].map(vlMat);
  constructor() {
    this.than = new THREE.Mesh(new THREE.BoxGeometry(CO, CO, CO), this.mat);
    this.than.castShadow = true;
    const vien = new THREE.Mesh(new THREE.BoxGeometry(CO + 0.01, CO + 0.01, CO + 0.01), new THREE.MeshBasicMaterial({ color: '#1d1a26', side: THREE.BackSide }));
    this.nhom.add(this.than, vien);
    this.nhom.visible = false;
  }
  /** Mặt `mat` ngửa lên trên, mặt đối diện cộng lại bằng bảy. */
  dat(mat: number, o: THREE.Vector3, xoay: number): void {
    const canh = [1, 2, 3, 4, 5, 6].filter((x) => x !== mat && x !== 7 - mat);
    const m = (x: number) => this.mat[x - 1]!;
    this.than.material = [m(canh[0]!), m(7 - canh[0]!), m(mat), m(7 - mat), m(canh[1]!), m(7 - canh[1]!)];
    this.nhom.position.copy(o);
    this.nhom.rotation.set(0, xoay, 0);
    this.nhom.visible = true;
    this.sang(false);
  }
  sang(co: boolean): void {
    for (const m of this.mat) m.color.set(co ? '#ffc94d' : '#fbf5e6');
    this.nhom.scale.setScalar(co ? 1.2 : 1);
  }
}
