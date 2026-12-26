import { useEffect, useState } from 'react';
import { tenMau, type Gioi, type Phai } from '../../luat/kieu.ts';
import { useKho } from '../kho.ts';

const DAI_DIEN = import.meta.glob<string>('../hinh/*.webp', { eager: true, query: '?url', import: 'default' });
export const hinh = (ten: string) => DAI_DIEN[`../hinh/${ten}.webp`];
type Ai = { phai: Phai; gioi: Gioi };
export const DaiDien = ({ ai, lon }: { ai: Ai; lon?: boolean }) => <img className={`dai-dien${lon ? ' lon' : ''}`} src={hinh(tenMau(ai))} alt="" draggable={false} />;

const GIAY = import.meta.glob<string>('../hinh/giay/*.webp', { eager: true, query: '?url', import: 'default' });
/** Nhân vật cắt giấy, chỉ hiện ở máy không dựng được 3D. */
export function NguoiGiay({ ai, vai }: { ai: Ai; vai: 'giua' | 'ban' | 'chet' }) {
  return useKho().khong3D ? <img className={`nguoi-giay ${vai}`} src={GIAY[`../hinh/giay/${tenMau(ai)}.webp`]} alt="" draggable={false} /> : null;
}

/** Vẽ lại đúng lúc mốc thời gian (performance.now) trôi qua. */
export function useDaQua(moc: number): boolean {
  const [, ve] = useState(0);
  const con = moc - performance.now();
  useEffect(() => {
    if (con <= 0) return;
    const h = window.setTimeout(() => ve((n) => n + 1), con + 4);
    return () => window.clearTimeout(h);
  }, [moc]); // eslint-disable-line react-hooks/exhaustive-deps
  return con <= 0;
}

export function useSau(ms: number): boolean {
  const [roi, dat] = useState(false);
  useEffect(() => {
    const h = window.setTimeout(() => dat(true), ms);
    return () => window.clearTimeout(h);
  }, [ms]);
  return roi;
}

export function DongHo({ han, tong, kieu }: { han: number; tong: number; kieu: 'nhang' | 'vach' }) {
  // Hoạt ảnh CSS bắt đầu từ phần đã trôi qua, nên không cần vẽ lại mỗi khung hình.
  const [tre] = useState(() => Math.min(0, han - performance.now() - tong));
  return <div className={`dong-ho ${kieu}`} aria-hidden><i style={{ animationDuration: `${tong}ms`, animationDelay: `${tre}ms` }} /></div>;
}

const NET = {
  sach: 'M4 5q5-2 8 1 3-3 8-1v13q-5-2-8 1-3-3-8-1zM12 6v13',
  loa: 'M4 9v6h4l5 4V5L8 9zM16 9q2 3 0 6M18.500 6.500q4 5.500 0 11',
  'loa-tat': 'M4 9v6h4l5 4V5L8 9zM16 9l5 6M21 9l-5 6',
  ra: 'M10 4H5v16h5M9 12h11M16 8l4 4-4 4',
  dong: 'M6 6l12 12M18 6L6 18',
  xuc: 'M5 5h14v14H5zM9 9h.01M15 15h.01M12 12h.01',
  chep: 'M8 8h11v12H8zM5 16V4h11',
  may: 'M5 9h14v10H5zM12 9V4.500M9.500 13.500v1M14.500 13.500v1M2 13v3M22 13v3',
  chat: 'M4 5h16v11h-9l-4.500 4v-4H4zM8.500 10.500h.01M12 10.500h.01M15.500 10.500h.01',
  khoa: 'M6 11h12v9H6zM8.500 11V8a3.500 3.500 0 0 1 7 0v3',
  moi: 'M12 15V4M8 7.5 12 3.5l4 4M7 11H5v9h14v-9h-2',
} as const;
export const BieuTuong = ({ ten }: { ten: keyof typeof NET }) => (
  <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d={NET[ten]} /></svg>
);

/** Dấu nhận ra người máy, đứng cạnh tên hay mặt của nó. */
export const DauMay = () => <i className="dau-may" role="img" aria-label="Người máy" title="Người máy"><BieuTuong ten="may" /></i>;
