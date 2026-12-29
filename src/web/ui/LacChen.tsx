/** Giao diện Lắc Chén: xúc xắc của mình, bảng hô, và lúc lật chén đếm. */
import { useState } from 'react';
import { hoDuoc, hoKe, type ChenNhin, type LoiHo } from '../../luat/lac-chen.ts';
import { CHEN_DEM_MS, CHEN_HO_MS, CHEN_LAC_MS, CHEN_MO_MS } from '../../luat/nhip.ts';
import { rung } from '../am-thanh.ts';
import { useKho } from '../kho.ts';
import { TEN_MAT } from '../noi-dung.ts';
import { CanhChet } from './BanChoi.tsx';
import { DaiDien, DongHo, useDaQua } from './chung.tsx';
import { BoQua } from './MoMan.tsx';
import { di, NhanNguoi, useTen } from './Tro.tsx';

const CHAM = [[], [4], [0, 8], [0, 4, 8], [0, 2, 6, 8], [0, 2, 4, 6, 8], [0, 2, 3, 5, 6, 8]];
/** Một viên xúc xắc phẳng. `mat` 0 là viên đang úp. */
export function Xuc({ mat, trung, tre }: { mat: number; trung?: boolean; tre?: number }) {
  return (
    <svg className={`xuc${trung ? ' trung' : ''}`} viewBox="0 0 30 30" style={tre === undefined ? undefined : { animationDelay: `${tre}ms` }} role="img" aria-label={mat ? `Mặt ${TEN_MAT[mat]}` : 'Đang úp'}>
      <rect x="1.500" y="1.500" width="27" height="27" rx="6" />
      {CHAM[mat]!.map((o) => <circle key={o} cx={7.5 + (o % 3) * 7.5} cy={7.5 + Math.floor(o / 3) * 7.5} r={mat === 1 ? 4.4 : 2.9} className={mat === 1 || mat === 4 ? 'do' : ''} />)}
    </svg>
  );
}
const LoiHoTo = ({ ho }: { ho: Pick<LoiHo, 'so' | 'mat'> }) => <span className="loi-xuc"><b>{ho.so} con {TEN_MAT[ho.mat]}</b><Xuc mat={ho.mat} /></span>;

export function LacChen({ tran }: { tran: ChenNhin }) {
  const { toi, hanDen, canh } = useKho();
  const { ten } = useTen();
  const { pha } = tran;
  // Lắc xong mới nhìn được xúc xắc của mình.
  const daLac = useDaQua(pha.k === 'lac' ? (hanDen ?? 0) - CHEN_LAC_MS + 1350 : 0);
  if (canh) return null;
  const toiCon = tran.nguoi.find((n) => n.id === toi && n.con && n.so > 0);
  const tong = tran.nguoi.reduce((s, n) => s + n.so, 0);
  if (pha.k === 'loai') return <CanhChet sk={{ k: 'chet', nguoi: pha.nguoi, kieu: pha.kieu, hungThu: pha.hungThu, cau: pha.cau }} ten={ten} />;
  if (pha.k === 'het') return null;
  const luotToi = pha.k === 'ho' && tran.luot === toi;
  return (
    <div className="tro-ban">
      {pha.k !== 'mo' && tran.nguoi.filter((n) => n.id !== toi).map((n) => (
        <NhanNguoi key={n.id} id={n.id} hon={!n.con || n.so === 0} luot={pha.k === 'ho' && tran.luot === n.id} phu={!n.con ? 'Bỏ về' : n.so === 0 ? 'Oan hồn' : pha.k === 'ho' && pha.ho?.ai === n.id ? `hô ${pha.ho.so} con ${TEN_MAT[pha.ho.mat]}` : `${n.so} viên`} />
      ))}
      <div className="day-man">
        {pha.k === 'mo' ? <LatChen p={pha} /> : (
          <>
            {pha.k === 'ho' && pha.ho && <p className="dang-ho" role="status" key={`${pha.ho.so}${pha.ho.mat}`}><small>{ten(pha.ho.ai)} hô cả bàn có ít nhất</small><LoiHoTo ho={pha.ho} /></p>}
            {!luotToi && <p className="trang-thai" role="status"><span>{pha.k === 'lac' ? `Vòng ${tran.vong}. Cả bàn lắc chén…` : `${ten(tran.luot)} đang tính`}</span></p>}
            {toiCon && (
              <section className={`bang-chon xuc-toi the-giay${luotToi ? ' toi-luot' : ''}`} aria-label="Xúc xắc của bạn">
                <p className="tay-xuc"><small>Chén của bạn</small>{tran.xucToi.map((m, i) => <Xuc key={`${tran.vong}-${i}`} mat={daLac ? m : 0} />)}<small>Cả bàn {tong} viên</small></p>
                {luotToi && <BangHo key={tran.vong * 100 + (pha.ho?.so ?? 0) * 10 + (pha.ho?.mat ?? 0)} ho={pha.ho} tong={tong} han={hanDen} />}
              </section>
            )}
            {!toiCon && <p className="oan-hon tinh">Bạn hết xúc xắc rồi. Ngồi xem người ta nói dóc.</p>}
          </>
        )}
      </div>
    </div>
  );
}

function BangHo({ ho, tong, han }: { ho: LoiHo | null; tong: number; han: number | null }) {
  const [c, dat] = useState(() => hoKe(ho, tong));
  const [bam, datBam] = useState(false);
  const duoc = (so: number, mat: number) => hoDuoc(ho, so, mat, tong);
  /** Mặt nhỏ hơn mặt vừa hô thì phải thêm một con, tự thêm giùm. */
  const so = (mat: number) => [c?.so ?? 0, (ho?.so ?? 0) + 1].find((n) => duoc(n, mat));
  return (
    <>
      {han !== null && <DongHo key={han} han={han} tong={CHEN_HO_MS} kieu="vach" />}
      {c && (
        <div className="bang-ho">
          <div className="so-con" role="group" aria-label="Bao nhiêu con">
            <button className="nut" aria-label="Bớt một con" disabled={!duoc(c.so - 1, c.mat)} onClick={() => dat({ ...c, so: c.so - 1 })}>−</button>
            <output><b>{c.so}</b> con</output>
            <button className="nut" aria-label="Thêm một con" disabled={!duoc(c.so + 1, c.mat)} onClick={() => dat({ ...c, so: c.so + 1 })}>+</button>
          </div>
          <div className="mat-xuc" role="radiogroup" aria-label="Mặt nào">
            {[1, 2, 3, 4, 5, 6].map((m) => {
              const n = so(m);
              return <button key={m} role="radio" aria-checked={m === c.mat} aria-label={`Mặt ${TEN_MAT[m]}`} disabled={!n} onClick={() => n && dat({ so: n, mat: m })}><Xuc mat={m} /></button>;
            })}
          </div>
        </div>
      )}
      <div className="hang">
        {ho && <button className="nut boc" disabled={bam} onClick={() => (rung([20, 30, 60]), datBam(di({ k: 'boc' })))}>Bóc phốt!</button>}
        {c && <button className="nut chinh" data-uu-tien disabled={bam || !duoc(c.so, c.mat)} onClick={() => datBam(di({ k: 'ho', so: c.so, mat: c.mat }))}>Hô {c.so} con {TEN_MAT[c.mat]}</button>}
      </div>
    </>
  );
}

function LatChen({ p }: { p: Extract<ChenNhin['pha'], { k: 'mo' }> }) {
  const { khoaDen, toi } = useKho();
  const { tv, ten } = useTen();
  const ro = useDaQua(khoaDen - CHEN_MO_MS + CHEN_DEM_MS);
  const trungs = Object.values(p.tay).flat().filter((m) => m === p.ho.mat).length;
  let dem = 0;
  return (
    <section className={`bang-chon lat-chen the-giay${ro && p.thua === toi ? ' toi-thua' : ''}`} aria-label="Lật chén">
      <p><b>{ten(p.boc)}</b> bóc phốt. {ten(p.ho.ai)} hô <b>{p.ho.so} con {TEN_MAT[p.ho.mat]}</b></p>
      <ul>
        {Object.entries(p.tay).map(([id, tay]) => {
          const t = tv(id);
          return <li key={id}>{t && <DaiDien ai={t} />}<b>{ten(id)}</b><span>{tay.map((m, i) => <Xuc key={i} mat={m} trung={m === p.ho.mat} tre={m === p.ho.mat ? 1350 + (dem++ * (CHEN_DEM_MS - 1500)) / Math.max(1, trungs) : undefined} />)}</span></li>;
        })}
      </ul>
      <div className="phan" role="status">
        {ro ? <><strong className={p.that ? 'that' : 'xao'}>{p.that ? 'Thật!' : 'Xạo!'}</strong><p>Có {p.dem} con. <b>{ten(p.thua)}</b> {p.that ? 'bóc sai' : 'nói dóc bị lộ'}, mất 1 viên.</p></> : <p>Đang đếm…</p>}
      </div>
      <BoQua chu="Tiếp" />
    </section>
  );
}
