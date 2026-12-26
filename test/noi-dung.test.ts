import { expect, it } from 'vitest';
import { KHAU_NGU_TOI_DA, SO_DANG } from '../src/luat/giao-thuc.ts';
import { PHAI } from '../src/luat/kieu.ts';
import { taoVan } from '../src/luat/van.ts';
import { MOT_VAN, PHAI_TT } from '../src/web/noi-dung.ts';

it('mọi khẩu ngữ mẫu đều vừa giới hạn và mỗi phái đủ dáng', () => {
  for (const p of PHAI) {
    for (const g of ['nam', 'nu'] as const) {
      expect(PHAI_TT[p].dang[g]).toHaveLength(SO_DANG);
      // Dài hơn thì nút chọn dáng thành ba dòng trên điện thoại, khung phòng chờ nhảy khi đổi phái.
      for (const d of PHAI_TT[p].dang[g]) expect(d.length, d).toBeLessThanOrEqual(21);
    }
    for (const k of PHAI_TT[p].khauNgu) expect(k.length, k).toBeLessThanOrEqual(KHAU_NGU_TOI_DA);
  }
});

it('cẩm nang kể đúng cách chia bài của luật', () => {
  const loi = MOT_VAN[0]!.loi;
  for (const n of [3, 4, 5]) {
    const { van } = taoVan(['a', 'b', 'c', 'd', 'e'].slice(0, n), Math.random);
    for (const { tay } of van.nguoi) {
      expect(loi).toContain(`${tay.filter((l) => l.loai !== 'dan').length} lá ngẫu nhiên`);
      expect(loi).toContain(`${tay.filter((l) => l.loai === 'dan').length} Hộ Tâm Đan`);
    }
    expect(loi).toContain(`${n} người thì ${van.chong.filter((l) => l.loai === 'no').length} trang`);
  }
});
