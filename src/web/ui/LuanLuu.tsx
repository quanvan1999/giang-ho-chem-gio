/** Giao diện chế độ luân lưu: bảng điểm, bảng chọn, lời báo kết quả. */
import type { CSSProperties } from 'react';
import { HUONG, SO_VONG, type Huong, type KetQua, type BongNhin } from '../../luat/luan-luu.ts';
import { BONG_BAY_MS, CHAM_BONG_MS, CHON_MS, HO_MS, SUT_MS } from '../../luat/nhip.ts';
import { useKho } from '../kho.ts';
import { ganNhan } from '../nhan.ts';
import { HUONG_TT, PHAI_TT } from '../noi-dung.ts';
import { DaiDien, DongHo, NguoiGiay, useDaQua } from './chung.tsx';
import { BoQua } from './MoMan.tsx';
import { di, useTen } from './Tro.tsx';

export function LuanLuu({ tran }: { tran: BongNhin }) {
  const { toi, hanDen, khoaDen } = useKho();
  const { tv, ten } = useTen();
  // Kết quả chỉ được nói ra khi bóng đã tới nơi.
  const daRo = useDaQua(khoaDen - SUT_MS + CHAM_BONG_MS + BONG_BAY_MS + 80);
  const { pha } = tran;
  const sut = tv(tran.sut);
  const bat = tv(tran.bat);
  return (
    <div className="luan-luu">
      {sut && <NguoiGiay ai={sut} vai="giua" />}
      <BangDiem tran={tran} chua={pha.k === 'dien' && !daRo ? pha.cong : {}} />
      {pha.k === 'chon' && bat && <div ref={ganNhan(bat.id)} className="nhan" style={{ '--mau': PHAI_TT[bat.phai].mau } as CSSProperties}><b>{ten(bat.id)}</b></div>}
      {pha.k === 'ho' && (toi === tran.sut
        ? <BangChon key={`${tran.luot}-ho`} tua="Tới bạn sút. Hô sẽ sút hướng nào?" phu="Hô thật hay xạo tùy bạn, lát nữa mới chọn hướng sút thật." han={hanDen} tong={HO_MS} chon={(huong) => di({ k: 'ho', huong })} />
        : <p className="tin-bong" role="status"><span>{ten(tran.sut)} sắp sút, {ten(tran.bat).replace('Bạn', 'bạn')} bắt. Đợi {ten(tran.sut)} hô hướng…</span></p>)}
      {pha.k === 'chon' && <ChonKin tran={tran} ho={pha.ho} toi={toi} ten={ten} han={hanDen} />}
      {pha.k === 'dien' && <KetQuaSut kq={pha} daRo={daRo} toi={toi} sut={tran.sut} bat={tran.bat} ten={ten} />}
      {pha.k === 'dien' && <BoQua chu="Quả kế" />}
    </div>
  );
}

function BangDiem({ tran, chua }: { tran: BongNhin; chua: Record<string, number> }) {
  const { phong, toi } = useKho();
  return (
    <section className="bang-diem the-giay" aria-label="Bảng điểm">
      <small>Vòng {tran.vong + 1}/{SO_VONG}</small>
      <ul>
        {tran.nguoi.filter((n) => n.con).map((n) => {
          const t = phong!.thanhVien.find((x) => x.id === n.id);
          const vai = n.id === tran.sut ? 'sút' : n.id === tran.bat ? 'bắt' : '';
          return t && (
            <li key={n.id} className={`${vai && 'co-vai'}${n.id === toi ? ' toi' : ''}`} aria-label={`${t.ten}: ${n.diem - (chua[n.id] ?? 0)} điểm${vai && `, đang ${vai}`}`}>
              <DaiDien ai={t} /><b key={n.diem - (chua[n.id] ?? 0)}>{n.diem - (chua[n.id] ?? 0)}</b>
              <em>{vai || (tran.daChon.includes(n.id) ? 'xong' : n.id === toi ? 'bạn' : '')}</em>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

const MUI: Record<Huong, string> = { trai: 'M19 12H5M11 6l-6 6 6 6', giua: 'M12 19V5M6 11l6-6 6 6', phai: 'M5 12h14M13 6l6 6-6 6' };
function BangChon({ tua, phu, han, tong, chon, daHo }: { tua: string; phu?: string; han: number | null; tong: number; chon: (h: Huong) => boolean; daHo?: Huong }) {
  return (
    <section className="bang-chon the-giay" aria-label={tua}>
      <h2>{tua}</h2>
      {phu && <p>{phu}</p>}
      {han !== null && <DongHo key={han} han={han} tong={tong} kieu="vach" />}
      <div className="huong">
        {HUONG.map((h) => (
          <button key={h} className="nut chinh" onClick={() => chon(h)}>
            <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d={MUI[h]} /></svg>
            {HUONG_TT[h].ten}{h === daHo && <small>đã hô</small>}
          </button>
        ))}
      </div>
    </section>
  );
}

function ChonKin({ tran, ho, toi, ten, han }: { tran: BongNhin; ho: Huong; toi: string; ten: (id: string) => string; han: number | null }) {
  const { toiChon } = tran;
  const chon = (huong: Huong) => di({ k: 'chon', huong });
  const doan = (that: boolean) => di({ k: 'doan', that });
  const trenSan = tran.nguoi.some((n) => n.id === toi && n.con);
  return (
    <>
      <p className="loi-ho" role="status"><small>{ten(tran.sut)} hô</small><b>“{HUONG_TT[ho].ho}”</b></p>
      {!trenSan ? null
        : toiChon !== null ? (
          <p className="tin-bong" role="status"><span>{toi === tran.sut ? `Bạn sẽ sút ${HUONG_TT[toiChon as Huong].ten.toLowerCase()}` : toi === tran.bat ? (toiChon === 'giua' ? 'Bạn sẽ đứng giữa' : `Bạn sẽ bay ${HUONG_TT[toiChon as Huong].ten.toLowerCase()}`) : `Bạn đoán: hô ${toiChon ? 'thật' : 'xạo'}`}. Đợi cả sân chọn xong…</span></p>
        )
        : toi === tran.sut ? <BangChon tua="Giờ sút thật về đâu?" han={han} tong={CHON_MS} chon={chon} daHo={ho} />
        : toi === tran.bat ? <BangChon tua="Bạn bắt. Bay về đâu?" han={han} tong={CHON_MS} chon={chon} />
        : (
          <section className="bang-chon the-giay" aria-label="Đoán xem có xạo không">
            <h2>{ten(tran.sut)} hô thật hay xạo?</h2>
            {han !== null && <DongHo key={han} han={han} tong={CHON_MS} kieu="vach" />}
            <div className="huong hai"><button className="nut" onClick={() => doan(true)}>Thật</button><button className="nut boc" onClick={() => doan(false)}>Xạo</button></div>
          </section>
        )}
    </>
  );
}

function KetQuaSut({ kq, daRo, toi, sut, bat, ten }: { kq: KetQua; daRo: boolean; toi: string; sut: string; bat: string; ten: (id: string) => string }) {
  if (!daRo) return <p className="loi-ho yen" role="status"><small>{ten(sut)} hô</small><b>“{HUONG_TT[kq.ho].ho}”</b></p>;
  const [s, b] = [ten(sut), ten(bat)];
  const chu = kq.vao
    ? kq.that ? `${s} hô thật mà vẫn vào. ${b} không tin nên ăn quả đắng.` : `${s} hô ${HUONG_TT[kq.ho].gon}, sút ${HUONG_TT[kq.sut].gon}. Chém gió trót lọt.`
    : kq.that ? `${s} hô thật, ${b.replace('Bạn', 'bạn')} tin thật.` : `${s} hô ${HUONG_TT[kq.ho].gon}, sút ${HUONG_TT[kq.sut].gon}. ${b} bắt bài.`;
  const toiDoan = kq.doan[toi];
  const cong = kq.cong[toi];
  const cuaToi = cong ? `+${cong} điểm cho bạn` : toiDoan !== undefined ? 'Bạn đoán trật' : null;
  return (
    <div className="ket-qua" role="status">
      <strong className={kq.vao ? 'vao' : 'bat'}>{kq.vao ? 'Vào!' : 'Bắt được!'}</strong>
      <p>{chu}</p>
      {cuaToi && <p className={cong ? 'cong' : ''}>{cuaToi}</p>}
    </div>
  );
}
