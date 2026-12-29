import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { KHAU_NGU_TOI_DA, TEN_TOI_DA, type HoSo } from '../../luat/giao-thuc.ts';
import { PHAI, PHAI_CO_NU } from '../../luat/kieu.ts';
import { tieng } from '../am-thanh.ts';
import { baoKhoangCho, baoLoi, gui, luuHoSo, useKho, linkMoi } from '../kho.ts';
import { PHAI_TT } from '../noi-dung.ts';
import { BieuTuong, DaiDien, DauMay, NguoiGiay } from './chung.tsx';
import { ChonTro } from './Tro.tsx';

export function PhongCho() {
  const { phong, toi, noi } = useKho();
  const tv = phong!.thanhVien;
  const minh = tv.find((t) => t.id === toi)!;
  const [hs, datHsMoi] = useState<HoSo>({ ten: minh.ten, phai: minh.phai, gioi: minh.gioi, dang: minh.dang, khauNgu: minh.khauNgu });
  // Chỉ lưu và gửi khi chính người chơi sửa: tên "Tèo 2" do trùng tên không được thành tên thật của họ.
  const daSua = useRef(false);
  const [hienLink, datHienLink] = useState(false);
  const [hoiMoiRa, datHoiMoiRa] = useState('');
  const datHs = (h: HoSo) => {
    daSua.current = true;
    datHsMoi(h);
  };
  const chu = phong!.chuPhong === toi;
  const moiRa = tv.find((t) => t.id === hoiMoiRa);
  const coMat = tv.filter((t) => t.ketNoi).length;
  const tt = PHAI_TT[hs.phai];

  const ban = useRef<HTMLElement>(null);
  const sua = useRef<HTMLElement>(null);
  const { khoangCho } = useKho();
  useLayoutEffect(() => {
    const [b, s] = [ban.current!, sua.current!];
    const ro = new ResizeObserver(() => baoKhoangCho(b.offsetTop + b.offsetHeight, s.offsetTop));
    for (const e of [b, s, b.parentElement!]) ro.observe(e);
    return () => ro.disconnect();
  }, []);

  // Gõ xong một nhịp mới gửi, để bạn cùng bàn không thấy chữ nhảy từng ký tự.
  useEffect(() => {
    if (!daSua.current) return;
    const h = window.setTimeout(() => (luuHoSo(hs), gui({ t: 'ho_so', hoSo: hs })), 250);
    return () => window.clearTimeout(h);
  }, [hs, noi]); // sửa lúc mất mạng thì nối lại là gửi

  /** Nơi mở web cấm chép thì bày link ra cho người chơi tự chép. */
  const chep = async () => {
    if (!navigator.clipboard) return datHienLink(true);
    await navigator.clipboard.writeText(linkMoi(phong!.ma)).then(
      () => baoLoi('Đã chép link. Dán gửi bạn bè đi.'),
      () => datHienLink(true),
    );
  };
  /** Điện thoại mở bảng chia sẻ của máy. Máy tính chép luôn, vì bảng chia sẻ ở đó không có mục chép link rõ ràng. */
  const moi = async () => {
    tieng.cham();
    if (navigator.share && matchMedia('(pointer: coarse)').matches) {
      try {
        return await navigator.share({ title: 'Giang Hồ Chém Gió', text: `Vào bàn ${phong!.ma}, ta đợi.`, url: linkMoi(phong!.ma) });
      } catch (e) {
        if (e instanceof DOMException && e.name === 'AbortError') return; // tự đóng bảng chia sẻ
      }
    }
    await chep();
  };
  const chonPhai = (phai: HoSo['phai']) => {
    tieng.cham();
    const macDinh = PHAI.some((p) => PHAI_TT[p].khauNgu.includes(hs.khauNgu)) || !hs.khauNgu;
    datHs({ ...hs, phai, gioi: PHAI_CO_NU.includes(phai) ? hs.gioi : 'nam', khauNgu: macDinh ? PHAI_TT[phai].khauNgu[0]! : hs.khauNgu });
  };
  const ngauNhien = () => {
    tieng.cham();
    const con = tt.khauNgu.filter((k) => k !== hs.khauNgu);
    datHs({ ...hs, khauNgu: con[Math.floor(Math.random() * con.length)]! });
  };

  return (
    <div className="phong-cho" style={{ '--tren': `${khoangCho.tren}px`, '--trong': `${khoangCho.duoi - khoangCho.tren}px` } as React.CSSProperties}>
      <NguoiGiay ai={hs} vai="giua" />
      <section ref={ban} className="the-giay ds-ban" aria-label="Người trong bàn">
        <button className="ma-ban" onClick={() => (tieng.cham(), void chep())}><small>Mã bàn</small><b>{phong!.ma}</b><span><BieuTuong ten="chep" /> Chép link</span></button>
        <ul>
          {tv.map((t) => (
            <li key={t.id} className={t.ketNoi ? '' : 'mo'} style={{ '--mau': PHAI_TT[t.phai].mau } as React.CSSProperties}>
              <DaiDien ai={t} />
              {t.may && <DauMay />}
              <span>{t.ten}{t.id === toi && <small> (bạn)</small>}{!t.ketNoi && <small> (vắng)</small>}</span>
              {chu && t.id !== toi && <button className="nut-tron nho" onClick={() => (t.may ? gui({ t: 'bot_may', id: t.id }) : datHoiMoiRa(t.id))} aria-label={`Mời ${t.ten} về`}><BieuTuong ten="dong" /></button>}
            </li>
          ))}
          {chu && tv.length < 5 && <li><button className="them" aria-label="Thêm người máy" onClick={() => (tieng.cham(), gui({ t: 'them_may' }))}><i>+</i><span>Thêm máy</span></button></li>}
        </ul>
        <div className="hang-ban">
        <ChonTro nay={phong!.cheDo} duoc={chu} />
        {chu
          ? <button className="ban-kin" role="switch" aria-checked={phong!.kin} onClick={() => (tieng.cham(), gui({ t: 'dat_kin', kin: !phong!.kin }))}><BieuTuong ten="khoa" /><span><b>Bàn kín</b> <small>{phong!.kin ? 'có link mới vào được' : 'đang tắt, ai cũng vào'}</small></span><i /></button>
          : phong!.kin && <p className="ban-kin"><BieuTuong ten="khoa" /><span><b>Bàn kín</b> <small>có link mới vào được</small></span></p>}
        </div>
      </section>
      <section ref={sua} className="the-giay sua" aria-label="Đại hiệp của bạn">
        <div className="chon-phai" role="radiogroup" aria-label="Môn phái">
          {PHAI.map((p) => (
            <button key={p} role="radio" aria-checked={p === hs.phai} aria-label={PHAI_TT[p].ten} onClick={() => chonPhai(p)} style={{ '--mau': PHAI_TT[p].mau } as React.CSSProperties}><DaiDien ai={{ phai: p, gioi: PHAI_CO_NU.includes(p) ? hs.gioi : 'nam' }} lon /></button>
          ))}
        </div>
        <div className="dong-phai">
          <p className="phai-ten" style={{ color: tt.mauDam }}><b>{tt.ten}</b> {tt.mo}</p>
          {PHAI_CO_NU.length > 0 && (
            <div className="chon-gioi" role="radiogroup" aria-label="Nam hay nữ">
              {(['nam', 'nu'] as const).map((g) => (
                <button key={g} role="radio" aria-checked={g === hs.gioi} disabled={g === 'nu' && !PHAI_CO_NU.includes(hs.phai)} onClick={() => (tieng.cham(), datHs({ ...hs, gioi: g }))}>{g === 'nam' ? 'Nam' : 'Nữ'}</button>
              ))}
            </div>
          )}
        </div>
        <div className="hang">
          <label><span>Danh xưng</span><input value={hs.ten} maxLength={TEN_TOI_DA} onChange={(e) => datHs({ ...hs, ten: e.target.value })} /></label>
          <label><span>Khẩu ngữ</span>
            <span className="co-nut"><input value={hs.khauNgu} maxLength={KHAU_NGU_TOI_DA} placeholder="Câu nói để đời" onChange={(e) => datHs({ ...hs, khauNgu: e.target.value })} />
              <button className="nut-tron nho" onClick={ngauNhien} aria-label="Lấy câu khác của phái"><BieuTuong ten="xuc" /></button></span>
          </label>
        </div>
        <div className="chon-dang" role="radiogroup" aria-label="Dáng ra mắt">
          {tt.dang[hs.gioi].map((d, i) => <button key={d} role="radio" aria-checked={i === hs.dang} onClick={() => (tieng.cham(), datHs({ ...hs, dang: i }))}>{d}</button>)}
        </div>
        {chu
          ? <div className="hang khai">
              {tv.length < 5 && <button className={`nut moi${coMat < 3 ? ' chinh' : ''}`} onClick={() => void moi()}><BieuTuong ten="moi" />{coMat < 3 ? <span>Mời bạn bè <small>cần thêm {3 - coMat} người</small></span> : 'Mời thêm'}</button>}
              {coMat >= 3 && <button className="nut chinh" data-uu-tien onClick={() => gui({ t: 'bat_dau' })}>Khai trận</button>}
            </div>
          : <p className="cho-chu">Đợi {tv.find((t) => t.id === phong!.chuPhong)?.ten} khai trận…</p>}
      </section>
      {moiRa && (
        <div className="hoi-roi" role="alertdialog" aria-label={`Mời ${moiRa.ten} ra khỏi bàn?`}>
          <div className="the-giay">
            <p>Mời <b>{moiRa.ten}</b> ra khỏi bàn? Người này sẽ không vào lại bàn này được nữa.</p>
            <div className="hang"><button className="nut" autoFocus data-lui onClick={() => datHoiMoiRa('')}>Thôi</button><button className="nut boc" onClick={() => gui({ t: 'moi_ra', id: moiRa.id })}>Mời ra</button></div>
          </div>
        </div>
      )}
      {hienLink && (
        <div className="hoi-roi" role="dialog" aria-label="Link mời">
          <div className="the-giay">
            <p>Chép link này gửi cho bạn bè:</p>
            <input readOnly autoFocus value={linkMoi(phong!.ma)} onFocus={(e) => e.target.select()} aria-label="Link bàn" />
            <button className="nut" data-lui onClick={() => datHienLink(false)}>Xong</button>
          </div>
        </div>
      )}
    </div>
  );
}
