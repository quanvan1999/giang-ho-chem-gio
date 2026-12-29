import { useEffect, useState } from 'react';
import type { BanMo } from '../../luat/giao-thuc.ts';
import { taiDsBan } from '../kho.ts';
import { TRO_TT } from '../noi-dung.ts';
import { DaiDien } from './chung.tsx';

const XEM_LAI_MS = 4000;

/** Bàn đang có người, tự cập nhật khi trang đang được nhìn. `null` là chưa hỏi xong, `undefined` là hỏi không được. */
function useDsBan(): BanMo[] | null | undefined {
  const [ds, dat] = useState<BanMo[] | null | undefined>(null);
  useEffect(() => {
    const ngat = new AbortController();
    let hen: number | undefined;
    let dangHoi = false;
    const xem = async () => {
      window.clearTimeout(hen);
      if (document.hidden || dangHoi) return;
      dangHoi = true;
      const moi = await taiDsBan(ngat.signal).catch(() => undefined);
      dangHoi = false;
      if (ngat.signal.aborted) return;
      dat((cu) => moi ?? cu ?? undefined); // một lần hỏi hụt thì giữ danh sách cũ
      hen = window.setTimeout(xem, XEM_LAI_MS);
    };
    void xem();
    document.addEventListener('visibilitychange', xem);
    return () => {
      ngat.abort();
      window.clearTimeout(hen);
      document.removeEventListener('visibilitychange', xem);
    };
  }, []);
  return ds;
}

export function BanDangMo({ khoa, vao }: { khoa: boolean; vao: (ma: string) => void }) {
  const ds = useDsBan();
  return (
    <section className="the-giay ban-mo" aria-label="Bàn đang mở">
      {ds?.length ? (
        <>
          <h2>Bàn đang mở</h2>
          <ul>
            {ds.map((b) => (
              <li key={b.ma}>
                <p><b>{b.chu}</b><small>{b.nguoi.length}/5 {b.nguoi.some((n) => n.may) ? `· ${b.nguoi.filter((n) => n.may).length} máy` : 'người'} · {TRO_TT[b.cheDo].gon}</small></p>
                <span className="mat-ban" aria-hidden>{b.nguoi.map((n, i) => <DaiDien key={i} ai={n} />)}</span>
                {b.tinhTrang === 'moi'
                  ? <button className="nut" disabled={khoa} onClick={() => vao(b.ma)} aria-label={`Vào bàn của ${b.chu}`}>Vào</button>
                  : <em>{b.tinhTrang === 'du' ? 'Đủ người' : 'Đang chơi'}</em>}
              </li>
            ))}
          </ul>
        </>
      ) : (
        <p className="trong">{ds === null ? 'Đang ngó quanh…' : ds ? 'Giang hồ đang vắng. Mở một bàn đi.' : 'Chưa xem được danh sách bàn.'}</p>
      )}
    </section>
  );
}
