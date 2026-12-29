/** Bàn phím trên màn, chỉ mở khi người chơi bấm vào ô chữ bằng tay cầm. */
import { useState, useSyncExternalStore } from 'react';
import { datChu, datOGo, ngheOGo, oDangGo } from '../dieu-khien.ts';

const HANG = ['1234567890', 'qwertyuiop', 'asdfghjkl', 'zxcvbnm'];

export function BanPhimAo() {
  const o = useSyncExternalStore(ngheOGo, oDangGo);
  const [, ve] = useState(0);
  if (!o) return null;
  const dat = (chu: string) => (datChu(o, o.maxLength > 0 ? chu.slice(0, o.maxLength) : chu), ve((n) => n + 1));
  return (
    <div className="ban-phim-ao the-giay" role="dialog" aria-label="Bàn phím">
      <p><small>{o.getAttribute('aria-label') ?? o.closest('label')?.firstChild?.textContent}</small><b>{o.value || o.placeholder}</b></p>
      {HANG.map((h, i) => <div key={h}>{[...h].map((c) => <button key={c} {...(i === 1 && c === 'q' && { 'data-uu-tien': true })} onClick={() => dat(o.value + (o.value === '' ? c.toUpperCase() : c))}>{c.toUpperCase()}</button>)}</div>)}
      <div><button onClick={() => dat([...o.value].slice(0, -1).join(''))}>Xóa</button><button className="cach" onClick={() => dat(`${o.value} `)}>Cách</button><button className="xong" data-lui onClick={() => datOGo(null)}>Xong</button></div>
    </div>
  );
}
