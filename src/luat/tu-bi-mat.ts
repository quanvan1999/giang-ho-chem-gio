/** Các cặp từ của chế độ Nội Gián. Soạn riêng cho game này. */
export interface TuBiMat {
  tu: string;
  /** Lời tả chỉ hợp với từ này. */
  rieng: [string, string, string];
}
export interface CapTu {
  /** Cùng nhóm thì dùng làm đáp án nhiễu cho nhau. */
  nhom: 'mon' | 'vat' | 'noi' | 'nguoi' | 'viec';
  hai: [TuBiMat, TuBiMat];
  /** Lời tả nói cho từ nào cũng đúng. */
  chung: [string, string, string, string];
}
const cap = (nhom: CapTu['nhom'], a: string, ra: TuBiMat['rieng'], b: string, rb: TuBiMat['rieng'], chung: CapTu['chung']): CapTu => ({ nhom, hai: [{ tu: a, rieng: ra }, { tu: b, rieng: rb }], chung });

export const CAP_TU: readonly CapTu[] = [
  cap('mon', 'Phở', ['Sáng nào cũng có người xếp hàng', 'Hay vắt miếng chanh vào', 'Tái hay chín đều ngon'], 'Bún bò', ['Sợi tròn chứ không dẹt', 'Có mùi sả', 'Cay mới đúng điệu'], ['Ăn lúc còn nóng', 'Có nước dùng', 'Bán đầy ngoài phố', 'Húp xì xụp']),
  cap('mon', 'Trà đá', ['Ngồi ghế nhựa mà uống', 'Rẻ nhất quán', 'Nghe chuyện thiên hạ cùng nó'], 'Cà phê', ['Đắng mà vẫn mê', 'Uống vào khỏi ngủ', 'Nhỏ từng giọt'], ['Có bỏ đá', 'Uống ở vỉa hè', 'Màu nâu nâu', 'Mời bạn một ly']),
  cap('mon', 'Bánh mì', ['Cầm một tay ăn cũng được', 'Giòn rụm bên ngoài', 'Có pa tê'], 'Xôi', ['Gói trong lá', 'Ăn no tới trưa', 'Dẻo dính tay'], ['Mua ăn sáng', 'Mặn ngọt đều có', 'Vừa đi vừa ăn', 'Bán trên xe đẩy']),
  cap('mon', 'Mắm tôm', ['Đánh lên cho sủi bọt', 'Đi với bún đậu', 'Màu tím'], 'Sầu riêng', ['Vỏ đầy gai', 'Mua theo múi', 'Không cho mang lên máy bay'], ['Có người ghét có người mê', 'Ăn xong cả phòng biết', 'Hẹn hò thì nên tránh', 'Mùi khó quên']),
  cap('mon', 'Lẩu', ['Cả bọn thò đũa vào một chỗ', 'Nhúng cái gì cũng được', 'Trời mưa là nhớ tới'], 'Đồ nướng', ['Ám khói vào áo', 'Phải lật cho đều', 'Cháy cạnh mới ngon'], ['Đi đông mới vui', 'Vừa ăn vừa nấu', 'Ngồi được cả buổi', 'Hay kèm bia']),
  cap('mon', 'Bánh chưng', ['Vuông vức', 'Canh nồi thâu đêm', 'Buộc lạt'], 'Bánh trung thu', ['Tròn hoặc vuông', 'Hộp đẹp hơn ruột', 'Tặng qua tặng lại'], ['Mỗi năm một mùa', 'Ăn nhiều là ngán', 'Hay đem biếu', 'Có nhân bên trong']),

  cap('vat', 'Kiếm', ['Hai lưỡi', 'Đeo sau lưng cho ngầu', 'Hay có tua ở chuôi'], 'Đao', ['Một lưỡi thôi', 'Bản to và nặng', 'Chém chứ ít đâm'], ['Đại hiệp hay cầm', 'Có vỏ', 'Cất cẩn thận kẻo đứt tay', 'Rút ra nghe cái xoẹt']),
  cap('vat', 'Nón lá', ['Đan từ lá', 'Có quai buộc dưới cằm', 'Lật ngửa ra đựng đồ được'], 'Mũ bảo hiểm', ['Quên là bị phạt', 'Đội vào xẹp tóc', 'Treo ở xe'], ['Ra đường thì đội', 'Che được nắng', 'Để trên đầu', 'Hay bỏ quên ở quán']),
  cap('vat', 'Dép tổ ong', ['Màu trắng ngả vàng', 'Có nhiều lỗ', 'Đi cả chục năm chưa hỏng'], 'Dép lào', ['Kẹp ngón chân', 'Đứt quai là khổ', 'Đi biển rất hợp'], ['Đi trong nhà cũng được', 'Rẻ mà bền', 'Đi ăn cưới thì không hợp', 'Mẹ dùng làm vũ khí']),
  cap('vat', 'Quạt giấy', ['Gấp lại được', 'Che nửa mặt cho bí ẩn', 'Vẽ tranh lên được'], 'Quạt máy', ['Có ba số', 'Tuốc năng quay qua quay lại', 'Mất điện là chịu'], ['Mùa hè mới quý', 'Có gió', 'Giành nhau vì nóng', 'Xua được muỗi']),
  cap('vat', 'Điện thoại', ['Bỏ vừa túi', 'Hết pin là hoảng', 'Mất nó như mất hồn'], 'Máy tính', ['Có bàn phím to', 'Dùng để làm việc, nói vậy thôi', 'Ngồi lâu đau lưng'], ['Có màn hình', 'Dán mắt cả ngày', 'Chơi game được', 'Lâu lâu bị treo']),
  cap('vat', 'Chăn', ['Trùm kín khi sợ ma', 'Giành nhau giữa đêm', 'Mùa đông không muốn rời'], 'Gối', ['Kê dưới đầu', 'Ném nhau rất vui', 'Có loại để ôm'], ['Nằm trên giường', 'Mềm', 'Phải giặt mà lười', 'Thiếu là khó ngủ']),

  cap('noi', 'Quán net', ['Gọi mì tôm tại chỗ', 'Tính tiền theo giờ', 'Mẹ hay tới tìm'], 'Quán karaoke', ['Có người hát dở mà không chịu dừng', 'Giành nhau cái mic', 'Có trống lắc'], ['Đi cả nhóm', 'Ngồi trong phòng tối', 'Ồn ào', 'Trốn học hay tới']),
  cap('noi', 'Chùa', ['Ăn chay ở đó', 'Có tiếng mõ', 'Mặc kín đáo mà vào'], 'Nghĩa trang', ['Buổi tối ít ai dám ghé', 'Toàn người im lặng', 'Tảo mộ mới đi'], ['Yên tĩnh lắm', 'Có thắp nhang', 'Không nên cười đùa', 'Hay ở chỗ thoáng']),
  cap('noi', 'Bệnh viện', ['Mùi thuốc sát trùng', 'Lấy số chờ khám', 'Ai cũng sợ kim'], 'Trường học', ['Có trống báo giờ', 'Ngày nào cũng mong tới giờ về', 'Kiểm tra bất ngờ'], ['Nhiều người mặc đồng phục', 'Có giường ở phòng y tế', 'Không thích vẫn phải vào', 'Có nội quy']),
  cap('noi', 'Bãi biển', ['Xây lâu đài cát', 'Nước mặn', 'Về nhà vẫn còn cát trong giày'], 'Hồ bơi', ['Mùi clo', 'Có vạch dưới đáy', 'Nước xanh nhờ gạch'], ['Mùa hè đông nghẹt', 'Phải mang đồ tắm', 'Xuống là ướt', 'Không biết bơi thì đứng sát bờ']),
  cap('noi', 'Chợ', ['Trả giá được', 'Sáng sớm đã đông', 'Có hàng cá'], 'Siêu thị', ['Đẩy xe đi vòng vòng', 'Mát lạnh', 'Xếp hàng tính tiền'], ['Mua đồ về nấu ăn', 'Đi một món về mười món', 'Cuối tuần rất đông', 'Mang theo túi']),

  cap('nguoi', 'Sư phụ', ['Dạy võ', 'Hay ở trên núi', 'Truyền bí kíp lúc sắp mất'], 'Sếp', ['Trả lương cho mình', 'Nhắn tin lúc nửa đêm', 'Thích họp'], ['Nói gì cũng phải nghe', 'Giao việc khó', 'Hay mắng', 'Gặp là phải chào']),
  cap('nguoi', 'Ma', ['Đi không chạm đất', 'Hay ra lúc nửa đêm', 'Chưa ai chụp rõ mặt'], 'Trộm', ['Vào nhà khi chủ ngủ', 'Đi rất nhẹ chân', 'Sợ chó sủa'], ['Nghe tiếng động là nghi', 'Khóa cửa cho chắc', 'Không ai muốn gặp', 'Thích bóng tối']),
  cap('nguoi', 'Người yêu cũ', ['Lâu lâu lại vào xem', 'Đi đám cưới của họ thì buồn', 'Từng rất thân'], 'Chủ nợ', ['Nhớ mình hơn cả mẹ nhớ', 'Gọi là không dám bắt máy', 'Có giấy tờ hẳn hoi'], ['Gặp ngoài đường là né', 'Có chuyện chưa dứt', 'Nhắn tin là giật mình', 'Đừng nhắc tên']),
  cap('nguoi', 'Thầy bói', ['Xem chỉ tay', 'Biết trước tương lai, trừ của mình', 'Phán câu nào cũng trúng một nửa'], 'Bác sĩ', ['Chữ viết không ai đọc nổi', 'Bảo kiêng rượu bia', 'Mặc áo trắng'], ['Có chuyện lo mới tìm tới', 'Nghe phán mà hồi hộp', 'Ngồi đối diện nhau', 'Phải trả tiền mới nói']),
  cap('nguoi', 'Hàng xóm', ['Hát karaoke lúc mình ngủ', 'Qua xin tí hành', 'Biết mình về mấy giờ'], 'Bạn cùng phòng', ['Dùng chung nhà tắm', 'Ăn vụng đồ trong tủ lạnh', 'Chia tiền điện'], ['Ở rất gần', 'Ồn là biết liền', 'Không chọn được', 'Hay mượn đồ']),

  cap('viec', 'Ngủ trưa', ['Có hai mươi phút cũng quý', 'Gục xuống bàn là được', 'Dậy in dấu trên má'], 'Ngồi thiền', ['Xếp bằng', 'Nghe hơi thở', 'Cao thủ làm cả tháng'], ['Nhắm mắt', 'Im lặng', 'Làm xong thấy khỏe', 'Bị gọi thì bực']),
  cap('viec', 'Trả giá', ['Giả vờ bỏ đi', 'Chê trước rồi mới mua', 'Bớt được đồng nào vui đồng đó'], 'Tỏ tình', ['Tim đập thình thịch', 'Có khi tốn hoa', 'Bạn bè xúi mới dám'], ['Bị từ chối thì quê', 'Phải mặt dày', 'Chuẩn bị lời trước', 'Thành công là cười cả ngày']),
  cap('viec', 'Đi thi', ['Mang theo bút', 'Đêm trước mới học', 'Có người đi qua đi lại canh'], 'Phỏng vấn xin việc', ['Khoe điểm mạnh', 'Hỏi lương mà ngại', 'Mặc áo sơ mi'], ['Hồi hộp mất ngủ', 'Tới sớm cho chắc', 'Trả lời câu hỏi', 'Chờ kết quả rất lâu']),
  cap('viec', 'Đấu võ', ['Có đài', 'Phải bái nhau trước', 'Thua thì hẹn ba năm sau'], 'Cãi nhau trên mạng', ['Gõ phím rất nhanh', 'Chụp màn hình làm bằng chứng', 'Chặn là xong'], ['Ai cũng nghĩ mình thắng', 'Người xem đông hơn người trong cuộc', 'Xong là mệt', 'Nên tránh mà khó tránh']),
  cap('viec', 'Đi chợ Tết', ['Mua hoa', 'Chen chân không lọt', 'Hai mươi chín mới đi là rẻ'], 'Dọn nhà', ['Tìm ra đồ mất ba năm trước', 'Bụi mù', 'Vứt cái gì cũng tiếc'], ['Cuối năm hay làm', 'Mệt mà vui', 'Cả nhà bị lôi đi', 'Về tay chân rã rời']),
];
/** Lúc bí thì nói câu này, từ nào cũng hợp mà chẳng nói gì. */
export const TA_CHUNG = ['Ai cũng biết mà', 'Nhà ta từng có', 'Nói nữa là lộ', 'Hồi nhỏ hay gặp', 'Nghe là thấy quen', 'Ta mới gặp hôm qua', 'Khó tả lắm', 'Có tốn tiền đó'] as const;
