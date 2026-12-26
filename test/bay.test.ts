/** Những bẫy đã từng làm hỏng game trên máy thật. Mỗi bẫy một luật, khỏi phải nhớ. */
import { readdirSync, readFileSync } from 'node:fs';
import { expect, it } from 'vitest';

const web = readdirSync('src/web', { recursive: true, encoding: 'utf8' }).filter((f) => /\.tsx?$/.test(f)).map((f) => ({ f, ma: readFileSync(`src/web/${f}`, 'utf8') }));

it('bộ nhớ trình duyệt chỉ đi qua luu.ts: trình duyệt trong ứng dụng chat có thể cấm, đụng thẳng là trắng trang', () => {
  expect(web.filter(({ f, ma }) => f !== 'luu.ts' && /\b(local|session)Storage\s*[.[]/.test(ma)).map((x) => x.f)).toEqual([]);
});

it('bóng đổ không dùng phép so độ sâu của card đồ hoạ: Safari iOS trả sai, cả sân tối om', () => {
  const san = web.find((x) => x.f === 'san-khau/index.ts')!.ma;
  expect(san).toContain('shadowMap.type = THREE.BasicShadowMap');
});

it('đồng hồ sân khấu không bị chặn theo khung hình: máy yếu phải diễn kịp giờ của cả bàn', () => {
  const san = web.find((x) => x.f === 'san-khau/index.ts')!.ma;
  expect(san.match(/lich\.buoc\(/g)).toHaveLength(1);
  expect(san).toMatch(/for \(let con = tre; con > 0; con -= 0\.05\)/);
});
