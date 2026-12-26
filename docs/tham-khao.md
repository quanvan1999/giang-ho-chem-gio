# Tham khảo hình ảnh & dàn dựng — Giang Hồ Chém Gió

Tổng hợp các nguồn đã mở và kiểm tra trực tiếp cho giai đoạn chọn phong cách hình ảnh (không tải hay lưu hình nguồn ngoài vào repo).

## (a) Nhân vật 3D đầu to có viền mực, màu phẳng chạy thời gian thực

- **Drei `Outlines` (React Three Fiber)** — https://drei.docs.pmnd.rs/abstractions/outlines  
  Học cách bật viền vỏ lộn ngược (inverted hull) trực tiếp trên mô hình WebGL với tùy chọn `screenspace` để độ dày nét mực giữ ổn định trên cả màn hình điện thoại lẫn máy tính.
- **Three.js `OutlineEffect.js` (mã nguồn chính thức)** — https://github.com/mrdoob/three.js/blob/dev/examples/jsm/effects/OutlineEffect.js  
  Học cách vẽ lớp viền cho nhân vật có xương (`SkinnedMesh`) ngay trong vòng render nhẹ thay vì dùng bộ lọc hậu kỳ nặng, phù hợp cho 5 nhân vật dùng chung một bộ xương trên web.
- **Sketchfab Blog — *Art Spotlight: Here, at Last*** — https://sketchfab.com/blogs/community/art-spotlight-here-at-last/  
  Học cách dùng dữ liệu đỉnh (vertex data), chỉnh hướng pháp tuyến và vẽ nét mảnh bên trong (inlines) để mô hình 3D xoay thời gian thực vẫn giữ cảm giác minh họa 2D rõ nét.
- **80 Level — *3D Models of Ranma & Akane That Look 2D*** — https://80.lv/articles/can-you-guess-if-these-models-of-ranma-akane-from-ranma-1-2-are-2d-or-3d  
  Học cách chỉnh pháp tuyến khuôn mặt kết hợp mặt nạ tô màu phẳng tối giản để ánh sáng không tạo bóng lốm đốm, giữ nét mặt lạnh dễ đọc khi máy quay lướt gần.

## (b) Nền giấy cắt, tranh dân gian Việt Nam và thủy mặc trong không gian 3D

- **Wikipedia — *Đông Hồ painting* (Tranh dân gian Đông Hồ)** — https://en.wikipedia.org/wiki/%C4%90%C3%B4ng_H%E1%BB%93_painting  
  Học cách phối viền khắc đen đậm trên nền giấy điệp ấm với các mảng màu tự nhiên dứt khoát (đỏ son, vàng nghệ, trắng ngà) để tạo chất châm biếm dân gian Việt Nam thay vì nét hoạt hình đại trà.
- **Game Developer — *Tengami: The Art of a Folding World*** — https://www.gamedeveloper.com/programming/tengami-the-art-of-a-folding-world  
  Học cách xếp nhiều lớp giấy phẳng theo chiều sâu trong không gian 3D kiểu sách dựng hình, giúp nền núi và mây nhẹ máy mà vẫn có hiệu ứng thị sai đẹp khi máy quay bay từ sân ra mắt sang bàn trà.
- **bentoBAUX — *Forgotten Colors: Capturing Sumi-e in 3D*** — https://bentobaux.github.io/posts/forgotten-colors-capturing-sumi-e-in-3d/  
  Học cách bỏ chiếu sáng tả thực để dùng chuyển sắc không chiếu sáng (unlit gradients) và mở rộng phong cách thủy mặc ra ngoài đen–trắng bằng bảng màu điểm nhấn theo cảm xúc từng cảnh.
- **80 Level — *Bringing Sumi-E Dragon Art Into 3D With Blender*** — https://80.lv/articles/amazing-japanese-ink-style-3d-dragon-model-created-using-blender  
  Học cách kết hợp hình khối dựng từ Blender với độ đậm nhạt nét cọ mực để giữ khối 3D rõ ràng mà không mất cảm giác vẽ mực truyền thống.

## (c) Màn ra mắt nhân vật và cảnh hạ gục ngắn, hài trong game nhiều người

- **FrameSprite — *How can a victory animation read clearly without covering results UI?*** — https://www.framesprite.com/guides/victory-sprite-celebration-ui-attention  
  Học cách khóa khung biên màn hình và cho nhân vật làm một động tác ra mắt ngắn rồi đứng giữ dáng chủ đạo, chừa vùng an toàn cho tên và khẩu ngữ 2D hiện lên rõ ràng trong 4 giây.
- **Game Developer — *Funny Games: Comedy (and Horror) through Gameplay*** — https://www.gamedeveloper.com/design/funny-games-comedy-and-horror-through-gameplay  
  Học cách tạo tiếng cười bằng nhịp dẫn chuyện nghiêm túc rồi phá nhịp đột ngột (setup – punchline), rất hợp để dựng bốn kiểu chết tông "hài mặt lạnh" kéo dài 4–6 giây.
- **Game Developer — *Game Design Lessons in Making an Among Us-like Game in 10 Days*** — https://www.gamedeveloper.com/design/game-design-lessons-in-making-an-among-us-like-game-in-10-days  
  Học cách dùng mã màu tách biệt rõ từng người chơi và cắt gọn hoạt ảnh loại người để ván đấu suy luận nhiều người giữ nhịp nhanh, không gây sốt ruột cho người xem.
- **The Guardian — *Gang Beasts – probably the funniest fighting game ever made*** — https://www.theguardian.com/technology/2014/jul/21/gang-beasts-funniest-fighting-game-ever-made  
  Học cách bọc các pha đối kháng và "hội đồng" trong dáng nhân vật đầu to vụng về cùng phản ứng hoạt hình phi bạo lực (khói, sao, té ngửa) để cả người bị loại cũng bật cười.
