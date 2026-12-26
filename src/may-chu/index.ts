/** Máy chủ: phục vụ web đã dựng trong dist/ và nối người chơi vào phòng qua WebSocket. */
import { createReadStream } from 'node:fs';
import { stat } from 'node:fs/promises';
import { createServer } from 'node:http';
import { networkInterfaces } from 'node:os';
import { extname, join, normalize, sep } from 'node:path';
import { pipeline } from 'node:stream';
import { createGzip } from 'node:zlib';
import { WebSocketServer, type WebSocket } from 'ws';
import { LoiLuat } from '../luat/van.ts';
import { GOI_TOI_DA, hetNguoi, ketNoi, maMoi, xepBan, type SoPhong } from './ket-noi.ts';
import { Phong } from './phong.ts';

const CONG = Number(process.env.PORT ?? 5180);
const GOC = join(import.meta.dirname, '../../dist');
const SO_PHONG_TOI_DA = 500;
const KIEU: Record<string, string> = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.webp': 'image/webp', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.json': 'application/json',
};

/** Mẫu 3D xuất thô, nén khi gửi còn khoảng một phần ba. */
const NEN = new Set(['.html', '.js', '.css', '.svg', '.glb', '.json']);

const phong = new Map<string, Phong>();

const http = createServer(async (req, res) => {
  if (req.method !== 'GET' && req.method !== 'HEAD') return void res.writeHead(405).end();
  let duong: string;
  try {
    duong = normalize(decodeURIComponent(new URL(req.url ?? '/', 'http://x').pathname));
  } catch {
    return void res.writeHead(400).end();
  }
  if (duong === '/ds-ban') {
    const ds = [...phong.values()].map((p) => p.tomTat()).filter((b) => b !== null);
    return void res.writeHead(200, { 'content-type': KIEU['.json'], 'cache-control': 'no-store' }).end(JSON.stringify(xepBan(ds)));
  }
  let tep = join(GOC, duong);
  if (tep !== GOC && !tep.startsWith(GOC + sep)) return void res.writeHead(403).end();
  // Đường không có đuôi tệp (ví dụ /ABCD) là link phòng, trả về trang chính.
  if (extname(tep) === '') tep = join(GOC, 'index.html');
  const tt = await stat(tep).catch(() => null);
  if (!tt?.isFile()) return void res.writeHead(404, { 'content-type': 'text/plain; charset=utf-8' }).end('Không tìm thấy. Đã chạy "pnpm build" chưa?');
  const nen = NEN.has(extname(tep)) && /\bgzip\b/.test(String(req.headers['accept-encoding'] ?? ''));
  const dau = `W/"${tt.size.toString(36)}-${tt.mtimeMs.toString(36)}"`;
  const chung = { etag: dau, vary: 'accept-encoding', 'cache-control': duong.startsWith('/assets/') ? 'public, max-age=31536000, immutable' : 'no-cache' };
  if (req.headers['if-none-match'] === dau) return void res.writeHead(304, chung).end();
  res.writeHead(200, {
    ...chung,
    'content-type': KIEU[extname(tep)] ?? 'application/octet-stream',
    'x-content-type-options': 'nosniff',
    ...(nen ? { 'content-encoding': 'gzip' } : { 'content-length': tt.size }),
  });
  if (req.method === 'HEAD') return void res.end();
  // Người chơi đóng trang giữa chừng là chuyện thường; pipeline tự dọn luồng.
  const xong = () => {};
  if (nen) pipeline(createReadStream(tep), createGzip(), res, xong);
  else pipeline(createReadStream(tep), res, xong);
});

const so: SoPhong = {
  tao() {
    if (phong.size >= SO_PHONG_TOI_DA) throw new LoiLuat('Giang hồ hết bàn trống, thử lại sau.');
    let ma = maMoi();
    while (phong.has(ma)) ma = maMoi();
    const p = new Phong(ma);
    phong.set(ma, p);
    return p;
  },
  tim: (ma) => phong.get(ma),
};

const wss = new WebSocketServer({ server: http, path: '/ws', maxPayload: GOI_TOI_DA });
const conSong = new WeakSet<WebSocket>();

wss.on('connection', (ws) => {
  conSong.add(ws);
  ws.on('pong', () => conSong.add(ws));
  ws.on('error', (e) => console.error('ws', e.message));
  const k = ketNoi(
    {
      gui: (m) => ws.readyState === ws.OPEN && ws.send(JSON.stringify(m)),
      dong: (ma, lyDo) => ws.close(ma, lyDo),
    },
    so,
  );
  ws.on('message', (raw) => k.nhan(String(raw)));
  ws.on('close', k.dut);
});

setInterval(() => {
  for (const ws of wss.clients) {
    if (!conSong.has(ws)) ws.terminate();
    else {
      conSong.delete(ws);
      ws.ping();
    }
  }
  for (const [ma, p] of phong) {
    if (hetNguoi(p)) {
      p.huy();
      phong.delete(ma);
    }
  }
}, 15_000);

http.listen(CONG, () => {
  console.log(`Giang Hồ Chém Gió: http://localhost:${CONG}`);
  for (const ds of Object.values(networkInterfaces()))
    for (const d of ds ?? []) if (d.family === 'IPv4' && !d.internal) console.log(`  Cùng Wi-Fi:      http://${d.address}:${CONG}`);
});
