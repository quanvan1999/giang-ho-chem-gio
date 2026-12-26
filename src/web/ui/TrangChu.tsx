import { useEffect, useState } from 'react';
import { TEN_TOI_DA, type HoSo } from '../../luat/giao-thuc.ts';
import { PHAI } from '../../luat/kieu.ts';
import { moTieng, tieng } from '../am-thanh.ts';
import { docHoSoLuu, maTuLink, taoBan, useKho, vaoBan } from '../kho.ts';
import { PHAI_TT } from '../noi-dung.ts';
import { napMau } from '../san-khau/mau.ts';
import { BanDangMo } from './BanDangMo.tsx';
import { BieuTuong } from './chung.tsx';

export function TrangChu({ moCamNang }: { moCamNang: () => void }) {
  const { noi } = useKho();
  const [ma, datMa] = useState(maTuLink);
  // Vào bàn hỏng thì đường dẫn về trang chủ, và nút mở bàn mới hiện lại.
  const moi = maTuLink();
  const [ten, datTen] = useState(() => docHoSoLuu()?.ten ?? '');
  // Tải mẫu 3D trong lúc người chơi gõ tên. Lỗi mạng sẽ được xử lý khi vào bàn.
  useEffect(() => void napMau().catch(() => {}), []);
  const hoSo = (): HoSo => {
    const cu = docHoSoLuu();
    const phai = cu?.phai ?? PHAI[Math.floor(Math.random() * PHAI.length)]!;
    return { phai, gioi: cu?.gioi ?? 'nam', dang: cu?.dang ?? 0, khauNgu: cu?.khauNgu || PHAI_TT[phai].khauNgu[0]!, ten: ten.trim() || 'Vô Danh' };
  };
  const di = (viec: () => void) => () => {
    moTieng();
    tieng.hoChieu();
    viec();
  };
  const ban = noi === 'dang';
  return (
    <main className="trang-chu">
      <h1><span>Giang Hồ</span><span>Chém Gió</span></h1>
      {!moi && <BanDangMo khoa={ban} vao={(m) => di(() => vaoBan(m, hoSo()))()} />}
      <form className="the-giay" onSubmit={(e) => { e.preventDefault(); di(() => (ma.length === 4 ? vaoBan(ma, hoSo()) : taoBan(hoSo())))(); }}>
        <p className="gioi-thieu">Luyện chung một cuốn bí kíp dỏm. Chém gió để sống, bóc phốt để thắng. Từ 3 đến 5 người.</p>
        <div className="o-ten">
          <label>Danh xưng
            <input value={ten} onChange={(e) => datTen(e.target.value)} maxLength={TEN_TOI_DA} placeholder="Đại hiệp tên gì?" autoComplete="nickname" />
          </label>
          <button type="button" className="cach-choi" onClick={moCamNang}><BieuTuong ten="sach" /> Cách chơi</button>
        </div>
        {moi ? (
          <button className="nut chinh" disabled={ban}>Vào bàn {ma}</button>
        ) : (
          <>
            <button type="button" className="nut chinh" disabled={ban} onClick={di(() => taoBan(hoSo()))}>Mở bàn mới</button>
            <div className="vao-ma">
              <input value={ma} onChange={(e) => datMa(e.target.value.replace(/[^a-z]/gi, '').slice(0, 4).toUpperCase())} placeholder="Mã bàn" aria-label="Mã bàn 4 chữ" autoCapitalize="characters" autoComplete="off" />
              <button className="nut" disabled={ban || ma.length !== 4}>Vào bàn</button>
            </div>
          </>
        )}
      </form>
    </main>
  );
}
