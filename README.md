# Kho Game F2P

Trang tĩnh. Mỗi game là một thư mục trong `games/`, danh sách game lấy từ `games.json`.
Trang chủ, trang thể loại, trang 404, `sitemap.xml` và ảnh bìa WebP đều do `build.py` tạo ra, không sửa tay.

## Thêm game mới (3 bước)
1. Tạo thư mục `games/<ten-game>/` chứa `index.html` (và `assets/` nếu có) cùng ảnh bìa `cover.png` (tỉ lệ 16:9, ví dụ 800x450).
2. Thêm một mục vào **đầu** `games.json` (game đầu danh sách hiện đầu trang chủ). Các trường:

   | Trường | Bắt buộc | Ý nghĩa |
   |---|---|---|
   | `slug` | có | tên thư mục, không dấu, ví dụ `linh-thu-ky` |
   | `title` | có | tên game |
   | `genre` | có | thể loại hiển thị, ví dụ `3D · Hành động nhập vai` |
   | `genre_en` | có | thể loại tiếng Anh cho Google, ví dụ `Action RPG` |
   | `tags` | có | danh sách thể loại để lọc, ví dụ `["3D", "Nhập vai"]`. Thể loại có từ 2 game trở lên tự có trang riêng trong `the-loai/` |
   | `added` | có | ngày đưa game lên, dạng `2026-12-11`. Game mới trong 21 ngày có nhãn **MỚI** |
   | `updated` | không | ngày cập nhật lớn gần nhất. Trong 14 ngày có nhãn **VỪA CẬP NHẬT** |
   | `featured` | không | `true` để đưa game lên ô **Game nổi bật** đầu trang (không có thì lấy game đầu danh sách) |
   | `desc` | có | mô tả ngắn trên thẻ game |
   | `about` | có | đoạn giới thiệu dài cho Google |
   | `keywords` | có | từ khoá, ngăn cách bằng dấu phẩy |
   | `url` | có | `games/<ten-game>/`, hoặc địa chỉ web đầy đủ nếu game nằm nơi khác |
   | `cover`, `controls`, `credit` | không | ảnh bìa, cách điều khiển, nguồn hình ảnh |
   | `highlights`, `howto`, `who` | không | có đủ thì game được tạo trang “giới thiệu & cách chơi” |
3. Chạy `python3 build.py` (cần `pip install pillow` để tạo ảnh WebP), rồi commit và push. Cloudflare Pages tự đăng lại sau ít phút.

`build.py` báo lỗi rõ ràng nếu thiếu trường, sai ngày hoặc không thấy ảnh bìa.

Trong game, dùng đường dẫn tương đối (ví dụ `assets/hinh.png`), không dùng `/assets/...`.

## Triển khai
Cloudflare Pages: kết nối repo này, Build command để trống, Output directory là `/` (thư mục gốc).
Mỗi nhánh khác `main` được Cloudflare đăng thành bản xem thử riêng, không ảnh hưởng web thật.
`_headers` cho trình duyệt giữ ảnh, mô hình 3D, âm thanh 4 giờ để vào lại game nhanh hơn.

## Bản quyền hình ảnh
- Ngọn Đèn Rừng Sương: Ninja Adventure Asset Pack — Pixel-boy & AAA, giấy phép CC0.
- Linh Thú Ký: hình ảnh từ dự án Tuxemon và cộng đồng (CC BY-SA 4.0 / CC BY / CC0), danh sách tác giả tại `games/linh-thu-ky/credits.html`.
- Các game 3D: xem `credits.html` trong thư mục từng game.

## Tìm kiếm & quảng cáo
- Trang chủ có ô tìm kiếm (gõ không dấu cũng được, phím `/` để nhảy vào ô) và nút lọc thể loại. Đường dẫn dạng `/?the-loai=3D` hoặc `/?q=rong` mở sẵn bộ lọc.
- Quảng cáo: mã nhà xuất bản AdSense (`ca-pub-...`) nằm trong biến `CLIENT` của `ads.js`, kèm file `ads.txt`. Ô quảng cáo là các thẻ `<div class="ad-slot">`.
