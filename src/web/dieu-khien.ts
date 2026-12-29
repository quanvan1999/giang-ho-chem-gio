/**
 * Chơi bằng tay cầm và bàn phím. Mọi nút trên màn đều là nút thật, nên chỉ cần dời tiêu điểm theo hướng rồi bấm,
 * không màn nào phải biết người chơi đang dùng gì.
 */
import { noiRung } from './am-thanh.ts';
import { baoLoi } from './kho.ts';

type Nhap = 'cham' | 'phim' | 'tay';
type Huong = 'trai' | 'phai' | 'len' | 'xuong';
export interface ViecChung {
  chat(): void;
  camNang(): void;
  roi(): void;
  tieng(): void;
}

let nhap: Nhap = 'cham';
function dungNhap(n: Nhap): void {
  if (n === nhap) return;
  nhap = n;
  document.documentElement.dataset.nhap = n;
}

// ---- Tìm nút ----

/** Lớp trên cùng đang mở: chỉ đi trong lớp đó, không lọt xuống màn phía sau. */
const LOP = ['.ban-phim-ao', 'dialog[open]', '.hoi-roi', '.khung-chat'];
function lop(): HTMLElement {
  for (const l of LOP) {
    const e = document.querySelector<HTMLElement>(l);
    if (e) return e;
  }
  return document.body;
}
const dungDuoc = (e: HTMLElement) =>
  !(e as HTMLButtonElement).disabled && e.checkVisibility({ opacityProperty: true, visibilityProperty: true }) && getComputedStyle(e).pointerEvents !== 'none' && e.getClientRects().length > 0;
const cacNut = (trong: Element) => [...trong.querySelectorAll<HTMLElement>('button, input, a[href]')].filter(dungDuoc);
const oGoc = (e: Element) => e.closest('.goc-man') !== null;
const laOChu = (e: Element | null): e is HTMLInputElement => e instanceof HTMLInputElement && e.type !== 'range';
/** Nút đang được chọn, nếu nó còn bấm được và nằm ở lớp trên cùng. */
function dangChon(): HTMLElement | null {
  const e = document.activeElement;
  return e instanceof HTMLElement && e !== document.body && lop().contains(e) && dungDuoc(e) ? e : null;
}

function chon(e: HTMLElement | undefined): void {
  if (!e) return;
  e.focus({ preventScroll: true });
  e.scrollIntoView({ block: 'nearest', inline: 'nearest' });
}
/** Màn vừa đổi: đứng sẵn ở nút nên bấm nhất. */
function chonSan(): void {
  const l = lop();
  const ds = cacNut(l);
  const uu = ds.find((e) => e.hasAttribute('data-uu-tien')) ?? ds.find((e) => e.getAttribute('aria-checked') === 'true' && l !== document.body);
  chon(uu ?? ds.find((e) => e.closest('.bang-chon, .ho-chieu, .nut-boc, .liec, .nhet-lai')) ?? ds.find((e) => e.matches('.nut.chinh')) ?? ds.find((e) => !oGoc(e)));
}

/** Nút gần nhất theo hướng: đi thẳng thì gần, lệch ngang thì xa. */
function diChuyen(h: Huong): void {
  const tu = dangChon();
  if (!tu) return chonSan();
  const a = tu.getBoundingClientRect();
  const doc = h === 'len' || h === 'xuong';
  const dau = h === 'len' || h === 'trai' ? -1 : 1;
  let gan: HTMLElement | undefined;
  let diem = Infinity;
  for (const e of cacNut(lop())) {
    if (e === tu) continue;
    const b = e.getBoundingClientRect();
    const [ax, ay, bx, by] = [a.left + a.width / 2, a.top + a.height / 2, b.left + b.width / 2, b.top + b.height / 2];
    const toi = (doc ? by - ay : bx - ax) * dau;
    if (toi < 4) continue;
    // Phần lệch chỉ tính khoảng hở giữa hai cạnh: nút rộng nằm ngay bên dưới thì không bị coi là lệch.
    const lech = doc ? Math.max(0, b.left - a.right, a.left - b.right) : Math.max(0, b.top - a.bottom, a.top - b.bottom);
    const ho = Math.max(0, doc ? (dau > 0 ? b.top - a.bottom : a.top - b.bottom) : dau > 0 ? b.left - a.right : a.left - b.right);
    const d = ho + toi * 0.3 + lech * 3 + Math.abs(doc ? bx - ax : by - ay) * 0.15;
    if (d < diem) [diem, gan] = [d, e];
  }
  if (gan) chon(gan);
  else if (doc) cuon(dau * 120);
}
/** Hết nút theo hướng này thì cuộn nội dung, như trong cẩm nang. */
function cuon(d: number): void {
  const o = [...lop().querySelectorAll<HTMLElement>('*')].find((e) => e.scrollHeight > e.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(e).overflowY));
  o?.scrollBy({ top: d, behavior: 'auto' });
}

function lui(): void {
  const l = lop();
  if (l instanceof HTMLDialogElement) return l.close();
  if (l.matches('.khung-chat')) return document.querySelector<HTMLElement>('.nut-chat')?.click();
  cacNut(l).find((e) => e.hasAttribute('data-lui'))?.click();
}
function doiSo(e: HTMLInputElement, them: number): void {
  e.value = String(Number(e.value) + them * Math.max(1, Number(e.step) || 1)); // trình duyệt tự kẹp trong min và max
  e.dispatchEvent(new Event('input', { bubbles: true }));
}
/** React chỉ nhận giá trị mới khi đặt bằng hàm gốc của trình duyệt. */
export function datChu(e: HTMLInputElement, chu: string): void {
  Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value')!.set!.call(e, chu);
  e.dispatchEvent(new Event('input', { bubbles: true }));
}

// ---- Bàn phím ảo cho tay cầm ----

let oGo: HTMLInputElement | null = null;
const nghe = new Set<() => void>();
export const oDangGo = () => oGo;
export const ngheOGo = (f: () => void) => (nghe.add(f), () => void nghe.delete(f));
export function datOGo(e: HTMLInputElement | null): void {
  const cu = oGo;
  oGo = e;
  for (const f of nghe) f();
  if (!e && cu?.isConnected) chon(cu);
}

function bam(): void {
  const e = dangChon();
  if (!e) return chonSan();
  if (laOChu(e)) return datOGo(e);
  // Lá bài và cuốn bí kíp nghe phím Enter chứ không nghe click, vì ngón tay còn kéo chúng.
  if (e.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))) e.click();
}

// ---- Tay cầm (sơ đồ nút chuẩn của trình duyệt) ----

const NUT = { chon: 0, lui: 1, chat: 2, camNang: 3, roi: 8, chinh: 9, len: 12, xuong: 13, trai: 14, phai: 15 } as const;
const LAP_SAU_MS = 380;
const LAP_MOI_MS = 130;
const MUI_TEN: Record<string, Huong | undefined> = { ArrowUp: 'len', ArrowDown: 'xuong', ArrowLeft: 'trai', ArrowRight: 'phai' };
const PHIM_TAT: Record<string, keyof ViecChung | undefined> = { t: 'chat', h: 'camNang', m: 'tieng' };
const laSony = (id: string) => /054c|dualshock|dualsense|playstation|sony/i.test(id);

export function batDieuKhien(viec: (v: keyof ViecChung) => void): () => void {
  const truoc = new Map<number, boolean[]>();
  let huong: Huong | null = null;
  let lapLuc = 0;
  let vong = 0;
  let coBang = false;

  const huongCua = (p: Gamepad): Huong | null => {
    const [x = 0, y = 0] = p.axes;
    const an = (n: number) => p.buttons[n]?.pressed === true;
    if (an(NUT.len) || y < -0.55) return 'len';
    if (an(NUT.xuong) || y > 0.55) return 'xuong';
    if (an(NUT.trai) || x < -0.55) return 'trai';
    if (an(NUT.phai) || x > 0.55) return 'phai';
    return null;
  };
  const di = (h: Huong) => {
    const e = dangChon();
    if (e instanceof HTMLInputElement && e.type === 'range' && (h === 'trai' || h === 'phai')) return doiSo(e, h === 'trai' ? -1 : 1);
    diChuyen(h);
  };
  const docTay = () => {
    vong = 0;
    const ds = navigator.getGamepads().filter((p) => p !== null);
    if (ds.length === 0) return;
    vong = requestAnimationFrame(docTay);
    // Mở hai cửa sổ thì chỉ cửa sổ đang dùng mới nghe tay cầm.
    if (!document.hasFocus()) return;
    let h: Huong | null = null;
    for (const p of ds) {
      const cu = truoc.get(p.index) ?? [];
      const vua = (n: number) => p.buttons[n]?.pressed === true && !cu[n];
      if (p.buttons.some((b, n) => b.pressed && !cu[n])) {
        dungNhap('tay');
        document.documentElement.dataset.tay = laSony(p.id) ? 'sony' : 'xbox';
      }
      if (vua(NUT.chon)) bam();
      if (vua(NUT.lui)) lui();
      if (vua(NUT.chat)) viec('chat');
      if (vua(NUT.camNang)) viec('camNang');
      if (vua(NUT.roi)) viec('roi');
      if (vua(NUT.chinh)) cacNut(lop()).find((e) => e.hasAttribute('data-uu-tien') || e.matches('.bo-qua'))?.click();
      const [, , , y2 = 0] = p.axes;
      if (Math.abs(y2) > 0.3) cuon(y2 * 14);
      truoc.set(p.index, p.buttons.map((b) => b.pressed));
      h ??= huongCua(p);
    }
    const nay = performance.now();
    if (h && (h !== huong || nay > lapLuc)) {
      dungNhap('tay');
      lapLuc = nay + (h === huong ? LAP_MOI_MS : LAP_SAU_MS);
      di(h);
    }
    huong = h;
  };
  const cam = (e: GamepadEvent) => {
    baoLoi(laSony(e.gamepad.id) ? 'Đã nhận tay cầm: ✕ chọn, ○ lùi, □ trò chuyện, △ cẩm nang' : 'Đã nhận tay cầm: A chọn, B lùi, X trò chuyện, Y cẩm nang');
    if (vong === 0) docTay();
  };

  // Màn đổi thì nút đang chọn biến mất: đưa tiêu điểm tới bảng mới, khỏi phải dò lại từ đầu.
  const giu = window.setInterval(() => {
    if (nhap === 'cham' || document.hidden) return;
    const co = cacNut(lop()).some((e) => !oGoc(e));
    const e = dangChon();
    if (co && (!e || (!coBang && oGoc(e)))) chonSan();
    coBang = co;
  }, 150);

  const phim = (e: KeyboardEvent) => {
    if (!e.isTrusted || e.ctrlKey || e.metaKey || e.altKey) return;
    const o = document.activeElement;
    const go = laOChu(o);
    const h = MUI_TEN[e.key];
    if (h) {
      const ngang = h === 'trai' || h === 'phai';
      if (ngang && o instanceof HTMLInputElement) return; // ô chữ và thanh kéo tự dùng hai phím này
      e.preventDefault();
      dungNhap('phim');
      return diChuyen(h);
    }
    if (e.key === 'Tab') return dungNhap('phim');
    if (e.key === 'Escape') return lop() instanceof HTMLDialogElement ? undefined : lui(); // hộp thoại thì trình duyệt tự đóng
    if (go || e.repeat) return;
    if (/^[1-9]$/.test(e.key)) {
      const day = [...lop().querySelectorAll('.huong, .dich, .bau .so, .nut-boc, .ds-chieu, .mat-xuc')].find((x) => cacNut(x).length > 0);
      const b = day?.querySelectorAll('button')[Number(e.key) - 1];
      if (b && dungDuoc(b)) (dungNhap('phim'), b.click());
      return;
    }
    if (lop() !== document.body) return;
    const v = PHIM_TAT[e.key.toLowerCase()];
    if (v) (e.preventDefault(), viec(v));
  };
  const cham = () => dungNhap('cham');

  noiRung((ms) => {
    if (nhap !== 'tay') return false;
    for (const p of navigator.getGamepads()) void p?.vibrationActuator?.playEffect('dual-rumble', { duration: ms, strongMagnitude: 0.5, weakMagnitude: 0.8 });
    return true;
  });
  document.documentElement.dataset.nhap = nhap;
  window.addEventListener('gamepadconnected', cam);
  window.addEventListener('keydown', phim);
  window.addEventListener('pointerdown', cham);
  docTay();
  return () => {
    cancelAnimationFrame(vong);
    window.clearInterval(giu);
    window.removeEventListener('gamepadconnected', cam);
    window.removeEventListener('keydown', phim);
    window.removeEventListener('pointerdown', cham);
  };
}
