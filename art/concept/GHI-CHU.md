# Ghi chú tạo hình concept — Giang Hồ Chém Gió

Bộ hình thử phong cách (vòng chọn hướng hình ảnh, chưa phải tài sản cuối).
- Quy chuẩn chung: khổ ngang 16:9, không có chữ/ký tự trong hình, không máu me, không nêu tên họa sĩ/phim/truyện/game hay nhân vật có sẵn.
- Công cụ dự kiến: **Antigravity Image Generator (`image-generator` / Nano Banana)**.

---

## 1. `art/concept/phong-cach-a.png` — Phong cách A (theo `docs/thiet-ke.md`)

- **Ý tưởng:** Đúng hướng trong `docs/thiet-ke.md`: nhân vật 3D đầu to, thân lùn, khối đơn giản dễ nhận diện bằng bóng đen; viền mực dày `#1d1a26`, màu phẳng ít bóng; nền núi và mây là các lớp giấy cắt 2D xếp tầng trong không gian 3D; đúng bảng màu mực `#1d1a26`, giấy `#f3e6c8`, son `#c8352b`, nghệ `#e9a52b`, lục `#3f7f5c`, lam `#2f5d8a`.
- **Công cụ / mô hình:** `image-generator` (Antigravity / `gemini-nano-banana-3`, xuất `.jpg` rồi chuyển sang PNG 1344×756 bằng `sips`)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt — giữ lại, không tạo lại)
- **Prompt:**
```text
16:9 widescreen stylized real-time 3D game concept art with a deadpan comedic East Asian martial arts tone. Scene: five exaggerated big-headed short-bodied martial artists sitting in a wide semicircle around a round wooden tea table on a mountain peak at sunset, all facing mostly toward the camera so every character and prop is clearly visible without blocking the table. On the center of the round table sit one old weathered thread-bound martial arts manual with a blank cover, a neat stack of face-down playing cards with simple geometric backs, and small ceramic teacups. The five distinct characters from left to right: (1) Mountain Turtle sect in forest green (#3f7f5c) wearing a huge turtle shell strapped to their back and holding a wooden staff; (2) Scrap Metal gang in burnt terracotta orange (#c46a2d) wearing a patched robe, an inverted metal cooking pot on their head as a helmet, and holding a traditional steelyard balance pole; (3) Village Quack guild in warm ivory white (#e9e0cc) with teal trim, a very long flowing white beard, and a giant yellow-tan gourd strapped at their side; (4) Iced Tea pavilion in deep slate blue (#2f5d8a) with a tall topknot hairstyle, holding a ceramic teapot in one hand and a woven bamboo fan in the other; (5) Wrong Delivery escort in vermilion red (#c8352b) wearing a wide Vietnamese conical straw hat and carrying a tall wooden delivery crate strapped on their back. Art style: chunky simple low-poly 3D character proportions with huge readable silhouettes, thick dark ink outlines (#1d1a26), flat cel-shaded colors with minimal soft shadows, matte paper-like finish. Background: layered 2D paper-cutout mountain peaks, stylized swirling paper clouds, and a warm sunset sky placed at different depths in 3D space like a handcrafted diorama. Strict palette anchored in deep ink (#1d1a26), warm parchment (#f3e6c8), vermilion red (#c8352b), golden ochre sunset (#e9a52b), forest green (#3f7f5c), and indigo blue (#2f5d8a). Deadpan serious faces contrasting with ridiculous outfits. Clean composition, strictly no text, no letters, no calligraphy characters, no numbers, no logos, no watermarks.
```
- **Lỗi còn lại / Ghi nhận kiểm tra:**
  - Đã mở xem trực tiếp `art/concept/phong-cach-a.png`: đủ 5 đại hiệp ngồi quanh bàn trà tròn lúc hoàng hôn, giữa bàn có cuốn bí kíp khâu chỉ bìa trơn, chồng bài úp và 5 chén trà.
  - Đúng dấu hiệu và màu chủ đạo của cả 5 phái từ trái sang phải: Phái Rùa Núi (áo lục, mai rùa to, cầm gậy), Bang Đồng Nát (áo cam đất vá, nồi úp đầu, vác đòn cân), Hội Lang Vườn (áo trắng ngà viền lam ngọc, râu bạc dài, hồ lô to), Lầu Trà Đá (áo lam, búi tóc cao, một tay ấm trà một tay quạt nan), Tiêu Cục Giao Nhầm (áo đỏ son, nón lá rộng vành, thùng hàng cao trên lưng).
  - Không có chữ rác, không watermark, tay cầm đạo cụ sạch không lỗi giải phẫu.
  - Điểm nhỏ cần lưu ý: các lớp núi và mây ở hậu cảnh thiên về tranh 2D phẳng, chưa nhấn mạnh rõ độ dày cạnh giấy cắt/bóng đổ giữa các lớp trong không gian 3D (nhưng vẫn đủ rõ hướng mỹ thuật cho vòng so sánh).

---

## 2. `art/concept/phong-cach-b.png` — Phong cách B (Đề xuất: Tượng rối gỗ sơn mài & tranh khắc dân gian)

- **Ý tưởng:** Biến thể giàu chất liệu thủ công Việt Nam: nhân vật đầu to khối tròn mập giống tượng gỗ tiện / rối dân gian sơn mài mờ, không dùng viền mực cứng mà dùng đường nét chạm gỗ mềm và ánh sáng hoàng hôn ấm; đỉnh núi và mây là sa bàn gỗ sơn mài nhiều lớp đặt trong không gian 3D. Vẫn nhẹ cho web 3D (ít đa giác, vân chất liệu sơn mài/gỗ đơn giản) và giữ sự tương phản mặt lạnh–đồ ngớ ngẩn.
- **Công cụ / mô hình:** `image-generator` (Antigravity / `gemini-nano-banana-3`)
- **Trạng thái:** Thất bại ở lần thử 1/1 (đã dừng ngay, không thử lặp theo yêu cầu)
- **Prompt:**
```text
16:9 widescreen stylized 3D game concept art in a handcrafted Vietnamese lacquered wooden puppet and folk woodcarving toy diorama aesthetic, deadpan comedic martial arts tone. Scene: the same five martial artists sitting in a wide semicircle around a round carved wooden tea table on a mountain peak at sunset, all clearly visible facing toward the viewer. At the center of the table lie an old weathered bound manual with a blank paper cover, a small stack of face-down patterned playing cards, and tiny clay teacups. Five characters from left to right: (1) forest green (#3f7f5c) martial artist with a giant carved turtle shell strapped to their back and a wooden staff; (2) burnt orange (#c46a2d) martial artist in a patched robe wearing an upside-down metal cooking pot on their head and holding a traditional steelyard balance pole; (3) ivory white (#e9e0cc) and teal-trimmed elder with a long silver-white beard and a huge glossy gourd tied at their waist; (4) deep blue (#2f5d8a) martial artist with a tall topknot holding a teapot in one hand and a bamboo fan in the other; (5) vermilion red (#c8352b) courier wearing a wide Vietnamese conical straw hat and carrying a tall strapped wooden cargo crate on their back. Art style: tactile chunky turned-wood miniature figurine proportions, satin-matte traditional lacquer paint with subtle woodgrain and hand-carved bevels, soft warm studio-diorama sunset lighting, gentle ambient occlusion, NO heavy black comic ink outlines. Background: theatrical layered wooden stage flats of misty mountains, lacquered golden-ochre sunset clouds, and carved pine silhouettes arranged like a traditional folk puppet theater in 3D space. Warm rich palette of dark lacquer (#1d1a26), cream paper (#f3e6c8), vermilion (#c8352b), gold ochre (#e9a52b), jade green (#3f7f5c), and indigo (#2f5d8a). Serious deadpan carved expressions. Strictly no text, no letters, no calligraphy, no numbers, no watermarks.
```
- **Lỗi còn lại / Ghi nhận kiểm tra:**
  - Nguyên văn lỗi: `Encountered error in tool execution: image failed to generate: transport error (Unavailable, HTTP 503): No capacity available for model gemini-nano-banana-3 on the server: UNAVAILABLE (code 503): No capacity available for model gemini-nano-banana-3 on the server`
  - Giờ hết giới hạn: không có thông báo thời điểm mở lại từ máy chủ.

---

## 3. `art/concept/phong-cach-c.png` — Phong cách C (Đề xuất: Thủy mặc kịch tính & ánh viền hoàng hôn)

- **Ý tưởng:** Hướng tương phản mạnh kiểu sân khấu thủy mặc + ánh sáng viền ngược (rim lighting): phông nền núi mây loang mực khô–ướt tối giản màu mực–giấy, mặt trời hoàng hôn vàng son rọi ngược tạo viền sáng sắc nét quanh năm nhân vật; nhân vật tỷ lệ đầu hơi to nhưng hình khối góc cạnh sắc sảo, nét cọ chấm phá thay vì viền đều. Không khí "chính kịch kiếm hiệp" càng nghiêm túc thì tình huống bài dỏm càng buồn cười.
- **Công cụ / mô hình:** `image-generator` (Antigravity / `gemini-nano-banana-3`)
- **Trạng thái:** Chưa tạo (dừng ngay sau khi `phong-cach-b.png` gặp lỗi HTTP 503; prompt đã chuẩn bị sẵn)
- **Prompt:**
```text
16:9 widescreen stylized 3D game concept art in a dramatic East Asian ink-wash painting and backlit paper-theater 3D style, deadpan satirical martial arts tone. Scene: the same five martial artists seated in a wide semicircle around a round dark-wood tea table on a windswept mountain summit at sunset, all facing mostly toward the viewer. At the center of the round table are one tattered ancient bound manual with a blank cover, a neat pile of face-down playing cards with simple geometric backs, and steaming tea cups. Five distinct characters from left to right: (1) forest green (#3f7f5c) martial artist with an oversized turtle shell on their back and a bamboo staff; (2) burnt terracotta orange (#c46a2d) martial artist in a patched tunic with an inverted cooking pot perched on their head and holding a traditional steelyard balance pole; (3) ivory white (#e9e0cc) and teal-trimmed elder with a long flowing white beard and a giant gourd slung at their side; (4) deep slate blue (#2f5d8a) martial artist with a tall topknot holding a teapot in one hand and a woven fan in the other; (5) vermilion red (#c8352b) escort wearing a wide Vietnamese conical straw hat with a tall wooden delivery crate strapped to their back. Art style: angular stylized 3D forms with expressive dry-brush ink shading, painterly brushstroke textures, high-contrast backlit golden-ochre (#e9a52b) sunset rim lighting carving crisp silhouettes against misty monochrome ink-wash mountain layers and drifting ink clouds on textured parchment (#f3e6c8). Restrained high-contrast palette where dark ink (#1d1a26) and warm paper dominate while each sect's accent color pops boldly like cinnabar seals. Solemn dramatic expressions clashing comically with their absurd props. Strictly no text, no letters, no calligraphy characters, no numbers, no watermarks.
```
- **Lỗi còn lại / Ghi nhận kiểm tra:** Chưa chạy, chờ lượt gọi lại.

---

## 4. `art/concept/nhan-vat-a.png` — Dàn 5 nhân vật đứng thành hàng (Phong cách A)

- **Ý tưởng:** Bảng đối chiếu trực diện 5 môn phái theo đúng phong cách A (`docs/thiet-ke.md`) trên nền giấy sáng sạch để Blender dựng mẫu chung bộ xương và kiểm tra bóng đen nhận diện từng phái từ xa.
- **Công cụ / mô hình:** `image-generator` (Antigravity / `gemini-nano-banana-3`, tham chiếu phong cách từ `art/concept/phong-cach-a.png`, xuất `.jpg` rồi chuyển sang PNG 1344×756 bằng `sips`)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt — giữ lại, không tạo lại)
- **Prompt:**
```text
16:9 widescreen stylized 3D game character reference lineup sheet matching the exact art style, thick dark ink outlines (#1d1a26), flat cel-shaded colors, minimal soft shading, deadpan solemn expressions, and big-headed short-bodied chibi proportions of the reference image. Clean flat warm parchment background (#f3e6c8) with subtle paper grain and simple soft ground contact shadows under their feet. Five distinct martial arts characters standing upright side by side in a single straight horizontal row, evenly spaced, full body head-to-toe clearly visible, neutral eye-level front three-quarter view, uniform height and rig proportions across all five characters for 3D modeling reference. Strictly left to right, exactly five characters matching the reference:
1. Forest green (#3f7f5c) robe martial artist wearing a huge oversized turtle shell strapped to their back, leaning calmly on a sturdy wooden staff.
2. Burnt terracotta orange (#c46a2d) visibly patched robe martial artist wearing an upside-down old metal cooking pot on their head like a helmet, holding a traditional steelyard balance pole with hanging scale pan.
3. Warm ivory white (#e9e0cc) robe with teal-jade trim elder martial artist with a very long flowing silver-white beard and a giant yellow-tan gourd strapped at their back/side.
4. Deep slate blue (#2f5d8a) robe martial artist with a tall neat topknot hairstyle, holding a ceramic teapot in one hand and a woven bamboo fan in the other hand.
5. Vermilion red (#c8352b) robe martial artist wearing a wide Vietnamese conical straw hat and carrying a tall wooden delivery crate strapped high on their back.
Clean crisp silhouettes readable from afar. Strictly no text, no labels, no numbers, no calligraphy, no UI borders, no frames, no watermarks.
```
- **Lỗi còn lại / Ghi nhận kiểm tra:**
  - Đã mở xem trực tiếp `art/concept/nhan-vat-a.png` (1344×756, 16:9): đồng bộ hoàn toàn về nét mực, bảng màu và gương mặt với `phong-cach-a.png`; cả 5 nhân vật đứng thẳng toàn thân từ đầu tới chân, khoảng cách đều, chiều cao và tỷ lệ đầu–thân đồng nhất, phù hợp làm bản đối chiếu dựng Blender dùng chung bộ xương.
  - Đủ 5 phái đúng dấu hiệu nhận diện và màu chủ đạo; không có chữ rác, không khung viền, không lỗi tay.
  - Ghi nhận nhỏ: tay phải của Hội Lang Vườn khép sau vạt áo dài, còn tay trái lộ rõ — dáng tự nhiên, không gây nhầm cấu trúc xương.

---

## 5. Dàn nhân vật 10 phái nam/nữ mới (Phong cách A)

### 5.1 `art/concept/nhan-vat-nu-a.png` — Dàn 5 nhân vật nữ đứng hàng (16:9)
- **Công cụ / mô hình:** `image-generator` (Antigravity / `gemini-nano-banana-3`, tham chiếu `art/concept/nhan-vat-a.png` và `art/concept/phong-cach-a.png`; xuất `.jpg` chuyển sang PNG 1344×756 bằng `sips`)
- **Trạng thái:** Đã tạo xong (lần 1 gặp `HTTP 503`, chờ 3 phút, lần 2 đạt — giữ lại)
- **Prompt:**
```text
16:9 widescreen stylized 3D game character reference lineup sheet matching the exact art style of the reference images: thick dark ink outlines (#1d1a26), two-step flat cel-shaded colors, minimal shading, clean readable 3D volumes, and stylized big-headed proportions, on a completely plain flat warm parchment background (#f3e6c8) with soft ground shadows under feet. Five distinct adult women martial artists (all clearly mature adults over 25 years old with poised, charming adult facial features, alluring confident gazes, elegant postures, and graceful deadpan charisma), slightly taller and slimmer-bodied than the male characters in the reference while still keeping the game's stylized large-head short-body aesthetic so each silhouette is sharply distinct. Modest, tasteful stylized traditional East Asian attire throughout: fully covered chests and midriffs, never revealing or provocative, silk trousers worn under any side-slit dress, high modest inner collar worn under any wide boat-neck collar. Full body head-to-toe clearly visible, evenly spaced in a single straight row, eye-level front three-quarter view for 3D modeling reference. Strictly left to right in this exact order of five characters:
1. Forest green (#3f7f5c): elegant adult woman with long glossy black hair swept over one shoulder, modest high-collar green traditional cheongsam-inspired martial robe with side slits clearly revealing matching dark silk trousers underneath, a polished jade-green turtle shell worn neatly on her back like a chic cape-pack, holding a slender bamboo staff gracefully.
2. Burnt terracotta orange (#c46a2d): stylish adult woman with curly brown hair tied in a high updo pinned with cute crossed silver spoon-and-fork hairpins, modest wide-collar orange martial tunic with a fully covered cream inner shirt underneath and decorative patchwork stitched cleanly into geometric patterns, wearing chunky metallic hex-nut bangles on her wrist, holding a brass traditional steelyard balance scale pole.
3. Warm ivory white (#e9e0cc) with jade-teal trim: serene immortal-healer adult woman with long flowing silver-white hair, striking jade-teal eyes, modest flowing ivory silk martial arts robes with teal borders, slender silver acupuncture needles tucked neatly into her hair bun as hairpins, and a small polished golden gourd tied at her waist.
4. Deep slate blue (#2f5d8a): charismatic teahouse mistress adult woman with a tall elegant hair bun adorned with a flower pin, modest boat-neck slate-blue traditional silk robe with full inner neckline, holding a woven folding fan lightly across one side of her lower face revealing a subtle beauty mark near the corner of her lips and a knowing glamorous gaze, holding a small ceramic teapot in her other hand.
5. Vermilion red (#c8352b): poised courier captain adult woman in a tailored modest fitted vermilion red martial tunic with dark trousers and tall dark boots, wearing a wide Vietnamese conical straw hat tilted down subtly shading one eye, a long neat black braid draped forward over one shoulder, and a neat tall wooden delivery crate strapped on her back tied with a crisp decorative ribbon bow.
Clean crisp silhouettes, clear 3D forms, completely plain #f3e6c8 paper background, strictly no text, no labels, no numbers, no calligraphy, no borders, no watermarks.
```
- **Lỗi còn lại / Ghi nhận kiểm tra:**
  - Đã mở xem trực tiếp: đủ 5 nữ trưởng thành, đúng thứ tự phái (Rùa Núi → Đồng Nát → Lang Vườn → Trà Đá → Giao Nhầm), trang phục hoàn toàn kín đáo (xẻ tà Rùa Núi có quần lụa tối bên trong, cổ áo Đồng Nát có áo lót kín), đủ tay chân, không chữ/watermark, bóng đen tách biệt rõ và thân thon hơn bản nam.
  - Chi tiết nhỏ chưa sát 100% bảng: đòn cân của Đồng Nát có 2 đĩa cân đối thay vì 1 đầu móc + quả cân; nón lá của Giao Nhầm đội khá thẳng thay vì nghiêng che một mắt (vẫn rõ dáng, không ảnh hưởng dựng 3D).

### 5.2 `art/concept/nhan-vat-nam-b.png` — Dàn 5 nhân vật nam bản bựa hơn (16:9)
- **Công cụ / mô hình:** `image-generator` (Antigravity / `gemini-nano-banana-3`, tham chiếu `art/concept/nhan-vat-a.png` và `art/concept/phong-cach-a.png`; xuất `.jpg` chuyển sang PNG 1344×756 bằng `sips`)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt — giữ lại)
- **Prompt:**
```text
16:9 widescreen stylized 3D game character reference lineup sheet matching the exact art style of the reference images: thick dark ink outlines (#1d1a26), two-step flat cel-shaded colors, minimal shading, clean readable 3D volumes, and chunky big-headed short-bodied proportions on a completely plain flat warm parchment background (#f3e6c8) with soft ground shadows under feet. Five hilariously slovenly, eccentric adult male martial artists standing upright side by side in a single straight horizontal row, evenly spaced, full body head-to-toe clearly visible, neutral eye-level front three-quarter view for 3D modeling reference, all wearing completely deadpan serious expressions despite looking ridiculous. Strictly left to right in this exact order of five characters:
1. Forest green (#3f7f5c): sleepy droopy-eyed martial artist with a round potbelly poking out showing his belly button beneath a tight green tunic, wearing a huge turtle shell on his back crudely patched with crisscrossed beige adhesive tape strips, leaning lazily on a wooden staff, wearing casual slip-on sandals.
2. Burnt terracotta orange (#c46a2d): scruffy martial artist with an upside-down metal cooking pot tilted crookedly over one eye, a deadpan grumpy face showing a missing front tooth gap, a heavily patched ragged orange robe with small tin cans and a tiny frying pan dangling noisily from his belt, holding a traditional steelyard balance pole.
3. Warm ivory white (#e9e0cc) with teal trim: eccentric long white-bearded old herbalist with crooked round spectacles askew on his nose, dozens of tiny silver acupuncture needles comically poking out like porcupine quills all over his forehead and cheeks (pure cartoon comedy, zero blood or redness), and a huge gourd on his back visibly leaking a few cartoon water droplets from a crack.
4. Deep slate blue (#2f5d8a): burly potbellied martial artist with a tall topknot, a white cloth towel draped casually around his neck, chewing on a toothpick at the corner of his mouth, wearing casual shorts peeking underneath his blue traditional robe, holding a visibly chipped teapot in one hand and a woven bamboo fan in the other.
5. Vermilion red (#c8352b): exhausted courier martial artist in a red tunic with big cartoon sweat drops rolling down his solemn face, wearing a wide Vietnamese conical straw hat with a small ragged hole poked through the brim, wearing one sandal on one foot and barefoot on the other foot, carrying a tall wooden delivery crate strapped crookedly and leaning sideways on his back.
Clean bold silhouettes, clear 3D volumes, completely plain #f3e6c8 background, strictly no text, no labels, no numbers, no calligraphy, no borders, no watermarks.
```
- **Lỗi còn lại / Ghi nhận kiểm tra:**
  - Đã mở xem trực tiếp: đủ 5 nam đúng thứ tự, đúng màu, đồng bộ phong cách A, mặt lạnh tanh rất bựa (Rùa Núi bụng phệ lòi rốn + mai dán băng keo + dép lê; Đồng Nát răng sún + lon + chảo nhỏ; Lang Vườn kim châm quanh đầu + kính lệch + hồ lô rò nước; Trà Đá khăn vắt cổ + ngậm tăm + ấm mẻ; Giao Nhầm nón thủng + mồ hôi + một chân dép một chân đất).
  - Điểm nhỏ chưa thật sát 100% bảng: nồi của Đồng Nát chỉ hơi lệch chứ chưa che hẳn một mắt; Lầu Trà Đá chưa lộ rõ bụng to hay quần đùi dưới áo dài, và trên thân ấm trà mẻ có một vết rạn nhỏ hình chữ X hơi giống nét chữ mờ (rất nhỏ).

---

## 6. Năm tờ xoay 3 góc nhân vật nữ (`art/concept/nu/`) — Trước / Nghiêng / Sau (A-pose, 16:9)

Tất cả đều tham chiếu trực tiếp `art/concept/nhan-vat-nu-a.png`, giữ cùng tỷ lệ, cùng trang phục, nền giấy trơn `#f3e6c8`, không chữ, tay hơi dang (A-pose) để dựng mẫu Blender.

### 6.1 `art/concept/nu/rua-nui.png` — Phái Rùa Núi (Nữ)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `nhan-vat-nu-a.png`; PNG 1344×756)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
16:9 widescreen 3D modeling character turnaround reference sheet of ONLY the first character on the far left (the forest-green #3f7f5c Mountain Turtle adult woman) from the reference image `nhan-vat-nu-a.png`, matching her exact face, mature adult charm, stylized big-headed slim-bodied proportions, thick dark ink outlines (#1d1a26), and two-step flat cel-shaded colors. Completely plain flat warm parchment background (#f3e6c8) with soft ground contact shadows only. Show the exact same single character three times standing upright in a straight horizontal row at identical height and proportions, left to right: (1) straight-on FRONT view, (2) clean SIDE profile view facing right, (3) straight-on BACK view. All three views in a clean relaxed A-pose with both arms angled slightly away from the torso and hands open (no bamboo staff obstructing the body so the outfit and joints are clear for 3D modeling). Exact costume from the reference: long glossy black hair swept over one shoulder with small jade hairpin, modest high-collar forest green (#3f7f5c) traditional cheongsam-style martial robe with side slits clearly revealing dark green silk trousers underneath and dark flats, and the polished jade-green turtle shell worn neatly on her back via simple shoulder straps (clearly visible in side and back views). Strictly no text, no labels, no arrows, no measurement lines, no borders, no watermarks.
```
- **Nhận xét kiểm tra:** Rất tốt. Ba góc trước / nghiêng phải / sau bằng chiều cao, cùng tỷ lệ và tư thế A-pose rõ khớp vai–tay (đủ 5 ngón mỗi bàn tay); trâm ngọc và lọn tóc buông vai nhất quán cả 3 góc, mai rùa và dây đeo sau lưng cực rõ cho dựng 3D. Không có lỗi đáng kể.

### 6.2 `art/concept/nu/dong-nat.png` — Bang Đồng Nát (Nữ)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `nhan-vat-nu-a.png`; PNG 1344×756)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
16:9 widescreen 3D modeling character turnaround reference sheet of ONLY the second character from the left (the burnt-terracotta-orange #c46a2d Scrap Metal adult woman) from the reference image `nhan-vat-nu-a.png`, matching her exact warm tanned adult face, charming confident expression, stylized big-headed slim-bodied proportions, thick dark ink outlines (#1d1a26), and two-step flat cel-shaded colors. Completely plain flat warm parchment background (#f3e6c8) with soft ground contact shadows only. Show the exact same single character three times standing upright in a straight horizontal row at identical height and proportions, left to right: (1) straight-on FRONT view, (2) clean SIDE profile view facing right, (3) straight-on BACK view. All three views in a clean relaxed A-pose with both arms angled slightly away from the torso and hands open (no balance pole obstructing the body so outfit and joints are clear for 3D modeling). Exact costume from the reference: curly dark brown hair tied in a high updo bun pinned with a small silver spoon hairpin on one side and a silver fork hairpin on the other side, modest burnt-orange (#c46a2d) crossover martial tunic neatly stitched with decorative cloth patches, dark brown waist sash, chunky silver metallic bangles on her right wrist, matching patched orange trousers tucked into beige shin wraps and simple dark flat shoes. Strictly no text, no labels, no arrows, no measurement lines, no borders, no watermarks.
```
- **Nhận xét kiểm tra:** Rất tốt. Trâm muỗng–nĩa đảo chiều chính xác giữa góc trước và góc sau; vòng tay kim loại giữ đúng cổ tay phải ở cả 3 góc; tỷ lệ đồng bộ hoàn toàn với `rua-nui.png`, cổ áo kín có lớp lót trắng bên trong. Không có lỗi đáng kể.

### 6.3 `art/concept/nu/lang-vuon.png` — Hội Lang Vườn (Nữ)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `nhan-vat-nu-a.png`; PNG 1344×756)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
16:9 widescreen 3D modeling character turnaround reference sheet of ONLY the third center character (the warm-ivory-white #e9e0cc with jade-teal trim Village Quack immortal-healer adult woman) from the reference image `nhan-vat-nu-a.png`, matching her exact serene adult face, striking jade-teal eyes, stylized big-headed slim-bodied proportions, thick dark ink outlines (#1d1a26), and two-step flat cel-shaded colors. Completely plain flat warm parchment background (#f3e6c8) with soft ground contact shadows only. Show the exact same single character three times standing upright in a straight horizontal row at identical height and proportions, left to right: (1) straight-on FRONT view, (2) clean SIDE profile view facing right, (3) straight-on BACK view. All three views in a clean relaxed A-pose with both arms angled slightly away from the torso and hands open for 3D modeling reference. Exact costume from the reference: long straight flowing silver-white hair with a neat top bun pinned with crossed slender silver acupuncture needles and a teal hair tie, modest long flowing warm ivory (#e9e0cc) traditional silk martial robe trimmed cleanly with jade-teal borders on the crossover collar, wide sleeves, and long hem, tied with a jade-teal waist sash with hanging ribbon tails, a small polished golden gourd tied neatly at her left hip, and dark flat shoes peeking beneath the hem. Strictly no text, no labels, no arrows, no measurement lines, no borders, no watermarks.
```
- **Nhận xét kiểm tra:** Rất tốt. Ba góc đều khớp khuôn mặt, mắt lam ngọc, trâm kim châm cứu, viền lam ngọc và hồ lô vàng nhỏ bên hông trái (ở góc sau hồ lô nằm phía trước hông nên khuất sau thân áo, khớp vị trí góc nghiêng). Tỷ lệ chuẩn với hai tờ trước.

### 6.4 `art/concept/nu/tra-da.png` — Lầu Trà Đá (Nữ)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `nhan-vat-nu-a.png`; PNG 1344×756)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
16:9 widescreen 3D modeling character turnaround reference sheet of ONLY the fourth character from the left (the deep-slate-blue #2f5d8a Iced Tea Pavilion teahouse mistress adult woman) from the reference image `nhan-vat-nu-a.png`, matching her exact glamorous adult face, knowing confident eyes, small beauty mark near the corner of her lips, stylized big-headed slim-bodied proportions, thick dark ink outlines (#1d1a26), and two-step flat cel-shaded colors. Completely plain flat warm parchment background (#f3e6c8) with soft ground contact shadows only. Show the exact same single character three times standing upright in a straight horizontal row at identical height and proportions, left to right: (1) straight-on FRONT view, (2) clean SIDE profile view facing right, (3) straight-on BACK view. All three views in a clean relaxed A-pose with both arms angled slightly away from the torso and hands empty and open (no fan or teapot blocking her face or robe so 3D modeling of face, beauty mark, collar, and sleeves is completely unobstructed). Exact costume from the reference: tall elegant dark-black updo hair bun decorated with a soft pale-pink blossom hairpin and a horizontal dark hair stick, tiny drop earrings, modest deep slate-blue (#2f5d8a) traditional long silk robe with wide sleeves, white modest inner neckline collar, matching deep blue waist sash, pale blue-grey under-skirt hem peeking cleanly beneath the blue robe, and dark flat shoes. Strictly no text, no labels, no arrows, no measurement lines, no borders, no watermarks.
```
- **Nhận xét kiểm tra:** Rất tốt. Búi tóc cài hoa đảo đúng hướng trước–nghiêng–sau, nốt ruồi khóe môi rõ nét, cổ áo kín có viền áo lót trắng, hai tay mở trống giúp dựng thân và tay áo cực sạch.

### 6.5 `art/concept/nu/giao-nham.png` — Tiêu Cục Giao Nhầm (Nữ)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `nhan-vat-nu-a.png`; PNG 1344×756)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
16:9 widescreen 3D modeling character turnaround reference sheet of ONLY the fifth character on the far right (the vermilion-red #c8352b Wrong Delivery courier captain adult woman) from the reference image `nhan-vat-nu-a.png`, matching her exact poised cool adult face, stylized big-headed slim-bodied proportions, thick dark ink outlines (#1d1a26), and two-step flat cel-shaded colors. Completely plain flat warm parchment background (#f3e6c8) with soft ground contact shadows only. Show the exact same single character three times standing upright in a straight horizontal row at identical height and proportions, left to right: (1) straight-on FRONT view, (2) clean SIDE profile view facing right, (3) straight-on BACK view. All three views in a clean relaxed A-pose with both arms angled slightly away from the torso and hands open for 3D modeling reference. Exact costume from the reference: wide Vietnamese conical woven straw hat worn neatly on her head, long thick black hair braid draped over her left shoulder, modest fitted vermilion-red (#c8352b) crossover martial tunic over a white inner collar, dark brown wrist wraps, dark brown waist belt, fitted dark charcoal trousers tucked into tall dark brown boots, and a neat wooden slatted delivery crate strapped vertically on her back tied with a crisp decorative ribbon bow on top (clearly visible in side and back views). Strictly no text, no labels, no arrows, no measurement lines, no borders, no watermarks.
```
- **Nhận xét kiểm tra:** Rất tốt. Ba góc khớp nón lá, áo đỏ ôm kín, bốt cao, thùng hàng gỗ buộc nơ rõ chi tiết từ góc nghiêng và góc sau. Ghi nhận nhỏ: ở góc nghiêng quay phải, bím tóc được đặt sang vai gần ống kính (vai phải) thay vì vai trái như ở góc trước/sau (dễ chỉnh khi dựng 3D theo góc trước và sau).

---

## 7. Bộ tranh lá bài (`art/concept/la/`) — Phong cách A

Quy chuẩn chung cho 8 lá mặt trước: khổ vuông **1:1** (1024×1024), phong cách A (tham chiếu `art/concept/phong-cach-a.png`: viền mực dày `#1d1a26`, mảng màu phẳng hai nấc), **một chủ thể lớn rõ ràng ở giữa**, nền phẳng màu giấy `#f3e6c8`, **không chữ, không khung viền**, đọc rõ khi thu nhỏ còn **120 px**. Riêng `lung.png` là khổ dọc **5:7** (860×1204).

### 7.1 `art/concept/la/no.png` — Tẩu Hỏa Nhập Ma (1:1, 1024×1024)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `phong-cach-a.png`; PNG 1024×1024)
- **Trạng thái:** Đã tạo xong (1/1 lần ở lượt sau khi mở hạn mức, đạt)
- **Prompt:**
```text
1:1 square stylized game card illustration matching the exact art style, thick dark ink outlines (#1d1a26), flat two-step cel-shaded colors, and minimal shading of the reference image. Completely flat solid warm parchment background (#f3e6c8), no scenery, no border, no frame, no vignette. One single large bold subject centered cleanly in the frame for instant readability even at 120px icon size: a big-headed short-bodied comical East Asian martial artist in a vermilion red (#c8352b) and indigo (#2f5d8a) robe puffing both cheeks out hugely like a balloon, face flushed crimson and smudged with dark charcoal soot, wide panicked deadpan eyes, thick white and dark-ink cartoon steam clouds blasting horizontally out of both ears, hair standing slightly on end, about to burst comically like a cartoon firework (zero blood or gore). Bold simple silhouette, high contrast, strictly no text, no letters, no symbols, no frame, no border, no watermarks.
```
- **Nhận xét kiểm tra:** Đạt chuẩn. Nhân vật phồng má đỏ bừng lem muội, xịt khói hai bên tai cực rõ hình bóng ở cỡ 120 px, nền giấy phẳng `#f3e6c8`, không chữ/khung/máu me.

### 7.2 `art/concept/la/dan.png` — Hộ Tâm Đan (1:1, 1024×1024)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `phong-cach-a.png`; PNG 1024×1024)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
1:1 square stylized game card illustration matching the exact art style, thick dark ink outlines (#1d1a26), flat two-step cel-shaded colors, and minimal shading of the reference image. Completely flat solid warm parchment background (#f3e6c8), no scenery, no border, no frame, no vignette. One single large bold subject centered cleanly in the frame for instant readability even at 120px icon size: a small rustic carved wooden pill box with its hinged lid popped open toward the viewer, lined with vermilion red (#c8352b) cloth, holding one oversized glossy amber-ochre (#e9a52b) round medicinal pill that looks hilariously suspicious like a lumpy sticky homemade ginger candy with a bright white cartoon shine highlight and a tiny whimsical green-tinted herbal puff swirling gently above it. Bold clean silhouette, high contrast, strictly no text, no letters, no symbols, no frame, no border, no watermarks.
```
- **Nhận xét kiểm tra:** Đạt chuẩn. Viên thuốc bóng lồi lõm trông đúng kiểu kẹo gừng đáng ngờ nằm trong hộp gỗ lót vải đỏ, có làn khói thảo dược nhẹ, nền phẳng sạch, rất nổi ở 120 px.

### 7.3 `art/concept/la/chuon.png` — Chuồn Chuồn Đạp Nước (1:1, 1024×1024)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `phong-cach-a.png`; PNG 1024×1024)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
1:1 square stylized game card illustration matching the exact art style, thick dark ink outlines (#1d1a26), flat two-step cel-shaded colors, and minimal shading of the reference image. Completely flat solid warm parchment background (#f3e6c8), no full scenery, no border, no frame, no vignette. One single large bold subject centered cleanly in the frame for instant readability even at 120px icon size: a big-headed short-bodied comical East Asian martial artist in a forest green (#3f7f5c) and deep indigo (#2f5d8a) robe balancing effortlessly on one tiptoe with hands clasped calmly behind their back and a completely unbothered deadpan face, perched directly atop the back of a giant stylized jade-green and golden-ochre (#e9a52b) dragonfly skimming right above two simple clean curved slate-blue (#2f5d8a) water ripple rings below it. Bold crisp silhouette, high contrast, strictly no text, no letters, no symbols, no frame, no border, no watermarks.
```
- **Nhận xét kiểm tra:** Đạt chuẩn. Đại hiệp đứng một chân chắp tay sau lưng, mặt lạnh tỉnh bơ trên lưng chuồn chuồn lướt vòng gợn nước, đọc cực rõ ở 120 px, không chữ/khung.

### 7.4 `art/concept/la/moi.png` — Mời Huynh Luyện Trước (1:1, 1024×1024)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `phong-cach-a.png`; PNG 1024×1024)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
1:1 square stylized game card illustration matching the exact art style, thick dark ink outlines (#1d1a26), flat two-step cel-shaded colors, and minimal shading of the reference image. Completely flat solid warm parchment background (#f3e6c8), no scenery, no border, no frame, no vignette. One single large bold subject centered cleanly in the frame for instant readability even at 120px icon size: two polite traditional martial artist hands emerging symmetrically from wide flowing deep-indigo (#2f5d8a) robe sleeves with cream (#e9e0cc) cuffs, gently and ceremoniously sliding an old weathered thread-bound martial arts manual with a completely blank beige cover and vermilion red (#c8352b) stitched spine forward toward the viewer, with two small crisp cartoon swoosh-slide lines behind the book suggesting a suspiciously eager polite shove. Clean five-finger hand anatomy on both hands, bold silhouette, strictly no text, no letters, no calligraphy or symbols on the book cover, no frame, no border, no watermarks.
```
- **Nhận xét kiểm tra:** Đạt chuẩn. Hai tay sạch (đủ 5 ngón rõ ràng) từ ống tay áo lam lễ phép đẩy cuốn bí kíp khâu chỉ bìa trơn về phía trước, không chữ/khung, rõ nét ở 120 px.

### 7.5 `art/concept/la/liec.png` — Liếc Trộm Thiên Cơ (1:1, 1024×1024)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `phong-cach-a.png`; PNG 1024×1024)
- **Trạng thái:** Đã tạo xong (lần 1 gặp `HTTP 503`, chờ 3 phút, lần 2 đạt)
- **Prompt:**
```text
1:1 square stylized game card illustration matching the exact art style, thick dark ink outlines (#1d1a26), flat two-step cel-shaded colors, and minimal shading of the reference image. Completely flat solid warm parchment background (#f3e6c8), no scenery, no border, no frame, no vignette. One single large bold subject centered cleanly in the frame for instant readability even at 120px icon size: a close-up of a comical big-headed East Asian martial artist in a deep slate-blue (#2f5d8a) robe with a high black topknot holding a wide open golden-ochre (#e9a52b) woven bamboo folding fan hiding the lower half of their face and one eye, while their other sharp scheming eye peeks sneakily sideways and downward at the tilted open blank page of an old weathered thread-bound martial arts book held near the lower corner. Bold crisp silhouette, clean hand holding the fan, strictly no text, no letters, no calligraphy or symbols on the book page or fan, no frame, no border, no watermarks.
```
- **Nhận xét kiểm tra:** Đạt chuẩn. Cận cảnh đại hiệp che quạt nan vàng và cầm sách bìa trơn rất dễ đọc ở 120 px, không chữ/khung. Ghi nhận nhỏ: ánh mắt liếc ngang sang phải thay vì liếc thẳng xuống trang sách (nhưng vẫn truyền tải rõ ý "liếc trộm").

### 7.6 `art/concept/la/lat.png` — Cuồng Phong Lật Sách (1:1, 1024×1024)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `phong-cach-a.png`; PNG 1024×1024)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
1:1 square stylized game card illustration matching the exact art style, thick dark ink outlines (#1d1a26), flat two-step cel-shaded colors, and minimal shading of the reference image. Completely flat solid warm parchment background (#f3e6c8), no scenery, no border, no frame, no vignette. One single large bold subject centered cleanly in the frame for instant readability even at 120px icon size: an old weathered thread-bound martial arts manual with a beige cover and vermilion red (#c8352b) stitched spine lying open in mid-air as a dramatic swirling gust of bold stylized wind curls in deep ink (#1d1a26) and slate blue (#2f5d8a) violently blows and fans blank cream pages fluttering upward with a couple of loose blank pages flying off into the swirl. Crisp high-contrast dynamic silhouette, strictly no text, no letters, no calligraphy or symbols on any pages, no frame, no border, no watermarks.
```
- **Nhận xét kiểm tra:** Đạt chuẩn. Cuốn bí kíp bị luồng gió mực–lam cuộn tung các trang giấy trắng bay lên, bố cục mạnh và rất rõ ở 120 px, không chữ/khung.

### 7.7 `art/concept/la/tay.png` — Tay Nhanh Hơn Não (1:1, 1024×1024)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `phong-cach-a.png`; PNG 1024×1024)
- **Trạng thái:** Đã tạo xong (lần 1 gặp `HTTP 503`, chờ 3 phút, lần 2 đạt)
- **Prompt:**
```text
1:1 square stylized game card illustration matching the exact art style, thick dark ink outlines (#1d1a26), flat two-step cel-shaded colors, and minimal shading of the reference image. Completely flat solid warm parchment background (#f3e6c8), no scenery, no border, no frame, no vignette. One single large bold subject centered cleanly in the frame for instant readability even at 120px icon size: a comical nimble hand with five clear fingers darting swiftly out from a wide flowing burnt-orange (#c46a2d) patched martial arts robe sleeve entering from the left, fingers snatching and pinching a single tilted face-down vermilion-red (#c8352b) playing card decorated only with a simple golden-ochre (#e9a52b) geometric cloud emblem, with sharp cartoon motion speed lines trailing behind the grab. Crisp clean hand anatomy, bold dynamic silhouette, strictly no text, no letters, no numbers on the card, no frame, no border, no watermarks.
```
- **Nhận xét kiểm tra:** Đạt chuẩn. Bàn tay đủ đúng 5 ngón rõ giải phẫu vươn ra từ ống tay áo cam vá chộp lá bài đỏ son, vệt tốc độ gọn, nền phẳng `#f3e6c8`, không chữ/khung.

### 7.8 `art/concept/la/dom.png` — Chiêu Dỏm (1:1, 1024×1024)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `phong-cach-a.png`; PNG 1024×1024)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
1:1 square stylized game card illustration matching the exact art style, thick dark ink outlines (#1d1a26), flat two-step cel-shaded colors, and minimal shading of the reference image. Completely flat solid warm parchment background (#f3e6c8), no scenery, no border, no frame, no vignette. One single large bold subject centered cleanly at a bold diagonal across the frame for instant readability even at 120px icon size: a hilariously shoddy ancient martial arts sword with a crooked bent, chipped dull-grey metal blade snapped clean in the middle and clumsily splinted back together with messy crisscrossing hemp rope (#e9a52b) and two small uneven wooden stick splints, with a crooked brass guard and a sad drooping vermilion-red (#c8352b) tassel dangling from the pommel. Bold comical silhouette, high contrast, strictly no text, no letters, no symbols, no frame, no border, no watermarks.
```
- **Nhận xét kiểm tra:** Đạt chuẩn. Thanh kiếm mẻ gãy đôi được nẹp gỗ buộc dây thừng chằng chịt kèm tua đỏ rũ, bố cục chéo lớn đọc tức thì ở 120 px, không chữ/khung.

### 7.9 `art/concept/la/lung.png` — Mặt sau lá bài (khổ dọc 5:7, 860×1204)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `phong-cach-a.png`; tạo bản gốc 3:4 864×1152 rồi căn chuẩn tỷ lệ 5:7 860×1204 bằng `sips` để giữ đều biên đỏ 4 phía)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
5:7 vertical portrait stylized playing card back pattern matching the exact thick dark ink outlines (#1d1a26) and flat two-step cel-shaded traditional woodblock-comic art style of the reference image. Full-bleed rich vermilion red (#c8352b) background extending cleanly to all four edges (no white outer margin, no paper table background, no rounded card corners, no mockups—flat straight 2D print art filling the whole canvas). Perfectly symmetrical top-to-bottom and left-to-right ornamental design in warm parchment cream (#f3e6c8), golden ochre (#e9a52b), and deep ink (#1d1a26), centered with a comfortable even vermilion-red outer margin around the inner decorative line frame: stylized swirling traditional auspicious clouds framing a bold centered iconic closed thread-bound martial arts book emblem with mirrored cloud scrolls at the top and bottom and clean corner flourishes. Crisp flat colors, high contrast, readable even at small card size, completely symmetrical, strictly no text, no letters, no calligraphy characters, no numbers, no logos, no watermarks.
```
- **Nhận xét kiểm tra:** Đạt chuẩn tỷ lệ dọc 5:7 (860×1204), nền đỏ son `#c8352b` tràn đều, mây cuộn và cặp cuốn sách khâu chỉ đối xứng trên–dưới, không chữ/watermark. Ghi nhận nhỏ: ô nhãn bìa trơn trên cuốn sách phía dưới hơi lệch phải nhẹ so với cuốn phía trên (không ảnh hưởng khi thu cỡ lá bài).


---

## 8. Bộ 3 hình trang chủ & biểu tượng ứng dụng — Phong cách A

Tất cả đều đồng bộ phong cách A, tham chiếu trực tiếp `art/concept/phong-cach-a.png`, `art/concept/nhan-vat-nam-b.png` và `art/concept/nhan-vat-nu-a.png`, không chữ, không watermark.

### 8.1 `art/concept/trang-chu-ngang.png` — Ảnh bìa trang chủ khổ ngang (16:9, 1344×756)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `phong-cach-a.png`, `nhan-vat-nam-b.png`, `nhan-vat-nu-a.png`; PNG 1344×756)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
16:9 widescreen stylized game homepage hero illustration matching the exact Style A thick dark ink outlines (#1d1a26), two-step flat cel-shaded colors, warm golden-ochre (#e9a52b) sunset sky, and layered paper-cutout rocky mountain valley with swirling cream clouds from `phong-cach-a.png`. STRICT MANDATORY VERTICAL COMPOSITION ZONES (camera pulled back wide so every zone is respected):
- TOP 0% to 25% of image height: ONLY open warm golden-ochre sunset sky and a few light swirling cream clouds (completely empty of heads, hats, or tall mountain peaks, leaving clean sky space for a title banner).
- MIDDLE BAND 28% to 58% of image height: ALL TEN characters' heads and faces sit cleanly inside this middle band, all fully visible, unobstructed, and none cropped at the left or right edges.
- BOTTOM 60% to 100% of image height: ONLY lower torsos, wooden stools, the wide round wooden tea table (holding one blank weathered thread-bound manual, face-down red-backed playing cards, and small teacups), and simple rocky mountain-top ground (kept calm and uncluttered for foreground UI).
ALL TEN adult martial artists from `nhan-vat-nam-b.png` and `nhan-vat-nu-a.png` gathered around the round wooden tea table in a wide open semicircle, paired by sect left to right (each sect's slovenly deadpan male beside their poised, charming, modestly dressed adult female counterpart—all women mature over 25 in fully covered traditional attire):
1. Far left (Forest Green #3f7f5c): green woman with side-swept black hair, jade hairpin, modest green cheongsam over dark trousers, jade turtle shell & bamboo staff standing beside the sleepy potbellied green man with taped turtle shell & sandals.
2. Mid-left (Burnt Orange #c46a2d): orange woman with curly updo, spoon-and-fork hairpins, patched tunic & brass scale leaning slyly to peek sideways at a neighbor's hand beside the orange tooth-gap man with crooked metal pot helmet & dangling tin cans.
3. Center (Ivory White #e9e0cc & Teal): serene silver-haired jade-eyed woman in ivory-teal silk robe with acupuncture-needle hairpins & golden gourd standing behind the white-bearded old herbalist with askew round glasses, cartoon acupuncture needles on his forehead, and leaking gourd—one of them slyly hiding a red-backed playing card behind their sleeve.
4. Mid-right (Slate Blue #2f5d8a): glamorous blue teahouse mistress with flower updo hiding a knowing smile behind her open golden folding fan beside the deadpan blue man with white neck towel, toothpick, and chipped teapot glancing sideways suspiciously.
5. Far right (Vermilion Red #c8352b): poised red courier woman in conical straw hat, black braid, fitted red tunic, boots & bow-tied crate standing beside the sweating red courier man with holed conical hat, crooked crate & one sandal sneaking a playing card behind his back.
Playful deadpan mutual suspicion across the group, zero blood/gore, strictly no text, no letters, no calligraphy, no logos, no watermarks.
```
- **Nhận xét kiểm tra:**
  - Đủ trọn 10 đại hiệp (5 cặp nam–nữ đúng phái từ trái sang phải), khớp rất sát khuôn mặt, trang phục và phụ kiện của `nhan-vat-nu-a.png` và `nhan-vat-nam-b.png`; nữ kín đáo thần thái, nam mặt lạnh bựa (Lang Vườn nam & Giao Nhầm nam đều giấu lá bài đỏ, Trà Đá nữ che quạt cười, Trà Đá nam liếc nghi ngờ).
  - Kiểm tra dải bố cục: 100% khuôn mặt của cả 10 nhân vật nằm gọn trong dải ~33%–57% chiều cao (đúng yêu cầu 28%–58%); phần trung tâm phía trên 0%–32% hoàn toàn thoáng trời mây để đặt tên game; phần dưới 60% chỉ có bàn trà tròn, thân/chân và nền đất đá trống cho khung nhập.
  - Ghi nhận nhỏ: hai chóp núi đá ở sát mép trái–phải có vươn nhẹ vào dải 15%–25% (không chạm vùng giữa đặt chữ); nơ buộc thùng hàng nằm trên thùng của nam Giao Nhầm trong khi nữ Giao Nhầm ngồi trước thùng của mình. Không chữ rác, không lỗi tay, không watermark.

### 8.2 `art/concept/trang-chu-doc.png` — Ảnh bìa trang chủ khổ dọc di động (9:16, 756×1344)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `phong-cach-a.png`, `nhan-vat-nam-b.png`, `nhan-vat-nu-a.png`; PNG 756×1344)
- **Trạng thái:** Đã tạo xong (1/1 lần gọi mô hình, đạt)
- **Prompt:**
```text
9:16 vertical portrait stylized mobile game homepage illustration matching the exact Style A thick dark ink outlines (#1d1a26), two-step flat cel-shaded colors, warm golden-ochre (#e9a52b) sunset sky, and low distant paper-cutout mountain valley with swirling cream clouds from `phong-cach-a.png`. STRICT MANDATORY VERTICAL COMPOSITION ZONES (camera pulled back comfortably wide so NO character is cropped at the left or right edges, leaving safe margins on both sides):
- TOP 0% to 20% of image height: ONLY open warm golden-ochre sunset sky and a few small light cream paper clouds (keep all mountain peaks low below 25%, leaving the top 20% completely clean sky for a title logo).
- MIDDLE BAND 22% to 52% of image height: ALL TEN characters' heads and faces sit cleanly inside this 22%–52% band, arranged in TWO neat yearbook-style group photo rows with ZERO blocked faces and ZERO characters cut off at the left or right edges:
  * BACK ROW (standing upright, 5 adult women from `nhan-vat-nu-a.png` strictly left to right, heads around 24%–35% height, poised and modestly dressed): (1) Forest green #3f7f5c woman with side-swept black hair, jade hairpin, jade turtle shell & bamboo staff; (2) Burnt orange #c46a2d woman with curly updo & spoon-and-fork hairpins; (3) Ivory white & teal #e9e0cc woman with silver hair, jade eyes & acupuncture needle hairpins; (4) Slate blue #2f5d8a teahouse mistress with flower updo holding a golden folding fan with a subtle knowing smile; (5) Vermilion red #c8352b courier woman with conical straw hat, black braid & bow-tied crate.
  * FRONT ROW (seated neatly on low wooden stools directly in front of the back row, 5 slovenly deadpan adult men from `nhan-vat-nam-b.png` strictly left to right, heads around 39%–50% height so EVERY back-row face remains 100% unobstructed above their shoulders): (1) Sleepy potbellied green man with taped turtle shell & staff; (2) Grumpy tooth-gap orange man with crooked metal pot helmet, tin cans & balance scale; (3) White-bearded ivory herbalist with crooked spectacles, cartoon acupuncture needles on forehead & leaking gourd; (4) Deadpan blue man with white neck towel, toothpick, chipped teapot & fan; (5) Sweating red courier man with holed conical hat, crooked crate, one sandal/one bare foot, sneakily holding a red-backed playing card.
- BOTTOM 58% to 100% of image height: ONLY the round wooden tea table in front of the seated row (holding a blank weathered thread-bound manual, a stack of face-down red-backed playing cards, and small teacups) and expansive, simple, uncluttered sandy-rocky mountain-top ground extending smoothly to the bottom edge (clean lower space for mobile UI controls).
Playful deadpan mutual suspicion, zero blood/gore, strictly no text, no letters, no calligraphy, no logos, no watermarks.
```
- **Nhận xét kiểm tra:**
  - Đủ 10 người xếp đúng 2 hàng kỷ yếu (5 nữ đứng sau, 5 nam ngồi trước theo đúng thứ tự 5 phái), không một khuôn mặt nào bị che, không ai bị cắt ở mép trái–phải.
  - Kiểm tra dải bố cục: 25% phía trên hoàn toàn chỉ có trời hoàng hôn và mây giấy cắt (vượt chuẩn 20%); 5 khuôn mặt hàng sau nằm khoảng 34%–43%, 5 khuôn mặt hàng trước nằm khoảng 48%–56% (cằm hàng trước nhích nhẹ qua mốc 52% khoảng 3–4% nhưng vẫn nằm hoàn toàn phía trên mốc 58%); từ 60%–100% chỉ có bàn trà và mặt đất đá thoáng sạch cho khung giao diện di động.
  - Ghi nhận nhỏ: do ngồi chồm tới nên nam Rùa Núi không lộ bụng phệ, và nón nam Giao Nhầm không thấy lỗ thủng rõ như bản gốc; không có chữ rác, không lỗi tay, không watermark.

### 8.3 `art/concept/bieu-tuong.png` — Biểu tượng ứng dụng (1:1, 1024×1024)
- **Công cụ / mô hình:** `image-generator` (`gemini-nano-banana-3`, tham chiếu `nhan-vat-nam-b.png`, `phong-cach-a.png`; PNG 1024×1024)
- **Trạng thái:** Đã tạo xong (1/1 lần, đạt)
- **Prompt:**
```text
1:1 square minimalist stylized game app icon illustration matching the exact Style A thick bold dark ink outlines (#1d1a26) and flat two-step cel-shaded colors of the reference images, designed with ultra-bold simplified shapes so it remains instantly recognizable even when shrunk down to 48x48 pixels. Completely flat solid rich vermilion red (#c8352b) background extending cleanly to all four square edges (no border, no rounded corners, no gradient, no vignette, no extra scenery). Centered large extreme close-up portrait filling most of the frame: the deadpan East Asian martial artist with a neat high black topknot tied with a slate-blue (#2f5d8a) band, thick furrowed eyebrows, and sharp suspicious side-glancing deadpan eyes, holding up ONE crisp warm parchment-cream (#f3e6c8) playing card vertically right in front of the lower half of his face covering his nose-tip and mouth, pinched neatly at the bottom edge by a simple cartoon hand. The playing card has a bold dark ink (#1d1a26) outline and a single clean small golden-ochre (#e9a52b) stylized cloud icon in its center (strictly NO text, NO letters, NO numbers, NO calligraphy). Extra-thick clean ink contours, maximum contrast between the vermilion red background, warm cream card, dark hair, and deadpan eyes, strictly no text, no logos, no watermarks.
```
- **Nhận xét kiểm tra:** Rất đạt. Cận mặt đại hiệp búi tóc cao mặt lạnh tanh liếc nghi ngờ, giơ lá bài giấy kem họa tiết mây vàng che nửa miệng trên nền đỏ son `#c8352b` phẳng tràn biên, viền mực dày tương phản mạnh, đọc tức thì ở kích thước 48 px. Không chữ, không khung bo góc thừa, không lỗi tay, không watermark.
