/** Giao diện Lôi Đài: máu và khí trên đầu từng người, chọn chiêu, tường thuật từng đòn. */
import { useState, type CSSProperties } from 'react';
import { GIA, HIEP_TOI_DA, KHI_TOI_DA, SINH_DAU, type DaiNhin, type Don } from '../../luat/loi-dai.ts';
import { DAI_CHON_MS, DAI_LO_MS, daiDienMs, DON_CHAM_MS, DON_MS } from '../../luat/nhip.ts';
import { useKho } from '../kho.ts';
import { DaiDien, DongHo } from './chung.tsx';
import { BoQua } from './MoMan.tsx';
import { di, giuaCau, NhanNguoi, useSoMoc, useTen } from './Tro.tsx';

const HINH = {
  van: 'M12 3c3 4 5 6 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-5 1-9z',
  do: 'M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z',
  danh: 'M5 19 16 8M14 4l6 6M4 15l5 5',
  tuyet: 'M13 2 5 14h6l-1 8 9-13h-6z',
};
const Hinh = ({ k }: { k: keyof typeof HINH }) => <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d={HINH[k]} /></svg>;

function MauKhi({ sinh, khi }: { sinh: number; khi: number }) {
  return (
    <span className="mau-khi" role="img" aria-label={`${sinh} máu, ${khi} khí`}>
      <span>{Array.from({ length: SINH_DAU }, (_, i) => <i key={i} className={i < sinh ? 'sinh' : ''} />)}</span>
      <span>{Array.from({ length: KHI_TOI_DA }, (_, i) => <i key={i} className={i < khi ? 'khi' : ''} />)}</span>
    </span>
  );
}

/** Máu và khí đúng với những gì đã diễn tới lúc này, để không lộ kết quả trước cú đá. */
function denLuc(t: DaiNhin, id: string, daCham: number): { sinh: number; khi: number } {
  const n = t.nguoi.find((x) => x.id === id)!;
  const { pha } = t;
  const truoc = pha.k === 'dien' ? pha.truoc[id] : undefined;
  if (pha.k !== 'dien' || !truoc) return n;
  const matRoi = pha.don.slice(0, daCham).filter((d) => d.den === id).reduce((s, d) => s + d.mat, 0);
  return { sinh: truoc.sinh - matRoi, khi: daCham >= pha.don.length ? n.khi : truoc.khi };
}

export function LoiDai({ tran }: { tran: DaiNhin }) {
  const { toi, hanDen, khoaDen } = useKho();
  const { pha } = tran;
  const batDau = pha.k === 'dien' ? khoaDen - daiDienMs(pha.don.length, pha.loai.length > 0) + DAI_LO_MS : 0;
  const daCham = useSoMoc(pha.k === 'dien' ? pha.don.map((_, i) => Math.round(batDau + i * DON_MS + DON_CHAM_MS)) : []);
  if (pha.k === 'het') return null;
  const minh = tran.nguoi.find((n) => n.id === toi && n.con && n.sinh > 0);
  return (
    <div className="tro-ban loi-dai">
      {tran.nguoi.filter((n) => n.con).map((n) => {
        const c = denLuc(tran, n.id, daCham);
        const guc = n.sinh === 0 && c.sinh === 0;
        return <NhanNguoi key={n.id} id={n.id} hon={guc} phu={guc ? 'Đã gục' : <><MauKhi {...c} />{pha.k === 'chon' && tran.daChon.includes(n.id) && <em>xong</em>}</>} />;
      })}
      <div className="day-man">
        {pha.k === 'dien' ? <TuongThuat p={pha} daCham={daCham} /> : minh ? <ChonChieu key={tran.hiep} tran={tran} han={hanDen} /> : <p className="trang-thai" role="status"><span>Hiệp {tran.hiep}. {tran.nguoi.some((n) => n.id === toi) ? 'Bạn đã gục, đứng dưới đài hóng.' : 'Đang chọn chiêu…'}</span></p>}
        {pha.k === 'dien' && <BoQua chu="Tiếp" />}
      </div>
    </div>
  );
}

function ChonChieu({ tran, han }: { tran: DaiNhin; han: number | null }) {
  const { toi } = useKho();
  const { tv, ten } = useTen();
  const [nham, datNham] = useState<'danh' | 'tuyet' | null>(null);
  const minh = tran.nguoi.find((n) => n.id === toi)!;
  const c = tran.toiChon;
  if (c) {
    const chu = c.k === 'van' ? 'Bạn sẽ vận công' : c.k === 'do' ? 'Bạn sẽ đỡ' : `Bạn sẽ ${c.k === 'danh' ? 'đánh' : 'tung tuyệt chiêu vào'} ${ten(c.nguoi)}`;
    return <p className="trang-thai" role="status"><span>{chu}. Đợi mọi người…</span></p>;
  }
  const dich = tran.nguoi.filter((n) => n.id !== toi && n.con && n.sinh > 0);
  return (
    <section className="bang-chon the-giay" aria-label="Chọn chiêu">
      <h2>{nham ? (nham === 'danh' ? 'Đánh ai?' : 'Tung tuyệt chiêu vào ai?') : `Hiệp ${tran.hiep}/${HIEP_TOI_DA}. Ra chiêu gì?`}</h2>
      {han !== null && <DongHo key={han} han={han} tong={DAI_CHON_MS} kieu="vach" />}
      {nham ? (
        <>
          <div className="dich" style={{ '--n': dich.length } as CSSProperties}>{dich.map((n) => <button key={n.id} className="nut" onClick={() => di({ k: nham, nguoi: n.id })}>{tv(n.id) && <DaiDien ai={tv(n.id)!} />}<span>{ten(n.id)}</span><MauKhi sinh={n.sinh} khi={n.khi} /></button>)}</div>
          <button className="chu-nut" data-lui onClick={() => datNham(null)}>Chọn chiêu khác</button>
        </>
      ) : (
        <div className="huong bon">
          <button className="nut" disabled={minh.khi >= KHI_TOI_DA} onClick={() => di({ k: 'van' })}><Hinh k="van" />Vận công<small>{minh.khi >= KHI_TOI_DA ? 'khí đầy' : '+1 khí'}</small></button>
          <button className="nut" disabled={minh.vuaDo} onClick={() => di({ k: 'do' })}><Hinh k="do" />Đỡ<small>{minh.vuaDo ? 'vừa đỡ' : 'chặn đòn'}</small></button>
          <button className="nut chinh" disabled={minh.khi < GIA.danh} onClick={() => datNham('danh')}><Hinh k="danh" />Đánh<small>{GIA.danh} khí</small></button>
          <button className="nut boc" disabled={minh.khi < GIA.tuyet} onClick={() => datNham('tuyet')}><Hinh k="tuyet" />Tuyệt chiêu<small>{GIA.tuyet} khí</small></button>
        </div>
      )}
    </section>
  );
}

function TuongThuat({ p, daCham }: { p: Extract<DaiNhin['pha'], { k: 'dien' }>; daCham: number }) {
  const { ten } = useTen();
  const d = p.don[daCham - 1];
  const vanCong = Object.entries(p.chon).filter(([, c]) => c.k === 'van').map(([id]) => ten(id));
  const dangDo = Object.entries(p.chon).filter(([, c]) => c.k === 'do').map(([id]) => ten(id));
  const liet = (ds: string[]) => ds.map((x, i) => (i ? giuaCau(x) : x)).join(', ');
  const mo = p.don.length === 0
    ? 'Không ai đánh ai. Giang hồ thái bình.'
    : [vanCong.length > 0 && `${liet(vanCong)} vận công`, dangDo.length > 0 && `${liet(dangDo)} thủ thế`].filter(Boolean).join('. ') || 'Cả bọn cùng lao vào!';
  const guc = daCham === p.don.length ? p.loai : [];
  return (
    <div className="tuong-thuat" role="status">
      <p key={daCham}>{d ? ketDon(d, ten) : mo}</p>
      {guc.length > 0 && <strong key="guc">{liet(guc.map(ten))} gục!</strong>}
    </div>
  );
}
function ketDon(d: Don, ten: (id: string) => string): string {
  const [a, b] = [ten(d.tu), giuaCau(ten(d.den))];
  if (d.kq === 'cham') return `${a} và ${b} đánh trúng nhau, huề`;
  if (d.kq === 'do') return d.k === 'tuyet' ? `${a} tung tuyệt chiêu, ${b} đỡ vẫn mất ${d.mat} máu` : `${a} đánh, ${b} đỡ được, thêm 1 khí`;
  return d.k === 'tuyet' ? `Tuyệt chiêu của ${giuaCau(a)} trúng ${b}, mất ${d.mat} máu` : `${a} đánh trúng ${b}, mất ${d.mat} máu`;
}
