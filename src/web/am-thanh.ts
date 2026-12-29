/** Âm thanh tạo tại chỗ bằng Web Audio, không cần tệp. */
import { luuDai } from './luu.ts';

let ctx: AudioContext | null = null;
let tong: GainNode | null = null;
let tat = luuDai.getItem('ghcg-tat-tieng') === '1';

/** Trình duyệt chỉ cho phát tiếng sau một lần chạm. */
export function moTieng(): void {
  if (!ctx) {
    ctx = new AudioContext();
    tong = ctx.createGain();
    tong.gain.value = tat ? 0 : 0.5;
    // Nhiều tiếng dồn một lúc (kiếm, nổ, nhạc) thì ép đỉnh lại cho khỏi vỡ.
    const ep = new DynamicsCompressorNode(ctx, { threshold: -14, knee: 10, ratio: 8, attack: 0.002, release: 0.18 });
    tong.connect(ep).connect(ctx.destination);
  }
  if (ctx.state !== 'running') void ctx.resume(); // iPhone có cuộc gọi tới thì là 'interrupted'
}
document.addEventListener('visibilitychange', () => void (document.hidden ? ctx?.suspend() : ctx?.resume()));
/** Đang đuổi theo giờ thật sau khi máy khựng: các tiếng đã lỡ thì bỏ, không dồn vào một lúc. */
let cam = false;
export function imLang(viec: () => void): void {
  cam = true;
  viec();
  cam = false;
}
const nghe = () => !cam && !document.hidden;
export const dangTat = () => tat;
export function datTat(t: boolean): void {
  tat = t;
  luuDai.setItem('ghcg-tat-tieng', t ? '1' : '0');
  if (ctx && tong) tong.gain.setTargetAtTime(t ? 0 : 0.5, ctx.currentTime, 0.02);
}

function not(tan: number, dai: number, o: { den?: number; loai?: OscillatorType; to?: number; tre?: number; vao?: number } = {}): void {
  if (!ctx || !tong || !nghe()) return;
  const t = ctx.currentTime + (o.tre ?? 0);
  const g = ctx.createGain();
  const s = ctx.createOscillator();
  s.type = o.loai ?? 'sine';
  s.frequency.setValueAtTime(tan, t);
  if (o.den) s.frequency.exponentialRampToValueAtTime(o.den, t + dai);
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(o.to ?? 0.3, t + (o.vao ?? 0.005));
  g.gain.exponentialRampToValueAtTime(0.0001, t + dai);
  s.connect(g).connect(tong);
  s.start(t);
  s.stop(t + dai + 0.05);
}
let nhieu: AudioBuffer | null = null;
function gio(dai: number, tu: number, den: number, o: { to?: number; tre?: number; q?: number; loai?: BiquadFilterType } = {}): void {
  if (!ctx || !tong || !nghe()) return;
  if (!nhieu) {
    nhieu = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
    const d = nhieu.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  }
  const t = ctx.currentTime + (o.tre ?? 0);
  const s = ctx.createBufferSource();
  const f = ctx.createBiquadFilter();
  const g = ctx.createGain();
  s.buffer = nhieu;
  s.loop = true;
  f.type = o.loai ?? 'bandpass';
  f.Q.value = o.q ?? 1;
  f.frequency.setValueAtTime(tu, t);
  f.frequency.exponentialRampToValueAtTime(den, t + dai);
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(o.to ?? 0.3, t + dai * 0.15);
  g.gain.exponentialRampToValueAtTime(0.0001, t + dai);
  s.connect(f).connect(g).connect(tong);
  s.start(t, Math.random());
  s.stop(t + dai + 0.05);
}
/** Tiếng dây gảy, thang âm năm cung. */
const day = (cung: number, tre = 0, to = 0.22) => {
  const tan = [220, 247, 294, 330, 392, 440, 494, 587, 659, 784][cung] ?? 440;
  not(tan * 1.02, 0.9, { den: tan, loai: 'triangle', to, tre });
  not(tan * 2, 0.35, { loai: 'sine', to: to * 0.3, tre });
};
const trong = (tre = 0, to = 0.7) => {
  not(130, 0.35, { den: 48, to, tre });
  not(420, 0.09, { den: 160, loai: 'triangle', to: to * 0.5, tre }); // loa điện thoại không phát nổi phần trầm
  gio(0.06, 900, 300, { to: to * 0.4, tre });
};

export const tieng = {
  cham: () => not(620, 0.16, { loai: 'triangle', to: 0.35 }),
  tin: () => { not(740, 0.09, { loai: 'triangle', to: 0.22 }); not(990, 0.14, { loai: 'triangle', to: 0.2, tre: 0.08 }); },
  nhac: () => gio(0.12, 2200, 3800, { to: 0.7, q: 1.2 }),
  upBai: () => { trong(0, 0.5); gio(0.08, 1600, 500, { to: 0.25 }); },
  hoChieu: () => { gio(0.3, 500, 3200, { to: 0.2, q: 1.5 }); day(4, 0.05); day(7, 0.12); },
  bocPhot: () => { trong(0, 0.9); trong(0.14, 0.9); not(170, 1.4, { den: 160, loai: 'sawtooth', to: 0.12, tre: 0.14 }); not(253, 1.6, { loai: 'triangle', to: 0.15, tre: 0.14 }); },
  latDom: () => { day(5, 0); day(3, 0.13); day(1, 0.26); not(240, 0.55, { den: 90, loai: 'sawtooth', to: 0.12, tre: 0.42 }); },
  latThat: () => { day(2, 0); day(4, 0.08); day(6, 0.16); day(9, 0.26, 0.3); },
  luyen: () => { gio(1.2, 300, 1400, { to: 0.3, q: 3 }); not(196, 1.3, { den: 294, loai: 'triangle', to: 0.14, vao: 0.6 }); },
  anToan: () => { day(4, 0, 0.16); day(7, 0.09, 0.16); },
  no: () => { trong(0, 1); gio(1.5, 1800, 60, { to: 0.9, loai: 'lowpass' }); not(90, 1.2, { den: 28, to: 0.8 }); },
  xiHoi: () => { not(520, 1.1, { den: 130, loai: 'sawtooth', to: 0.14 }); gio(1.1, 2600, 700, { to: 0.6 }); },
  sung: () => { gio(0.5, 5000, 200, { to: 1, loai: 'lowpass' }); not(160, 0.25, { den: 40, to: 0.9 }); },
  kiem: () => { gio(0.25, 3000, 9000, { to: 0.9, q: 2 }); not(2400, 0.7, { den: 2300, to: 0.24 }); not(3170, 0.6, { to: 0.17 }); },
  dam: () => { for (let i = 0; i < 9; i++) trong(i * 0.19 + Math.random() * 0.06, 0.45); },
  dam1: () => { trong(0, 0.9); gio(0.12, 1400, 300, { to: 0.5 }); },
  lacXuc: () => { for (let i = 0; i < 13; i++) { const tre = i * 0.085 + Math.random() * 0.03; not(1500 + Math.random() * 1300, 0.045, { loai: 'triangle', to: 0.2, tre }); gio(0.04, 3000, 5200, { to: 0.4, tre, q: 2 }); } },
  dem: (n: number) => day(Math.min(9, 2 + n), 0, 0.26),
  trong: () => { trong(0, 0.7); trong(0.22, 0.5); },
  sut: () => { trong(0, 1); gio(0.35, 900, 3200, { to: 0.6, tre: 0.03 }); },
  coi: () => { for (const [tre, dai] of [[0, 0.12], [0.18, 0.4]] as const) { not(2150, dai, { loai: 'square', to: 0.05, tre }); not(2230, dai, { loai: 'square', to: 0.04, tre }); } },
  reo: () => { gio(1.8, 700, 1300, { to: 0.7, q: 0.7 }); gio(1.5, 1500, 2300, { to: 0.35, q: 1.5, tre: 0.08 }); },
  gio: () => gio(0.8, 400, 2600, { to: 1, q: 1.2 }),
  toiLuot: () => { day(5, 0, 0.18); day(8, 0.1, 0.2); },
  thang: () => { [2, 4, 5, 7, 9].forEach((c, i) => day(c, i * 0.12, 0.26)); trong(0.6, 0.8); },
};
// ---- Nhạc nền ----

/** Một câu 32 nhịp, mỗi số là bậc trong thang năm cung, -1 là nghỉ. */
const CAU = [2, -1, -1, 4, 5, -1, 4, -1, 2, -1, 1, -1, 2, -1, -1, -1, 5, -1, -1, 7, 5, -1, 4, -1, 2, -1, 4, 1, 0, -1, -1, -1];
const TRAM = [0, 3, 1, 0];
const NHIP = 0.29;
let hen: number | undefined;
let buoc = 0;
let ke = 0;
/** 0 là im, 1 là đủ câu. Bí kíp càng mỏng thì nhạc càng thưa. */
let day_ = 0;

export function nhacNen(muc: number): void {
  day_ = muc;
  if (muc === 0) return;
  if (hen !== undefined) return;
  // Lên lịch trước 0,4 giây theo đồng hồ âm thanh, để máy bận vẽ thì nhạc không vấp.
  hen = window.setInterval(() => {
    if (!ctx || ctx.state !== 'running') return;
    if (ke < ctx.currentTime) ke = ctx.currentTime + 0.1;
    while (ke < ctx.currentTime + 0.4) {
      const tre = ke - ctx.currentTime;
      const n = buoc % 32;
      const cung = CAU[n]!;
      if (day_ > 0) {
        if (cung >= 0 && (n % 8 === 0 || (n * 7) % 16 < day_ * 16)) day(cung, tre, 0.055);
        if (n % 8 === 0) not([110, 147, 123, 110][TRAM[n / 8]!]!, 1.6, { loai: 'triangle', to: 0.06, tre, vao: 0.03 });
        if (n % 8 === 6 && day_ > 0.5) not(880, 0.05, { loai: 'triangle', to: 0.025, tre });
      }
      buoc++;
      ke += NHIP;
    }
  }, 150);
}

/** Đang cầm tay cầm thì rung tay cầm; trả về false là không có, để rung điện thoại. */
let rungTay: (ms: number) => boolean = () => false;
export const noiRung = (f: (ms: number) => boolean) => void (rungTay = f);
export function rung(mau: number | number[]): void {
  if (!nghe()) return;
  // Vừa tải lại trang mà chưa chạm gì thì trình duyệt không cho rung.
  if (!rungTay([mau].flat().reduce((t, m) => t + m, 0)) && navigator.userActivation?.hasBeenActive !== false) navigator.vibrate?.(mau);
}
