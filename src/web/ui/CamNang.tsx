import { useEffect, useRef } from 'react';
import { CHIEU, KIEU_CHET } from '../../luat/kieu.ts';
import { LUOT_MS } from '../../luat/nhip.ts';
import { SO_LA } from '../../luat/van.ts';
import { useKho } from '../kho.ts';
import type { TroNhin } from '../../luat/giao-thuc.ts';
import { KIEU_CHET_TT, LA, LUAT_BUOC, MOT_VAN, TRO_TT } from '../noi-dung.ts';
import { BieuTuong } from './chung.tsx';
import { HinhLa, MinhHoa } from './LaBai.tsx';
import { LuatTro } from './Tro.tsx';

const HET_GIO = {
  chen: 'Hết giờ mà chưa đi thì coi như bóc phốt người vừa hô.',
  gian: 'Hết giờ mà chưa tả thì mất câu đó. Phiếu cao nhất mà ngang nhau thì không ai bị đuổi.',
  dai: 'Hết giờ mà chưa chọn thì tự đỡ, vừa đỡ rồi thì vận công.',
  bong: 'Hết giờ mà chưa chọn thì người sút sút đúng hướng đã hô, người bắt đứng giữa.',
};
const DieuKhien = () => (
  <section>
    <h3>Tay cầm và bàn phím</h3>
    <ul>
      <li><b>Tay cầm:</b> cần trái hoặc phím hướng để di chuyển, A (✕) chọn, B (○) lùi, X (□) trò chuyện, Y (△) cẩm nang, Start để tiếp tục.</li>
      <li><b>Bàn phím:</b> mũi tên để di chuyển, Enter chọn, Esc lùi, số 1–9 chọn nhanh, T trò chuyện, H cẩm nang, M tắt tiếng.</li>
    </ul>
  </section>
);
/** Trận đang chờ mình làm gì; null là chưa tới phiên. */
function goiTro(t: TroNhin, toi: string): string | null {
  const con = t.nguoi.some((n) => n.id === toi && n.con);
  if (!con) return null;
  switch (t.tro) {
    case 'bong': return t.pha.k === 'ho' && t.sut === toi ? 'Tới bạn hô hướng sút' : t.pha.k === 'chon' && t.toiChon === null ? 'Đang chờ bạn chọn' : null;
    case 'chen': return t.pha.k === 'ho' && t.luot === toi ? 'Tới lượt bạn hô' : null;
    case 'gian': return t.pha.k === 'ta' && t.pha.ai === toi ? 'Tới lượt bạn tả' : t.pha.k === 'bau' && !t.toiBau ? 'Đang chờ bạn bầu' : t.pha.k === 'doan' && t.pha.gian === toi ? 'Bạn phải đoán từ' : null;
    case 'dai': return t.pha.k === 'chon' && !t.toiChon && t.nguoi.some((n) => n.id === toi && n.sinh > 0) ? 'Đang chờ bạn chọn chiêu' : null;
  }
}

/** Chỉ mở ở máy của người bấm. Ván vẫn chạy. */
export function CamNang({ dong }: { dong: () => void }) {
  const o = useRef<HTMLDialogElement>(null);
  useEffect(() => o.current?.showModal(), []);
  const { van, tran, toi, phong } = useKho();
  const pha = phong?.giaiDoan === 'choi' ? van?.pha : undefined;
  const song = van?.nguoi.find((n) => n.id === toi)?.song;
  const goi =
    phong?.giaiDoan === 'choi' && tran ? goiTro(tran, toi)
    : pha?.k === 'ra_chieu' && van?.luot === toi ? 'Đến lượt bạn rồi'
    : pha?.k === 'nhet' && pha.nguoi === toi ? 'Bạn phải giấu trang sai'
    : pha?.k === 'cho_boc' && song && pha.nguoi !== toi && !pha.daBo.includes(toi) ? 'Có người vừa hô chiêu, bóc không?'
    : null;
  return (
    <dialog ref={o} className="cam-nang" onClose={dong} onClick={(e) => e.target === o.current && o.current.close()} aria-labelledby="cn-tua">
      <header>
        <h2 id="cn-tua">Cẩm nang</h2>
        <button className="nut-tron" onClick={() => o.current?.close()} aria-label="Đóng cẩm nang"><BieuTuong ten="dong" /></button>
      </header>
      {goi && <button className="cn-goi" role="status" onClick={() => o.current?.close()}><b>{goi}</b> Về bàn</button>}
      {phong && phong.cheDo !== 'bai' ? <div className="cn-than"><h3>{TRO_TT[phong.cheDo].ten}</h3><LuatTro cheDo={phong.cheDo} /><p>{HET_GIO[phong.cheDo]}</p><DieuKhien /></div> : <div className="cn-than">
        <h3>Một ván diễn ra thế nào</h3>
        <p>Cả bàn luyện chung một cuốn bí kíp dỏm, trong đó có vài trang sai, rút trúng là nổ. <b>Ai ngồi lại cuối cùng thì thắng.</b></p>
        <ol className="cn-van">{MOT_VAN.map((b) => <li key={b.tua}><b>{b.tua}</b>{b.loi}</li>)}</ol>
        <h3>Lượt của bạn</h3>
        <p><b>Ra chiêu</b> bao nhiêu tùy ý, không ra cũng được. Rồi <b>luyện</b>: rút một trang, hết lượt. Bạn có {LUOT_MS / 1000} giây, hết giờ thì tự rút.</p>
        {[LUAT_BUOC[2]!, LUAT_BUOC[3]!].map((b) => <section key={b.tua}><h3>{b.tua}</h3><p>{b.loi}</p><MinhHoa hinh={b.hinh} /></section>)}
        <p>Lá nào cũng úp để hô xạo được, không riêng Chiêu Dỏm. Úp rồi thì lá đó bỏ luôn, dù thật hay xạo.</p>
        <h3>Các chiêu</h3>
        <ul className="cn-chieu">
          {[...CHIEU, 'dom' as const].map((c) => (
            <li key={c}><HinhLa loai={c} /><div><b>{LA[c].ten}</b><span>{LA[c].luat}</span></div><em>{SO_LA[c]} lá</em></li>
          ))}
        </ul>
        <h3>Trúng trang sai</h3>
        <p>Có Hộ Tâm Đan thì tự dùng, rồi bạn nhét trang sai lại vào bí kíp. Không có thì nổ. Cách bạn nổ tùy chuyện vừa xảy ra:</p>
        <ul>
          {KIEU_CHET.map((k) => <li key={k}><b>{KIEU_CHET_TT[k].ten}:</b> {{ tau_hoa: 'tự luyện trúng.', hoa_khi: 'chém gió bị bóc rồi nổ.', dau_kiem: 'bóc phốt sai rồi nổ.', hoi_dong: 'bị ép đi 2 lượt rồi nổ.' }[k]}</li>)}
        </ul>
        <h3>Đang phải đi 2 lượt</h3>
        <p>Chuồn Chuồn Đạp Nước thoát 1 lượt. Mời Huynh Luyện Trước thoát hết, người kế đi 2 lượt, không cộng dồn.</p>
        {!phong && (['chen', 'gian', 'dai', 'bong'] as const).map((c) => <section key={c}><h3>{TRO_TT[c].ten}</h3><p>{TRO_TT[c].mo}</p><LuatTro cheDo={c} /></section>)}
        <DieuKhien />
      </div>}
    </dialog>
  );
}
