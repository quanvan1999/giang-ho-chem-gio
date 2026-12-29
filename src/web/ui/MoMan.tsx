import { useEffect, useState } from 'react';
import { LUAT_MS, RA_MAT_MOI_NGUOI_MS } from '../../luat/nhip.ts';
import { gui, useKho } from '../kho.ts';
import { LUAT_BUOC, PHAI_TT } from '../noi-dung.ts';
import { DauMay, NguoiGiay, useSau } from './chung.tsx';
import { MinhHoa } from './LaBai.tsx';

/** `cho`: nút vừa hiện ra đúng chỗ nút của màn trước, chờ một nhịp để cú chạm đúp không bỏ qua luôn màn này. */
export function BoQua({ chu, cho = 0 }: { chu: string; cho?: number }) {
  const san = useSau(cho);
  const { phong, toi } = useKho();
  const can = phong!.thanhVien.filter((t) => !t.may && t.ketNoi);
  const da = can.filter((t) => phong!.daBoQua.includes(t.id));
  const roi = phong!.daBoQua.includes(toi);
  return <button className="nut bo-qua" disabled={roi || !san} onClick={() => gui({ t: 'bo_qua_canh' })}>{roi ? 'Đợi người khác' : chu}{can.length > 1 && <small> {da.length}/{can.length} đã bỏ qua</small>}</button>;
}

/** Bước hiện tại, tính theo giờ hết cảnh do máy chủ báo. */
function useBuoc(tong: number, moiBuoc: number): number {
  const { hanDen } = useKho();
  const tinh = () => Math.max(0, Math.floor((tong - ((hanDen ?? 0) - performance.now())) / moiBuoc));
  const [b, dat] = useState(tinh);
  useEffect(() => {
    dat(tinh());
    const h = window.setInterval(() => dat(tinh()), 100);
    return () => window.clearInterval(h);
  });
  return b;
}

export function RaMat({ nhapTiec }: { nhapTiec: number }) {
  const { phong } = useKho();
  const tv = phong!.thanhVien;
  const b = useBuoc(tv.length * RA_MAT_MOI_NGUOI_MS + nhapTiec, RA_MAT_MOI_NGUOI_MS);
  const ai = tv[b];
  return (
    <div className="ra-mat">
      {ai && <NguoiGiay key={`${ai.id}-giay`} ai={ai} vai="giua" />}
      {ai && (
        <div key={ai.id} className={`bang-ten ${b % 2 ? 'phai' : 'trai'}`} style={{ '--mau': PHAI_TT[ai.phai].mau } as React.CSSProperties}>
          <small>{PHAI_TT[ai.phai].ten}{ai.may && <DauMay />}</small>
          <h2>{ai.ten}</h2>
          {ai.khauNgu && <p>“{ai.khauNgu}”</p>}
        </div>
      )}
      <BoQua chu="Bỏ qua" />
    </div>
  );
}

/** Bước mở lúc giây nào, cộng dồn từ các bước trước. */
const MO_LUC = LUAT_BUOC.map((_, i) => LUAT_BUOC.slice(0, i).reduce((t, b) => t + b.giay, 0));

export function GiaiThich() {
  const giay = useBuoc(LUAT_MS, 1000);
  const tuDong = MO_LUC.findLastIndex((t) => giay >= t);
  const [tay, datTay] = useState<number | null>(null);
  const i = tay ?? tuDong;
  const b = LUAT_BUOC[i]!;
  return (
    <div className="giai-thich">
      <article className="the-giay" key={i}>
        <h2>{b.tua}</h2>
        <p>{b.loi}</p>
        <MinhHoa hinh={b.hinh} />
      </article>
      <nav aria-label="Các bước luật">{LUAT_BUOC.map((x, j) => <button key={x.tua} aria-label={x.tua} aria-current={j === i} onClick={() => datTay(j)} />)}</nav>
      <BoQua chu="Ta biết rồi, bỏ qua" cho={900} />
    </div>
  );
}
