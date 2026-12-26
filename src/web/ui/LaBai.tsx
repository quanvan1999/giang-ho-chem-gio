import type { CSSProperties } from 'react';
import type { LoaiLa } from '../../luat/kieu.ts';
import { LA, type HinhLuat } from '../noi-dung.ts';

const S = '#c8352b', N = '#e9a52b', L = '#3f7f5c', B = '#2f5d8a', G = '#fbf5e6', M = '#1d1a26';
const sao = (R: number, r: number) =>
  Array.from({ length: 22 }, (_, i) => {
    const a = (Math.PI * i) / 11 - Math.PI / 2;
    const d = i % 2 ? r : R;
    return `${(50 + d * Math.cos(a)).toFixed(1)},${(50 + d * Math.sin(a)).toFixed(1)}`;
  }).join(' ');

const NET: Record<LoaiLa, React.ReactNode> = {
  no: <><polygon points={sao(46, 31)} fill={S} /><polygon points={sao(33, 23)} fill={N} /><path d="M36 42l9 7m0-7l-9 7M55 42l9 7m0-7l-9 7M39 63q4-6 7 0t7 0 8 0" /></>,
  dan: <><path d="M50 88C20 66 10 50 14 33c4-15 26-18 36 0 10-18 32-15 36 0 4 17-6 33-36 55z" fill={L} /><circle cx="50" cy="50" r="17" fill={G} /><path d="M50 41v18M41 50h18" /></>,
  chuon: <><path d="M12 84q9-7 19 0t19 0 19 0 19 0" stroke={B} /><ellipse cx="29" cy="35" rx="22" ry="8" transform="rotate(16 29 35)" fill={G} /><ellipse cx="71" cy="35" rx="22" ry="8" transform="rotate(-16 71 35)" fill={G} /><ellipse cx="32" cy="51" rx="18" ry="6.5" transform="rotate(-14 32 51)" fill={G} /><ellipse cx="68" cy="51" rx="18" ry="6.5" transform="rotate(14 68 51)" fill={G} /><path d="M46 34h8l-2 42h-4z" fill={B} /><circle cx="50" cy="26" r="9" fill={B} /></>,
  moi: <><path d="M8 30q17-8 28 2 11-10 28-2v42q-17-8-28 2-11-10-28-2z" fill={G} /><path d="M36 32v42M15 42q8-3 14 1M15 53q8-3 14 1M43 43q7-4 14-1" /><path d="M52 55h22V44l20 18-20 18V69H52z" fill={N} /></>,
  liec: <><path d="M26 60h38v32H26zM32 54h38v32H32zM38 48h38v32H38z" fill={G} /><path d="M8 34q42-42 84 0-42 36-84 0z" fill={G} /><circle cx="62" cy="33" r="13" fill={B} /><circle cx="66" cy="33" r="4.5" fill={M} /><path d="M10 18l13 6M30 7l7 9" /></>,
  lat: <><path d="M8 38h52q15 0 15-13T62 13q-10 0-11 9M8 54h70q15 0 15 13T80 81q-11 0-12-10M8 70h34q11 0 11 10t-9 10q-7 0-8-6" stroke={B} strokeWidth="5" /><path d="M20 20l17-9 7 17-17 9zM70 34l17 5-5 17-17-5z" fill={G} /></>,
  tay: <><path d="M4 58l24-8v34L4 88z" fill={S} /><path d="M50 14h34v48H50z" fill={G} transform="rotate(12 67 38)" /><path d="M28 53l18-13q7-3 9 3l-5 8h26q7 1 6 7-1 5-6 5 5 2 3 7-2 4-7 4 2 6-5 8H41l-13-1z" fill={N} /><path d="M58 63h17M58 74h13" /></>,
  dom: <><path d="M44 66l4-27-9-9 13-11-4-13 9-1 8 17-11 11 9 10-7 23z" fill={G} /><path d="M30 63h40v8H30z" fill={N} /><path d="M45 71h10v20H45z" fill={S} /><path d="M74 24l9-7M78 36l12 2M29 20l-10-6M27 36l-11 4" /></>,
};
// Tranh vẽ có sẵn thì dùng, chưa có thì dùng nét vẽ ở trên.
const TRANH = import.meta.glob<string>('../hinh/la/*.webp', { eager: true, query: '?url', import: 'default' });
const tranh = (l: string) => TRANH[`../hinh/la/${l}.webp`];

/** `net`: luôn dùng nét vẽ, cho chỗ bé quá không nhìn ra tranh. */
export const HinhLa = ({ loai, net }: { loai: LoaiLa; net?: boolean }) =>
  tranh(loai) && !net ? <img className="hinh-la" src={tranh(loai)} alt="" draggable={false} /> : <svg className="hinh-la net" viewBox="0 0 100 100" aria-hidden>{NET[loai]}</svg>;

/** Hai hình cạnh nhau cho một bước luật, dùng ở màn giải thích và cẩm nang. */
export const MinhHoa = ({ hinh }: { hinh: readonly HinhLuat[] }) => (
  <div className="minh-hoa">
    {hinh.map((h) => (
      <figure key={h.ten}>
        <div className="mh-la">
          {h.la === 'lung' ? <MatSau /> : <HinhLa loai={h.la} />}
          {h.dau && <span className={`dau ${h.dau}`}>{h.dau === 'that' ? 'Thật!' : 'Xạo!'}</span>}
          {h.ho && <q>{h.ho}</q>}
        </div>
        <figcaption><b>{h.ten}</b> {h.chu}</figcaption>
      </figure>
    ))}
  </div>
);

export const MatTruoc = ({ loai }: { loai: LoaiLa }) => (
  <div className={`la mat-truoc${tranh(loai) ? ' co-tranh' : ''}`} style={{ '--mau': LA[loai].mau, '--chu': loai === 'dom' ? M : '#fff' } as CSSProperties}>
    <b className="la-ten">{LA[loai].ten}</b>
    <b className="la-ngan" aria-hidden>{LA[loai].ngan}</b>
    <HinhLa loai={loai} />
    <span className="la-luat">{LA[loai].luat}</span>
  </div>
);
export const MatSau = () =>
  tranh('lung') ? <div className="la mat-sau"><img src={tranh('lung')} alt="" draggable={false} /></div> : (
    <div className="la mat-sau"><span>Giang<br />Hồ<br />Chém<br />Gió</span></div>
  );
/** Lá có hai mặt, lật khi `ngua` đổi. */
export const LaLat = ({ loai, ngua }: { loai: LoaiLa | null; ngua: boolean }) => (
  <div className={`la-lat${ngua && loai ? ' ngua' : ''}`}>
    <MatSau />
    {loai && <MatTruoc loai={loai} />}
  </div>
);
