/** Hẹn giờ và chuyển động theo đồng hồ của sân khấu, để cắt cảnh là dừng sạch mọi thứ. */
export type Em = (t: number) => number;
export const em = {
  deu: ((t) => t) as Em,
  ra: ((t) => 1 - (1 - t) ** 3) as Em,
  vao: ((t) => t ** 3) as Em,
  vaoRa: ((t) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2)) as Em,
  nay: ((t) => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2) as Em,
};
interface Viec { batDau: number; dai: number; f: (k: number) => void; em: Em; nhom: string }

export class LichDien {
  gio = 0;
  private ds: Viec[] = [];
  /** Chạy f(0→1) trong `dai` giây, sau `tre` giây. */
  chay(nhom: string, tre: number, dai: number, f: (k: number) => void, e: Em = em.vaoRa): void {
    this.ds.push({ batDau: this.gio + tre, dai, f, em: e, nhom });
  }
  sau(nhom: string, tre: number, f: () => void): void {
    this.chay(nhom, tre, 0, f, em.deu);
  }
  huy(nhom: string): void {
    this.ds = this.ds.filter((v) => v.nhom !== nhom);
  }
  buoc(dt: number): void {
    this.gio += dt;
    const xong = new Set<Viec>();
    for (const v of [...this.ds]) {
      if (this.gio < v.batDau || !this.ds.includes(v)) continue;
      const k = v.dai === 0 ? 1 : Math.min(1, (this.gio - v.batDau) / v.dai);
      v.f(v.em(k));
      if (k >= 1) xong.add(v);
    }
    if (xong.size > 0) this.ds = this.ds.filter((v) => !xong.has(v));
  }
}
