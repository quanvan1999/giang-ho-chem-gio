import { StrictMode, useCallback, useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { O_BAN_TRA, type TroNhin } from '../luat/giao-thuc.ts';
import { NHAP_TIEC_MS } from '../luat/nhip.ts';
import { dangTat, datTat, moTieng, nhacNen } from './am-thanh.ts';
import { batDieuKhien, type ViecChung } from './dieu-khien.ts';
import { dangVeBan, roiBan, tuVaoLai, useKho } from './kho.ts';
import { batDauSanKhau } from './san-khau/index.ts';
import './style.css';
import { BanChoi } from './ui/BanChoi.tsx';
import { BanPhimAo } from './ui/BanPhimAo.tsx';
import { CamNang } from './ui/CamNang.tsx';
import { BongChat, KhungChat, NutChat } from './ui/Chat.tsx';
import { BieuTuong } from './ui/chung.tsx';
import { LacChen } from './ui/LacChen.tsx';
import { LoiDai } from './ui/LoiDai.tsx';
import { LuanLuu } from './ui/LuanLuu.tsx';
import { NoiGian } from './ui/NoiGian.tsx';
import { GiaiThichTro, KetTro } from './ui/Tro.tsx';
import { KetVan } from './ui/KetVan.tsx';
import { GiaiThich, RaMat } from './ui/MoMan.tsx';
import { PhongCho } from './ui/PhongCho.tsx';
import { TrangChu } from './ui/TrangChu.tsx';

function TroDangChoi({ tran }: { tran: TroNhin }) {
  switch (tran.tro) {
    case 'bong': return <LuanLuu tran={tran} />;
    case 'chen': return <LacChen tran={tran} />;
    case 'gian': return <NoiGian tran={tran} />;
    case 'dai': return <LoiDai tran={tran} />;
  }
}

function App() {
  const { phong, noi, loi, canh, van, tran, toi, daTai, khoangCho } = useKho();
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

  const doiTieng = useCallback(() => (datTat(!dangTat()), datT(dangTat())), []);
  // Chỉ bật một lần: bật lại giữa chừng thì nút đang giữ trên tay cầm bị tính thành hai lần bấm.
  const viec = useRef<ViecChung>(null);
  useEffect(() => {
    viec.current = { chat: () => co && datMoChat((m) => !m), camNang: () => datCn((m) => !m), roi: () => co && datHoi((h) => !h), tieng: doiTieng };
  }, [co, doiTieng]);
  useEffect(() => batDieuKhien((v) => viec.current?.[v]()), []);

  // Luyện trang nào nhạc cũng nín: chỉ nín khi trúng thì nghe là biết trước. Cảnh chết nín để nhường cú nổ.
  const nin = canh?.sk.k === 'rut' || canh?.sk.k === 'trung_no' || canh?.sk.k === 'chet';
  const muc = !phong || nin ? 0 : phong.giaiDoan === 'choi' && tran ? (['dien', 'mo', 'loai', 'lo'].includes(tran.pha.k) ? 0.3 : 0.7) : phong.giaiDoan === 'choi' && van ? Math.min(1, 0.25 + van.soTrang / 24) : 1;
  useEffect(() => nhacNen(muc), [muc]);

  return (
    <>
      {!phong && (dangVeBan() ? <main className="trang-chu"><p className="bao" role="status">Đang quay lại bàn…</p></main> : <TrangChu moCamNang={() => datCn(true)} />)}
      {phong && (
        <>
          <canvas ref={o} className="san-khau" aria-hidden />
          <p className="dang-dung" role="status" style={trongGiua ? { top: (khoangCho.tren + khoangCho.duoi) / 2, bottom: 'auto', translate: '0 -50%' } : undefined}>Đang dựng sân khấu… {Math.round(daTai * 100)}%</p>
          {phong.giaiDoan === 'cho' && <PhongCho key={phong.ma + toi} />}
          {phong.giaiDoan === 'ra_mat' && <RaMat nhapTiec={O_BAN_TRA[phong.cheDo] ? NHAP_TIEC_MS : 0} />}
          {phong.giaiDoan === 'luat' && (phong.cheDo === 'bai' ? <GiaiThich /> : <GiaiThichTro cheDo={phong.cheDo} />)}
          {phong.giaiDoan === 'choi' && tran && <TroDangChoi tran={tran} />}
          {van && (phong.giaiDoan === 'choi' || (phong.giaiDoan === 'het' && canh)) && <BanChoi />}
          {phong.giaiDoan === 'het' && !canh && (tran ? <KetTro /> : <KetVan />)}
          <nav className="goc-man" aria-label="Công cụ">
            <button className="nut-tron" data-nut="roi" onClick={() => datHoi(true)} aria-label="Rời bàn"><BieuTuong ten="ra" /></button>
            <NutChat mo={moChat} bam={() => datMoChat(!moChat)} />
            <span />
            <button className="nut-tron" onClick={doiTieng} aria-label={tat ? 'Bật tiếng' : 'Tắt tiếng'}><BieuTuong ten={tat ? 'loa-tat' : 'loa'} /></button>
            <button className="nut-tron" data-nut="cam-nang" onClick={() => datCn(true)} aria-label="Mở cẩm nang"><BieuTuong ten="sach" /></button>
          </nav>
          <BongChat dangMo={moChat} />
          {moChat && <KhungChat dong={dongChat} />}
          {hoi && <div className="hoi-roi" role="alertdialog" aria-label="Rời bàn?"><div className="the-giay"><p>Rời bàn thật à? Đang chơi mà rời thì coi như thua.</p><div className="hang"><button className="nut" autoFocus data-lui onClick={() => datHoi(false)}>Ở lại</button><button className="nut boc" onClick={() => (datHoi(false), roiBan())}>Rời bàn</button></div></div></div>}
        </>
      )}
      <BanPhimAo />
      {cn && <CamNang dong={() => datCn(false)} />}
      {phong && noi !== 'mo' && <p className="bao mat" role="alert">Mất kết nối. Đang quay lại bàn…</p>}
      {loi && <p className="bao" role="alert">{loi}</p>}
    </>
  );
}
tuVaoLai();
createRoot(document.getElementById('goc')!).render(<StrictMode><App /></StrictMode>);
