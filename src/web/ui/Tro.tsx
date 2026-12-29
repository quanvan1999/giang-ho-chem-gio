/** Phần dùng chung của các trò ngoài đánh bài: nút chọn trò, màn luật, bảng tên, bảng tổng kết. */
import { useEffect, useRef, useState, type CSSProperties, type ReactNode } from 'react';
import { createPortal } from 'react-dom';
import { CHE_DO, type CheDo, type HanhDongTro, type TroNhin } from '../../luat/giao-thuc.ts';
import { tieng } from '../am-thanh.ts';
import { baoLoi, gui, useKho } from '../kho.ts';
import { ganNhan } from '../nhan.ts';
import { PHAI_TT, TRO_TT } from '../noi-dung.ts';
import { BieuTuong, DaiDien, DauMay, NguoiGiay } from './chung.tsx';
import { BoQua } from './MoMan.tsx';

/** Gửi một nước đi. Mất mạng thì báo, đừng để người chơi tưởng đã chọn. */
export function di(hd: HanhDongTro): boolean {
  tieng.cham();
  const duoc = gui({ t: 'tro', hd });
  if (!duoc) baoLoi('Đang mất mạng, chưa gửi được.');
  return duoc;
}
export function useTen() {
  const { phong, toi } = useKho();
  const tv = (id: string) => phong!.thanhVien.find((t) => t.id === id);
  return { tv, ten: (id: string) => (id === toi ? 'Bạn' : (tv(id)?.ten ?? 'Khách vãng lai')) };
}
/** Chữ "Bạn" đứng giữa câu. */
export const giuaCau = (ten: string) => (ten === 'Bạn' ? 'bạn' : ten);

/** Đã qua bao nhiêu mốc trong danh sách (performance.now), tự vẽ lại đúng lúc từng mốc trôi qua. */
export function useSoMoc(moc: number[]): number {
  const [, ve] = useState(0);
  const khoa = moc.join();
  useEffect(() => {
    const hen = moc.map((m) => m - performance.now()).filter((c) => c > 0).map((c) => window.setTimeout(() => ve((n) => n + 1), c + 4));
    return () => hen.forEach((h) => window.clearTimeout(h));
  }, [khoa]); // eslint-disable-line react-hooks/exhaustive-deps
  return moc.filter((m) => m <= performance.now()).length;
}

export function ChonTro({ nay, duoc }: { nay: CheDo; duoc: boolean }) {
  const [mo, datMo] = useState(false);
  const o = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    if (!mo) return;
    o.current?.showModal();
    o.current?.querySelector<HTMLElement>('[aria-checked=true]:enabled')?.focus(); // trình duyệt mặc định đứng ở nút Đóng
  }, [mo]);
  return (
    <>
      <button className="chon-tro" onClick={() => (tieng.cham(), datMo(true))} aria-haspopup="dialog"><small>{duoc ? 'Đổi trò' : 'Trò'}</small><b>{TRO_TT[nay].ten}</b></button>
      {mo && createPortal(
        <dialog ref={o} className="ds-tro the-giay" onClose={() => datMo(false)} onClick={(e) => e.target === o.current && o.current.close()} aria-labelledby="ds-tro">
          <header><h2 id="ds-tro">{duoc ? 'Chơi trò gì?' : 'Chủ bàn chọn trò'}</h2><button className="nut-tron nho" onClick={() => o.current?.close()} aria-label="Đóng"><BieuTuong ten="dong" /></button></header>
          <ul role="radiogroup" aria-label="Trò chơi">
            {CHE_DO.map((c) => (
              <li key={c}><button role="radio" aria-checked={c === nay} disabled={!duoc} onClick={() => { tieng.cham(); if (gui({ t: 'dat_che_do', cheDo: c })) o.current?.close(); }}>
                <b>{TRO_TT[c].ten}</b><small>{TRO_TT[c].bao}</small><span>{TRO_TT[c].mo}</span>
              </button></li>
            ))}
          </ul>
        </dialog>, document.body)}
    </>
  );
}

export const LuatTro = ({ cheDo }: { cheDo: CheDo }) => <ol className="cn-van">{TRO_TT[cheDo].luat.map((b) => <li key={b.tua}><b>{b.tua}</b>{b.loi}</li>)}</ol>;

export function GiaiThichTro({ cheDo }: { cheDo: CheDo }) {
  return (
    <div className="giai-thich luat-bong">
      <article className="the-giay"><h2>{TRO_TT[cheDo].ten}</h2><LuatTro cheDo={cheDo} /></article>
      <BoQua chu="Ta biết rồi, bỏ qua" cho={900} />
    </div>
  );
}

/** Bảng tên treo trên đầu từng người, sân khấu tự đặt chỗ. */
export function NhanNguoi({ id, phu, luot, hon }: { id: string; phu: ReactNode; luot?: boolean; hon?: boolean }) {
  const { tv, ten } = useTen();
  const t = tv(id);
  return (
    <div ref={ganNhan(id)} className={`nhan${hon ? ' hon' : ''}${luot ? ' luot' : ''}`} style={{ '--mau': t ? PHAI_TT[t.phai].mau : '#555' } as CSSProperties}>
      <b>{t?.may && <DauMay />}{ten(id)}</b>
      <span>{phu}{t && !t.ketNoi && ' · mất mạng'}</span>
      {t && <NguoiGiay ai={t} vai="ban" />}
    </div>
  );
}

/** Mỗi người một dòng trong bảng tổng kết: xếp theo thứ tự, kèm việc đã làm. */
function xepHang(t: TroNhin): { id: string; con: boolean; viec: string; diem: string }[] {
  const ke = (ds: (string | false | 0)[], khong: string) => ds.filter(Boolean).join(', ') || khong;
  switch (t.tro) {
    case 'bong':
      return t.nguoi.toSorted((a, b) => b.diem - a.diem).map((n) => ({ id: n.id, con: n.con, diem: `${n.diem} điểm`, viec: ke([n.vao && `${n.vao} bàn`, n.bat && `${n.bat} lần bắt`, n.doan && `${n.doan} lần đoán`], 'Ra sân hóng gió') }));
    case 'chen':
      return t.nguoi.toSorted((a, b) => (b.thuTuLoai || 99) - (a.thuTuLoai || 99)).map((n) => ({ id: n.id, con: n.con, diem: n.so > 0 ? `còn ${n.so} viên` : '', viec: n.so > 0 ? 'Nói dóc có nghề' : n.thuTuLoai === 1 ? 'Rời bàn đầu tiên' : `Rời bàn thứ ${n.thuTuLoai}` }));
    case 'gian':
      return t.nguoi.toSorted((a, b) => b.diem - a.diem).map((n) => ({ id: n.id, con: n.con, diem: `${n.diem} điểm`, viec: ke([n.soi && `${n.soi} lần soi trúng`, n.thoat && `${n.thoat} lần làm nội gián trót lọt`], 'Uống trà là chính') }));
    case 'dai':
      return t.nguoi.toSorted((a, b) => b.sinh - a.sinh || b.gay - a.gay).map((n) => ({ id: n.id, con: n.con, diem: n.sinh > 0 ? `còn ${n.sinh} máu` : 'gục', viec: n.gay > 0 ? `Đánh mất ${n.gay} máu của người khác` : 'Chưa chạm được ai' }));
  }
}

export function KetTro() {
  const { tran, phong, toi } = useKho();
  useEffect(() => tieng.thang(), []);
  const { tv } = useTen();
  if (tran?.pha.k !== 'het') return null;
  const { thang } = tran.pha;
  const { lai } = TRO_TT[phong!.cheDo];
  const chu = phong!.chuPhong === toi;
  const ds = xepHang(tran).filter((n) => tv(n.id)).sort((a, b) => Number(b.con) - Number(a.con) || Number(thang.includes(b.id)) - Number(thang.includes(a.id)));
  const moiDen = phong!.thanhVien.filter((t) => t.ketNoi && !tran.nguoi.some((n) => n.id === t.id));
  const cua = { bong: 'Bạn là vua phá lưới!', chen: 'Bạn nói dóc giỏi nhất bàn!', gian: 'Bạn đứng đầu trà quán!', dai: 'Bạn đứng vững trên lôi đài!' }[tran.tro];
  const tua = thang.length > 1 ? `${thang.map((id) => (id === toi ? 'Bạn' : tv(id)?.ten)).join(', ')} đồng hạng nhất` : thang[0] === toi ? cua : thang[0] ? `${tv(thang[0])?.ten ?? 'Có người'} thắng trận này` : 'Mọi người về hết rồi';
  return (
    <div className="ket-van">
      <section className="the-giay" aria-labelledby="kv">
        <h2 id="kv">{tua}</h2>
        <ul>
          {ds.map((n, i) => {
            const t = tv(n.id)!;
            return (
              <li key={n.id} className={thang.includes(n.id) ? 'thang' : ''} style={{ '--mau': PHAI_TT[t.phai].mau, animationDelay: `${300 + i * 130}ms` } as CSSProperties}>
                <DaiDien ai={t} /><b>{t.may && <DauMay />}{t.ten}{n.id === toi && ' (bạn)'}</b><span>{n.con ? n.viec : 'Bỏ về giữa trận'}</span><small>{n.diem}</small>
              </li>
            );
          })}
        </ul>
        {moiDen.length > 0 && <p className="moi-den">Chờ vào trận sau: <b>{moiDen.map((t) => (t.id === toi ? 'bạn' : t.ten)).join(', ')}</b></p>}
        {chu ? <div className="hang"><button className="nut" onClick={() => gui({ t: 've_phong' })}>Về phòng chờ</button><button className="nut chinh" data-uu-tien onClick={() => gui({ t: 'choi_lai' })}>{lai}</button></div> : <p className="cho-chu">Đợi chủ bàn mở trận mới…</p>}
      </section>
    </div>
  );
}
