/** Toàn bộ lời văn của game. Tạo mới cho dự án này. */
import { CHO_BOC_MS } from '../luat/nhip.ts';
import type { Chieu, KieuChet, LoaiLa, Gioi, Phai, ThongKe } from '../luat/kieu.ts';

export const LA: Record<LoaiLa, { ten: string; ngan: string; luat: string; gon: string; mau: string }> = {
  no: { ten: 'Tẩu Hỏa Nhập\u00a0Ma', ngan: 'Nổ', luat: 'Không có Hộ Tâm Đan thì nổ, rời bàn.', gon: '', mau: '#1d1a26' },
  dan: { ten: 'Hộ Tâm Đan', ngan: 'Đan', luat: 'Tự dùng khi trúng trang sai. Thoát một lần nổ.', gon: 'thoát nổ', mau: '#3f7f5c' },
  chuon: { ten: 'Chuồn Chuồn Đạp\u00a0Nước', ngan: 'Chuồn', luat: 'Kết thúc lượt ngay, không phải luyện.', gon: 'khỏi luyện', mau: '#2f5d8a' },
  moi: { ten: 'Mời Huynh Luyện\u00a0Trước', ngan: 'Mời', luat: 'Không phải luyện. Người kế đi 2 lượt.', gon: 'đẩy người kế 2 lượt', mau: '#c8352b' },
  liec: { ten: 'Liếc Trộm Thiên\u00a0Cơ', ngan: 'Liếc', luat: 'Xem 3 trang trên cùng.', gon: 'xem 3 trang', mau: '#2f5d8a' },
  lat: { ten: 'Cuồng Phong Lật\u00a0Sách', ngan: 'Lật', luat: 'Trộn bí kíp.', gon: 'trộn bí kíp', mau: '#3f7f5c' },
  tay: { ten: 'Tay Nhanh Hơn Não', ngan: 'Chộp', luat: 'Lấy ngẫu nhiên 1 lá của một người.', gon: 'lấy 1 lá', mau: '#c8352b' },
  dom: { ten: 'Chiêu Dỏm', ngan: 'Dỏm', luat: 'Tự nó vô dụng. Úp xuống rồi hô đại chiêu khác.', gon: '', mau: '#e9a52b' },
};
export const tenChieu = (c: Chieu) => LA[c].ten;

export const PHAI_TT: Record<Phai, { ten: string; mau: string; mauDam: string; mo: string; dang: Record<Gioi, [string, string, string]>; khauNgu: string[] }> = {
  'rua-nui': {
    ten: 'Phái Rùa Núi', mau: '#3f7f5c', mauDam: '#2a5a40', mo: 'Đi sau cùng, về cũng sau cùng.',
    dang: { nam: ['Múa gậy khai chưởng', 'Đứng tấn ngủ gật', 'Chống gậy ngắm mây'], nu: ['Múa gậy trúc hái sao', 'Ngồi thiền trên mai', 'Che miệng ngáp duyên'] },
    khauNgu: ['Chậm mà chắc, chắc là chậm.', 'Ta không trễ, là các huynh vội.', 'Đợi ta nghĩ đã. Mai trả lời.'],
  },
  'dong-nat': {
    ten: 'Bang Đồng Nát', mau: '#c46a2d', mauDam: '#8f4718', mo: 'Đồ của huynh, trước sau cũng là của ta.',
    dang: { nam: ['Gõ nồi khai trận', 'Gánh cả giang hồ', 'Soi hàng dưới nắng'], nu: ['Gõ muỗng gọi khách', 'Vác đòn cân hất tóc', 'Soi gương đáy chảo'] },
    khauNgu: ['Thiên hạ bỏ gì, ta nhặt nấy.', 'Kiếm gãy cũng cân ký.', 'Nồi này đỡ được mười đao.'],
  },
  'lang-vuon': {
    ten: 'Hội Lang Vườn', mau: '#4f9a94', mauDam: '#2c6b66', mo: 'Chưa chữa chết ai mà người đó biết.',
    dang: { nam: ['Giơ kim chỉ trời', 'Bắt mạch gió', 'Uống nhầm thuốc'], nu: ['Kẹp kim cười hiền', 'Tung thuốc như hoa', 'Nếm thuốc nháy mắt'] },
    khauNgu: ['Bệnh nào cũng chữa, khỏi hay không là tùy duyên.', 'Uống đi, đắng là tốt.', 'Mạch này… còn đập là được.'],
  },
  'tra-da': {
    ten: 'Lầu Trà Đá', mau: '#2f5d8a', mauDam: '#1d3f61', mo: 'Biết hết mọi chuyện, kể sai một nửa.',
    dang: { nam: ['Rót trà từ trên cao', 'Quạt che nửa mặt', 'Ngồi xổm nghe ngóng'], nu: ['Rót trà không nhìn', 'Khép quạt lộ nốt ruồi', 'Tựa vai kể chuyện'] },
    khauNgu: ['Chuyện này ta chỉ kể cho mình huynh.', 'Nghe đâu là thế, tin hay không tùy.', 'Trà nóng, tin còn nóng hơn.'],
  },
  'giao-nham': {
    ten: 'Tiêu Cục Giao Nhầm', mau: '#c8352b', mauDam: '#8e1f18', mo: 'Giao đúng hẹn, sai địa chỉ.',
    dang: { nam: ['Ký nhận tại đây', 'Chạy mà không tới', 'Ôm hàng bỏ trốn'], nu: ['Nghiêng nón giao hàng', 'Tung hàng xoay người', 'Thổi hôn gửi hóa đơn'] },
    khauNgu: ['Hàng đã giao, còn giao cho ai thì không rõ.', 'Ta gọi rồi, huynh không bắt máy.', 'Hàng dễ vỡ, người giao cũng vậy.'],
  },
};

export const KIEU_CHET_TT: Record<KieuChet, { ten: string; cau: [string, string, string] }> = {
  tau_hoa: {
    ten: 'Tẩu hỏa nhập\u00a0ma',
    cau: ['Khoan… trang này in ngược.', 'Ta cảm nhận được rồi! À không, đau bụng.', 'Sư phụ dặn đừng luyện trang này… mà ta tưởng người đùa.'],
  },
  hoa_khi: {
    ten: 'Hỏa khí Tây\u00a0Dương',
    cau: ['Võ công của ta không gì xuyên thủng… cái gì trên tay huynh vậy?', 'Mười năm khổ luyện, thua một cú bóp cò.', 'Ám khí gì mà ồn thế…'],
  },
  dau_kiem: {
    ten: 'Đấu kiếm thần\u00a0sầu',
    cau: ['Kiếm của huynh nhanh lắm… mà ta quên mang kiếm.', 'Ta thua không phải vì yếu, mà vì… thôi, vì yếu.', 'Trả lại huynh hai chữ: xin lỗi.'],
  },
  hoi_dong: {
    ten: 'Quần hùng hội\u00a0đồng',
    cau: ['Giang hồ hiểm ác, mà các huynh còn ác hơn!', 'Từng người một thôi! Có xếp hàng không?', 'Khoan, ai vừa cù ta đấy?'],
  },
};

export type HinhLuat = { la: LoaiLa | 'lung'; ho?: string; dau?: 'that' | 'xao'; ten: string; chu: string };
/** Một ví dụ đi xuyên suốt: hô Liếc Trộm Thiên Cơ. `giay`: bước đứng lại bao lâu, bước cuối đứng tới hết giờ. */
export const LUAT_BUOC: readonly { giay: number; tua: string; loi: string; hinh: readonly [HinhLuat, HinhLuat] }[] = [
  {
    giay: 9, tua: 'Rút trúng trang sai là nổ',
    loi: 'Cả bàn luyện chung một cuốn bí kíp. Cuối lượt mình, ai cũng phải rút một trang. Người cuối cùng còn ngồi thì thắng.',
    hinh: [
      { la: 'no', ten: 'Tẩu Hỏa Nhập\u00a0Ma', chu: 'Đây là trang sai. Rút trúng là nổ, rời bàn.' },
      { la: 'dan', ten: 'Hộ Tâm Đan', chu: 'Ai cũng có sẵn một viên. Tự đỡ cho bạn một lần nổ.' },
    ],
  },
  {
    giay: 10, tua: 'Trên tay có chiêu thật và Chiêu\u00a0Dỏm',
    loi: 'Trước khi rút trang, bạn được ra chiêu để né nổ. Nhưng không phải lá nào cũng xài được:',
    hinh: [
      { la: 'liec', ten: 'Chiêu thật', chu: 'Mỗi lá một công dụng. Lá này cho xem trước 3 trang.' },
      { la: 'dom', ten: 'Chiêu Dỏm', chu: 'Lá hình kiếm gãy. Tự nó vô dụng, chỉ để giả làm chiêu khác.' },
    ],
  },
  {
    giay: 11, tua: 'Chém gió: úp một lá, hô một chiêu',
    loi: 'Ra chiêu là úp lá xuống rồi hô tên chiêu. Không ai thấy mặt lá nên hô xạo cũng được. Không bị bóc thì chiêu vẫn có tác dụng như thật.',
    hinh: [
      { la: 'lung', ho: 'Liếc Trộm Thiên Cơ!', ten: 'Cả bàn thấy', chu: 'Một lá úp và tên chiêu bạn hô.' },
      { la: 'dom', ten: 'Chỉ mình bạn biết', chu: 'Lá đó là Chiêu Dỏm. Bạn đang hô xạo!' },
    ],
  },
  {
    giay: 14, tua: 'Bóc phốt: lật lá xem có xạo không',
    loi: `Người khác hô, bạn có ${CHO_BOC_MS / 1000} giây: nghi xạo thì bấm “Bóc phốt!”, tin thì bấm “Ta tin”. Ai sai phải luyện phạt, tức là rút ngay một trang, có thể nổ.`,
    hinh: [
      { la: 'dom', dau: 'xao', ten: 'Hô Liếc Trộm, lật ra kiếm gãy', chu: 'Người hô bị phạt. Chiêu hỏng.' },
      { la: 'liec', dau: 'that', ten: 'Hô Liếc Trộm, lật ra đúng lá đó', chu: 'Người bóc bị phạt. Chiêu vẫn chạy.' },
    ],
  },
];

/** Cả ván từ lúc chia bài tới lúc xong, đứng đầu cẩm nang. Số lá và số trang sai theo `taoVan`. */
export const MOT_VAN: readonly { tua: string; loi: string }[] = [
  { tua: 'Chia bài', loi: 'Mỗi người 4 lá ngẫu nhiên và 1 Hộ Tâm Đan. Phần còn lại úp giữa bàn làm bí kíp, có lẫn trang sai: 3 người thì 2 trang, 4 người thì 3 trang, 5 người thì 4 trang.' },
  { tua: 'Lần lượt từng người đi', loi: 'Tới lượt thì ra chiêu nếu muốn, rồi rút một trang bí kíp. Trang lành thì cầm lên tay để dùng sau.' },
  { tua: 'Có người hô chiêu, cả bàn nghi', loi: `Mọi người có ${CHO_BOC_MS / 1000} giây để bóc phốt hoặc tin. Ai sai phải rút phạt một trang.` },
  { tua: 'Có người rút trúng trang sai', loi: 'Còn Hộ Tâm Đan thì thoát, trang sai được giấu lại vào bí kíp. Hết đan thì nổ, rời bàn, ngồi xem tới hết ván.' },
  { tua: 'Còn một người thì xong ván', loi: 'Bí kíp càng mỏng càng dễ trúng trang sai, nên về cuối ai cũng phải chém gió. Người còn ngồi là thắng.' },
];

/** Phong danh cuối ván: mỗi người một danh hiệu, ưu tiên thành tích nổi bật nhất. */
export function phongDanh(tk: Record<string, ThongKe>, thang: string): Record<string, { ten: string; vi: string }> {
  const kq: Record<string, { ten: string; vi: string }> = { [thang]: { ten: 'Võ lâm minh chủ', vi: 'Ngồi được đến cuối' } };
  const loai: [keyof ThongKe, string, (n: number) => string][] = [
    ['biBoc', 'Đệ nhất lộ tẩy', (n) => `Bị bóc trúng ${n} lần`],
    ['thoatTot', 'Chém gió không chớp mắt', (n) => `Nói dối trót lọt ${n} lần`],
    ['bocTrung', 'Mắt thần soi phốt', (n) => `Bóc trúng ${n} lần`],
    ['bocTrat', 'Oan nhất võ lâm', (n) => `Nghi oan ${n} lần`],
    ['dan', 'Nghiện kẹo gừng', (n) => `Nuốt ${n} viên Hộ Tâm Đan`],
  ];
  for (const [k, ten, vi] of loai) {
    const ai = Object.keys(tk).filter((id) => !kq[id] && tk[id]![k] > 0).sort((a, b) => tk[b]![k] - tk[a]![k])[0];
    if (ai) kq[ai] = { ten, vi: vi(tk[ai]![k]) };
  }
  for (const id of Object.keys(tk)) kq[id] ??= { ten: 'Khách qua đường', vi: 'Đến uống trà rồi về' };
  return kq;
}

/** Câu bấm là nói, vì giữa ván không ai kịp gõ. */
export const CAU_NHANH = {
  choi: ['Hàng thật đó', 'Xạo!', 'Bóc đi, ta thách', 'Tha cho ta lần này', 'Nhìn mặt là biết', 'Lẹ lên, nguội trà'],
  nghi: ['Khai trận đi', 'Đợi ta tí', 'Rủ thêm người đi', 'Ta tới để thua', 'Làm ván nữa', 'Lẹ lên, nguội trà'],
};
