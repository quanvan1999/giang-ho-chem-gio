import { useEffect } from 'react';
import { tieng } from '../am-thanh.ts';
import { gui, useKho } from '../kho.ts';
import { PHAI_TT, phongDanh } from '../noi-dung.ts';
import { DaiDien, DauMay } from './chung.tsx';

export function KetVan() {
  const { van, phong, toi } = useKho();
  useEffect(() => tieng.thang(), []);
  if (van?.pha.k !== 'het' || !van.thongKe) return null;
  const { thang } = van.pha;
  const danh = phongDanh(van.thongKe, thang);
  const chu = phong!.chuPhong === toi;
  const ds = van.nguoi.map((n) => phong!.thanhVien.find((t) => t.id === n.id)).filter((t) => t !== undefined).sort((a, b) => Number(b.id === thang) - Number(a.id === thang));
  const moiDen = phong!.thanhVien.filter((t) => t.ketNoi && !van.nguoi.some((n) => n.id === t.id));
  const nguoiThang = ds.find((t) => t.id === thang);
  return (
    <div className="ket-van">
      <section className="the-giay" aria-labelledby="kv">
        <h2 id="kv">{thang === toi ? 'Bạn là võ lâm minh chủ!' : `${nguoiThang?.ten ?? 'Có người'} thắng ván này`}</h2>
        {nguoiThang?.khauNgu && <p className="cau-thang">“{nguoiThang.khauNgu}”</p>}
        <ul>
          {ds.map((t, i) => (
            <li key={t.id} className={t.id === thang ? 'thang' : ''} style={{ '--mau': PHAI_TT[t.phai].mau, animationDelay: `${300 + i * 130}ms` } as React.CSSProperties}>
              <DaiDien ai={t} /><b>{danh[t.id]?.ten}</b><span>{t.may && <DauMay />}{t.ten}{t.id === toi && ' (bạn)'}</span><small>{danh[t.id]?.vi}</small>
            </li>
          ))}
        </ul>
        {moiDen.length > 0 && <p className="moi-den">Chờ vào ván sau: <b>{moiDen.map((t) => (t.id === toi ? 'bạn' : t.ten)).join(', ')}</b></p>}
        {chu ? <div className="hang"><button className="nut" onClick={() => gui({ t: 've_phong' })}>Về phòng chờ</button><button className="nut chinh" data-uu-tien onClick={() => gui({ t: 'choi_lai' })}>Phục thù</button></div> : <p className="cho-chu">Đợi chủ bàn mở ván phục thù…</p>}
      </section>
    </div>
  );
}
