/** Bộ nhớ của trình duyệt. Trình duyệt trong ứng dụng chat hay chế độ ẩn danh có thể cấm hẳn, khi đó chỉ nhớ đến lúc đóng trang. */
function mo(ten: 'localStorage' | 'sessionStorage'): Pick<Storage, 'getItem' | 'setItem' | 'removeItem'> {
  try {
    const kho = window[ten];
    kho.setItem('ghcg-thu', '1');
    kho.removeItem('ghcg-thu');
    return kho;
  } catch {
    const tam = new Map<string, string>();
    return { getItem: (k) => tam.get(k) ?? null, setItem: (k, v) => void tam.set(k, v), removeItem: (k) => void tam.delete(k) };
  }
}
export const luuDai = mo('localStorage');
/** Mỗi tab một bản riêng. */
export const luuTab = mo('sessionStorage');
