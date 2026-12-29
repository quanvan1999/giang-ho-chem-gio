/** Lôi đài: sàn gỗ tròn, mọi người đứng quanh, từng đòn diễn lần lượt. */
import * as THREE from 'three';
import type { DaiNhin, Don } from '../../luat/loi-dai.ts';
import { DAI_LO_MS, DAI_LOAI_MS, DON_CHAM_MS, DON_MS, daiDienMs } from '../../luat/nhip.ts';
import { rung, tieng } from '../am-thanh.ts';
import type { TrangThai } from '../kho.ts';
import type { DoNghe, Khuon, SanNgoai } from './do-nghe.ts';
import { phang } from './mau.ts';
import { em, type Em } from './nhip-dien.ts';

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const TAM = V(-3, 0, 1.1);
const CAO = 0.24;
const [R_SAN, R_DUNG] = [2.05, 1.4];
const [LO, DON, CHAM, LOAI] = [DAI_LO_MS / 1000, DON_MS / 1000, DON_CHAM_MS / 1000, DAI_LOAI_MS / 1000];

export class SanDai implements SanNgoai {
  private readonly do: DoNghe;
  private readonly nhom = new THREE.Group();
  /** Vòng khí hộ thân của người đang đỡ. */
  private readonly khien = Array.from({ length: 5 }, vongKhi);
  private readonly cho = new Map<string, THREE.Vector3>();
  private dangO = '';
  private khuonNay: () => Khuon = () => this.khuonRong();

  constructor(doNghe: DoNghe) {
    this.do = doNghe;
    this.nhom.add(sanGo(), ...this.khien);
    doNghe.canh.add(this.nhom);
  }
  hien(co: boolean): void {
    this.nhom.visible = co;
    if (!co) this.dangO = '';
  }
  khuon(): Khuon {
    return this.khuonNay();
  }
  /** Người đứng nửa sàn phía gần máy treo bảng tên dưới chân, khỏi che mặt người đứng sau. */
  nhanDuoi(id: string): boolean {
    return (this.cho.get(id)?.z ?? -Infinity) > TAM.z + 0.3;
  }
  private quay(k: () => Khuon, dai: number, tre = 0, e?: Em): void {
    this.do.quay(() => ((this.khuonNay = k), k()), dai, tre, e);
  }
  private khuonRong(he = 1): Khuon {
    return this.do.doc()
      ? { nhin: V(TAM.x, 0.75, TAM.z), huong: V(0, 0.62, 1), rong: 3.75 * he, cao: 4.6 * he, lech: [0, 0.1] }
      : { nhin: V(TAM.x, 0.72, TAM.z), huong: V(0, 0.5, 1), rong: 6 * he, cao: (this.do.thap() ? 4.3 : 3.9) * he, lech: [0, this.do.thap() ? 0.06 : 0.1] };
  }

  /** Mình đứng gần máy quay, lệch sang trái để không che người đối diện. */
  private xepCho(tt: TrangThai, t: DaiNhin | null): void {
    const ids = t ? t.nguoi.map((n) => n.id) : tt.phong!.thanhVien.map((n) => n.id);
    const toi = Math.max(0, ids.indexOf(tt.toi));
    for (const k of this.khien) k.visible = false;
    for (const { id } of tt.phong!.thanhVien) if (!ids.includes(id)) this.do.nguoi(id)!.goc.visible = false;
    ids.forEach((id, i) => {
      const nv = this.do.nguoi(id);
      if (!nv) return;
      const n = t?.nguoi[i];
      const song = !n || (n.con && (n.sinh > 0 || (t.pha.k === 'dien' && t.pha.loai.includes(id))));
      const a = -0.42 - ((i - toi) * 2 * Math.PI) / ids.length;
      // Người đã gục thành oan hồn, đứng ngoài đài mà hóng.
      const r = song ? R_DUNG : R_SAN + 0.6;
      const o = V(TAM.x + Math.sin(a) * r, song ? CAO : 0, TAM.z + Math.cos(a) * r * (song ? 0.95 : 0.8));
      this.cho.set(id, o);
      nv.goc.visible = !n || n.con;
      nv.goc.position.copy(o);
      nv.goc.rotation.set(0, 0, 0);
      nv.lon(0);
      nv.camDo(null);
      nv.hon(!song);
      nv.huong(TAM);
      nv.nhin(null);
      nv.dien('dung_tho', { hoa: 0.2 });
    });
  }

  capNhat(tt: TrangThai): void {
    const t = tt.tran?.tro === 'dai' ? tt.tran : null;
    const gd = tt.phong!.giaiDoan;
    const o = gd === 'luat' ? 'luat' : t ? `${t.hiep}-${t.pha.k}-${t.nguoi.filter((n) => n.con).length}` : '';
    if (!o || o === this.dangO) return;
    // Có người bỏ về giữa lúc đang diễn đòn thì cứ diễn nốt.
    const dangDien = t?.pha.k === 'dien' && this.dangO.startsWith(`${t.hiep}-dien`);
    this.dangO = o;
    if (dangDien) return;
    this.do.lich.huy('canh');
    this.do.lich.huy('may');
    this.do.hu.xoa();
    this.xepCho(tt, t);
    if (!t) {
      this.quay(() => ({ ...this.khuonRong(), huong: V(0.5, 0.45, 1), lech: [0, 0.17] }), 0);
      this.quay(() => ({ ...this.khuonRong(), huong: V(-0.5, 0.4, 1), lech: [0, 0.17] }), 26, 0.05, em.deu);
      return;
    }
    const { pha } = t;
    if (pha.k === 'chon') {
      this.quay(() => this.khuonRong(), 0.7);
      const song = t.nguoi.some((n) => n.id === tt.toi && n.con && n.sinh > 0);
      this.do.lich.sau('canh', 0.2, () => (tieng.trong(), song && rung(20)));
    } else if (pha.k === 'dien') {
      const con = ((tt.hanDen ?? 0) - performance.now()) / 1000;
      if (con > daiDienMs(pha.don.length, pha.loai.length > 0) / 1000 - 1) this.dienHiep(pha);
    } else this.mung(pha.thang);
  }

  private dienHiep(p: Extract<DaiNhin['pha'], { k: 'dien' }>): void {
    const { lich, hu } = this.do;
    let k = 0;
    for (const [id, c] of Object.entries(p.chon)) {
      const nv = this.do.nguoi(id);
      const o = this.cho.get(id);
      if (!nv || !o) continue;
      if (c.k === 'van') {
        nv.dien('mua_quyen', { tocDo: 1.3 });
        for (let i = 0; i < 5; i++) lich.sau('canh', 0.1 + i * 0.17, () => hu.phunKhoi(o.clone().add(V(0, 0.1 + i * 0.16, 0)), 4, { mau: ['#ffd36b', '#fff3c9'], luc: 0.5, co: 0.05, len: 0.5, trai: 0.25 }));
        lich.sau('canh', LO, () => nv.dien('dung_tho'));
      } else if (c.k === 'do') {
        nv.dien('ra_chieu', { giu: true });
        const vong = this.khien[k++]!;
        vong.position.copy(o);
        lich.chay('canh', 0.1, 0.35, (h) => ((vong.visible = true), vong.scale.setScalar(Math.max(0.01, h))), em.nay);
      } else {
        nv.huong(this.cho.get(c.nguoi) ?? TAM);
        nv.dien('bat_chay', { giu: true, tocDo: 0.7 });
        if (c.k === 'tuyet') for (let i = 0; i < 6; i++) lich.sau('canh', i * 0.15, () => hu.phunKhoi(o.clone().add(V(0, 0.2, 0)), 5, { mau: ['#c8352b', '#e9a52b', '#4a4038'], luc: 0.9, co: 0.07, len: 0.6, trai: 0.3 }));
      }
    }
    tieng.gio();
    this.quay(() => this.khuonRong(0.94), LO, 0);
    p.don.forEach((d, i) => this.motDon(d, LO + i * DON));
    const T = LO + p.don.length * DON;
    if (p.don.length === 0) for (const id of Object.keys(p.chon)) lich.sau('canh', T, () => this.do.nguoi(id)?.dien('cuoi'));
    if (p.loai.length === 0) return;
    this.quay(() => this.khuonRong(1.12), 0.5, T - 0.1);
    for (const id of p.loai) this.vangKhoiDai(id, T);
  }

  /** Người đánh bay tới, chạm ở mốc CHAM, rồi lộn về chỗ cũ. */
  private motDon(d: Don, T: number): void {
    const { lich, hu } = this.do;
    const [a, b] = [this.do.nguoi(d.tu), this.do.nguoi(d.den)];
    const [oa, ob] = [this.cho.get(d.tu), this.cho.get(d.den)];
    if (!a || !b || !oa || !ob) return;
    const huong = ob.clone().sub(oa).setY(0).normalize();
    const giua = oa.clone().lerp(ob, 0.5);
    this.quay(() => ({ ...this.khuonRong(0.72), nhin: giua.clone().lerp(TAM, 0.35).setY(0.85) }), 0.45, T, em.ra);
    const cham = d.kq === 'cham';
    const bay = (nv: typeof a, tu: THREE.Vector3, den: THREE.Vector3, ve: THREE.Vector3) => {
      lich.sau('canh', T + CHAM - 0.54, () => (nv.huong(ve), nv.dien('phi_cuoc', { giu: true, hoa: 0.08, tocDo: 1 }), tieng.gio(), hu.phunKhoi(tu.clone().add(V(0, 0.05, 0)), 6, { luc: 1.2, co: 0.06, len: 0.1 })));
      lich.chay('canh', T + CHAM - 0.3, 0.3, (k) => (nv.goc.position.lerpVectors(tu, den, k).y += 0.35 * Math.sin(Math.PI * k)), em.deu);
      // Bật ngược về chỗ, lộn một vòng.
      lich.chay('canh', T + CHAM + 0.2, 0.5, (k) => {
        nv.goc.position.lerpVectors(den, tu, k).y += 0.8 * 4 * k * (1 - k) * 0.6;
        nv.lon(k < 1 ? -Math.PI * 2 * k : 0);
      }, em.deu);
      lich.sau('canh', T + CHAM + 0.7, () => (nv.huong(TAM), nv.dien('dung_tho'), hu.phunKhoi(tu.clone().add(V(0, 0.05, 0)), 5, { luc: 0.9, co: 0.05, len: 0.1 })));
    };
    if (cham) {
      bay(a, oa, giua.clone().addScaledVector(huong, -0.42), ob);
      bay(b, ob, giua.clone().addScaledVector(huong, 0.42), oa);
    } else bay(a, oa, ob.clone().addScaledVector(huong, -0.68), ob);
    lich.sau('canh', T + CHAM, () => {
      const diem = (cham ? giua : ob).clone().add(V(0, 0.7, 0));
      if (cham) {
        tieng.kiem();
        hu.tungSao(diem, 16, { mau: ['#fbf5e6', '#cfe0ff', '#ffd27a'], luc: 3, co: 0.055 });
      } else if (d.kq === 'do') {
        tieng.kiem();
        if (d.k === 'tuyet') tieng.dam1();
        hu.tungSao(diem, 12, { mau: ['#9fd0ff', '#ffffff'], luc: 2.6, co: 0.05 });
        const vong = this.khien.find((k) => k.visible && k.position.distanceTo(ob) < 0.01);
        if (vong) lich.chay('canh', 0, 0.35, (k) => vong.scale.setScalar(1 + 0.35 * Math.sin(Math.PI * k)), em.deu);
        if (d.mat > 0) b.anDon(huong, 0.7);
      } else {
        if (d.k === 'tuyet') tieng.no();
        else tieng.dam1();
        b.dien('giat_minh', { hoa: 0.05 });
        b.anDon(huong, d.k === 'tuyet' ? 1.5 : 1);
        hu.tungSao(diem, d.k === 'tuyet' ? 22 : 12, { luc: 3, co: 0.06 });
        hu.phunKhoi(diem, d.k === 'tuyet' ? 14 : 5, { luc: 1.8, co: 0.09 });
        lich.chay('canh', 0, 0.14, (k) => (b.goc.position.lerpVectors(ob, ob.clone().addScaledVector(huong, 0.22), k)), em.ra);
        lich.chay('canh', 0.3, 0.35, (k) => (b.goc.position.lerpVectors(ob.clone().addScaledVector(huong, 0.22), ob, k)));
      }
      this.do.lac(d.k === 'tuyet' ? 0.16 : 0.07);
      rung(d.k === 'tuyet' ? [60, 30, 80] : 35);
    });
  }

  private vangKhoiDai(id: string, T: number): void {
    const { lich, hu } = this.do;
    const nv = this.do.nguoi(id);
    const o = this.cho.get(id);
    if (!nv || !o) return;
    const ra = o.clone().sub(TAM).setY(0).normalize();
    // Ai đứng phía trước thì văng chéo sang bên, khỏi đập vào ống kính.
    if (ra.z > 0.4) ra.set(Math.sign(ra.x || 1), 0, 0.15).normalize();
    const roi = TAM.clone().addScaledVector(ra, R_SAN + 0.75).setY(0);
    lich.sau('canh', T, () => {
      nv.goc.rotation.y = Math.atan2(-ra.x, -ra.z);
      nv.dien('bi_da', { giu: true, hoa: 0.05, mat: 'giat_minh' });
      tieng.dam1();
      hu.tungSao(o.clone().add(V(0, 0.8, 0)), 12, { luc: 3, co: 0.06 });
    });
    lich.chay('canh', T, 0.75, (k) => (nv.goc.position.lerpVectors(o, roi, k).y += 1.1 * 4 * k * (1 - k)), em.deu);
    lich.sau('canh', T + 0.75, () => (tieng.upBai(), this.do.lac(0.12), hu.phunKhoi(roi.clone().setY(0.06), 18, { luc: 2, co: 0.09, len: 0.12 })));
    lich.sau('canh', T + LOAI - 0.45, () => (hu.phunKhoi(nv.goc.position.clone().setY(0.3), 12, { mau: ['#dff1ff', '#ffffff'], luc: 0.7, co: 0.09 }), nv.hon(true), nv.dien('dung_tho'), nv.huong(TAM)));
  }

  private mung(thang: string[]): void {
    const giua = V(TAM.x, CAO, TAM.z + 0.5);
    const rong = (thang.length - 1) * 0.95;
    [...this.cho].filter(([id]) => !thang.includes(id)).forEach(([id], i, ds) => {
      const nv = this.do.nguoi(id);
      nv?.goc.position.set(TAM.x + (i - (ds.length - 1) / 2) * 1.05, CAO, TAM.z - 1.25);
      nv?.huong(giua);
      nv?.dien('cuoi', { lap: true, giu: true });
    });
    thang.forEach((id, i) => {
      const nv = this.do.nguoi(id);
      nv?.hon(false);
      nv?.goc.position.set(giua.x - rong / 2 + i * 0.95, CAO, giua.z);
      nv?.goc.rotation.set(0, 0, 0);
      nv?.dien('ra_mat', { giu: true });
    });
    const k = (cheo: number, he: number): Khuon => {
      const nhin = giua.clone().setY(CAO + 0.64);
      return this.do.doc()
        ? { nhin, huong: V(cheo, 0.1, 1), rong: (1.6 + rong) * he, cao: 4.4 * he, lech: [0, 0.29] }
        : { nhin, huong: V(cheo, 0.1, 1), rong: (3.4 + rong) * he, cao: (2 + rong * 0.4) * he, lech: [this.do.thap() ? -0.32 : -0.22, 0] };
    };
    this.quay(() => k(0.2, 1), 0);
    this.quay(() => k(-0.1, 0.92), 7, 0.02, em.ra);
    for (let i = 0; i < 6; i++) this.do.lich.sau('canh', 0.45 + i * 0.7, () => this.do.hu.tungSao(giua.clone().add(V((Math.random() - 0.5) * 1.6, 1.6, -0.2)), 12, { luc: 2.4, co: 0.06 }));
  }
}

const VIEN = () => new THREE.MeshBasicMaterial({ color: '#1d1a26', side: THREE.BackSide });
function sanGo(): THREE.Group {
  const nhom = new THREE.Group();
  const tru = (r1: number, r2: number, cao: number, y: number, mau: string, vien = 0) => {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, cao, 48), phang(mau));
    m.position.y = y;
    m.receiveShadow = true;
    if (vien > 0) m.add(new THREE.Mesh(new THREE.CylinderGeometry(r1 + vien, r2 + vien, cao + vien, 48), VIEN()));
    nhom.add(m);
  };
  tru(R_SAN, R_SAN + 0.12, CAO, CAO / 2, '#b9824a', 0.03);
  tru(R_SAN - 0.16, R_SAN - 0.16, 0.012, CAO + 0.004, '#c8352b');
  tru(R_SAN - 0.24, R_SAN - 0.24, 0.012, CAO + 0.009, '#d9a866');
  tru(0.5, 0.5, 0.012, CAO + 0.013, '#c8352b');
  tru(0.43, 0.43, 0.012, CAO + 0.018, '#d9a866');
  // Hai cây tre và tấm biển ở phía sau, không bao giờ nằm giữa máy quay và người.
  const cot = (x: number) => {
    const c = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 2.5, 14), phang('#c7a24a'));
    c.add(new THREE.Mesh(new THREE.CylinderGeometry(0.064, 0.074, 2.53, 14), VIEN()));
    c.position.set(x, 1.25, -2.15);
    c.castShadow = true;
    return c;
  };
  const bien = new THREE.Mesh(new THREE.PlaneGeometry(2, 0.62), new THREE.MeshBasicMaterial({ map: chuBien('LÔI ĐÀI') }));
  bien.position.set(0, 2.05, -2.07);
  nhom.add(cot(-1.12), cot(1.12), bien);
  nhom.position.copy(TAM);
  return nhom;
}
function chuBien(chu: string): THREE.CanvasTexture {
  const o = document.createElement('canvas');
  [o.width, o.height] = [768, 238];
  const t = new THREE.CanvasTexture(o);
  t.colorSpace = THREE.SRGBColorSpace;
  const ve = () => {
    const v = o.getContext('2d')!;
    v.fillStyle = '#1d1a26';
    v.fillRect(0, 0, o.width, o.height);
    v.fillStyle = '#c8352b';
    v.fillRect(12, 12, o.width - 24, o.height - 24);
    v.fillStyle = '#fbf5e6';
    v.font = '130px Dela';
    v.textAlign = 'center';
    v.textBaseline = 'middle';
    v.fillText(chu, o.width / 2, o.height / 2 + 6);
    t.needsUpdate = true;
  };
  ve();
  void document.fonts.load('130px Dela', chu).then(ve); // chữ chưa tải xong thì vẽ lại lần nữa
  return t;
}
function vongKhi(): THREE.Group {
  const nhom = new THREE.Group();
  const vl = new THREE.MeshBasicMaterial({ color: '#8fc6ff', transparent: true, opacity: 0.28, depthWrite: false });
  const bau = new THREE.Mesh(new THREE.SphereGeometry(0.68, 28, 18), vl);
  bau.position.y = 0.6;
  bau.scale.y = 1.08;
  const vanh = new THREE.Mesh(new THREE.TorusGeometry(0.66, 0.022, 8, 44).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#2f5d8a' }));
  vanh.position.y = 0.03;
  nhom.add(bau, vanh);
  nhom.visible = false;
  return nhom;
}
