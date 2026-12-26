import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { PHAI, PHAI_CO_NU, tenMau } from '../src/luat/kieu.ts';

/** Phần JSON của một file GLB. */
function docGlb(ten: string): { animations?: { name: string }[]; extensionsRequired?: string[] } {
  const b = readFileSync(`public/mau/${ten}.glb`);
  return JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()) as ReturnType<typeof docGlb>;
}
const clip = (ten: string): string[] => (docGlb(ten).animations ?? []).map((a) => a.name);
/** Clip dựng trên web từ clip khác. */
const DUNG_TAI_WEB = ['mua_quyen'];

it('mọi động tác mà sân khấu gọi đều có trong file mẫu', () => {
  const ma = readdirSync('src/web/san-khau').map((f) => readFileSync(`src/web/san-khau/${f}`, 'utf8')).join('\n');
  const goi = new Set([...ma.matchAll(/\.dien\('([a-z_0-9]+)'/g), ...ma.matchAll(/chayTheo\([^\n]*'([a-z_]+)'\)/g)].map((m) => m[1]!));
  expect(goi.size).toBeGreaterThan(10);
  const chung = [...clip('dong-tac'), ...DUNG_TAI_WEB];
  for (const p of [...PHAI, ...PHAI_CO_NU.map((phai) => tenMau({ phai, gioi: 'nu' }))]) {
    const co = new Set([...chung, ...clip(p)]);
    expect([...goi].filter((g) => !co.has(g)), p).toEqual([]);
  }
});

it('danh sách phái có nữ khớp với file mẫu và ảnh, mẫu nào cũng đủ ba dáng ra mắt', () => {
  for (const phai of PHAI) {
    const nu = tenMau({ phai, gioi: 'nu' });
    expect(existsSync(`public/mau/${nu}.glb`), nu).toBe(PHAI_CO_NU.includes(phai));
    for (const ten of PHAI_CO_NU.includes(phai) ? [phai, nu] : [phai]) {
      for (const f of [`src/web/hinh/${ten}.webp`, `src/web/hinh/giay/${ten}.webp`]) expect(existsSync(f), f).toBe(true);
      expect(clip(ten), ten).toEqual(expect.arrayContaining(['ra_mat', 'ra_mat_2', 'ra_mat_3']));
    }
  }
});

it('sân khấu và đạo cụ không bị lượng tử hoá, nếu không ghế và chén sẽ lệch gốc', () => {
  for (const ten of ['san-khau', 'dao-cu']) expect(docGlb(ten).extensionsRequired ?? [], ten).not.toContain('KHR_mesh_quantization');
});
