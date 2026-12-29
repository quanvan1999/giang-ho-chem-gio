/** Mọi trò ngoài đánh bài, tra theo chế độ bàn đang chơi. */
import type { TroNhin } from './giao-thuc.ts';
import { LAC_CHEN } from './lac-chen.ts';
import { LOI_DAI } from './loi-dai.ts';
import { LUAN_LUU } from './luan-luu.ts';
import { NOI_GIAN } from './noi-gian.ts';
import type { LuatTro } from './tro.ts';
import type { NgauNhien } from './van.ts';

export const TRO = { bong: LUAN_LUU, chen: LAC_CHEN, gian: NOI_GIAN, dai: LOI_DAI };

/** Một trận đang chơi, đã gắn với luật của nó, nên phòng chơi gọi được mà không cần biết đó là trò nào. */
export interface Tran {
  pha(): { k: string };
  lam(id: string, hd: unknown): void;
  chonDu(coMat: (id: string) => boolean): boolean;
  hetGio(): void;
  roi(id: string): void;
  nhin(toi: string): TroNhin;
  /** Người máy ở ghế này đi một nước, nếu tới phiên nó. */
  may(id: string): boolean;
  nhip(): { ms: number; dien?: boolean; cho?: string } | null;
}
function gan<T extends { pha: { k: string } }, N extends TroNhin, H>(luat: LuatTro<T, N, H>, ids: string[], rng: NgauNhien): Tran {
  const t = luat.tao(ids, rng);
  return {
    pha: () => t.pha,
    lam: (id, hd) => luat.lam(t, id, hd as H, rng), // luật tự kiểm từng trường, xem LuatTro.lam
    chonDu: (coMat) => luat.chonDu(t, coMat),
    hetGio: () => luat.hetGio(t, rng),
    roi: (id) => luat.roi(t, id, rng),
    nhin: (toi) => luat.nhin(t, toi),
    may(id) {
      const hd = luat.bot(luat.nhin(t, id), id, rng);
      if (hd) luat.lam(t, id, hd, rng);
      return hd !== null;
    },
    nhip: () => luat.nhip(t),
  };
}
export function moTran(tro: keyof typeof TRO, ids: string[], rng: NgauNhien): Tran {
  switch (tro) {
    case 'bong': return gan(TRO.bong, ids, rng);
    case 'chen': return gan(TRO.chen, ids, rng);
    case 'gian': return gan(TRO.gian, ids, rng);
    case 'dai': return gan(TRO.dai, ids, rng);
  }
}
