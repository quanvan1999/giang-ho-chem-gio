/** Đỉnh núi, sân ra mắt và bàn trà lấy từ san-khau.glb, thêm ánh sáng và các phần cử động. */
import * as THREE from 'three';
import { veMau, type Mau } from './mau.ts';
import { SanBong } from './san-bong.ts';

export const SAN = new THREE.Vector3(-6.2, 0, 0.35);
export const MAT_BAN = 0.42;
export const R_NGOI = 0.925; // gốc nhân vật khi ngồi
export const R_GHE = 1.08; // tâm ghế đẩu
/** Hàng đứng lúc ra mắt, từ trái sang phải. */
export const HANG = [-6.35, -5.15, -3.95, -2.92, -1.9].map((x, i) => new THREE.Vector3(x, 0, [0.55, 0, -0.12, -0.1, 0][i]!));

/** Trên đỉnh núi đang bày gì: bàn trà với bài, bàn trà cho trò khác, hay dẹp bàn làm sân. */
export type CachBay = 'bai' | 'tro' | 'san';

export function dungCanh(mau: Mau) {
  const nhom = mau.san;
  const vl = veMau(nhom);
  const lay = (dau: string) => nhom.children.filter((o) => o.name.startsWith(dau));
  const nang = new THREE.DirectionalLight('#fff3dc', 2.5);
  nang.position.set(-4, 7, 5);
  nang.castShadow = true;
  nang.shadow.mapSize.set(2048, 2048);
  nang.shadow.bias = -0.0006;
  nang.shadow.normalBias = 0.012;
  Object.assign(nang.shadow.camera, { left: -9, right: 5, top: 6, bottom: -6, near: 0.5, far: 24 });
  nang.target.position.set(-2.5, 0, 0);
  const moi = new THREE.HemisphereLight('#fff6e4', '#e2bd8c', 1.55);
  const den = new THREE.Mesh(
    new THREE.RingGeometry(0.3, 0.37, 44).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ color: '#c8352b', transparent: true, depthWrite: false }),
  );
  den.visible = false;
  const anh = new THREE.Group().add(nang, nang.target, moi, den);
  const may = nhom.getObjectByName('may');
  const sach = nhom.getObjectByName('bi_kip')!;
  const DEM = new THREE.Color('#7385c4');
  const dem = troiDem(nhom.getObjectByName('troi')!);
  anh.add(dem.nhom);
  nhom.updateMatrixWorld(true);
  /** Cây, đá, cỏ: có thể lọt vào giữa máy quay và nhân vật. */
  const vatCan = ['thong_', 'da_', 'co_'].flatMap(lay).map((o) => ({ o, hop: new THREE.Box3().setFromObject(o).expandByScalar(0.2) }));
  // Sân luân lưu nằm chồng lên bàn trà và mấy hòn đá, nên lúc đá bóng phải dẹp chúng đi.
  const doBan = ['ban', 'bi_kip', 'chen_', 'chong_bai', 'dia_lac', 'ghe_'].flatMap(lay);
  /** Đồ của ván bài: trò khác chơi trên bàn này thì cất đi cho trống. */
  const doBai = ['bi_kip', 'chong_bai', 'dia_lac', 'chen_'].flatMap(lay);
  let cachBay: CachBay = 'bai';
  const tia = new THREE.Ray();
  const cho = new THREE.Vector3();
  return {
    nhom, anh, sach, den,
    trang: dem.trang,
    sachGoc: sach.position.clone(),
    ghe: lay('ghe_'),
    chen: lay('chen_'),
    /** 0 là hoàng hôn, 1 là đêm trăng. */
    dat(k: number) {
      for (const m of vl.values()) if (m.name !== 'vien') m.color.copy(m.userData.goc as THREE.Color).lerp(DEM.clone().multiply(m.userData.goc as THREE.Color), k);
      dem.nhom.visible = k > 0;
      nang.intensity = 2.5 - 0.9 * k;
      nang.color.set('#fff3dc').lerp(new THREE.Color('#b9caff'), k);
      moi.intensity = 1.55 - 0.55 * k;
    },
    bay(cach: CachBay) {
      if (cach === cachBay) return;
      cachBay = cach;
      for (const o of doBan) o.visible = cach !== 'san';
      if (cach === 'tro') for (const o of doBai) o.visible = false;
    },
    /** Ẩn cảnh vật nằm giữa ống kính và chỗ đang nhìn, kể cả khi máy quay lùi hẳn vào trong tán cây. */
    choThoang(may: THREE.Vector3, nhin: THREE.Vector3) {
      const xa = may.distanceTo(nhin);
      tia.origin.copy(may);
      tia.direction.copy(nhin).sub(may).normalize();
      for (const { o, hop } of vatCan) o.visible = !(cachBay === 'san' && hop.intersectsBox(SanBong.vung)) && !hop.containsPoint(may) && !((tia.intersectBox(hop, cho)?.distanceTo(may) ?? Infinity) < xa - 0.6);
    },
    buoc(t: number) {
      if (may) may.position.x = Math.sin(t * 0.05) * 0.9;
    },
  };
}
/** Trời đêm và trăng tròn. Màu trời hoàng hôn nằm trong đỉnh lưới nên không nhuộm xanh được, phải có vòm riêng. */
function troiDem(troi: THREE.Object3D) {
  const nhom = new THREE.Group();
  nhom.visible = false;
  const [duoi, tren] = [new THREE.Color('#5b6fae'), new THREE.Color('#1c2147')];
  troi.updateWorldMatrix(true, true);
  troi.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    const g = m.geometry.clone().applyMatrix4(m.matrixWorld);
    g.computeBoundingBox();
    const cao = g.boundingBox!.max.y;
    const vt = g.getAttribute('position');
    const mau = new Float32Array(vt.count * 3);
    for (let i = 0; i < vt.count; i++) duoi.clone().lerp(tren, THREE.MathUtils.clamp((vt.getY(i) / cao) * 1.6, 0, 1)).toArray(mau, i * 3);
    g.setAttribute('color', new THREE.BufferAttribute(mau, 3));
    const vom = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    vom.scale.setScalar(0.985); // nằm sát trong vòm ban ngày
    nhom.add(vom);
  });
  const trang = new THREE.Mesh(new THREE.CircleGeometry(4.2, 48), new THREE.MeshBasicMaterial({ color: '#fff1c4' }));
  const vien = new THREE.Mesh(new THREE.CircleGeometry(4.45, 48), new THREE.MeshBasicMaterial({ color: '#1d1a26' }));
  vien.position.z = -0.05;
  trang.add(vien);
  trang.position.set(-6.1, 5.2, -24);
  nhom.add(trang);
  return { nhom, trang };
}
export type CanhVat = ReturnType<typeof dungCanh>;
