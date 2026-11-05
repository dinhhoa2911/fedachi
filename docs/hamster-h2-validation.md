# H2.1 — Bằng chứng chuẩn bị duyệt, 2026-11-05

## Phạm vi và nguồn

Đọc AGENTS.md, TASKS.md, hợp đồng companion local; xác minh đúng nhánh
`hamster-companion`. Chủ dự án đã thử H1 thấy ổn, cho phép H2. Ghi nhận trong
hamster-h1-validation.md; không chuyển các ca Windows chưa được báo riêng
thành PASS. Phạm vi hiện tại chỉ H2.1, dừng trước H2.2–H2.5/H3/Keyboard Buddy.

Đã tìm ảnh trong toàn workspace, ngoài .venv/build/dist: không có ảnh gốc
Itachi riêng. `samples/itachi.petpack` có manifest và 13 PNG, không có ảnh
nguồn/tài liệu nguồn khác. Đã mở preview và thấy hamster vàng kem/bụng trắng,
mắt đỏ nâu, tai tròn, thân mũm mĩm phù hợp mô tả; cần chủ dự án xác nhận đúng
Itachi. Không suy từ tên file để tự thay bằng mẫu khác.

SHA-256 petpack trước/sau:
`6626254e274d6d659a6489c8102ed747beebe817b059709e7e95ad1fe5774ebc`.
PNG reference giữ đúng byte:
`e56d26deea75bef420830001cdd2976890cb4581ba1f0b3645936861a7ad4640`.
Không sửa alpha, retouch, sinh ảnh hoặc tạo pose mới. Chưa có xác nhận quyền
phát hành; preview cá nhân chỉ nằm trong build/ ignored, không phân phối ảnh.

## Bàn giao preview

- [Bản xem local tương tác](../build/hamster-h2-review/index.html): nền
  sáng/tối/caro, bật/tắt khung/anchor, xem 120/180/240 px.
- [Ảnh tổng quan đã render và xem](../build/hamster-h2-review/itachi-review-r1.png).
- [SVG tổng quan](../build/hamster-h2-review/contact-sheet.svg).
- [Đặc tả để duyệt](hamster-h2-design.md): nhận diện, sáu bố cục, kế hoạch
  frame/FPS, budget và các quyết định còn chờ.

Nếu cần tạo lại tại output mới (không ghi đè bản đang duyệt):

```powershell
.\.venv\Scripts\python.exe tools/build_hamster_review.py --reference-petpack samples/itachi.petpack --output build/hamster-h2-review-v2 --render
```

Không tải font hoặc gọi mạng: HTML dùng font hệ thống, SVG được render bằng
QtSvg đã có trong .venv. Qt offscreen không tự thấy font Windows ở máy này;
đã đăng ký Segoe UI vào process render từ font local, không cài/copy font.
Bản PNG sau đó đã được mở kiểm tra chữ tiếng Việt và đủ sáu ô không cắt.
HTML được kiểm tra cấu trúc, chưa có phiên kiểm thử browser tương tác riêng.

## Đối chiếu hợp đồng

256x256 / anchor [128,224] là đề xuất hợp lệ trong reader hiện tại, **không
phải thay đổi hợp đồng v1**. Base mới và mọi action phải cùng geometry;
fixture 180 và các gói cũ giữ nguyên. Tổng thiết kế 155 PNG / 38,75 MiB RGBA,
8 hoặc 12 FPS; loop và thời lượng đúng catalog. Chưa có frame sản xuất nên
không khẳng định PNG alpha/cache/hoạt ảnh thực hoặc mask native đã đạt H2.

Thời điểm bàn giao: H2.1 **BLOCKED — chờ duyệt ngoại hình/đạo cụ**, không tự
DONE từ sơ đồ. Ảnh gốc riêng còn thiếu nếu chủ dự án yêu cầu đối chiếu thêm.
H2.2–H2.5 vẫn TODO. Player/mask/runtime/profile/thư viện và ZIP v1 không đổi.

Kiểm tra H2.1: source hash/PNG bytes, đủ sáu action, geometry/budget/loop,
SVG parse/render và kiểm tra trực quan PNG. Không chạy lại toàn suite app
vì chưa sửa runtime; các kết quả H1 trước đó giữ là lịch sử.
[Báo cáo kiểm tra và hash preview](measurements/hamster-h2-review.json):
PASS cho cấu trúc SVG/HTML, budget/catalog, ảnh nguồn và hash runtime H1
không đổi. Byte/alpha frame H2 và trải nghiệm hoạt ảnh chưa có để kiểm tra.
