/** Giao diện Nội Gián: từ bí mật, sổ lời tả, bầu kín, mở phiếu. */
import { useState, type FormEvent } from 'react';
import { LOI_TA_TOI_DA } from '../../luat/giao-thuc.ts';
import { BAU_MS, DOAN_MS, LO_MS, TA_MS } from '../../luat/nhip.ts';
import { SO_HIEP, SO_LAN_TA, type GianNhin } from '../../luat/noi-gian.ts';
import { useKho } from '../kho.ts';
import { DaiDien, DongHo, useDaQua } from './chung.tsx';
import { BoQua } from './MoMan.tsx';
import { di, giuaCau, NhanNguoi, useTen } from './Tro.tsx';

export function NoiGian({ tran }: { tran: GianNhin }) {
  const { toi, hanDen } = useKho();
  const { ten } = useTen();
  const { pha } = tran;
  if (pha.k === 'het') return null;
  const cuoi = tran.loi.at(-1);
  return (
    <div className="tro-ban">
      {(pha.k === 'ta' || pha.k === 'bau') && tran.nguoi.filter((n) => n.id !== toi && n.con).map((n) => (
        <NhanNguoi key={n.id} id={n.id} luot={pha.k === 'ta' && pha.ai === n.id} phu={pha.k === 'bau' ? (tran.daBau.includes(n.id) ? 'đã bầu' : 'đang nghĩ') : cuoi?.ai === n.id ? `“${cuoi.chu || '…'}”` : `${n.diem} điểm`} />
      ))}
      {tran.tuToi && pha.k !== 'ket' && <p className="tu-toi the-giay"><small>Từ của bạn</small><b>{tran.tuToi}</b></p>}
      <div className="day-man">
        {pha.k === 'ta' && pha.ai !== toi && <p className="trang-thai" role="status"><span>Hiệp {tran.hiep}/{SO_HIEP}. {ten(pha.ai)} đang tả{tran.conTa === 1 && ', câu cuối rồi bầu'}</span></p>}
        {pha.k === 'ta' && <section className="bang-chon so-ta the-giay" aria-label="Lời tả"><SoTa tran={tran} />{pha.ai === toi && <OTa key={tran.loi.length} tran={tran} han={hanDen} />}</section>}
        {pha.k === 'bau' && <Bau tran={tran} han={hanDen} />}
        {pha.k === 'lo' && <MoPhieu tran={tran} p={pha} />}
        {pha.k === 'doan' && <Doan p={pha} han={hanDen} />}
        {pha.k === 'ket' && <KetHiep tran={tran} p={pha} />}
      </div>
    </div>
  );
}

const loiCua = (tran: GianNhin, id: string) => tran.loi.filter((l) => l.ai === id).map((l) => l.chu || '(im lặng)').join(' · ');
function SoTa({ tran }: { tran: GianNhin }) {
  const { tv, ten } = useTen();
  const co = tran.nguoi.filter((n) => n.con && tran.loi.some((l) => l.ai === n.id));
  if (co.length === 0) return <p className="chua-ta">Chưa ai tả câu nào. Mỗi người {SO_LAN_TA} câu, rồi bầu.</p>;
  return <ul className="so">{co.map((n) => <li key={n.id}><DaiDien ai={tv(n.id)!} /><p><b>{ten(n.id)}</b> {loiCua(tran, n.id)}</p></li>)}</ul>;
}

function OTa({ tran, han }: { tran: GianNhin; han: number | null }) {
  const [chu, datChu] = useState('');
  const con = tran.goiY.filter((g) => !tran.loi.some((l) => l.chu.toLowerCase() === g.toLowerCase()) && g !== chu);
  const gui_ = (e: FormEvent) => {
    e.preventDefault();
    if (chu.trim()) di({ k: 'ta', chu });
  };
  return (
    <form className="o-ta" onSubmit={gui_}>
      {han !== null && <DongHo key={han} han={han} tong={TA_MS} kieu="vach" />}
      <input value={chu} onChange={(e) => datChu(e.target.value)} maxLength={LOI_TA_TOI_DA} placeholder="Tả từ của bạn, đừng nói thẳng" aria-label="Lời tả" autoComplete="off" enterKeyHint="send" autoFocus={matchMedia('(pointer: fine)').matches} />
      <div className="hang">
        <button type="button" className="nut" disabled={con.length === 0} onClick={() => datChu(con[Math.floor(Math.random() * con.length)]!)}>Bí quá, gợi ý</button>
        <button className="nut chinh" data-uu-tien disabled={!chu.trim()}>Nói luôn</button>
      </div>
    </form>
  );
}

function Bau({ tran, han }: { tran: GianNhin; han: number | null }) {
  const { toi } = useKho();
  const { tv, ten } = useTen();
  const trong = tran.tuToi !== null;
  return (
    <section className="bang-chon bau the-giay" aria-label="Bầu nội gián">
      <h2>{!trong ? 'Cả bàn đang bầu' : tran.toiBau ? `Bạn bầu ${ten(tran.toiBau)}. Đợi mọi người…` : 'Ai là nội gián?'}</h2>
      {han !== null && <DongHo key={han} han={han} tong={BAU_MS} kieu="vach" />}
      <ul className="so">
        {tran.nguoi.filter((n) => n.con).map((n) => (
          <li key={n.id}>
            <button disabled={!trong || n.id === toi || tran.toiBau !== null} aria-pressed={tran.toiBau === n.id} onClick={() => di({ k: 'bau', nguoi: n.id })}><DaiDien ai={tv(n.id)!} /><p><b>{ten(n.id)}</b> {loiCua(tran, n.id)}</p></button>
          </li>
        ))}
      </ul>
    </section>
  );
}

function MoPhieu({ tran, p }: { tran: GianNhin; p: Extract<GianNhin['pha'], { k: 'lo' }> }) {
  const { khoaDen } = useKho();
  const { tv, ten } = useTen();
  const ro = useDaQua(khoaDen - LO_MS + 2600);
  return (
    <section className="bang-chon lat-chen the-giay" aria-label="Mở phiếu">
      <h2>{p.bi ? `${ten(p.bi)} bị nghi nhiều nhất` : 'Phiếu ngang nhau, không đuổi được ai'}</h2>
      <ul className="phieu">
        {tran.nguoi.filter((n) => Object.values(p.phieu).includes(n.id)).map((n) => (
          <li key={n.id}><DaiDien ai={tv(n.id)!} /><b>{ten(n.id)}</b><span>{Object.entries(p.phieu).filter(([, v]) => v === n.id).map(([ai]) => tv(ai) && <DaiDien key={ai} ai={tv(ai)!} />)}</span></li>
        ))}
        {Object.keys(p.phieu).length === 0 && <li>Không ai bỏ phiếu.</li>}
      </ul>
      <div className="phan" role="status">
        {ro ? <><strong className={p.bi === p.gian ? 'that' : 'xao'}>{p.bi === p.gian ? 'Trúng!' : p.bi ? 'Oan!' : 'Thoát!'}</strong><p>Nội gián {p.bi === p.gian ? 'đúng' : 'chính'} là <b>{giuaCau(ten(p.gian))}</b>.</p></> : <p>Có trúng không đây…</p>}
      </div>
      <BoQua chu="Tiếp" />
    </section>
  );
}

function Doan({ p, han }: { p: Extract<GianNhin['pha'], { k: 'doan' }>; han: number | null }) {
  const { toi } = useKho();
  const { ten } = useTen();
  const cuaToi = p.gian === toi;
  return (
    <section className="bang-chon the-giay" aria-label="Đoán từ của cả bàn">
      <h2>{cuaToi ? 'Bạn là nội gián! Từ của cả bàn là gì?' : `${ten(p.gian)} đang đoán từ của cả bàn`}</h2>
      {han !== null && <DongHo key={han} han={han} tong={DOAN_MS} kieu="vach" />}
      <div className="huong hai">{p.luaChon.map((tu) => <button key={tu} className="nut" disabled={!cuaToi} onClick={() => di({ k: 'doan', tu })}>{tu}</button>)}</div>
    </section>
  );
}

function KetHiep({ tran, p }: { tran: GianNhin; p: Extract<GianNhin['pha'], { k: 'ket' }> }) {
  const { tv, ten } = useTen();
  const g = ten(p.gian);
  const biBat = p.bi === p.gian;
  return (
    <section className="bang-chon ket-hiep the-giay" aria-label="Kết quả hiệp">
      <h2>{!biBat ? `${g} thoát êm!` : p.trung ? `${g} bị bắt mà đoán trúng từ!` : p.doan ? `${g} đoán “${p.doan}”, trật lất` : `${g} bị bắt tại trận`}</h2>
      <p className="hai-tu"><span>Cả bàn <b>{p.chung}</b></span><span>Nội gián <b>{p.la}</b></span></p>
      <ul className="diem-hiep">{tran.nguoi.filter((n) => n.con).map((n) => <li key={n.id}>{tv(n.id) && <DaiDien ai={tv(n.id)!} />}<b>{n.diem}</b>{p.cong[n.id] && <em>+{p.cong[n.id]}</em>}</li>)}</ul>
      <BoQua chu={tran.hiep === SO_HIEP ? 'Xem kết quả' : 'Hiệp kế'} />
    </section>
  );
}
