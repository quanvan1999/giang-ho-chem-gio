/** Người máy tập dượt, để thử bàn khi thiếu người. Chỉ dùng thông tin một người chơi thật cũng thấy. */
import { CHIEU, type Chieu, type HanhDong, type LoaiLa, type VanNhin } from './kieu.ts';
import { SO_LA, type NgauNhien } from './van.ts';

/** `biet`: các trang trên cùng mà bot vừa liếc được, trang đầu là trên cùng. */
export function botNghi(v: VanNhin, biet: LoaiLa[], daRa: number, rng: NgauNhien): HanhDong | null {
  const chon = <T,>(ds: readonly T[]): T => ds[Math.floor(rng() * ds.length)]!;
  const dem = (c: LoaiLa) => v.tay.filter((l) => l.loai === c).length;

  if (v.pha.k === 'nhet' && v.pha.nguoi === v.toi) {
    return { k: 'nhet', viTri: Math.min(v.soTrang, rng() < 0.6 ? Math.floor(rng() * 3) : Math.floor(rng() * (v.soTrang + 1))) };
  }
  if (v.pha.k === 'cho_boc' && v.pha.nguoi !== v.toi && !v.pha.daBo.includes(v.toi)) {
    // Càng cầm nhiều lá chiêu đó trên tay, càng khó tin người kia có thật.
    const nghi = 0.1 + 0.55 * (dem(v.pha.chieu) / SO_LA[v.pha.chieu]);
    return rng() < nghi ? { k: 'boc' } : { k: 'bo_qua' };
  }
  if (v.pha.k !== 'ra_chieu' || v.luot !== v.toi) return null;

  const song = v.nguoi.filter((n) => n.song);
  const nguyHiem = biet.length > 0 ? (biet[0] === 'no' ? 1 : 0) : (song.length - 1) / Math.max(1, v.soTrang);
  const la = v.tay.filter((l) => l.loai !== 'dan');
  const muonRa = nguyHiem === 1 ? 0.95 : 0.3 + nguyHiem;
  if (la.length === 0 || daRa >= 2 || nguyHiem === 0 || rng() > muonRa) return { k: 'luyen' };

  const ne: Chieu[] = ['chuon', 'moi', 'lat'];
  const co = CHIEU.filter((c) => dem(c) > 0 && (nguyHiem < 1 || ne.includes(c)));
  const that = co.length > 0 && rng() < 0.65;
  const chieu = that ? chon(co) : chon(nguyHiem > 0.3 ? ne : CHIEU);
  const dom = la.filter((l) => l.loai === 'dom');
  const dung = la.find((l) => l.loai === chieu) ?? (dom.length > 0 ? chon(dom) : chon(la));
  if (chieu !== 'tay') return { k: 'ra_chieu', la: dung.id, chieu };
  const moi = song.filter((n) => n.id !== v.toi && n.soLa > 0);
  return moi.length > 0 ? { k: 'ra_chieu', la: dung.id, chieu, mucTieu: chon(moi).id } : { k: 'luyen' };
}
