# Giang Hồ Chém Gió

Game kiếm hiệp hài hước trên web cho 3–5 người, có năm trò. Trò chính là ván bài 10–15 phút, cả bọn luyện chung một cuốn bí kíp dỏm: chém gió để sống, bóc phốt để thắng.

**[Chơi ngay](https://giang-ho-chem-gio.quan-van.workers.dev)**: mở bằng điện thoại hay máy tính đều được, không cần cài đặt hay đăng ký.

![Mười nhân vật của năm môn phái quanh bàn trà](art/concept/trang-chu-ngang.png)

## Cách chơi

1. Mỗi người có 4 lá ngẫu nhiên và 1 **Hộ Tâm Đan**. Phần còn lại úp giữa bàn làm bí kíp, có lẫn vài trang **Tẩu Hỏa Nhập Ma**.
2. Tới lượt thì ra chiêu nếu muốn, rồi rút một trang bí kíp.
3. Ra chiêu là úp một lá bất kỳ và hô tên một chiêu. Lá đó có thể đúng là chiêu ấy, hoặc bạn đang chém gió.
4. Cả bàn có 8 giây để **bóc phốt**. Bóc trúng thì người ra chiêu rút phạt một trang, bóc trật thì người bóc rút phạt.
5. Rút trúng Tẩu Hỏa Nhập Ma mà hết Hộ Tâm Đan là nổ. Người cuối cùng còn ngồi ở bàn trà thắng.

Đủ các chiêu và trường hợp khó: [Luật chơi](docs/luat-choi.md).

### Bốn trò khác

Chủ bàn đổi trò ở phòng chờ, cả bàn giữ nguyên nhân vật.

- **Lắc Chén Nói Dóc** (5–10 phút): mỗi người giấu 3 viên xúc xắc, lần lượt hô cả bàn có ít nhất bao nhiêu con. Người sau phải hô cao hơn hoặc bóc phốt. Sai thì mất 1 viên, hết viên thì rời bàn.
- **Nội Gián Trà Quán** (7–10 phút): ai cũng nhận một từ bí mật, riêng một người nhận từ gần giống. Mỗi người tả 2 câu rồi cả bàn bầu xem ai là nội gián.
- **Lôi Đài Tỷ Võ** (3–5 phút): mỗi hiệp chọn kín vận công, đỡ, đánh hay tuyệt chiêu, rồi tất cả ra đòn cùng lúc. Người cuối cùng còn đứng thắng.
- **Luân Lưu Chém Gió** (5–8 phút): người sút hô một hướng, rồi chọn kín hướng sút thật. Thủ môn chọn hướng bay, khán giả đoán lời hô thật hay xạo.

## Có gì trong game

- Mở bàn rồi gửi link mời, hoặc vào một bàn đang mở. Bàn kín thì chỉ ai có link mới vào được.
- Thiếu người thì thêm người máy.
- Mười nhân vật 3D thuộc năm môn phái, có màn ra mắt riêng và bốn kiểu nổ.
- Trò chuyện trong bàn, xem lại cẩm nang bất cứ lúc nào.
- Chơi bằng cảm ứng, chuột, bàn phím hoặc tay cầm.

| Việc | Bàn phím | Xbox | PlayStation |
| --- | --- | --- | --- |
| Di chuyển | Mũi tên | Cần trái, nút hướng | Cần trái, nút hướng |
| Chọn | Enter | A | ✕ |
| Lùi | Esc | B | ○ |
| Trò chuyện | T | X | □ |
| Cẩm nang | H | Y | △ |
| Chọn nhanh | 1–9 | | |
| Tắt tiếng | M | | |

## Chạy trên máy

Cần Node 22.18 trở lên và pnpm.

```sh
pnpm install
pnpm build
pnpm start
```

Mở `http://localhost:5180`. Máy chủ in ra địa chỉ để điện thoại cùng Wi-Fi vào chơi.

| Lệnh | Việc |
| --- | --- |
| `pnpm dev` và `pnpm dev:web` | Máy chủ và web tự nạp lại khi sửa |
| `pnpm test` | Kiểm thử luật, phòng chơi, lời văn |
| `pnpm typecheck` | Kiểm tra kiểu |
| `pnpm mau` | Nén mẫu 3D từ `art/blender/glb` rồi đưa sang web |
| `python3 tools/mo_phong.py` | Mô phỏng luật |

Xem riêng từng cảnh 3D: chạy `pnpm dev:web` rồi mở `/tools/xem-canh/`. Thêm `?n=5&nan=2&hung=1&dang=0&gioi=nu` để đổi số người, nạn nhân, hung thủ, dáng, nam hay nữ.

## Đưa lên Cloudflare

Một Worker phục vụ cả web lẫn máy chủ. Mỗi bàn là một Durable Object, thêm một cái giữ danh sách bàn đang mở.

1. Đổi `name` trong `wrangler.jsonc` nếu muốn tên khác.
2. Sửa `VITE_GOC` trong `.env.cloudflare` thành địa chỉ Worker của bạn.
3. Chạy `pnpm wrangler login`, rồi `pnpm deploy:cloudflare`.

Đẩy bản mới sẽ làm mất các ván đang chơi. Muốn đặt thêm bản web ở tên miền khác mà dùng chung máy chủ này thì dựng web với `VITE_MAY_CHU=wss://<địa chỉ Worker>`, rồi khai tên miền đó (cả `https://`) vào biến `WEB` của Worker trên trang quản trị Cloudflare.

## Mã nguồn

- `src/luat`: luật, nhịp ván, người máy. Máy chủ và web dùng chung.
- `src/may-chu`: phòng chơi và kết nối, chạy được bằng Node hoặc Cloudflare Workers. Máy chủ giữ bài, mỗi người chỉ nhận phần mình được thấy.
- `src/web`: giao diện React; `src/web/san-khau` là sân khấu 3D bằng three.js.
- `art/blender`: mẫu, chuyển động và phim dựng thử trong Blender. `art/concept`: tranh định hướng.
- `docs/thiet-ke.md`: [bản thiết kế](docs/thiet-ke.md).

## Bản in giấy

[Bộ bài in thử](in-thu/bo-bai.pdf): in A4, tỉ lệ 100%. Trang 1–5 là mặt trước, trang 6 là mặt sau (in 5 lần). Giấy mỏng dễ nhìn xuyên, nên lồng bao bài kèm một lá bài cũ.
