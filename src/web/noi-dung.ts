/** Toàn bộ lời văn của game. Tạo mới cho dự án này. */
import type { CheDo } from '../luat/giao-thuc.ts';
import { SO_XUC } from '../luat/lac-chen.ts';
import { GIA, HIEP_TOI_DA, KHI_TOI_DA, SINH_DAU } from '../luat/loi-dai.ts';
import { DIEM, SO_VONG, type Huong } from '../luat/luan-luu.ts';
import { CHO_BOC_MS, CHON_MS, DAI_CHON_MS } from '../luat/nhip.ts';
import { DIEM_GIAN, SO_HIEP, SO_LAN_TA } from '../luat/noi-gian.ts';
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

export const HUONG_TT: Record<Huong, { ten: string; gon: string; ho: string }> = {
  trai: { ten: 'Góc trái', gon: 'trái', ho: 'Ta sút góc trái!' },
  giua: { ten: 'Chính giữa', gon: 'giữa', ho: 'Ta sút chính giữa!' },
  phai: { ten: 'Góc phải', gon: 'phải', ho: 'Ta sút góc phải!' },
};
export const TEN_MAT = ['', 'nhất', 'nhị', 'tam', 'tứ', 'ngũ', 'lục'] as const;

/** Tên trò cho nút chọn trò, trang chủ, cẩm nang. `luat` của đánh bài nằm riêng ở LUAT_BUOC và MOT_VAN. */
export const TRO_TT: Record<CheDo, { ten: string; gon: string; mo: string; bao: string; lai: string; luat: readonly { tua: string; loi: string }[] }> = {
  bai: { ten: 'Bí Kíp Dỏm', gon: 'đánh bài', mo: 'Úp một lá, hô một chiêu. Rút trúng trang sai là nổ.', bao: '10–15 phút', lai: 'Ván nữa', luat: [] },
  chen: {
    ten: 'Lắc Chén Nói Dóc', gon: 'lắc chén', mo: 'Xúc xắc giấu dưới chén. Hô cao dần tới khi có người bóc phốt.', bao: '5–10 phút', lai: 'Lắc lại',
    luat: [
      { tua: `Mỗi người ${SO_XUC} viên úp dưới chén`, loi: 'Chỉ mình bạn thấy xúc xắc của mình.' },
      { tua: 'Lần lượt hô cho cả bàn', loi: 'Ví dụ “cả bàn có ít nhất 4 con ngũ”. Người sau phải hô nhiều con hơn, hoặc cùng số con mà mặt lớn hơn.' },
      { tua: 'Nghi xạo thì bóc phốt', loi: 'Cả bàn lật chén đếm. Có đủ số đã hô thì người bóc mất 1 viên, thiếu thì người hô mất 1 viên.' },
      { tua: 'Hết xúc xắc là rời bàn', loi: 'Người cuối cùng còn xúc xắc thì thắng.' },
    ],
  },
  gian: {
    ten: 'Nội Gián Trà Quán', gon: 'nội gián', mo: 'Ai cũng có một từ bí mật, có một người bị phát từ khác.', bao: '7–10 phút', lai: 'Chơi lại',
    luat: [
      { tua: 'Mỗi người nhận một từ bí mật', loi: 'Cả bàn chung một từ, riêng nội gián nhận từ hơi khác. Không ai được báo mình là nội gián, kể cả nội gián.' },
      { tua: `Lần lượt tả từ của mình, mỗi người ${SO_LAN_TA} câu`, loi: 'Tả mập mờ thôi: rõ quá thì nội gián biết đường nói theo, lạ quá thì bạn bị nghi.' },
      { tua: 'Bầu kín xem ai là nội gián', loi: `Bầu trúng được +${DIEM_GIAN.bauTrung}. Nội gián không bị đuổi thì được +${DIEM_GIAN.thoat}.` },
      { tua: 'Bị đuổi vẫn còn một cơ hội', loi: `Nội gián đoán đúng từ của cả bàn thì gỡ được +${DIEM_GIAN.doanTrung}. Chơi ${SO_HIEP} hiệp, nhiều điểm nhất thì thắng.` },
    ],
  },
  dai: {
    ten: 'Lôi Đài Tỷ Võ', gon: 'lôi đài', mo: 'Chọn chiêu kín, ra đòn cùng lúc. Đọc trúng ý nhau thì sống.', bao: '3–5 phút', lai: 'Đấu lại',
    luat: [
      { tua: `Mỗi người ${SINH_DAU} máu và 1 khí`, loi: `Mỗi hiệp có ${DAI_CHON_MS / 1000} giây để chọn kín một chiêu, rồi tất cả ra đòn cùng lúc.` },
      { tua: 'Vận công hoặc đỡ', loi: `Vận công được +1 khí, giữ nhiều nhất ${KHI_TOI_DA}, nhưng hở sườn. Đỡ thì chặn mọi cú đánh, mỗi cú chặn được +1 khí. Không đỡ được hai hiệp liền.` },
      { tua: 'Đánh hoặc tung tuyệt chiêu', loi: `Đánh tốn ${GIA.danh} khí, đối thủ mất 1 máu. Tuyệt chiêu tốn ${GIA.tuyet} khí, mất 2 máu, có đỡ vẫn mất 1. Hai người đánh trúng nhau thì huề.` },
      { tua: 'Người cuối cùng còn đứng thì thắng', loi: `Hết ${HIEP_TOI_DA} hiệp thì ai còn nhiều máu nhất thắng.` },
    ],
  },
  bong: {
    ten: 'Luân Lưu Chém Gió', gon: 'đá bóng', mo: 'Hô một hướng, sút một nẻo. Thủ môn tin hay không tùy.', bao: '5–8 phút', lai: 'Đá lại',
    luat: [
      { tua: 'Người sút hô một hướng', loi: 'Trái, giữa hay phải. Hô thật hay xạo đều được.' },
      { tua: `Cả sân chọn kín trong ${CHON_MS / 1000} giây`, loi: 'Người sút chọn hướng sút thật, người bắt chọn hướng bay, khán giả đoán lời hô thật hay xạo.' },
      { tua: 'Cùng lộ ra một lúc', loi: `Bay trúng hướng là bắt được, +${DIEM.bat}. Ghi bàn +${DIEM.vao}, ghi bàn đúng hướng đã hô +${DIEM.vaoThat}. Khán giả đoán trúng +${DIEM.doan}.` },
      { tua: `Mỗi người sút ${SO_VONG} quả`, loi: 'Ai cũng bắt chừng ấy quả. Nhiều điểm nhất thì thắng.' },
    ],
  },
};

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
  bai: ['Hàng thật đó', 'Xạo!', 'Bóc đi, ta thách', 'Tha cho ta lần này', 'Nhìn mặt là biết', 'Lẹ lên, nguội trà'],
  bong: ['Ta nói thật đó', 'Xạo!', 'Bên trái, tin ta đi', 'Thủ môn ngủ gật kìa', 'May thôi', 'Sút lẹ, nguội trà'],
  chen: ['Có thật mà', 'Xạo!', 'Bóc đi, ta thách', 'Chén ta toàn lục', 'Đếm lại coi', 'Lẹ lên, nguội trà'],
  gian: ['Ta không phải nội gián', 'Tả gì lạ vậy?', 'Nghi huynh lắm', 'Bầu người kia đi', 'Khó tả thật', 'Lẹ lên, nguội trà'],
  dai: ['Ta đánh huynh đó', 'Ta chỉ vận công thôi', 'Liên minh không?', 'Đánh người kia đi', 'Đau đó nha', 'Chờ đó!'],
  nghi: ['Khai trận đi', 'Đợi ta tí', 'Rủ thêm người đi', 'Ta tới để thua', 'Làm ván nữa', 'Lẹ lên, nguội trà'],
};
