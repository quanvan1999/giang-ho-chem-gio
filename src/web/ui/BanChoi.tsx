import { useEffect, useLayoutEffect, useRef, useState, type CSSProperties, type PointerEvent as PE } from 'react';
import { CHIEU, type Chieu, type La, type LoaiLa, type SuKien, type VanNhin } from '../../luat/kieu.ts';
import { CHO_BOC_MS, HOI_HOP_MS, LANG_MS, LUOT_MS, NHET_MS } from '../../luat/nhip.ts';
import { rung, tieng } from '../am-thanh.ts';
import { catCanh, dangLam, gui, useKho } from '../kho.ts';
import { ganNhan } from '../nhan.ts';
import { KIEU_CHET_TT, LA, PHAI_TT, tenChieu } from '../noi-dung.ts';
import { DaiDien, DauMay, DongHo, NguoiGiay, useDaQua, useSau } from './chung.tsx';
import { HinhLa, LaLat, MatSau, MatTruoc } from './LaBai.tsx';

export function BanChoi() {
  const { van, phong, toi, canh, hanDen, khoaDen } = useKho();
  const mo = useDaQua(khoaDen) && !canh;
  const [chon, datChon] = useState<string | null>(null);
  /** Lượt liếc đã bấm "Nhớ rồi". */
  const [nho, datNho] = useState('');
  const sk = canh?.sk;

  useEffect(() => {
    if (sk?.k === 'luot') datChon(null);
  }, [sk]);
  if (!van) return null;

  const tv = (id: string) => phong!.thanhVien.find((t) => t.id === id);
  const ten = (id: string) => (id === toi ? 'Bạn' : (tv(id)?.ten ?? 'Khách vãng lai'));
  const lam = dangLam({ canh, van });
  const pha = van.pha;
  const toiSong = van.nguoi.find((n) => n.id === toi)?.song ?? false;
  const luotToi = mo && pha.k === 'ra_chieu' && van.luot === toi;
  const laChon = van.tay.find((l) => l.id === chon);
  const la = luotToi ? laChon : undefined;
  const cam = sk?.k === 'chet' || sk?.k === 'boc';
  // Đang diễn cảnh bí kíp đổi thì trang đã liếc không còn đúng nữa.
  const liec = sk && ['tron', 'nhet_xong', 'rut', 'trung_no'].includes(sk.k) ? null : van.liec;
  const khoaLiec = liec?.map((l) => l.id).join() ?? '';

  return (
    <div className={`ban-choi${cam ? ' dien-canh' : ''}${sk?.k === 'het' ? ' mung' : ''}`}>
      {van.nguoi.filter((n) => n.id !== toi).map((n) => {
        const t = tv(n.id);
        return (
          <div key={n.id} ref={ganNhan(n.id)} className={`nhan${n.song ? '' : ' hon'}${lam === n.id && n.song ? ' luot' : ''}`} style={{ '--mau': t ? PHAI_TT[t.phai].mau : '#555' } as CSSProperties}>
            <b>{t?.may && <DauMay />}{ten(n.id)}</b>
            <span>{n.song ? `${n.soLa} lá` : 'Oan hồn'}{t && !t.ketNoi && ' · mất mạng'}</span>
            {t && <NguoiGiay ai={t} vai="ban" />}
          </div>
        );
      })}

      {laChon && !la && !sk ? <p className="trang-thai xem-la" role="status"><span><b>{LA[laChon.loai].ten}:</b> {LA[laChon.loai].luat}</span></p> : <TrangThaiLuot van={van} mo={mo} ten={ten} sk={sk} />}

      {pha.k === 'cho_boc' && (mo || sk?.k === 'ra_chieu') && <ChoBoc van={van} mo={mo} han={hanDen} ten={ten} vang={(id) => !tv(id)?.ketNoi} />}
      {sk?.k === 'boc' && <LatBai key={canh!.so} sk={sk} toi={toi} ten={ten} />}
      {(sk?.k === 'rut' || sk?.k === 'trung_no') && <RutTrang key={canh!.so} sk={sk} toi={toi} ten={ten} bocSai={sk.nguoi !== van.luot} />}
      {sk?.k === 'lay' && <LayBai key={canh!.so} sk={sk} toi={toi} ten={ten} />}
      {sk?.k === 'chet' && <CanhChet key={canh!.so} sk={sk} ten={ten} />}
      {mo && pha.k === 'nhet' && pha.nguoi === toi && <NhetLai soTrang={van.soTrang} />}
      {liec && !cam && khoaLiec !== nho && <Liec la={liec} dong={() => datNho(khoaLiec)} />}

      {la && <HoChieu key={la.id} la={la} van={van} ten={ten} xong={() => datChon(null)} />}
      {toiSong ? (
        <div className={`tay-toi${luotToi ? ' toi-luot' : ''}`}>
          {luotToi && hanDen !== null && <DongHo key={hanDen} han={hanDen} tong={LUOT_MS} kieu="vach" />}
          <TayBai tay={van.tay} chon={chon} duoc={luotToi} datChon={datChon} />
          <BiKip so={van.soTrang} duoc={luotToi && !la} vuaRut={(sk?.k === 'rut' || sk?.k === 'trung_no') && sk.nguoi === toi} />
        </div>
      ) : (
        !sk && <p className="oan-hon">Bạn là oan hồn. Ngồi xem các huynh đệ hại nhau.</p>
      )}
    </div>
  );
}

function TrangThaiLuot({ van, mo, ten, sk }: { van: VanNhin; mo: boolean; ten: (id: string) => string; sk: SuKien | undefined }) {
  const toi = van.toi;
  const chu = (() => {
    if (sk) {
      switch (sk.k) {
        case 'chia': return 'Chia bài. Mỗi người 5 lá, có sẵn 1 Hộ Tâm Đan';
        case 'luot': return sk.nguoi === toi ? (sk.so > 1 ? 'Đến bạn, và phải đi 2 lượt!' : 'Đến lượt bạn') : `Đến lượt ${ten(sk.nguoi)}${sk.so > 1 ? ', phải đi 2 lượt' : ''}`;
        case 'khong_boc': return 'Không ai dám bóc';
        case 'thoat': return sk.chieu === 'chuon' ? `${ten(sk.nguoi)} lướt mất, khỏi luyện` : `${ten(sk.nguoi)} nhường người kế luyện trước`;
        case 'liec': return sk.nguoi === toi ? 'Bạn liếc được 3 trang' : `${ten(sk.nguoi)} đang liếc 3 trang trên cùng`;
        case 'tron': return `${ten(sk.nguoi)} trộn tung bí kíp`;
        case 'hut': return `${ten(sk.nguoi)} chộp hụt, tay không trở về`;
        case 'nhet_xong': return `${ten(sk.nguoi)} đã giấu trang sai vào đâu đó…`;
        case 'roi': return `${ten(sk.nguoi)} đã bỏ bàn trà ra về`;
        case 'het': return `${ten(sk.thang)} là người cuối cùng còn ngồi đây`;
        default: return null;
      }
    }
    if (!mo) return null;
    if (van.pha.k === 'nhet' && van.pha.nguoi !== toi) return `${ten(van.pha.nguoi)} đang giấu trang sai…`;
    if (van.pha.k !== 'ra_chieu') return null;
    if (van.luot !== toi) return `${ten(van.luot)} đang tính kế${van.soLuot > 1 ? ', còn 2 lượt' : ''}`;
    return van.soLuot > 1 ? 'Còn 2 lượt. Ra chiêu, hoặc kéo một trang bí kíp để luyện' : 'Ra chiêu, hoặc kéo một trang bí kíp để luyện';
  })();
  return <p className={`trang-thai${!sk && van.luot === toi && van.pha.k === 'ra_chieu' || sk?.k === 'luot' && sk.nguoi === toi ? ' cua-toi' : ''}`} role="status">{chu && <span key={chu}>{chu}</span>}</p>;
}

// ---- Bài trên tay ----

/** Trên tay có nhiều nhất 7 loại lá, nên gom lá giống nhau thành chồng thì tay đông mấy cũng chỉ có 7 chồng. */
const THU_TU: LoaiLa[] = ['dom', 'liec', 'tay', 'lat', 'chuon', 'moi', 'dan'];
/** Mỗi chồng phải hở ra ít nhất ngần này để đọc trọn tên ngắn. Một hàng không đủ chỗ thì chia hai hàng. */
const HO_TOI_THIEU = 50;

function TayBai({ tay, chon, duoc, datChon }: { tay: La[]; chon: string | null; duoc: boolean; datChon: (id: string | null) => void }) {
  const chong = THU_TU.map((loai) => tay.filter((l) => l.loai === loai)).filter((c) => c.length > 0);
  const n = chong.length;
  const o = useRef<HTMLUListElement>(null);
  const [suc, datSuc] = useState(THU_TU.length);
  useLayoutEffect(() => {
    const ul = o.current!;
    const la = ul.querySelector('li');
    if (!la) return;
    const do_ = () => datSuc(1 + Math.floor((ul.clientWidth - la.offsetWidth) / HO_TOI_THIEU));
    do_();
    const ro = new ResizeObserver(do_);
    ro.observe(ul);
    return () => ro.disconnect();
  }, [n]);
  const sau = n > suc ? Math.ceil(n / 2) : 0; // số chồng ở hàng sau
  return (
    <ul ref={o} className={`tay-bai${sau ? ' hai-hang' : ''}`} aria-label="Bài trên tay">
      {chong.map((c, i) => {
        const oSau = i < sau;
        const cungHang = oSau ? sau : n - sau;
        return <ChongLa key={c[0]!.loai} chong={c} sau={oSau} cungHang={cungHang} lech={(oSau ? i : i - sau) - (cungHang - 1) / 2} chon={c.some((l) => l.id === chon)} duoc={duoc} datChon={datChon} />;
      })}
    </ul>
  );
}

function ChongLa({ chong, sau, cungHang, lech, chon, duoc, datChon }: { chong: La[]; sau: boolean; cungHang: number; lech: number; chon: boolean; duoc: boolean; datChon: (id: string | null) => void }) {
  const la = chong.at(-1)!;
  const so = chong.length;
  const o = useRef<HTMLButtonElement>(null);
  const keo = useRef<{ x: number; y: number; dx: number; dy: number; di: boolean } | null>(null);
  const ve = (dx: number, dy: number, dang: boolean) => {
    const el = o.current!;
    el.classList.toggle('dang-keo', dang);
    el.style.setProperty('--dx', `${dx}px`);
    el.style.setProperty('--dy', `${dy}px`);
    el.style.setProperty('--nghieng', `${Math.max(-14, Math.min(14, dx / 6))}deg`);
  };
  const xuong = (e: PE) => {
    if (!duoc) return;
    o.current!.setPointerCapture(e.pointerId);
    keo.current = { x: e.clientX, y: e.clientY, dx: 0, dy: 0, di: false };
    tieng.nhac();
  };
  const di = (e: PE) => {
    const k = keo.current;
    if (!k) return;
    k.dx = e.clientX - k.x;
    k.dy = e.clientY - k.y;
    if (Math.hypot(k.dx, k.dy) > 6) k.di = true;
    if (k.di) ve(k.dx, k.dy, true);
  };
  const len = () => {
    const k = keo.current;
    if (!k) return;
    keo.current = null;
    ve(0, 0, false);
    if (k.di) return datChon(k.dy < -40 ? la.id : null);
    datChon(chon ? null : la.id);
  };
  return (
    <li style={{ '--lech': lech, '--n': cungHang } as CSSProperties} className={`${sau ? 'sau' : ''}${chon ? ' chon' : ''}`}>
      {so > 1 && <span className="la-duoi" aria-hidden><MatTruoc loai={la.loai} /></span>}
      <button ref={o} aria-pressed={chon} aria-label={`${LA[la.loai].ten}${so > 1 ? `, có ${so} lá` : ''}. ${LA[la.loai].luat}`}
        onPointerDown={xuong} onPointerMove={di} onPointerUp={len} onPointerCancel={() => { keo.current = null; ve(0, 0, false); }}
        onClick={() => !duoc && datChon(chon ? null : la.id)}
        onKeyDown={(e) => { if ((e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); datChon(chon ? null : la.id); } }}>
        <MatTruoc loai={la.loai} />
      </button>
      {so > 1 && <b key={so} className="so-la" aria-hidden>×{so}</b>}
    </li>
  );
}

function HoChieu({ la, van, ten, xong }: { la: La; van: VanNhin; ten: (id: string) => string; xong: () => void }) {
  const [tay, datTay] = useState(false);
  const { phong } = useKho();
  const may = new Set(phong!.thanhVien.filter((t) => t.may).map((t) => t.id));
  const moi = van.nguoi.filter((n) => n.song && n.id !== van.toi && n.soLa > 0);
  const ra = (chieu: Chieu, mucTieu: string | null = null) => {
    if (!gui({ t: 'hd', hd: { k: 'ra_chieu', la: la.id, chieu, mucTieu } })) return;
    rung(15);
    xong();
  };
  return (
    <div className="ho-chieu the-giay" role="group" aria-label="Hô chiêu gì?">
      {tay ? (
        <>
          <p>Lấy bài của ai?</p>
          <div className="ds-chieu">{moi.map((n) => <button key={n.id} className="nut" onClick={() => ra('tay', n.id)}><span>{may.has(n.id) && <DauMay />}{ten(n.id)}</span> <small>{n.soLa} lá</small></button>)}</div>
          <button className="chu-nut" data-lui onClick={() => datTay(false)}>Chọn chiêu khác</button>
        </>
      ) : (
        <>
          <p>Úp <b className="ten-la" style={{ '--mau': LA[la.loai].mau } as CSSProperties}>{LA[la.loai].ten}</b> và hô…</p>
          {la.loai === 'dan' && <p className="can-than">Úp viên này là mất mạng dự phòng. Giữ trên tay thì nó tự cứu bạn.</p>}
          <div className="ds-chieu">
            {CHIEU.map((c) => (
              <button key={c} style={{ '--mau': LA[c].mau } as CSSProperties} className={`nut-chieu${c === la.loai ? ' that' : ''}`} disabled={c === 'tay' && moi.length === 0} onClick={() => (tieng.cham(), c === 'tay' ? datTay(true) : ra(c))}>
                <HinhLa loai={c} net /><span><b>{tenChieu(c)}</b><small><em>{c === la.loai ? 'Hàng thật' : 'Chém gió'}</em> · {LA[c].gon}</small></span>
              </button>
            ))}
          </div>
          <button className="chu-nut" data-lui onClick={xong}>Thôi, để lại</button>
        </>
      )}
    </div>
  );
}

/**
 * Luyện là nước đi có thể chết nên không ăn ngay ở cú chạm đầu: kéo trang ra khỏi chồng (hướng nào cũng được) rồi thả,
 * hoặc chạm lần một để nhấc trang, chạm lần hai để luyện.
 */
function BiKip({ so, duoc, vuaRut }: { so: number; duoc: boolean; vuaRut: boolean }) {
  const o = useRef<HTMLButtonElement>(null);
  const goc = useRef<{ x: number; y: number } | null>(null);
  const [cho, datCho] = useState(false);
  const [nhac, datNhac] = useState(false);
  const [keo, datKeo] = useState<'' | 'dang' | 'du'>('');
  const NGUONG = 48;
  const { noi } = useKho();
  const xa = (e: PE) => (goc.current ? Math.hypot(e.clientX - goc.current.x, e.clientY - goc.current.y) : 0);
  const buong = () => {
    goc.current = null;
    datKeo('');
    for (const b of ['--dx', '--dy', '--nghieng']) o.current!.style.removeProperty(b);
  };
  // Hết giờ giữa lúc đang kéo: trang về chồng, thả tay sau đó không tính là luyện lượt kế.
  // Vừa nối lại mạng: lệnh luyện gửi vào kết nối cũ có thể đã mất, cho luyện lại.
  useEffect(() => (datCho(false), datNhac(false), buong()), [so, duoc, noi]);
  const luyen = () => {
    if (!duoc || cho || !gui({ t: 'hd', hd: { k: 'luyen' } })) return;
    datCho(true);
    rung(20);
  };
  return (
    <button ref={o} className={`bi-kip${duoc && !cho ? ' duoc' : ''}${vuaRut ? ' vua-rut' : ''}${nhac ? ' nhac' : ''}${keo ? ' dang-keo' : ''}${keo === 'du' ? ' du' : ''}`} disabled={!duoc} aria-label={`Luyện một trang. Bí kíp còn ${so} trang`}
      onPointerDown={(e) => {
        if (!duoc || cho) return;
        o.current!.setPointerCapture(e.pointerId);
        goc.current = { x: e.clientX, y: e.clientY };
        datKeo('dang');
        tieng.nhac();
      }}
      onPointerMove={(e) => {
        if (!goc.current) return;
        const dx = e.clientX - goc.current.x;
        const st = o.current!.style;
        st.setProperty('--dx', `${dx}px`);
        st.setProperty('--dy', `${e.clientY - goc.current.y}px`);
        st.setProperty('--nghieng', `${Math.max(-14, Math.min(14, dx / 8))}deg`);
        datKeo(xa(e) >= NGUONG ? 'du' : 'dang');
      }}
      onPointerUp={(e) => {
        if (!goc.current) return;
        const d = xa(e);
        buong();
        if (d >= NGUONG || (d < 10 && nhac)) return luyen();
        datNhac(true);
      }}
      onPointerCancel={buong}
      onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (nhac) luyen(); else datNhac(true); } }}>
      <span className="chong"><i /><i /><i /><MatSau /></span>
      <span className="bk-chu">{keo === 'du' ? <b>Thả ra để luyện</b> : nhac ? <b>Bấm lần nữa để luyện</b> : <><b>Luyện</b> <small>còn {so} trang</small></>}</span>
    </button>
  );
}

// ---- Khoảnh khắc ----

function ChoBoc({ van, mo, han, ten, vang }: { van: VanNhin; mo: boolean; han: number | null; ten: (id: string) => string; vang: (id: string) => boolean }) {
  const pha = van.pha;
  const [bam, datBam] = useState(false);
  const { noi } = useKho();
  // Lệnh gửi vào kết nối vừa đứt có thể chưa tới nơi, nên nối lại thì cho bấm lại.
  useEffect(() => datBam(false), [noi]);
  if (pha.k !== 'cho_boc') return null;
  const cuaToi = pha.nguoi === van.toi;
  const song = van.nguoi.find((n) => n.id === van.toi)?.song;
  const daBo = pha.daBo.includes(van.toi);
  const conCho = van.nguoi.filter((n) => n.song && n.id !== pha.nguoi && !pha.daBo.includes(n.id) && !vang(n.id)).length;
  return (
    <div className="cho-boc">
      <p className="ai-ho">{ten(pha.nguoi)} hô{pha.mucTieu && <> nhắm vào <b>{pha.mucTieu === van.toi ? 'bạn' : ten(pha.mucTieu)}</b></>}</p>
      <h2 className="ten-chieu" style={{ '--mau': LA[pha.chieu].mau } as CSSProperties}>{tenChieu(pha.chieu)}!</h2>
      <p className="luat-chieu">{LA[pha.chieu].luat}</p>
      {mo && han !== null && <DongHo key={han} han={han} tong={CHO_BOC_MS} kieu="nhang" />}
      {!cuaToi && song && (
        <div className="nut-boc">
          <button className="nut boc" disabled={!mo || bam || daBo} onClick={() => { if (!gui({ t: 'hd', hd: { k: 'boc' } })) return; datBam(true); rung([20, 30, 60]); }}>Bóc phốt!</button>
          <button className="nut" data-uu-tien disabled={!mo || bam || daBo} onClick={() => datBam(gui({ t: 'hd', hd: { k: 'bo_qua' } }))}>{daBo ? 'Đã tin' : 'Ta tin'}</button>
        </div>
      )}
      {mo && (cuaToi || daBo || !song) && conCho > 0 && <p className="nin-tho">{cuaToi && 'Giữ mặt tỉnh bơ… '}Còn {conCho} người chưa lên tiếng</p>}
    </div>
  );
}

function LatBai({ sk, toi, ten }: { sk: Extract<SuKien, { k: 'boc' }>; toi: string; ten: (id: string) => string }) {
  const { phong } = useKho();
  // Lá thật thì người bóc phốt sai; lá xạo thì người hô bị bắt. Ai thua cũng phải luyện phạt.
  const thua = sk.that ? sk.nguoi : sk.bi;
  const toiThua = thua === toi;
  const mat = phong!.thanhVien.find((t) => t.id === thua);
  const lat = useSau(950);
  const ro = useSau(1650); // dấu đã đóng xuống rồi mới giải thích
  useEffect(() => tieng.bocPhot(), []);
  useEffect(() => {
    if (!lat) return;
    if (sk.that && !toiThua) tieng.latThat();
    else tieng.latDom();
    rung(toiThua ? [40, 50, 40, 50, 160] : 30);
  }, [lat, sk.that, toiThua]);
  return (
    <div className={`lat-bai man${ro && toiThua ? ' toi-thua' : ''}`}>
      {ro ? (
        <div className="da-ho phan-quyet"><p>{sk.that ? `${LA[sk.la].ten} thật, không hề xạo` : `Úp ${LA[sk.la].ten} mà dám hô ${tenChieu(sk.chieu)}`}</p><p className="ten-chieu">{ten(thua)} {sk.that ? 'bóc sai!' : 'bị bóc trúng!'}</p></div>
      ) : <div className="da-ho"><p><b>{ten(sk.nguoi)}</b> bóc phốt. <b>{ten(sk.bi)}</b> đã hô</p><p className={`ten-chieu${lat && !sk.that ? ' gach' : ''}`} style={{ '--mau': LA[sk.chieu].mau } as CSSProperties}>{tenChieu(sk.chieu)}!</p></div>}
      <div className="khung-la"><LaLat loai={sk.la} ngua={lat} />{lat && <span className={`dau ${sk.that ? 'that' : 'xao'}`}>{sk.that ? 'Thật!' : 'Xạo!'}</span>}</div>
      <div className="cho-phat" role="status">
        {ro && <div className="hinh-phat the-giay"><span className="trang-bay" aria-hidden><MatSau /></span>{mat && <DaiDien ai={mat} />}<p><b>Phạt:</b> {toiThua ? 'bạn' : ten(thua)} phải luyện 1 trang</p></div>}
      </div>
    </div>
  );
}

function RutTrang({ sk, toi, ten, bocSai }: { sk: Extract<SuKien, { k: 'rut' | 'trung_no' }>; toi: string; ten: (id: string) => string; bocSai: boolean }) {
  const lat = useSau(HOI_HOP_MS);
  const no = sk.k === 'trung_no';
  const veTay = useSau(HOI_HOP_MS + 850) && sk.phat && !no && sk.nguoi === toi;
  const hieu = useSau(HOI_HOP_MS + LANG_MS) && no;
  const tho = useSau(HOI_HOP_MS + LANG_MS + 600) && no;
  const loai: LoaiLa | null = no ? 'no' : (sk.la?.loai ?? null);
  useEffect(() => tieng.luyen(), []);
  useEffect(() => {
    if (lat && !no) tieng.anToan();
    if (hieu) rung([60, 40, 120]);
    if (tho && sk.k === 'trung_no' && sk.coDan) tieng.xiHoi();
  }, [lat, no, hieu, tho, sk]);
  return (
    <div className={`rut-trang man${hieu ? ' trung' : ''}`}>
      {sk.phat && <span className="dau-phat">Phạt</span>}
      <p><b>{ten(sk.nguoi)}</b> {sk.phat ? `phải luyện 1 trang vì ${bocSai ? 'bóc sai' : 'nói xạo'}` : 'luyện một trang…'}</p>
      {/* Người khác rút thì nhìn trang giấy trên bàn 3D, chỉ đưa lá ra giữa màn khi là bài của mình hoặc trúng trang nổ. */}
      {(sk.nguoi === toi || (lat && no)) && <div className={`khung-la ${sk.nguoi === toi ? 'nang' : 'bat-ra'}${veTay ? ' roi-tay' : ''}`}><LaLat loai={loai} ngua={lat} /></div>}
      <p className="ket">{no ? (sk.coDan ? tho && `${ten(sk.nguoi)} nuốt vội Hộ Tâm Đan. Phù!` : hieu && 'Không có Hộ Tâm Đan…') : lat && (sk.nguoi === toi ? 'An toàn. Lá này về tay bạn' : sk.phat ? 'An toàn, nhưng phải ôm thêm 1 lá' : 'An toàn')}</p>
    </div>
  );
}

function LayBai({ sk, toi, ten }: { sk: Extract<SuKien, { k: 'lay' }>; toi: string; ten: (id: string) => string }) {
  useEffect(() => tieng.gio(), []);
  return (
    <div className="lay-bai man">
      <p><b>{ten(sk.nguoi)}</b> chộp 1 lá của <b>{sk.tu === toi ? 'bạn' : ten(sk.tu)}</b></p>
      <div className={`khung-la ${sk.nguoi === toi ? 've-toi' : sk.tu === toi ? 'mat-di' : 'bay-ngang'}`}>{sk.la ? <MatTruoc loai={sk.la.loai} /> : <MatSau />}</div>
    </div>
  );
}

export function CanhChet({ sk, ten }: { sk: Extract<SuKien, { k: 'chet' }>; ten: (id: string) => string }) {
  const tt = KIEU_CHET_TT[sk.kieu];
  const { phong, toi } = useKho();
  const can = phong!.thanhVien.filter((t) => !t.may && t.ketNoi).length;
  const da = phong!.daBoQua.includes(toi);
  const nanNhan = phong!.thanhVien.find((t) => t.id === sk.nguoi);
  return (
    <div className={`canh-chet ${sk.kieu}`}>
      {nanNhan && <NguoiGiay ai={nanNhan} vai="chet" />}
      <h2>{tt.ten}</h2>
      <figure>{nanNhan && <DaiDien ai={nanNhan} lon />}<blockquote>“{tt.cau[sk.cau]}”</blockquote><figcaption>{ten(sk.nguoi)}{sk.kieu !== 'hoi_dong' && sk.hungThu[0] && `, bại dưới tay ${sk.hungThu[0] === toi ? 'bạn' : ten(sk.hungThu[0])}`}</figcaption></figure>
      <button className="nut bo-qua" disabled={da} onClick={() => { gui({ t: 'bo_qua_canh' }); if (can > 1) catCanh(); }}>{da ? 'Đợi người khác' : 'Bỏ qua'}</button>
    </div>
  );
}

function Liec({ la, dong }: { la: La[]; dong: () => void }) {
  return (
    <div className="liec the-giay" role="dialog" aria-label="Ba trang trên cùng">
      <p>Các trang trên cùng. Trang 1 sẽ bị luyện trước</p>
      <ol>{la.map((l, i) => <li key={l.id}><b>{i + 1}</b><MatTruoc loai={l.loai} /></li>)}</ol>
      <button className="nut" data-uu-tien data-lui onClick={dong}>Nhớ rồi</button>
    </div>
  );
}

function NhetLai({ soTrang }: { soTrang: number }) {
  const { hanDen, noi } = useKho();
  const [v, dat] = useState(0);
  const [da, datDa] = useState(false);
  useEffect(() => datDa(false), [noi]);
  const xong = (viTri: number) => (tieng.nhac(), datDa(gui({ t: 'hd', hd: { k: 'nhet', viTri } })));
  const mo = v === 0 ? 'Trên cùng, người kế lãnh ngay' : v === soTrang ? 'Dưới đáy' : `Sau ${v} trang nữa`;
  return (
    <div className="nhet-lai the-giay" role="dialog" aria-label="Giấu trang sai">
      <h2>Giấu trang sai vào đâu?</h2>
      <p>Chỉ mình bạn biết chỗ này.</p>
      <div className="chong-trang" style={{ '--v': v / Math.max(1, soTrang) } as CSSProperties} aria-hidden>{Array.from({ length: Math.min(24, soTrang + 1) }, (_, i) => <i key={i} />)}<em /></div>
      <input type="range" min={0} max={soTrang} value={v} onChange={(e) => (dat(Number(e.target.value)), tieng.cham())} aria-label="Vị trí" aria-valuetext={mo} />
      <output>{mo}</output>
      <div className="hang">
        <button className="nut" disabled={da} onClick={() => xong(Math.floor(Math.random() * (soTrang + 1)))}>Nhắm mắt nhét bừa</button>
        <button className="nut chinh" disabled={da} onClick={() => xong(v)}>Giấu vào đây</button>
      </div>
      {hanDen !== null && <DongHo key={hanDen} han={hanDen} tong={NHET_MS} kieu="vach" />}
    </div>
  );
}
