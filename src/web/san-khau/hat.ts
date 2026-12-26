/** Khói, sao, tia lửa kiểu hoạt hình. Một bể dùng lại, không tạo mới trong lúc diễn. */
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

interface Hat { v: THREE.Vector3; p: THREE.Vector3; doi: number; tuoi: number; co: number; xoay: number; roi: number; no: number; can: number }

const VIEN = new THREE.MeshBasicMaterial({ color: '#1d1a26', side: THREE.BackSide, toneMapped: false, depthWrite: false });

class Be {
  private readonly ds: (Hat | null)[];
  readonly than: THREE.InstancedMesh;
  readonly vien: THREE.InstancedMesh;
  private i = 0;
  private readonly m = new THREE.Matrix4();
  private readonly q = new THREE.Quaternion();
  private readonly e = new THREE.Euler();
  private readonly c = new THREE.Vector3();
  private readonly dayVien: number;
  constructor(hinh: THREE.BufferGeometry, n: number, dayVien = 0.013) {
    this.dayVien = dayVien;
    this.ds = Array.from({ length: n }, () => null);
    this.than = new THREE.InstancedMesh(hinh, new THREE.MeshBasicMaterial({ toneMapped: false }), n);
    this.vien = new THREE.InstancedMesh(hinh, VIEN, n);
    for (const o of [this.than, this.vien]) {
      o.frustumCulled = false;
      o.count = n;
      for (let k = 0; k < n; k++) o.setMatrixAt(k, new THREE.Matrix4().makeScale(0, 0, 0));
    }
    // Vẽ hết viền trước rồi mới tới thân, nên cả cụm khói chung một đường viền ngoài thay vì từng quả bóng.
    this.vien.renderOrder = 1;
    this.than.renderOrder = 2;
    this.than.setColorAt(0, new THREE.Color('#fff'));
  }
  them(h: Hat, mau: THREE.ColorRepresentation): void {
    this.ds[this.i] = h;
    this.than.setColorAt(this.i, new THREE.Color(mau));
    if (this.than.instanceColor) this.than.instanceColor.needsUpdate = true;
    this.i = (this.i + 1) % this.ds.length;
  }
  buoc(dt: number): void {
    let doi = false;
    this.ds.forEach((h, k) => {
      if (!h) return;
      doi = true;
      h.tuoi += dt;
      const t = h.tuoi / h.doi;
      if (h.tuoi < 0) return;
      if (t >= 1) {
        this.ds[k] = null;
        this.c.setScalar(0);
      } else {
        h.v.y -= h.roi * dt;
        h.v.multiplyScalar(Math.exp(-h.can * dt));
        h.p.addScaledVector(h.v, dt);
        if (h.p.y < 0.03 && h.roi > 0) { h.p.y = 0.03; h.v.y *= -0.45; h.v.x *= 0.7; h.v.z *= 0.7; }
        const phong = Math.min(1, t * 7) * (1 + h.no * t);
        this.c.setScalar(h.co * phong * (t > 0.6 ? 1 - ((t - 0.6) / 0.4) ** 2 : 1));
      }
      this.e.set(h.xoay * h.tuoi, h.xoay * 0.7 * h.tuoi, h.xoay * 1.3 * h.tuoi);
      this.q.setFromEuler(this.e);
      this.than.setMatrixAt(k, this.m.compose(h.p, this.q, this.c));
      this.c.addScalar(this.c.x > 0 ? this.dayVien : 0);
      this.vien.setMatrixAt(k, this.m.compose(h.p, this.q, this.c));
    });
    if (doi) this.than.instanceMatrix.needsUpdate = this.vien.instanceMatrix.needsUpdate = true;
  }
  xoa(): void {
    this.ds.forEach((h) => h && (h.tuoi = h.doi));
  }
}

function saoPhang(canh: number, lom: number, lech = 0): THREE.Shape {
  const h = new THREE.Shape();
  for (let i = 0; i < canh * 2; i++) {
    const a = (Math.PI * i) / canh + Math.PI / 2;
    const r = (i % 2 ? lom : 1) * (1 - lech * ((i * 7) % 5) * 0.2);
    if (i === 0) h.moveTo(Math.cos(a) * r, Math.sin(a) * r);
    else h.lineTo(Math.cos(a) * r, Math.sin(a) * r);
  }
  return h;
}

/** Một cụm khói là vài quả cầu dính nhau, để cụm bay lẻ vẫn ra khói chứ không ra bong bóng. */
function cumKhoi(): THREE.BufferGeometry {
  const mui = [[0, 0, 0, 0.72], [0.62, 0.1, 0.15, 0.5], [-0.55, -0.12, 0.3, 0.52], [0.08, 0.55, -0.2, 0.5], [-0.12, -0.3, -0.58, 0.46], [0.25, -0.42, 0.45, 0.42]] as const;
  return mergeGeometries(mui.map(([x, y, z, r], i) => new THREE.IcosahedronGeometry(r, i ? 1 : 2).translate(x, y, z)));
}

/** Cánh hoa: hình giọt nước mỏng, hơi cong. */
function canhHoa(): THREE.BufferGeometry {
  const h = new THREE.Shape();
  h.moveTo(0, -1);
  h.bezierCurveTo(0.9, -0.3, 0.75, 0.8, 0.12, 1);
  h.lineTo(0, 0.8);
  h.lineTo(-0.12, 1);
  h.bezierCurveTo(-0.75, 0.8, -0.9, -0.3, 0, -1);
  return new THREE.ExtrudeGeometry(h, { depth: 0.08, bevelEnabled: false, curveSegments: 6 }).center();
}

const rd = (a: number, b: number) => a + Math.random() * (b - a);
const huongNgau = (len: number) => new THREE.Vector3(rd(-1, 1), rd(len, 1), rd(-1, 1)).normalize();

export class HieuUng {
  readonly nhom = new THREE.Group();
  private readonly khoi = new Be(cumKhoi(), 160);
  private readonly sao = new Be(new THREE.ExtrudeGeometry(saoPhang(5, 0.45), { depth: 0.3, bevelEnabled: false }).center(), 90);
  private readonly hoa = new Be(canhHoa(), 120, 0.006);
  /** Tia nổ răng cưa hai lớp, chỉ lóe một phần tám giây. */
  private readonly tia = new THREE.Group();
  constructor() {
    [['#1d1a26', 1.08, 11], ['#c8352b', 1, 11], ['#f7d774', 0.72, 11], ['#fffaf0', 0.42, 9]].forEach(([mau, co, canh], i) => {
      const m = new THREE.Mesh(new THREE.ShapeGeometry(saoPhang(canh as number, 0.62, 0.35)), new THREE.MeshBasicMaterial({ color: mau, depthTest: false, toneMapped: false }));
      m.scale.setScalar(co as number);
      m.renderOrder = 10 + i;
      this.tia.add(m);
    });
    this.tia.visible = false;
    this.nhom.add(this.tia);
    this.nhom.add(this.khoi.vien, this.khoi.than, this.sao.vien, this.sao.than, this.hoa.vien, this.hoa.than);
  }
  phunKhoi(o: THREE.Vector3, n: number, x: { mau?: string[]; co?: number; luc?: number; doi?: number; len?: number; trai?: number } = {}): void {
    const mau = x.mau ?? ['#f3e6c8', '#ddcba6', '#fbf5e6'];
    for (let i = 0; i < n; i++) {
      this.khoi.them({ v: huongNgau(-0.1).multiplyScalar(rd(0.3, 1) * (x.luc ?? 1.5)).add(new THREE.Vector3(0, x.len ?? 0.4, 0)), p: o.clone().add(huongNgau(-1).multiplyScalar(rd(0, x.trai ?? 0.15))), doi: rd(0.7, 1.3) * (x.doi ?? 1), tuoi: -rd(0, 0.08), co: rd(0.6, 1.2) * (x.co ?? 0.12), xoay: rd(-2, 2), roi: 0, no: 0.8, can: 2.6 }, mau[i % mau.length]!);
    }
  }
  /** Cánh hoa bay lả tả theo gió rồi rơi chậm. */
  raiHoa(o: THREE.Vector3, n: number): void {
    const mau = ['#f29aa6', '#f8c3c6', '#fbe3e0'];
    for (let i = 0; i < n; i++) {
      this.hoa.them({ v: huongNgau(-0.4).multiplyScalar(rd(0.3, 0.9)), p: o.clone().add(huongNgau(-1).multiplyScalar(rd(0.1, 0.3))), doi: rd(1.3, 2.3), tuoi: -rd(0, 0.12), co: rd(0.035, 0.055), xoay: rd(-5, 5), roi: 1.1, no: 0, can: 1.5 }, mau[i % mau.length]!);
    }
  }
  tungSao(o: THREE.Vector3, n: number, x: { mau?: string[]; luc?: number; co?: number } = {}): void {
    const mau = x.mau ?? ['#e9a52b', '#f7d774', '#c8352b'];
    for (let i = 0; i < n; i++) {
      this.sao.them({ v: huongNgau(0.1).multiplyScalar(rd(0.5, 1) * (x.luc ?? 4.5)), p: o.clone(), doi: rd(1.1, 2.1), tuoi: 0, co: rd(0.7, 1.3) * (x.co ?? 0.1), xoay: rd(-7, 7), roi: 6.5, no: 0, can: 0.5 }, mau[i % mau.length]!);
    }
  }
  /** k chạy 0→1. Quay mặt về máy. */
  tiaNo(o: THREE.Vector3, may: THREE.Camera, co: number, k: number): void {
    this.tia.visible = k < 1;
    this.tia.position.copy(o);
    this.tia.quaternion.copy(may.quaternion);
    this.tia.rotateZ(k * 0.5);
    this.tia.scale.setScalar(co * (0.55 + 0.45 * k));
  }
  buoc(dt: number): void {
    this.khoi.buoc(dt);
    this.sao.buoc(dt);
    this.hoa.buoc(dt);
  }
  xoa(): void {
    this.tia.visible = false;
    this.khoi.xoa();
    this.sao.xoa();
    this.hoa.xoa();
  }
}
