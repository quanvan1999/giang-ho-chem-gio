/** Bảng tên 2D bám theo đầu nhân vật 3D. Sân khấu ghi vị trí thẳng vào DOM, không qua React. */
export const nhan = new Map<string, HTMLElement>();
/** Bong bóng thoại trên đầu nhân vật, cùng cách đặt với bảng tên. */
export const bong = new Map<string, HTMLElement>();
const gan = (so: Map<string, HTMLElement>) => (id: string) => (el: HTMLElement | null) => {
  if (!el) return;
  so.set(id, el);
  return () => void (so.get(id) === el && so.delete(id));
};
export const ganBong = gan(bong);
export const ganNhan = gan(nhan);
