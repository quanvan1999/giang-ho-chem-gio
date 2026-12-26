import { StrictMode, useCallback, useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { NHAP_TIEC_MS } from '../luat/nhip.ts';
import { dangTat, datTat, moTieng, nhacNen } from './am-thanh.ts';
import { dangVeBan, roiBan, tuVaoLai, useKho } from './kho.ts';
import { batDauSanKhau } from './san-khau/index.ts';
import './style.css';
import { BanChoi } from './ui/BanChoi.tsx';
import { CamNang } from './ui/CamNang.tsx';
import { BongChat, KhungChat, NutChat } from './ui/Chat.tsx';
import { BieuTuong } from './ui/chung.tsx';
import { KetVan } from './ui/KetVan.tsx';
import { GiaiThich, RaMat } from './ui/MoMan.tsx';
import { PhongCho } from './ui/PhongCho.tsx';
import { TrangChu } from './ui/TrangChu.tsx';

function App() {
  const { phong, noi, loi, canh, van, toi, daTai, khoangCho } = useKho();
  const [cn, datCn] = useState(false);
  const [tat, datT] = useState(dangTat);
  const [hoi, datHoi] = useState(false);
  const [moChat, datMoChat] = useState(false);
  const dongChat = useCallback(() => datMoChat(false), []);
  const o = useRef<HTMLCanvasElement>(null);
  const co = phong !== null;
  // Phòng chờ màn dọc: chữ báo tải đứng ở khoảng trống giữa hai bảng.
  const trongGiua = phong?.giaiDoan === 'cho' && khoangCho.duoi - khoangCho.tren > 40;
  if (!co && moChat) datMoChat(false);
  useEffect(() => (co && o.current ? batDauSanKhau(o.current) : undefined), [co]);
  useEffect(() => {
    // Safari chỉ tính lúc nhấc ngón tay là một lần chạm thật.
    for (const k of ['pointerdown', 'pointerup'] as const) window.addEventListener(k, moTieng);
    return () => {
      for (const k of ['pointerdown', 'pointerup'] as const) window.removeEventListener(k, moTieng);
    };
  }, []);

  // Luyện trang nào nhạc cũng nín: chỉ nín khi trúng thì nghe là biết trước. Cảnh chết nín để nhường cú nổ.
  const nin = canh?.sk.k === 'rut' || canh?.sk.k === 'trung_no' || canh?.sk.k === 'chet';
  const muc = !phong || nin ? 0 : phong.giaiDoan === 'choi' && van ? Math.min(1, 0.25 + van.soTrang / 24) : 1;
  useEffect(() => nhacNen(muc), [muc]);

  return (
    <>
      {!phong && (dangVeBan() ? <main className="trang-chu"><p className="bao" role="status">Đang quay lại bàn…</p></main> : <TrangChu moCamNang={() => datCn(true)} />)}
      {phong && (
        <>
          <canvas ref={o} className="san-khau" aria-hidden />
          <p className="dang-dung" role="status" style={trongGiua ? { top: (khoangCho.tren + khoangCho.duoi) / 2, bottom: 'auto', translate: '0 -50%' } : undefined}>Đang dựng sân khấu… {Math.round(daTai * 100)}%</p>
          {phong.giaiDoan === 'cho' && <PhongCho key={phong.ma + toi} />}
          {phong.giaiDoan === 'ra_mat' && <RaMat nhapTiec={NHAP_TIEC_MS} />}
          {phong.giaiDoan === 'luat' && <GiaiThich />}
          {(phong.giaiDoan === 'choi' || (phong.giaiDoan === 'het' && canh)) && <BanChoi />}
          {phong.giaiDoan === 'het' && !canh && <KetVan />}
          <nav className="goc-man" aria-label="Công cụ">
            <button className="nut-tron" onClick={() => datHoi(true)} aria-label="Rời bàn"><BieuTuong ten="ra" /></button>
            <NutChat mo={moChat} bam={() => datMoChat(!moChat)} />
            <span />
            <button className="nut-tron" onClick={() => (datTat(!tat), datT(!tat))} aria-label={tat ? 'Bật tiếng' : 'Tắt tiếng'}><BieuTuong ten={tat ? 'loa-tat' : 'loa'} /></button>
            <button className="nut-tron" onClick={() => datCn(true)} aria-label="Mở cẩm nang"><BieuTuong ten="sach" /></button>
          </nav>
          <BongChat dangMo={moChat} />
          {moChat && <KhungChat dong={dongChat} />}
          {hoi && <div className="hoi-roi" role="alertdialog" aria-label="Rời bàn?"><div className="the-giay"><p>Rời bàn thật à? Đang chơi mà rời thì coi như thua.</p><div className="hang"><button className="nut" autoFocus onClick={() => datHoi(false)}>Ở lại</button><button className="nut boc" onClick={() => (datHoi(false), roiBan())}>Rời bàn</button></div></div></div>}
        </>
      )}
      {cn && <CamNang dong={() => datCn(false)} />}
      {phong && noi !== 'mo' && <p className="bao mat" role="alert">Mất kết nối. Đang quay lại bàn…</p>}
      {loi && <p className="bao" role="alert">{loi}</p>}
    </>
  );
}
tuVaoLai();
createRoot(document.getElementById('goc')!).render(<StrictMode><App /></StrictMode>);
