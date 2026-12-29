/** Trò chuyện trong bàn. Tin chỉ nằm trong bộ nhớ của tab này: rời bàn hay tải lại trang là hết. */
import { useLayoutEffect, useRef, useState, type CSSProperties, type FormEvent } from 'react';
import { CHAT_TOI_DA } from '../../luat/giao-thuc.ts';
import { BONG_MS, baoLoi, gui, useKho, type TinChat } from '../kho.ts';
import { ganBong } from '../nhan.ts';
import { CAU_NHANH, PHAI_TT } from '../noi-dung.ts';
import { BieuTuong, useDaQua } from './chung.tsx';

const mau = (t: TinChat) => ({ '--mau': PHAI_TT[t.phai].mauDam }) as CSSProperties;

export function NutChat({ mo, bam }: { mo: boolean; bam: () => void }) {
  const { chat, toi } = useKho();
  const [doc, datDoc] = useState(0);
  const cuoi = chat.at(-1)?.so ?? 0;
  if (mo && doc !== cuoi) datDoc(cuoi);
  const moi = mo ? 0 : chat.filter((t) => t.so > doc && t.ai !== toi).length;
  return (
    <button className="nut-tron nut-chat" data-nut="chat" onClick={bam} aria-expanded={mo} aria-label={`Trò chuyện${moi ? `, ${moi} tin mới` : ''}`}>
      <BieuTuong ten={mo ? 'dong' : 'chat'} />
      {moi > 0 && <b key={moi} aria-hidden>{moi > 9 ? '9+' : moi}</b>}
    </button>
  );
}

export function KhungChat({ dong }: { dong: () => void }) {
  const { chat, toi, phong } = useKho();
  const [chu, datChu] = useState('');
  const khung = useRef<HTMLElement>(null);
  const ds = useRef<HTMLUListElement>(null);
  const cuoi = chat.at(-1)?.so;
  useLayoutEffect(() => {
    // Bàn phím điện thoại đè lên trang chứ không thu trang lại, nên phải tự đo phần còn nhìn thấy.
    const vv = window.visualViewport!;
    const do_ = () => {
      khung.current!.style.setProperty('--thay', `${vv.height}px`);
      ds.current!.scrollTo({ top: ds.current!.scrollHeight });
    };
    do_();
    vv.addEventListener('resize', do_);
    return () => vv.removeEventListener('resize', do_);
  }, []);
  useLayoutEffect(() => {
    ds.current!.scrollTo({ top: ds.current!.scrollHeight });
  }, [cuoi]);
  const noi = (cau: string) => {
    if (gui({ t: 'chat', chu: cau })) return true;
    baoLoi('Đang mất mạng, chưa gửi được.');
    return false;
  };
  const gui_ = (e: FormEvent) => {
    e.preventDefault();
    if (chu.trim() && noi(chu)) datChu('');
  };
  return (
    <section ref={khung} className="khung-chat the-giay" aria-label="Trò chuyện trong bàn">
      <ul ref={ds} role="log">
        {chat.length === 0 && <li className="trong">Chưa ai nói gì. Rời bàn là xóa hết, cứ tự nhiên.</li>}
        {chat.map((t) => <li key={t.so} className={t.ai === toi ? 'minh' : ''} style={mau(t)}><b>{t.ai === toi ? 'Bạn' : t.ten}</b> {t.chu}</li>)}
      </ul>
      <div className="cau-nhanh">{CAU_NHANH[phong!.giaiDoan !== 'choi' ? 'nghi' : phong!.cheDo].map((c) => <button key={c} onClick={() => noi(c) && dong()}>{c}</button>)}</div>
      <form onSubmit={gui_}>
        <input value={chu} onChange={(e) => datChu(e.target.value)} maxLength={CHAT_TOI_DA} placeholder="Nói gì đi" aria-label="Lời muốn nói" enterKeyHint="send" autoComplete="off" autoFocus={matchMedia('(pointer: fine)').matches} />
        <button className="nut" disabled={!chu.trim()}>Gửi</button>
      </form>
    </section>
  );
}

/** Lời vừa nói: bay trên đầu người đó khi đang ngồi quanh bàn, còn lại thì hiện ở góc trái. */
export function BongChat({ dangMo }: { dangMo: boolean }) {
  const { chat, toi, van, tran, phong, canh, khong3D, khoangCho } = useKho();
  const canCanh = canh?.sk.k === 'boc' || canh?.sk.k === 'chet' || canh?.sk.k === 'het';
  const quanhBan = phong!.giaiDoan === 'choi' && van && !canCanh && !khong3D;
  const trenDau = (id: string) => {
    if (tran) {
      if (khong3D || phong!.giaiDoan !== 'choi' || !['chon', 'ho', 'ta', 'bau', 'lac'].includes(tran.pha.k)) return false;
      return tran.tro === 'bong' ? tran.pha.k === 'chon' && (id === tran.sut || id === tran.bat) : id !== toi && tran.nguoi.some((n) => n.id === id && n.con);
    }
    return Boolean(quanhBan && id !== toi && van.nguoi.find((n) => n.id === id)?.song);
  };
  // Mỗi người chỉ giữ câu mới nhất.
  const moi = chat.slice(-10).filter((t, i, ds) => !ds.slice(i + 1).some((s) => s.ai === t.ai));
  return (
    <>
      {moi.filter((t) => trenDau(t.ai)).map((t) => <Bong key={t.so} tin={t} dau />)}
      {!dangMo && <div className="bong-goc" style={phong!.giaiDoan === 'cho' ? { top: khoangCho.tren + 8 } : undefined}>{moi.filter((t) => !trenDau(t.ai)).slice(-2).map((t) => <Bong key={t.so} tin={t} ten={t.ai === toi ? 'Bạn' : t.ten} />)}</div>}
    </>
  );
}

function Bong({ tin, ten, dau }: { tin: TinChat; ten?: string; dau?: boolean }) {
  if (useDaQua(tin.den)) return null;
  const chu = <span>{ten && <b>{ten}: </b>}{tin.chu}</span>;
  return dau ? <div ref={ganBong(tin.ai)} className="bong-dau">{chu}</div> : <p className="bong" style={{ ...mau(tin), animationDuration: `${BONG_MS}ms` }}>{chu}</p>;
}
