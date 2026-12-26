/** Nạp mẫu 3D xuất từ Blender (art/blender/glb), đã nén bằng `pnpm mau`. Gọi sớm ở trang chủ để vào bàn là có ngay. */
import * as THREE from 'three';
import { GLTFLoader, type GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { PHAI, PHAI_CO_NU, tenMau } from '../../luat/kieu.ts';
import { baoDaTai } from '../kho.ts';

export interface Mau {
  /** Theo tên mẫu: `rua-nui`, `rua-nui-nu`… */
  nguoi: Map<string, GLTF>;
  clip: THREE.AnimationClip[];
  san: THREE.Group;
  sung: THREE.Object3D;
  kiem: THREE.Object3D;
}
let hen: Promise<Mau> | null = null;

/** Mạng điện thoại hay rớt một tệp giữa chừng: thử lại hai lần rồi mới chịu chơi bằng tranh 2D. */
async function taiLai<T>(tai: () => Promise<T>, con = 2): Promise<T> {
  try {
    return await tai();
  } catch (e) {
    if (con === 0) throw e;
    await new Promise((xong) => setTimeout(xong, 800 * (3 - con)));
    return taiLai(tai, con - 1);
  }
}

export function napMau(): Promise<Mau> {
  hen ??= (async () => {
    const nap = new GLTFLoader().setPath('./mau/').setMeshoptDecoder(MeshoptDecoder);
    const ten = [...PHAI.map((phai) => tenMau({ phai, gioi: 'nam' })), ...PHAI_CO_NU.map((phai) => tenMau({ phai, gioi: 'nu' }))];
    const tep = ['san-khau', 'dong-tac', 'dao-cu', ...ten];
    let da = 0;
    const [san, clip, cu, ...ds] = await Promise.all(tep.map(async (f) => {
      const g = await taiLai(() => nap.loadAsync(`${f}.glb`));
      baoDaTai(++da / tep.length);
      return g;
    }));
    return {
      nguoi: new Map(ten.map((t, i) => [t, ds[i]!])),
      clip: clip!.animations,
      san: san!.scene,
      sung: cu!.scene.getObjectByName('sung')!,
      kiem: cu!.scene.getObjectByName('kiem')!,
    };
  })().catch((e: unknown) => {
    hen = null; // cho phép thử lại ở lần vào bàn sau
    throw e;
  });
  return hen;
}

const MUC = '#1d1a26';
const nac = (() => {
  const t = new THREE.DataTexture(new Uint8Array([150, 150, 150, 255, 150, 150, 150, 255, 255, 255, 255, 255, 255, 255, 255, 255]), 4, 1);
  t.minFilter = t.magFilter = THREE.NearestFilter;
  t.needsUpdate = true;
  return t;
})();

/** Đổi vật liệu glTF sang màu phẳng hai nấc. Mỗi nhân vật có bộ vật liệu riêng để nhuộm riêng. */
export function veMau(goc: THREE.Object3D): Map<string, THREE.MeshToonMaterial | THREE.MeshBasicMaterial> {
  const bo = new Map<string, THREE.MeshToonMaterial | THREE.MeshBasicMaterial>();
  const doi = (m: THREE.Material): THREE.Material => {
    const cu = m as THREE.MeshStandardMaterial;
    let moi = bo.get(m.name);
    if (!moi) {
      moi =
        m.name === 'vien' ? new THREE.MeshBasicMaterial({ color: MUC })
        : m.name === 'nen_giay' ? new THREE.MeshBasicMaterial({ color: cu.color, vertexColors: true, side: THREE.DoubleSide })
        : new THREE.MeshToonMaterial({ color: cu.color, vertexColors: cu.vertexColors, gradientMap: nac });
      moi.name = m.name;
      moi.userData.goc = moi.color.clone();
      bo.set(m.name, moi);
    }
    return moi;
  };
  goc.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    m.material = Array.isArray(m.material) ? m.material.map(doi) : doi(m.material);
    const ten = (m.material as THREE.Material).name;
    m.castShadow = ten !== 'vien' && ten !== 'nen_giay';
    m.receiveShadow = m.castShadow && ten !== 'da_mat'; // bóng vành nón đổ lên mặt trông như vết bẩn
  });
  return bo;
}
/** Lớp viền sáng phình thêm ra ngoài lớp viền mực, để cả dáng người nổi lên. `day` là độ dày, đổi được theo giờ. */
export function vlHaoQuang(day: { value: number }): THREE.MeshBasicMaterial {
  const m = new THREE.MeshBasicMaterial({ color: '#ff3b1f', toneMapped: false });
  m.onBeforeCompile = (s) => {
    s.uniforms.day = day;
    // Vỏ viền lật mặt vào trong, nên pháp tuyến ngược lại mới là hướng ra ngoài.
    s.vertexShader = `uniform float day;\n${s.vertexShader}`
      .replace('#include <begin_vertex>', 'vec3 transformed = position - normalize(normal) * day;')
      // Lùi độ sâu ra sau thân 0.22 m mà không đổi chỗ trên màn: nếp râu, nếp áo bị thân che, chỉ còn mép ngoài.
      .replace('#include <project_vertex>', `#include <project_vertex>
vec4 lui = projectionMatrix * vec4(mvPosition.xyz * (1.0 + 0.22 / length(mvPosition.xyz)), 1.0);
gl_Position.z = lui.z / lui.w * gl_Position.w;`);
  };
  return m;
}
export const phang = (mau: THREE.ColorRepresentation) => new THREE.MeshToonMaterial({ color: mau, gradientMap: nac });

/** Hộp có viền mực, cho lá bài và trang giấy. */
export function hopVien(w: number, h: number, d: number, mau: string, day: number): THREE.Mesh<THREE.BoxGeometry, THREE.MeshToonMaterial> {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), phang(mau));
  m.add(new THREE.Mesh(new THREE.BoxGeometry(w + day * 2, h + day * 2, d + day * 2), new THREE.MeshBasicMaterial({ color: MUC, side: THREE.BackSide })));
  return m;
}
