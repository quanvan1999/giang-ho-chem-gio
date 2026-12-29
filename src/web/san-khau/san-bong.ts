/** Sân luân lưu: khung thành tre, bóng, và cách diễn từng quả. Mượn máy quay, lịch diễn và nhân vật của SanKhau. */
import * as THREE from 'three';
import type { BongNhin, Huong, KetQua } from '../../luat/luan-luu.ts';
import { BONG_BAY_MS, CHAM_BONG_MS, SUT_MS } from '../../luat/nhip.ts';
import { rung, tieng } from '../am-thanh.ts';
import type { TrangThai } from '../kho.ts';
import type { DoNghe, Khuon, SanNgoai } from './do-nghe.ts';
import { phang } from './mau.ts';
import type { NhanVat } from './nhan-vat.ts';
import { em, type Em } from './nhip-dien.ts';

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/** Tâm vạch vôi trước khung thành. Khoảng sân này nằm giữa sân ra mắt và bàn trà. */
const TAM = V(-3, 0, -1.6);
const [NUA, CAO, SAU] = [1.35, 1.6, 0.75];
const R = 0.14;
const CHAM_DAT = V(TAM.x, R, 1.9);
/** Đứng lệch trái rồi chạy chéo vào, để thân người không che bóng. */
const DUNG_SUT = V(TAM.x - 0.95, 0, 3.7);
const KHAN = [-1.95, 1.95, -2.75].map((x, i) => V(TAM.x + x, 0, [-1.35, -1.35, -0.7][i]!));
const BEN: Record<Huong, number> = { trai: -1, giua: 0, phai: 1 };
const [CHAM, BAY, HET] = [CHAM_BONG_MS / 1000, BONG_BAY_MS / 1000, SUT_MS / 1000];

export class SanBong implements SanNgoai {
  private readonly nhom = new THREE.Group();
  private readonly bong = quaBong();
  private readonly luoi = new Luoi();
  private readonly do: DoNghe;
  private dangO = '';
  private khuonNay: () => Khuon = () => this.khuonSut();

  constructor(doNghe: DoNghe) {
    this.do = doNghe;
    const voi = new THREE.MeshBasicMaterial({ color: '#fbf5e6' });
    const vach = (w: number, d: number, x: number, z: number) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), voi);
      m.position.set(TAM.x + x, 0.012, z);
      return m;
    };
    const [z, rongVung, sauVung] = [TAM.z, 3.7, 2.1];
    this.nhom.add(
      vach(rongVung, 0.05, 0, z), vach(0.05, sauVung, -rongVung / 2, z + sauVung / 2), vach(0.05, sauVung, rongVung / 2, z + sauVung / 2), vach(rongVung + 0.05, 0.05, 0, z + sauVung),
      khungTre(), this.luoi.nhom, this.bong,
    );
    const cham = new THREE.Mesh(new THREE.CircleGeometry(0.09, 20).rotateX(-Math.PI / 2), voi);
    cham.position.set(CHAM_DAT.x, 0.013, CHAM_DAT.z);
    this.nhom.add(cham);
    doNghe.canh.add(this.nhom);
  }

  /** Có đồ của sân này ở đây thì phải dẹp cây cỏ, đá và bàn trà. */
  static readonly vung = new THREE.Box3(V(TAM.x - 3.2, -1, -3.2), V(TAM.x + 2.4, 2, 5.4));

  hien(co: boolean): void {
    this.nhom.visible = co;
    if (!co) this.dangO = '';
  }
  khuon(): Khuon {
    return this.khuonNay();
  }

  private quay(k: () => Khuon, dai: number, tre = 0, e?: Em): void {
    this.do.quay(() => ((this.khuonNay = k), k()), dai, tre, e);
  }
  /** Nhìn từ sau lưng người sút: thấy trọn khung thành. */
  private khuonSut(gan = 1): Khuon {
    return this.do.doc()
      ? { nhin: V(TAM.x, 0.85, 0.2), huong: V(0, 0.36, 1), rong: 4 * gan, cao: 4.4 * gan, lech: [0, 0.04] }
      : { nhin: V(TAM.x, 0.6, 0.9), huong: V(0, 0.4, 1), rong: 6 * gan, cao: 4.5 * gan, lech: [0, this.do.thap() ? 0.02 : 0.05] };
  }
  /** Cận một người đang quay mặt về máy. */
  private khuonCan(o: THREE.Vector3, cheo: number, rong = 1.9, cao = 2): Khuon {
    const doc = this.do.doc();
    return { nhin: V(o.x, 0.72, o.z), huong: V(cheo, 0.16, 1), rong, cao: doc ? cao * 1.7 : cao, lech: [0, doc ? 0.06 : this.do.thap() ? -0.02 : 0.03] };
  }

  capNhat(tt: TrangThai): void {
    const t = tt.tran?.tro === 'bong' ? tt.tran : null;
    const gd = tt.phong!.giaiDoan;
    const o = gd === 'luat' ? 'luat' : t ? `${t.luot}-${t.pha.k}` : '';
    if (!o || o === this.dangO) return;
    const truoc = this.dangO;
    this.dangO = o;
    const ids = tt.phong!.thanhVien.map((n) => n.id);
    this.do.lich.huy('canh');
    this.do.lich.huy('may');
    if (gd === 'luat') {
      this.xepCho(ids, ids[0]!, ids[1]!);
      this.quay(() => ({ ...this.khuonSut(), huong: V(0.45, 0.4, 1), lech: [0, 0.17] }), 0);
      this.quay(() => ({ ...this.khuonSut(), huong: V(-0.45, 0.34, 1), lech: [0, 0.17] }), 22, 0.05, em.deu);
      return;
    }
    if (!t) return;
    const trenSan = t.nguoi.filter((n) => n.con || (t.pha.k === 'dien' && (n.id === t.sut || n.id === t.bat))).map((n) => n.id);
    // Người đã bỏ về và người tới muộn chờ trận sau thì không đứng trên sân.
    for (const id of ids) if (!trenSan.includes(id)) this.do.nguoi(id)!.goc.visible = false;
    switch (t.pha.k) {
      case 'ho':
        this.xepCho(trenSan, t.sut, t.bat);
        this.hoHuong(t, tt.toi);
        return;
      case 'chon':
        if (truoc !== `${t.luot}-ho`) this.xepCho(trenSan, t.sut, t.bat);
        this.ngamNghia(t);
        return;
      case 'dien': {
        // Vào lại giữa cú sút thì đứng nhìn, chờ quả sau.
        this.xepCho(trenSan, t.sut, t.bat);
        const con = ((tt.hanDen ?? 0) - performance.now()) / 1000;
        if (con > HET - 1) this.sut(t, t.pha, trenSan);
        else this.quay(() => this.khuonSut(), 0);
        return;
      }
      case 'het':
        this.mung(t.pha.thang, t);
    }
  }

  private xepCho(ids: string[], sut: string, bat: string): void {
    this.do.hu.xoa();
    this.bong.position.copy(CHAM_DAT);
    this.bong.rotation.set(0, 0, 0);
    this.luoi.yen();
    let k = 0;
    for (const id of ids) {
      const nv = this.do.nguoi(id);
      if (!nv) continue;
      const o = id === sut ? DUNG_SUT : id === bat ? TAM : KHAN[k++ % KHAN.length]!;
      nv.goc.visible = true;
      nv.goc.position.copy(o);
      nv.goc.rotation.set(0, 0, 0);
      nv.lon(0);
      nv.camDo(null);
      nv.dien('dung_tho', { hoa: 0 });
      if (id === bat) nv.goc.position.z += 0.12;
      if (id !== sut && id !== bat) nv.huong(V(TAM.x, 0, 1.2));
      nv.nhin(id === sut ? null : CHAM_DAT);
    }
  }

  /** Người sút quay mặt lại khán giả mà tuyên bố, người bắt đứng xa xa phía sau. */
  private hoHuong(t: BongNhin, toi: string): void {
    this.quay(() => this.khuonCan(DUNG_SUT, -0.12, 1.75), 0);
    this.quay(() => this.khuonCan(DUNG_SUT, 0.1, 1.65), 10, 0.05, em.ra);
    const nv = this.do.nguoi(t.sut);
    this.do.lich.sau('canh', 0.1, () => nv?.dien('ra_mat'));
    if (t.sut === toi) (tieng.toiLuot(), rung(25));
  }

  /** Cả hai cùng cân não: người sút lấy đà, người bắt nhún qua nhún lại. Không gợi ý ai chọn gì. */
  private ngamNghia(t: BongNhin): void {
    const { lich } = this.do;
    const [s, b] = [this.do.nguoi(t.sut), this.do.nguoi(t.bat)];
    tieng.hoChieu();
    s?.dien('ra_chieu');
    lich.chay('canh', 0.75, 0.4, (k) => s && (s.goc.rotation.y = Math.PI * k));
    this.quay(() => this.khuonSut(), 1, 0.5);
    lich.sau('canh', 1.1, () => tieng.coi());
    lich.chay('canh', 1, 24, (k) => b && (b.goc.position.x = TAM.x + Math.sin(k * 24 * 2.6) * 0.22 * Math.min(1, k * 24)), em.deu);
    lich.sau('canh', 3, () => b?.dien('mo_hoi'));
  }

  private sut(t: BongNhin, kq: KetQua, ids: string[]): void {
    const { lich, hu } = this.do;
    const [s, b] = [this.do.nguoi(t.sut), this.do.nguoi(t.bat)];
    const khan = ids.filter((id) => id !== t.sut && id !== t.bat).map((id) => ({ id, nv: this.do.nguoi(id) }));
    if (!s || !b) return;
    this.quay(() => this.khuonSut(), 0);
    this.quay(() => this.khuonSut(0.86), CHAM, 0.02, em.vaoRa);
    s.goc.rotation.y = Math.PI;

    // Chạy đà rồi phi cước: clip phi_cuoc chạm ở giây 0,54, lúc đó gốc người cách bóng 0,7 m.
    const PHI = CHAM - 0.54;
    const giamNhay = V(CHAM_DAT.x - 0.5, 0, CHAM_DAT.z + 1.35);
    const cham = V(CHAM_DAT.x - 0.28, 0.02, CHAM_DAT.z + 0.62);
    const dap = V(CHAM_DAT.x - 0.75, 0, CHAM_DAT.z + 0.1);
    lich.sau('canh', 0.12, () => s.dien('chay', { lap: true, hoa: 0.1 }));
    lich.chay('canh', 0.12, PHI + 0.1 - 0.12, (k) => s.goc.position.lerpVectors(DUNG_SUT, giamNhay, k), em.deu);
    for (const g of [0.3, 0.55, 0.8]) lich.sau('canh', g, () => hu.phunKhoi(s.goc.position.clone().setY(0.05), 5, { luc: 0.9, co: 0.06, len: 0.1 }));
    lich.sau('canh', PHI, () => (tieng.gio(), s.dien('phi_cuoc', { giu: true, hoa: 0.08 })));
    lich.chay('canh', PHI + 0.1, CHAM - PHI - 0.1, (k) => (s.goc.position.lerpVectors(giamNhay, cham, k).y += 0.3 * Math.sin(Math.PI * k)), em.deu);
    lich.chay('canh', CHAM, 0.4, (k) => (s.goc.position.lerpVectors(cham, dap, k).y += 0.1 * Math.sin(Math.PI * k)), em.ra);

    // Bóng bay
    const ben = BEN[kq.sut];
    const dich = V(TAM.x + ben * 1.02, ben === 0 ? 0.85 : 0.62, TAM.z + (kq.vao ? 0 : 0.3));
    lich.sau('canh', CHAM, () => {
      tieng.sut();
      rung(40);
      this.do.lac(0.07);
      hu.tungSao(CHAM_DAT.clone(), 8, { luc: 2.4, co: 0.05 });
      hu.phunKhoi(CHAM_DAT.clone().setY(0.05), 12, { luc: 1.6, co: 0.08, len: 0.1 });
    });
    lich.chay('canh', CHAM, BAY, (k) => {
      this.bong.position.lerpVectors(CHAM_DAT, dich, k).y += 0.35 * Math.sin(Math.PI * k);
      this.bong.rotation.x = -k * 14;
    }, em.deu);

    this.bayNguoi(b, BEN[kq.bay], CHAM + 0.06);
    const TOI = CHAM + BAY;
    if (kq.vao) this.vaoLuoi(dich, TOI, khan.length > 0);
    else this.batDuoc(b, dich, ben, TOI);

    // Lộ kết quả rồi cả sân mới phản ứng.
    lich.sau('canh', TOI + 0.1, () => {
      for (const { id, nv } of khan) nv?.dien(kq.doan[id] === undefined ? 'cuoi' : kq.doan[id] === kq.that ? 'cuoi' : 'giat_minh');
    });
    const [hay, do_, tre] = kq.vao ? [s, b, TOI + 0.85] : [b, s, TOI + 1.05];
    const cho = kq.vao ? dap : V(TAM.x, 0, TAM.z + 0.5);
    lich.sau('canh', tre, () => {
      hay.lon(0);
      hay.goc.rotation.set(0, 0, 0);
      hay.goc.position.copy(cho);
      hay.dien('ra_mat', { giu: true, hoa: 0 });
      tieng.thang();
      for (let i = 0; i < 3; i++) lich.sau('canh', i * 0.6, () => hu.tungSao(cho.clone().add(V((Math.random() - 0.5) * 1.4, 1.5, -0.2)), 10, { luc: 2.2, co: 0.055 }));
    });
    this.quay(() => this.khuonCan(cho, 0.22, 2.1, 2.1), 0, tre);
    this.quay(() => this.khuonCan(cho, -0.1, 1.9, 1.95), 2.2, tre + 0.02, em.ra);
    if (kq.vao) lich.sau('canh', tre + 0.1, () => (do_.goc.rotation.set(0, 0, 0), do_.goc.position.set(TAM.x + BEN[kq.bay] * 0.5, 0, TAM.z + 0.1), do_.dien('mo_hoi', { giu: true })));
    else {
      lich.sau('canh', TOI + 0.15, () => do_.dien('giat_minh', { giu: true }));
      // Máy quay cận khung thành đứng đúng chỗ người sút, nên dời người sút lên đứng nhìn bên cạnh.
      lich.sau('canh', tre, () => {
        do_.goc.position.set(cho.x - 1.05, 0, cho.z - 0.15);
        do_.huong(cho);
        do_.dien('mo_hoi', { giu: true, hoa: 0 });
      });
    }
  }

  /** Người bắt bay về một bên, nằm sóng soài; đoán giữa thì đứng xòe tay chờ. */
  private bayNguoi(b: NhanVat, ben: number, tre: number): void {
    const { lich, hu } = this.do;
    const tu = V(TAM.x, 0, TAM.z + 0.12);
    lich.sau('canh', 0, () => b.goc.position.copy(tu));
    if (ben === 0) return void lich.sau('canh', tre, () => b.dien('ra_chieu', { giu: true, hoa: 0.08 }));
    lich.sau('canh', tre, () => (tieng.gio(), b.dien('nhao_vao', { giu: true, hoa: 0.08, tocDo: 1.3 })));
    const nam = Math.PI / 2 - 0.12;
    lich.chay('canh', tre, 0.46, (k) => {
      b.goc.position.set(tu.x + ben * 0.22 * em.ra(k), 0.5 * Math.sin(Math.PI * Math.min(1, k * 0.62)), tu.z);
      b.goc.rotation.z = -ben * nam * em.ra(k);
    }, em.deu);
    lich.chay('canh', tre + 0.46, 0.2, (k) => (b.goc.position.y = 0.5 * Math.sin(Math.PI * 0.62) * (1 - k) + 0.2 * k), em.vao);
    lich.sau('canh', tre + 0.66, () => {
      tieng.upBai();
      this.do.lac(0.05);
      hu.phunKhoi(b.goc.position.clone().add(V(ben * 0.6, 0.05, 0.2)), 12, { luc: 1.4, co: 0.08, len: 0.1 });
    });
  }

  private vaoLuoi(tu: THREE.Vector3, tre: number, coKhan: boolean): void {
    const { lich } = this.do;
    const sau = tu.clone().setZ(TAM.z - SAU + 0.05);
    lich.chay('canh', tre, 0.13, (k) => this.bong.position.lerpVectors(tu, sau, k), em.deu);
    lich.sau('canh', tre + 0.1, () => (tieng.reo(), rung([30, 40, 80]), this.do.lac(coKhan ? 0.08 : 0.05)));
    lich.chay('canh', tre + 0.1, 1.1, (k) => {
      const phong = Math.exp(-4 * k) * Math.cos(k * 15);
      this.luoi.phong(tu.x, tu.y, 0.4 * phong);
    }, em.deu);
    // Lưới giữ lại, bóng rơi xuống nảy vài cái.
    lich.chay('canh', tre + 0.2, 1.1, (k) => this.bong.position.set(sau.x, R + (tu.y - R) * nay(k), sau.z + 0.28 * k), em.deu);
  }

  private batDuoc(b: NhanVat, tu: THREE.Vector3, ben: number, tre: number): void {
    const { lich, hu } = this.do;
    lich.sau('canh', tre, () => {
      tieng.dam1();
      rung([60, 30, 60]);
      this.do.lac(0.12);
      hu.tungSao(tu.clone(), 14, { luc: 3, co: 0.06 });
      b.doiMat('giat_minh');
      if (ben === 0) b.anDon(V(0, 0, -1), 0.8);
    });
    const roi = V(tu.x + (ben || 0.5) * 0.35, R, tu.z + 1.5);
    lich.chay('canh', tre, 1, (k) => {
      this.bong.position.lerpVectors(tu, roi, em.ra(k));
      this.bong.position.y = R + (tu.y - R) * nay(k) + 0.6 * Math.sin(Math.PI * Math.min(1, k / 0.36));
      this.bong.rotation.x = k * 9;
    }, em.deu);
  }

  private mung(thang: string[], t: BongNhin): void {
    const con = t.nguoi.filter((n) => n.con).map((n) => n.id);
    this.xepCho(con, '', '');
    const giua = V(TAM.x, 0, 1.2);
    const rong = (thang.length - 1) * 0.95;
    thang.forEach((id, i) => {
      const nv = this.do.nguoi(id);
      nv?.goc.position.set(giua.x - rong / 2 + i * 0.95, 0, giua.z);
      nv?.goc.rotation.set(0, 0, 0);
      nv?.nhin(null);
      nv?.dien('ra_mat', { giu: true });
    });
    con.filter((id) => !thang.includes(id)).forEach((id, i) => {
      const nv = this.do.nguoi(id);
      nv?.goc.position.copy(KHAN[i % KHAN.length]!);
      nv?.huong(giua);
      nv?.dien('mo_hoi', { giu: true });
    });
    this.bong.position.set(giua.x + rong / 2 + 0.6, R, giua.z + 0.3);
    const k = (cheo: number, he: number): Khuon => {
      const nhin = giua.clone().setY(0.64);
      return this.do.doc()
        ? { nhin, huong: V(cheo, 0.08, 1), rong: (1.6 + rong) * he, cao: 4.4 * he, lech: [0, 0.29] }
        : { nhin, huong: V(cheo, 0.08, 1), rong: (3.4 + rong) * he, cao: (1.9 + rong * 0.4) * he, lech: [this.do.thap() ? -0.32 : -0.22, 0] };
    };
    this.quay(() => k(0.2, 1), 0);
    this.quay(() => k(-0.1, 0.92), 7, 0.02, em.ra);
    for (let i = 0; i < 6; i++) this.do.lich.sau('canh', 0.45 + i * 0.7, () => this.do.hu.tungSao(giua.clone().add(V((Math.random() - 0.5) * 1.6, 1.6, -0.2)), 12, { luc: 2.4, co: 0.06 }));
  }
}

/** Độ cao còn lại của quả bóng rơi rồi nảy hai lần, từ 1 về 0. */
function nay(k: number): number {
  if (k < 0.36) return 1 - (k / 0.36) ** 2;
  if (k < 0.72) return 0.3 * Math.sin((Math.PI * (k - 0.36)) / 0.36);
  return 0.09 * Math.sin((Math.PI * (k - 0.72)) / 0.28);
}

function quaBong(): THREE.Group {
  // Chia đều mặt cầu rồi tô đen quanh 12 đỉnh của khối hai mươi mặt, như bóng da cổ điển.
  const g = new THREE.IcosahedronGeometry(R, 9);
  const dinh = new THREE.IcosahedronGeometry(1, 0).getAttribute('position');
  const goc = Array.from({ length: dinh.count }, (_, i) => new THREE.Vector3().fromBufferAttribute(dinh, i).normalize());
  const vt = g.getAttribute('position');
  const mau = new Float32Array(vt.count * 3);
  const [den, trang] = [new THREE.Color('#1d1a26'), new THREE.Color('#fbf5e6')];
  const p = new THREE.Vector3();
  for (let i = 0; i < vt.count; i += 3) {
    const tam = [0, 1, 2].reduce((t, j) => t.add(p.fromBufferAttribute(vt, i + j)), new THREE.Vector3()).normalize();
    const c = goc.some((d) => d.dot(tam) > 0.93) ? den : trang;
    for (let j = 0; j < 3; j++) c.toArray(mau, (i + j) * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(mau, 3));
  const vl = phang('#ffffff');
  vl.vertexColors = true;
  const than = new THREE.Mesh(g, vl);
  than.castShadow = true;
  const vien = new THREE.Mesh(new THREE.SphereGeometry(R + 0.014, 24, 16), new THREE.MeshBasicMaterial({ color: '#1d1a26', side: THREE.BackSide }));
  return new THREE.Group().add(than, vien);
}

/** Hai cột tre và một xà, mỗi đốt một vòng mực. */
function khungTre(): THREE.Group {
  const nhom = new THREE.Group();
  const [tre, muc, dot] = [phang('#c7a24a'), new THREE.MeshBasicMaterial({ color: '#1d1a26', side: THREE.BackSide }), phang('#8d6d2a')];
  const cay = (dai: number) => {
    const c = new THREE.Group();
    const than = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, dai, 14), tre);
    than.castShadow = true;
    c.add(than, new THREE.Mesh(new THREE.CylinderGeometry(0.063, 0.063, dai + 0.026, 14), muc));
    for (let y = -dai / 2 + 0.3; y < dai / 2; y += 0.42) {
      const d = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.058, 0.028, 14), dot);
      d.position.y = y;
      c.add(d);
    }
    return c;
  };
  for (const s of [-1, 1]) {
    const cot = cay(CAO);
    cot.position.set(TAM.x + s * NUA, CAO / 2, TAM.z);
    nhom.add(cot);
  }
  const xa = cay(NUA * 2 + 0.36);
  xa.rotation.z = Math.PI / 2;
  xa.position.set(TAM.x, CAO, TAM.z);
  return nhom.add(xa);
}

/** Lưới: mặt sau phồng lên được khi bóng vào. */
class Luoi {
  readonly nhom = new THREE.Group();
  private readonly mat: THREE.BufferAttribute;
  private readonly goc: Float32Array;
  constructor() {
    const vl = new THREE.LineBasicMaterial({ color: '#fbf5e6', transparent: true, opacity: 0.85 });
    const o = 0.15;
    const doan: number[] = [];
    // Chia nhỏ từng sợi để lưới cong được.
    const soi = (a: THREE.Vector3, b: THREE.Vector3, ra: number[]) => {
      const n = Math.max(1, Math.round(a.distanceTo(b) / o));
      for (let i = 0; i < n; i++) ra.push(...a.clone().lerp(b, i / n).toArray(), ...a.clone().lerp(b, (i + 1) / n).toArray());
    };
    const z = TAM.z - SAU;
    const [ngang, dung, sau] = [Math.round((NUA * 2) / o), Math.round(CAO / o), Math.round(SAU / o)];
    const x = (i: number) => TAM.x - NUA + (i * NUA * 2) / ngang;
    const y = (i: number) => (i * CAO) / dung;
    const zz = (i: number) => TAM.z - (i * SAU) / sau;
    for (let i = 0; i <= ngang; i++) soi(V(x(i), 0, z), V(x(i), CAO, z), doan);
    for (let i = 0; i <= dung; i++) soi(V(x(0), y(i), z), V(x(ngang), y(i), z), doan);
    const yen: number[] = [];
    for (let i = 0; i <= ngang; i++) soi(V(x(i), CAO, TAM.z), V(x(i), CAO, z), yen);
    for (let i = 0; i <= sau; i++) {
      soi(V(x(0), CAO, zz(i)), V(x(ngang), CAO, zz(i)), yen);
      for (const s of [0, ngang]) soi(V(x(s), 0, zz(i)), V(x(s), CAO, zz(i)), yen);
    }
    for (const s of [0, ngang]) for (let i = 0; i <= dung; i++) soi(V(x(s), y(i), TAM.z), V(x(s), y(i), z), yen);
    const day = (d: number[]) => new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(d, 3)), vl);
    const matSau = day(doan);
    matSau.frustumCulled = false;
    this.mat = matSau.geometry.getAttribute('position') as THREE.BufferAttribute;
    this.goc = Float32Array.from(this.mat.array);
    this.nhom.add(matSau, day(yen));
  }
  phong(x: number, y: number, sau: number): void {
    for (let i = 0; i < this.mat.count; i++) {
      const [dx, dy] = [this.goc[i * 3]! - x, this.goc[i * 3 + 1]! - y];
      this.mat.setZ(i, this.goc[i * 3 + 2]! - sau * Math.exp(-(dx * dx + dy * dy) / 0.16));
    }
    this.mat.needsUpdate = true;
  }
  yen(): void {
    this.phong(0, 0, 0);
  }
}
