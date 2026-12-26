/** Máy chủ trên Cloudflare, phục vụ luôn bản web đã dựng (`assets` trong wrangler.jsonc). Mỗi bàn là một Durable Object, tên của nó là mã bàn. Luật và phòng dùng chung với index.ts. */
import { DurableObject } from 'cloudflare:workers';
import type { BanMo } from '../luat/giao-thuc.ts';
import { LoiLuat } from '../luat/van.ts';
import { GOI_TOI_DA, hetNguoi, ketNoi, maMoi, xepBan } from './ket-noi.ts';
import { Phong } from './phong.ts';

const NHIP_MS = 15_000;
/** Bàn báo về sảnh mỗi nhịp; im quá vài nhịp là bàn đã mất. */
const SANH_QUEN_MS = 3 * NHIP_MS;

interface Env {
  BAN: DurableObjectNamespace<Ban>;
  SANH: DurableObjectNamespace<Sanh>;
  HAN_CHE: RateLimit;
  HAN_CHE_XEM: RateLimit;
  /** Các trang web ở nơi khác được nối vào, cách nhau bằng dấu phẩy. Trang do chính máy chủ này phục vụ thì luôn được. */
  WEB?: string;
}

/** Danh sách các bàn đang có người. Cả máy chủ chỉ có một sảnh. */
export class Sanh extends DurableObject<Env> {
  bao(ma: string, ban: BanMo | null): void {
    if (ban) this.ctx.storage.kv.put(ma, { ban, luc: Date.now() });
    else this.ctx.storage.kv.delete(ma);
  }

  xem(): BanMo[] {
    const con: BanMo[] = [];
    for (const [ma, { ban, luc }] of [...this.ctx.storage.kv.list<{ ban: BanMo; luc: number }>()]) {
      if (Date.now() - luc < SANH_QUEN_MS) con.push(ban);
      else this.ctx.storage.kv.delete(ma);
    }
    return xepBan(con);
  }
}

export class Ban extends DurableObject<Env> {
  private phong: Phong | null = null;
  private daBao = 'null';
  private day = new Map<WebSocket, { con: boolean; dut(): void }>();

  override async fetch(req: Request): Promise<Response> {
    const q = new URL(req.url).searchParams;
    const ma = q.get('ban')!;
    const moi = q.has('moi');
    if (moi) {
      if (this.phong) return new Response(null, { status: 409 });
      this.phong = new Phong(ma); // giữ mã ngay, để hai người mở bàn cùng lúc không trúng chung một mã
    }
    const [khach, w] = Object.values(new WebSocketPair()) as [WebSocket, WebSocket];
    w.accept();
    const k = ketNoi(
      {
        gui: (m) => w.readyState === WebSocket.OPEN && w.send(JSON.stringify(m)),
        dong: (so, lyDo) => w.close(so, lyDo),
      },
      {
        tao: () => {
          if (!moi) throw new LoiLuat('Muốn mở bàn mới thì về trang chủ nhé.');
          return (this.phong ??= new Phong(ma));
        },
        tim: (x) => (x === ma ? (this.phong ?? undefined) : undefined),
      },
    );
    const tt = { con: true, dut: k.dut };
    this.day.set(w, tt);
    w.addEventListener('message', (e) => {
      tt.con = true;
      if (typeof e.data !== 'string' || e.data.length > GOI_TOI_DA) return w.close(1009, 'Gói quá lớn');
      k.nhan(e.data);
      this.baoSanh(ma);
    });
    const dut = () => {
      if (!this.day.delete(w)) return;
      k.dut();
      this.baoSanh(ma);
    };
    w.addEventListener('close', dut);
    w.addEventListener('error', dut);
    if ((await this.ctx.storage.getAlarm()) === null) await this.ctx.storage.setAlarm(Date.now() + NHIP_MS);
    return new Response(null, { status: 101, webSocket: khach });
  }

  /** Sảnh hỏng thì ván vẫn chơi bình thường, chỉ thiếu bàn này trong danh sách tới nhịp sau. */
  private baoSanh(ma: string, nhip = false): void {
    const ban = this.phong?.tomTat() ?? null;
    const chu = JSON.stringify(ban);
    if (chu === this.daBao && !(nhip && ban)) return;
    this.daBao = chu;
    this.ctx.waitUntil(this.env.SANH.getByName('sanh').bao(ma, ban).catch((e: unknown) => console.error('Không báo được sảnh', e)));
  }

  /** Báo thức vừa dò kết nối đã chết, vừa giữ bàn trong bộ nhớ khi mọi người cùng rớt mạng một lúc. */
  override async alarm(): Promise<void> {
    for (const [w, tt] of this.day) {
      if (tt.con) {
        tt.con = false;
        if (w.readyState === WebSocket.OPEN) w.send(JSON.stringify({ t: 'nhip' }));
      } else {
        this.day.delete(w);
        tt.dut();
        w.close(1001, 'Mất tín hiệu');
      }
    }
    if (this.phong) {
      const { ma } = this.phong;
      if (hetNguoi(this.phong)) {
        this.phong.huy();
        this.phong = null;
      }
      this.baoSanh(ma, true);
    }
    if (this.phong || this.day.size) await this.ctx.storage.setAlarm(Date.now() + NHIP_MS);
  }
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const goc = req.headers.get('origin') ?? '';
    // Trang gọi về đúng địa chỉ của nó thì trình duyệt không gửi Origin, chỉ có Sec-Fetch-Site.
    const quen = goc ? goc === url.origin || !!env.WEB?.split(',').includes(goc) : req.headers.get('sec-fetch-site') === 'same-origin';
    const khach = { key: req.headers.get('cf-connecting-ip') ?? '' };
    if (url.pathname === '/ds-ban') {
      if (!quen) return new Response(null, { status: 403 });
      const headers = { ...(goc && { 'access-control-allow-origin': goc }), vary: 'origin', 'cache-control': 'no-store' };
      if (!(await env.HAN_CHE_XEM.limit(khach)).success) return new Response(null, { status: 429, headers });
      return Response.json(await env.SANH.getByName('sanh').xem(), { headers });
    }
    if (url.pathname !== '/ws') return new Response('Không tìm thấy.', { status: 404, headers: { 'content-type': 'text/plain; charset=utf-8' } });
    if (req.headers.get('upgrade')?.toLowerCase() !== 'websocket') return new Response(null, { status: 426 });
    if (!quen) return new Response(null, { status: 403 });
    if (!(await env.HAN_CHE.limit(khach)).success) return new Response(null, { status: 429 });

    const vao = (ma: string, moi: boolean) => {
      url.search = `?ban=${ma}${moi ? '&moi' : ''}`;
      return env.BAN.get(env.BAN.idFromName(ma)).fetch(new Request(url, req));
    };
    const ma = url.searchParams.get('ban');
    if (ma !== null) return /^[A-Z]{4}$/.test(ma) ? vao(ma, false) : new Response(null, { status: 400 });
    for (let i = 0; i < 10; i++) {
      const r = await vao(maMoi(), true);
      if (r.status !== 409) return r;
    }
    return new Response(null, { status: 503 });
  },
} satisfies ExportedHandler<Env>;
