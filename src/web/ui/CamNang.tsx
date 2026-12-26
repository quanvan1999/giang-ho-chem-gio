import { useEffect, useRef } from 'react';
import { CHIEU, KIEU_CHET } from '../../luat/kieu.ts';
import { LUOT_MS } from '../../luat/nhip.ts';
import { SO_LA } from '../../luat/van.ts';
import { useKho } from '../kho.ts';
import { KIEU_CHET_TT, LA, LUAT_BUOC, MOT_VAN } from '../noi-dung.ts';
import { BieuTuong } from './chung.tsx';
import { HinhLa, MinhHoa } from './LaBai.tsx';

/** Chỉ mở ở máy của người bấm. Ván vẫn chạy. */
export function CamNang({ dong }: { dong: () => void }) {
  const o = useRef<HTMLDialogElement>(null);
  useEffect(() => o.current?.showModal(), []);
  const { van, toi, phong } = useKho();
  const pha = phong?.giaiDoan === 'choi' ? van?.pha : undefined;
  const song = van?.nguoi.find((n) => n.id === toi)?.song;
  const goi =
    pha?.k === 'ra_chieu' && van?.luot === toi ? 'Đến lượt bạn rồi'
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
      <div className="cn-than">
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
      </div>
    </dialog>
  );
}
