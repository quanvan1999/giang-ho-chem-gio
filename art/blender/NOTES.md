# Phần Blender: ghi chú bàn giao

Mọi hình khối, màu, xương, chuyển động đều sinh từ mã Python trong thư mục này. Không dùng mẫu, texture hay hình ngoài.

## Chạy lại

```bash
bash art/blender/lam.sh
```

Một lệnh, làm lần lượt: kiểm phim, 3 ảnh, `chuyen-canh.mp4`, `canh.blend`, `glb/`, nạp lại glb để kiểm. Chặng nào hỏng thì dừng ngay và in nhật ký.
Chạy riêng một chặng: `bash art/blender/lam.sh kiem` (hoặc `anh`, `phim`, `blend`, `glb`). Hai chặng chỉ chạy khi gọi tên: `ne` (giải lại đường tay né người) và `nu` (xuất và kiểm năm glb nữ).
Cần Blender 5.3 và ffmpeg. Blender ở chỗ khác thì đặt biến `BLENDER`, số tiến trình song song đặt biến `MAY` (mặc định 3).

| Tệp | Việc |
|---|---|
| `khoi.py` | khối cơ bản thuần numpy, vỏ mực. `CHI_TIET` 1 cho web, 2 cho ảnh và phim |
| `xuong.py` | bộ xương chung, tư thế sang ma trận, chân tay tự gập, lò xo dư âm |
| `nhan_vat.py` | một hàm dựng cả năm phái, khác nhau ở bảng `PHAI` và phụ kiện |
| `dong_tac.py` | mọi clip, bảng khoá theo khung (24 hình/giây) |
| `san_khau.py`, `canh.py` | núi, sân ra mắt, bàn trà và toạ độ chỗ ngồi |
| `phim.py`, `lam_phim.py` | cung bay, nhịp, máy quay; nướng và render phim |
| `hinh.py`, `hieu_ung.py` | ba ảnh tĩnh; khói, bụi, tia nổ |
| `xo_xat.py` | clip xô xát ở bàn trà: hội đồng, súng, đấu kiếm. Tự nâng người khỏi đất, tự né đồ cầm khỏi đầu, ép hai lưỡi kiếm gặp đúng điểm |
| `kiem_xo_xat.py` | kiểm số các clip trên, không cần mở cảnh (khoảng 2 phút); có cả đầu, nón, nồi của đủ 10 x 10 cặp đấu kiếm |
| `do_xuyen.py` | thước đo bằng lưới thật: đồ cầm tay chìm vào chính người cầm bao sâu; hai cái đầu (kể cả vành nón, nồi) cách nhau bao xa. Các ngưỡng nằm ở đầu tệp |
| `ne_do.py`, `ne_do.json` | giải và cất đường bù của tay để đồ không lẹm vào người; xem mục "Đồ cầm tay né người" |
| `bang_ne.py` | bảng ảnh trước và sau từ hai thư mục glb |
| `kiem_dau.py`, `nam_b.py` | xem hai người đấu từ glb; bảng ảnh năm nam (`nam-b.png`) |
| `xuat_glb.py`, `kiem_glb.py` | xuất glb; nạp lại glb để kiểm |
| `kiem_phim.py`, `kiem_do.py` | kiểm phim: trượt chân, quay ngoắt, xuyên khối; kiểm đồ cầm tay xuyên thân mình ở mọi khung của mọi clip web dùng, năm nam |
| `kiem_clip.py` | nòng súng nằm ngang tới đúng khung bắn; nằm xuống không lún, không lơ lửng; `ra_mat*` không đông cứng nửa sau |

## GLB: quy ước

- 1 đơn vị = 1 m. Mặt nhìn **+Z**, trên là **+Y**. Gốc nằm giữa hai bàn chân. Nhân vật cao khoảng 1,4 m.
- Năm file phái và `dong-tac.glb` chung một bộ xương `khung`, tên xương giống hệt, nên clip chung áp thẳng.
- Clip giữ gốc tại chỗ. Web tự dời gốc.
- Lưới: `than`, `do_L`, `do_R` (đồ trên tay), và năm lớp mặt `mat_thuong`, `mat_nham`, `mat_giat_minh`, `mat_cuoi`, `mat_lem_muoi`.
- **Đổi mặt:** chỉ để một lớp mặt hiện (`visible`). Mới nạp thì cả năm cùng hiện, phải tắt bốn.
- Vật liệu:
  - `mau_phang`: màu ở `COLOR_0`.
  - `dai_lung`: màu ở `material.color`, đổi khi trùng phái.
  - `da_mat`: da đầu và mặt, màu ở `COLOR_0`. **Mới so với bản glb 16:41.** Nên cho `receiveShadow = false`, nếu không bóng vành nón và nồi làm bẩn mặt.
  - `vien`: vỏ mực lật mặt. Giữ `side: FrontSide`, dùng `MeshBasicMaterial`, không đổ bóng.

### Chỗ ngồi (toạ độ GLB: x, z; y = 0)

| Phái | Gốc nhân vật | Tâm ghế | `rotation.y` |
|---|---|---|---|
| rua-nui | 0, 0.925 | 0, 1.080 | 180° |
| giao-nham | 0.880, 0.286 | 1.027, 0.334 | −108° |
| lang-vuon | 0.544, −0.748 | 0.635, −0.874 | −36° |
| tra-da | −0.544, −0.748 | −0.635, −0.874 | 36° |
| dong-nat | −0.880, 0.286 | −1.027, 0.334 | 108° |

Bàn ở gốc toạ độ, bán kính 0,66, mặt bàn cao 0,42. Ghế cao 0,205. Bán kính đặt gốc 0,925 không đổi.

### Sân ra mắt

Tâm sân: x −6.20, z 0.35, bán kính 1,75, mặt sân cao **y 0.03**. Hàng ra mắt trong phim (x, z):
rua-nui −6.35, 0.55 · dong-nat −5.15, 0 · tra-da −3.82, −0.12 · lang-vuon −2.92, −0.10 · giao-nham −2.02, 0.

**Đã đổi so với bản glb 16:41** (cũ: tâm sân x −6.00; hàng x −6.10, −4.95, −4.05, −3.15, −2.20). `san-khau.glb` mới khớp số mới.

## Clip

Tính bằng giây. "Mốc" là lúc cần gắn tiếng, bụi hay đổi mặt.

### Trong `dong-tac.glb`, dùng cho mọi phái

| Clip | Dài | Lặp | Thế | Mốc |
|---|---|---|---|---|
| `dung_tho` | 3.00 | có | đứng | |
| `ngoi_tho` | 3.00 | có | ngồi | |
| `di_bo` | 0.75 | có | đứng | mỗi vòng tiến 0,60 m, tức 0,80 m/giây thì chân không trượt |
| `ngoi_xuong` | 1.50 | | đứng sang ngồi | mông chạm ghế 0.67 |
| `ra_chieu` | 1.17 | | ngồi | đập bài 0.42 |
| `giat_minh` | 1.42 | | ngồi | bật lên 0.21, đổi `mat_giat_minh` từ 0.08; rơi lại 0.42 |
| `cuoi` | 2.00 | có | ngồi | `mat_cuoi` |
| `mo_hoi` | 2.00 | có | ngồi | |
| `tau_hoa` | 4.50 | | ngồi | phồng 0.5 tới 1.9; **nổ 2.08**, đổi `mat_lem_muoi`; rơi xuống ghế 2.71 |
| `rut_sung` | 2.75 | | đứng | chĩa 0.75, nòng nằm ngang thẳng +Z suốt tới **bắn 1.08**; giật lên 28° ở 1.17; hạ hết 1.50; thổi khói 1.92 tới 2.33 |
| `trung_dan` | 3.75 | | đứng | trúng 1.08; nhìn xuống 1.79; **lưng chạm đất 3.00**, nảy lại 3.25 |
| `dau_kiem_thang` | 4.17 | | đứng | web dời gốc 1.25 tới 1.50; chém 1.42; tra kiếm 3.17 |
| `dau_kiem_thua` | 4.58 | | đứng | dời gốc và chém như trên; **đổ sấp chạm đất 3.88** |
| `khinh_cong` | 1.79 | | đứng | nam. Lấy đà 0; giậm chân phải 0.21; bật 0.25 tới 0.46; lướt tới 1.15; duỗi chân 1.38; **chạm đất 1.46**; lún sâu nhất 1.56; đứng thẳng 1.79 |
| `khinh_cong_nu` | 1.79 | | đứng | nữ, cùng mốc. Kiễng chân 0.25; xoay nghiêng trái 0.58, nghiêng phải 1.13, về thẳng 1.46; **mũi chân chạm đất 1.46**; hạ tay tới 1.79 |
| `nhao_vao` | 1.17 | | đứng | rời đất 0.33, web dời gốc từ đó |

Khinh công: gốc đứng yên, web dời gốc theo cung bay từ 0.25 tới 1.46. Người lao theo +Z nên xoay gốc về hướng bay. Gió thổi ngược đã nướng sẵn trong tóc, râu, tay áo, vạt.

Mốc khung không đổi so với bản đầu: ra_chieu 10, rut_sung 26, trung_dan 26 và 72, dau_kiem 30–36 và 93, tau_hoa 50.

### Xô xát ở bàn trà (`xo_xat.py`)

Bản chung trong `dong-tac.glb`; phái nào có bản riêng thì dùng bản riêng. Mốc theo giây. "Dời gốc" là việc của web, trong clip gốc đứng yên.

| Clip | Dài | Lặp | Mốc | Dời gốc |
|---|---|---|---|---|
| `phi_cuoc` | 1.417 | | gan bàn chân chạm 0.542, cách gốc 0,70 m; đáp đất 0.958 | nếu mục tiêu xa hơn: tới 0,20 m trong 0.27 tới 0.54 |
| `bi_da` | 1.708 | | lưng chạm đất 0.708; lộn xong 1.083 | theo −Z từ 0 tới 1.08; rời ghế trước 0.5 |
| `an_don` | 1.00 | có | trúng 0, 0.25, 0.50, 0.75 | |
| `dam` | 1.00 | có | chạm 0.125, 0.375 (tay, 0,40 m), 0.625 (đá, 0,33 m), 0.875 (gõ đầu, 0,50 m) | đứng cách nạn nhân 0,55 tới 0,60 m |
| `bi_ha` | 1.583 | | lưng chạm đất 0.75; nảy xong 0.958 | không; thân tự lùi 0,30 m |
| `phui_tay` | 1.792 | | về đúng `dung_tho` | |
| `ban_tai_ban` | 3.00 | | hiện súng 0.29; nòng ngang từ 0.583; **bắn 1.00**; giật đỉnh 1.083; thổi khói 1.80 tới 2.17; quay súng 2.3 tới 2.6; giấu súng 2.75 | |
| `trung_dan_ngoi` | 3.417 | | trúng 0; **lưng chạm đất 1.917**; chân gác ghế 2.29; tuột một chân 2.7 tới 3.05 | không; ghế phải đứng yên |
| `bat_chay` | 0.50 | | bay 0.25 tới 0.33; nối thẳng vào `chay` | từ 0.25; xoay hướng 0.12 tới 0.40 |
| `chay`, `chay_duoi` | 0.50 | có | | 2,0 m/giây về +Z thì chân không trượt |
| `rut_kiem` | 0.708 | | hiện kiếm 0.29; nối thẳng vào `dau_a`, `dau_b` | |
| `dau_a`, `dau_b` | 5.00 | | xem dưới | không |

Đầu nòng lúc bắn: cách gốc 0,51 tới 0,55 m về +Z, cao 0,65 tới 0,71 m.

**Đấu kiếm.** Chạy `dau_a` và `dau_b` cùng lúc. B đứng ở +Z 1,10 m của A, quay ngược 180°. Toạ độ dưới theo trục A (x, cao, +Z).

| Lúc | Việc | Điểm toé lửa |
|---|---|---|
| 0.417 | chạm kiếm | 0, 0.98, 0.62 |
| 0.792 | chạm kiếm | 0.12, 0.72, 0.46 |
| 1.167 | chạm kiếm | 0, 0.66, 0.62 |
| 1.36 | B quét chân, A nhảy qua | |
| 1.50 | chạm kiếm | 0.02, 0.98, 0.64 |
| 1.792 | chạm kiếm sau khi A xoay một vòng | 0.10, 0.80, 0.62 |
| 2.083 tới 2.50 | ghì kiếm, bật ra 2.58 | 0, 0.93, 0.55 |
| **2.833** | A đâm; rút 3.58 | |
| 4.29 | thân B chạm đất | |
| 4.583 | A tra kiếm: giấu kiếm A, hiện lại `do_R` | |

Lưỡi kiếm luồn qua nách trái của B, nên **đặt máy phía +X của A** mới giống bị xiên. B ngã ra xa A, đầu tới khoảng 1,0 m sau gốc B.

Mặt gợi ý: `mat_giat_minh` cho `bi_da`, `an_don`, `trung_dan_ngoi`, người chạy, và B từ 2.833; `mat_lem_muoi` cho `bi_ha`.

Từ lúc áp vào tới lúc bật ra, A và B ngả đầu, ngả thân ra sau để vành nón Giao Nhầm và nồi Đồng Nát không chạm đầu đối thủ. `kiem_xo_xat.py` đo bằng lưới thật, đủ 10 x 10 cặp nam nữ, khe phải từ 1 cm.

### Trong file từng phái

`dung_tho` 3.00 và `ngoi_tho` 3.00, đều lặp, có cách cầm đồ riêng. `ra_mat`, `ra_mat_2`, `ra_mat_3` đều 3.50; vào dáng xong vẫn thở và có một trò phụ (bảng dưới). `ngoi_xuong` mỗi phái một kiểu.

| Phái | `ra_mat` | `ra_mat_2` | `ra_mat_3` |
|---|---|---|---|
| rua-nui | Múa gậy khai chưởng: chân phải giậm 0.88, chân trái 0.92 | Đứng tấn ngủ gật: xuống tấn 0.75; gục 1.96, giật tỉnh 2.13, gục hẳn 3.17. Nên dùng `mat_nham` 1.5 tới 2.1 và từ 2.8 | Chống gậy ngắm mây: gậy chống đất 0.58; tựa vào gậy 1.25; đầu trôi theo mây tới 3.1 |
| dong-nat | Gõ nồi khai trận: chân 0.88; **gõ 0.92 và 1.25** | Gánh cả giang hồ: nhấc đòn 1.04; loạng choạng 1.42, 1.83; ưỡn ngực 2.33 | Soi hàng dưới nắng: nâng đĩa cân 0.92; đẩy nồi 1.50; gật 2.71 |
| lang-vuon | Giơ kim chỉ trời: kim lên đỉnh 0.92; vuốt râu 1.25 tới 1.83 | Bắt mạch gió: chìa tay 1.08; gật 2.21 và 2.63. Nên dùng `mat_nham` từ 1.3 | Uống nhầm thuốc: tu 0.67 tới 1.17; nấc 1.88 và 2.38; lảo đảo từ 2.6. Nên dùng `mat_giat_minh` từ 1.7 |
| tra-da | Rót trà từ trên cao: chân 0.83; nghiêng ấm **1.42 tới 2.50** (web vẽ dòng trà lúc này) | Quạt che nửa mặt: che 1.17; hạ quạt liếc 2.33 | Ngồi xổm nghe ngóng: thụp 0.54; tai trái 1.21; tai phải 2.58 |
| giao-nham | Ký nhận tại đây: chân 0.88; chìa giấy 1.00 | Chạy mà không tới: guồng chân 0.3 tới 2.2; chống gối thở 2.83 | Ôm hàng bỏ trốn: liếc 0.29 và 0.79; ôm 1.13; rón rén 1.71, 2.17; đứng hình một chân 2.46 |

Trò phụ ở nửa sau (giây):

| Phái | `ra_mat` | `ra_mat_2` | `ra_mat_3` |
|---|---|---|---|
| rua-nui | mai tuột lệch 2.17, liếc ra sau 2.54, nhảy xốc lại 2.96 | (ngủ gật như trên) | gậy trượt 2.29, chống lại được 2.8 |
| dong-nat | nồi sụp che mắt 2.21, đẩy lên 2.83 | khuỵu gối 2.71, run run đứng lên 3.33 | (gật như trên) |
| lang-vuon | chọc nhầm kim vào tay mình 2.38, nảy người 2.46, giơ kim lại 3.21. Hợp `mat_giat_minh` 2.4 tới 2.9 | (gật như trên) | (lảo đảo như trên) |
| tra-da | trà nóng rớt trúng chân 2.08, giũ chân tới 2.58, đặt xuống 2.83 | phẩy quạt lia lịa 2.42 tới 3.25 | tê chân, chao qua lại 2.6 tới 3.4 |
| giao-nham | giũ giấy 2.04 và 2.25, thùng kéo ngửa 2.71, bật lại 3.17 | (thở dốc như trên) | chống chếnh trên một chân từ 2.6 |

Mỗi file phái còn có bản riêng của ba clip chung, cùng mốc:

- `trung_dan`: người nằm trên mai, trên thùng, trên bầu thuốc chứ không lún. Rùa dài 4.75 thay vì 3.75, nằm ngửa trên mai lắc lư từ 3.04.
- `dau_kiem_thua`: Rùa đổ **ngửa** (chạm đất vẫn 3.88), dài 5.58 thay vì 4.58, lắc lư từ 3.92. Bốn phái kia đổ sấp.
- `khinh_cong`: như bản chung, thêm cách giữ đồ: Rùa chĩa gậy như giáo, Đồng Nát giữ đòn cân khỏi quệt đất.

Bản chung của `trung_dan` và `dau_kiem_thua` vẫn lún nếu áp cho người đeo mai hay thùng; hãy dùng bản riêng.

| Phái | `ngoi_xuong` dài | Mông chạm ghế | Kiểu |
|---|---|---|---|
| rua-nui | 3.25 | 2.04 | ngoái nhìn ghế, hạ rất chậm, rơi nốt đoạn cuối, đầu thụt vào mai |
| dong-nat | 2.42 | 0.50 và 0.83 | thả phịch, nảy một cái, nồi sụp che mắt 0.88, đẩy lên 1.63 |
| lang-vuon | 3.17 | 1.67 | vịn gối, run run, vuốt râu |
| tra-da | 1.50 | 0.92 | hất vạt áo, ngồi nhẹ |
| giao-nham | 2.17 | 0.50 | thùng kéo ngửa ra sau 0.83, bật lại 1.50 |

### Gắn kiếm và súng

`dao-cu.glb` có `sung` và `kiem`, gốc toạ độ ở chỗ nắm. Thêm thẳng vào xương **`vat_R`**, không xoay, không dời, không phóng. Ẩn `do_R` trong lúc đó.
Cách này đúng vì `vat_L` và `vat_R` lúc nghỉ trùng trục thế giới. Bài kiểm glb giữ điều này. Các xương khác **không** như vậy, đừng gắn kiểu này vào `ban_tay_R`.

## Đồ cầm tay né người

Dáng gốc viết chung cho mọi phái, nên đồ của từng người (gậy, đòn cân, kim, quạt, ấm, hoá đơn, cả kiếm và súng) dễ lẹm vào thân, vào mặt. `ne_do.py` tính một đường bù nhỏ cho bàn tay ở từng khung rồi cất vào `ne_do.json`. Lúc xuất glb, đường bù được cộng vào clip.

- **Không sửa tay `ne_do.json`.** Đổi dáng, đổi hình đồ, đổi xương hay mốc thì chạy lại `lam.sh ne` (hoặc `MAY=3 <python của Blender> -B ne_do.py nam` rồi `nu`; thêm `rua,lang` và `dau_a,dam` để chỉ giải vài phái, vài clip). Mục nào còn đúng thì giữ nguyên. Sau đó xuất lại cả nam lẫn nữ.
- Clip chung nào có đường bù cho một phái thì **thành clip riêng trong file phái ấy**, cùng tên, cùng độ dài, cùng mốc. Web vốn ưu tiên clip riêng nên không phải đổi gì.
- Đồng Nát: thay vì bẻ tay, dây treo đĩa cân được cho dạt sang bên.
- Kiếm và súng không bị dời ở các khung khoá: ghì kiếm, đâm luồn nách, ngắm bắn. Ở năm mốc chạm kiếm, lưỡi vẫn đi qua đúng điểm toé lửa.

Phép kiểm (`kiem_do.py` cho nam, `kiem_nu.py <phái> dang` cho nữ) báo hỏng khi, ở bất kỳ khung nào của clip web dùng:

| Đo gì | Ngưỡng |
|---|---|
| đồ đang hiện chìm vào chính người cầm (trừ bàn tay, ống tay đang cầm; trừ lúc đã nằm đất) | 2 cm, nữ tính theo cỡ đã phóng 1,08 |
| đường bù đổi vận tốc | 3 cm và 23° mỗi khung bình phương |
| đường bù còn thừa ở khung đầu, khung cuối, nếu dáng gốc ở đó đã sạch | 6 cm và 29°, để nối clip không vung đồ |

Ảnh trước (trái) và sau (phải): `ne-do-1-cam-tay.png`, `ne-do-2-cam-tay.png`, `ne-do-3-nu.png`, `ne-do-4-ghi-kiem.png`, `ne-do-5-mep-clip.png`.

Đồ đang ẩn trên web không tính: `do_R` lúc cầm kiếm, cả `do_L` và `do_R` lúc cầm súng. Khung ẩn hiện nằm ở `KIEM_HIEN` và `SUNG_HIEN` trong `do_xuyen.py`; **web đổi lúc ẩn hiện thì phải đổi theo**.

## Số tam giác (gồm vỏ mực và một lớp mặt)

rua-nui 14.993 · lang-vuon 14.883 · dong-nat 14.384 · giao-nham 13.989 · tra-da 13.263. Bài kiểm glb báo hỏng nếu quá 15.000: hai người đầu đã sát trần, thêm gì phải bớt nấy.

## Năm nam, bản bựa

Theo `art/concept/nhan-vat-nam-b.png`. Bảng ảnh: `nam-b.png`. Xương, tên lưới, vật liệu, mốc clip không đổi. Đồ thêm nằm hết trong `than` (răng nằm trong `mat_*`), web không phải bật tắt gì.

| Phái | Thêm |
|---|---|
| rua-nui | áo ngắn hở bụng phệ, lòi rốn; hai chỗ băng keo trên mai; dép lê |
| dong-nat | nồi lệch hơn; răng sún ở mặt thường và mặt cười; hai lon và cái chảo ở hông |
| lang-vuon | kính lệch; chín cây kim trên đầu, mặt; hồ lô nứt, rỉ nước (giọt đứng yên) |
| tra-da | tăm ở khoé miệng, khăn vắt cổ, bụng hơi phệ |
| giao-nham | nón thủng, rách mép; mồ hôi trên trán, má; một chân dép, một chân đất |

`ra-mat.png`, `ban-choi.png`, `tau-hoa.png`, `chuyen-canh.mp4` và `canh.blend` vẫn là thân cũ. Chạy lại `lam.sh anh phim blend` nếu muốn đổi theo.

## Cái gì sang web được, cái gì không

- **Sang được nguyên:** khối, xương, clip, vỏ mực, màu đỉnh, năm lớp mặt. Dư âm tay áo, râu, thùng, nồi đã nướng sẵn trong clip.
- **Phải làm lại trên web:** bóng hai nấc (dùng `MeshToonMaterial` với dải 2 bậc, hoặc shader riêng), bụi, khói, tia nổ, dòng trà, chớp mắt, máy quay.
- **Không sang:** lò xo chạy trực tiếp. Khi nối hai clip bằng trộn, dư âm đổi hơi đột ngột; trộn 0,1 tới 0,2 giây là đủ che.
- Ảnh và phim dùng lưới dày hơn bản glb, nên đường viền trên web gãy góc hơn một chút.

## Phim `chuyen-canh.mp4`

1920x1080, 24 hình/giây, 288 khung, 12 giây, một cú máy không cắt. Rùa giậm chân (khung 23), cả hàng ra mắt, rồi từng người dùng khinh công ra bàn: bật khỏi sân, điểm nhẹ chân một cái giữa đường, đáp xuống ngay trước ghế.

| Ai | Lấy đà | Điểm chân | Chạm đất | Ghi chú |
|---|---|---|---|---|
| Trà Đá | 74 | 99 | 122 | |
| Đồng Nát | 90 | 115 | 139 | nồi sụp che mắt khi ngồi |
| Lang Vườn | 106 | 134 | 160 | |
| Giao Nhầm | 132 | 158 | 182 | bay lố ghế, trượt tới 191, quay mặt nhìn máy, lùi về từ 199, ngồi 224 |
| Rùa Núi | 186 | 215 | 243 | mông chạm ghế 246: bàn nảy lên, bốn người ngoảnh sang nhìn |

Số ở bảng là khung. Đổi nhịp thì sửa `NHIP`, `LO` và `MAY` trong `phim.py` rồi chạy lại `lam.sh kiem`.

`kiem_phim.py` báo hỏng khi: chân đang trụ trượt quá 8 mm mỗi khung, thân quay quá 24° mỗi khung, hoặc hai khối xuyên nhau quá 25 mm. Ngưỡng 25 mm vì khe giữa mép bàn và ghế chỉ 29 cm. Vạt áo phủ lên ghế của chính mình thì bỏ qua. Bài kiểm xuyên khối chạy cách một khung.

## Tham khảo

Chỉ để học, không chép hình, không lưu ảnh nào vào repo. Hướng hình lấy từ `art/concept/phong-cach-a.png` và `nhan-vat-a.png`.

- Cột đá vôi, thông, biển mây Hoàng Sơn: <https://www.travelchinaguide.com/attraction/anhui/huangshan/wonders.htm>, <https://www.chinahighlights.com/huangshan/yellow-mountain/sea-of-clouds.htm>
- Nón lá (số vòng nan, độ dốc): <https://en.wikipedia.org/wiki/N%C3%B3n_l%C3%A1>, <https://www.vietnamtourism.com/vi/non-la-chiec-non-hinh-non-cua-viet-nam-noi-lam-ra-no-va-cach>
- Mai rùa (5 vảy giữa, 4 cặp vảy bên, rìa 24 tấm): <https://ucmp.berkeley.edu/anapsids/testudines/testudinesmm.html>
- Dư âm và chồng nhịp: <https://en.wikipedia.org/wiki/Follow_through_and_overlapping_action>, <https://www.evl.uic.edu/ralph/508S99/follow.html>
- Quả bầu nậm: ba ảnh trên Wikimedia Commons (`Courge_encore_verte.jpg`, `Mate_gourd_(calabash)`, `Traditional_mate_set_calabash`).

Ngoài ba ảnh quả bầu, các trang trên mới được đọc phần chữ qua kết quả tìm kiếm, chưa xem ảnh gốc: lúc làm, Wikimedia từ chối vì quá tải.

## Nữ

Năm file `glb/{rua-nui,dong-nat,lang-vuon,tra-da,giao-nham}-nu.glb`. Tên xương, tên lưới, vật liệu và tên clip như file nam. Riêng nút `khung` có tỉ lệ **1,08** (nữ cao hơn): đừng đặt lại tỉ lệ nút này. `dong-tac.glb` dùng chung được; clip trong file nữ đè clip chung cùng tên.

Ảnh: `nu-tinh.png` (trước, chếch, nghiêng, sau, cận mặt) · `nu-mat.png` (thường, nhắm, giật mình, cười, lem muội) · `nu-dang-<phái>.png` (từ trên xuống: ba dáng ra mắt, ngồi xuống, `khinh_cong_nu`; 12 khung mỗi hàng).

### Chạy lại

Mã: `nu.py` (khối, mặt), `cau_nu.py` (dựng vào Blender), `dong_tac_nu.py` (clip). Tất cả chạy bằng `Blender -b --python-exit-code 1 -P <file> -- ...`:

| File | Tham số | Ra |
|---|---|---|
| `xuat_nu.py` | `<phái…>` | chỉ ghi `glb/*-nu.glb` |
| `kiem_nu.py` | `<phái> glb` rồi `<phái> dang` | cấu trúc, lún đất (mọi khung của clip riêng), tam giác, clip; đông cứng, trượt chân, đồ cầm tay lẹm vào người |
| `bang_nu.py` | `<thư mục> <tru\|mat> <phái…>` | bảng tĩnh, bảng mặt |
| `bang_dang_nu.py` | `<ảnh.png> <phái> <clip,clip…> [số khung]` | bảng dáng; clip chung viết `chung:<tên>` |

Mã phái: `rua dong_nat lang tra_da tieu_cuc`. `xuat_nu.py` lấy các clip xô xát từ `xo_xat.py`: sửa file đó, `dong_tac.py` hoặc `xuong.py` thì phải xuất lại nữ.

### Số tam giác (gồm vỏ mực; một lớp mặt thường / lớp mặt nặng nhất)

dong-nat 14.892 / 14.998 · giao-nham 14.771 / 14.877 · rua-nui 14.644 / 14.750 · lang-vuon 14.633 / 14.739 · tra-da 14.055 / 14.161.

### Ra mắt: 3,50 giây mỗi dáng. Mốc và lúc đổi mặt (giây)

Mọi dáng bắt đầu bằng mặt thường.

| Phái | Clip | Mốc | Đổi mặt |
|---|---|---|---|
| rua-nui | `ra_mat` | xoay gậy 0,29–1,25 · với sao 1,67 · giật hụt 1,96 · hái 2,13 · ngắm 2,58 · hất qua vai 3,21 | giữ mặt thường |
| | `ra_mat_2` | nhún 0,50 · đáp lên mai 0,88 · mai tự bò 1,92–2,92 · vỗ mai 3,00 và 3,17 | nhắm 1,17 · thường 2,83 |
| | `ra_mat_3` | che miệng 1,00 · ngáp tới 2,00 · gật gù 2,58 · choàng tỉnh 2,75 · vuốt tóc 3,08 | nhắm 0,75 · thường 1,83 · nhắm 2,25 · giật mình 2,67 · thường 2,88 |
| dong-nat | `ra_mat` | gõ 0,83 / 1,08 / 1,33 · mời khách 1,92–2,63 · búi tóc lệch 2,58 · sửa 3,13 | cười 1,83 · thường 2,50 |
| | `ra_mat_2` | đòn lên vai 0,79 · hất tóc 1,38 · thổi lọn tóc 2,58 | nhắm 1,00 · thường 1,42 |
| | `ra_mat_3` | nâng đĩa cân làm gương 0,83 · soi 1,00–2,38 · cụng trán 2,75 | cười 1,17 · thường 2,08 · nhắm 2,75 · thường 2,92 |
| lang-vuon | `ra_mat` | kim lên má 1,29 · chích gió 2,42 | nhắm 1,33 · thường 2,25 · nhắm 2,92 |
| | `ra_mat_2` | xoay tung 0,63–1,58 · hắt hơi 2,83 | nhắm 1,42 · thường 2,08 · nhắm 2,63 · thường 3,08 |
| | `ra_mat_3` | chấm 0,67 · nếm 1,25 · nháy mắt 2,21–2,58 · thuốc ngấm, giật nảy 2,88 | nhắm 1,17 · thường 1,54 · cười (= nháy mắt) 2,17 · thường 2,58 · giật mình 2,79 · thường 3,17 |
| tra-da | `ra_mat` | dòng trà 1,42–2,50 (trùng bản nam) · liếc 2,88 · gật 3,13 | nhắm 1,25 · thường 2,50 |
| | `ra_mat_2` | quạt che mặt 0,83 · khép 1,42–1,83 · chỉ nốt ruồi 2,17 · xoè lại 2,60–2,73 | cười 1,92 · thường 2,67 |
| | `ra_mat_3` | ngó 0,38 và 0,67 · nghiêng 1,13 · thì thầm 1,17–1,92 và 2,50–2,88 · đứng thẳng 3,08 | cười 1,17 · thường 1,92 · cười 2,50 · thường 2,88 |
| giao-nham | `ra_mat` | kéo nón 0,67 · ngẩng 1,25 · đưa hoá đơn 1,71 · xoè tay 2,71 · ngoắc 2,92 và 3,13 | cười 1,67 · thường 2,33 |
| | `ra_mat_2` | tung nắp thùng 0,50 · xoay 0,71–1,71 · nắp rơi khớp 1,92 · bị kéo ngửa 2,33 · sửa nón 3,33 | giật mình 2,08 · thường 2,67 |
| | `ra_mat_3` | hôn tay 0,75–1,08 · thổi 1,25–1,46 · chìa hoá đơn 1,92 · lắc 2,75 và 2,96 | nhắm 0,75 · cười 1,33 · thường 1,92 |

### Các clip riêng khác

- `dung_tho`, `ngoi_tho`: 3,00 giây, lặp.
- `ngoi_xuong`, dài / mông chạm ghế: rua-nui 2,17 / 1,25 · dong-nat 1,75 / 0,92 · lang-vuon 2,08 / 1,25 · tra-da 1,75 / 1,00 · giao-nham 1,92 / 1,00.
- `khinh_cong_nu` 1,79: mốc như bản chung. Có ở cả năm file, vì tà dài phải xoắn theo thân và đồ cầm tay phải tránh người.
- `trung_dan` 3,75 (rua-nui 4,75) và `dau_kiem_thua` 4,58 (rua-nui 5,58).
- Clip xô xát, chạy, nằm: tên, mốc và độ dài lấy nguyên từ `xo_xat.py`.

### Biết trước

- Lang Vườn ở mặt `mat_cuoi` là **nháy một mắt**, bốn người kia cười híp mắt.
- Mũi kiếm chìm dưới sàn khoảng 8 cm lúc quét ở `dau_a` khung 26. Sàn đục che hết.
- `nhao_vao`, `dau_kiem_thang`, `rut_sung`: web không dùng nữa nên không được né đồ và không được kiểm chỗ này.
- `nhao_vao`: lúc bật nhảy, gấu váy của Lang Vườn và Trà Đá gập nếp khoảng vài khung.
