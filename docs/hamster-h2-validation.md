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

## Sửa Drink Break — 2026-11-07

Yêu cầu mới cho phép sửa/kiểm tra bộ H2 hiện có trên nhánh
`hamster-companion`. Các mục H2.1 phía trên là lịch sử. Khi bắt đầu, Git có
hai nguồn chưa track: `samples/itachi-h2-companion/` và
`samples/itachi-h2.petpack`; không thay hoặc tự đưa chúng vào commit.
Bộ companion nằm trong thư mục con `itachi-companion`, khác ZIP manifest v1.
Không thử nhập companion vào importer ZIP v1 vì hợp đồng chưa hỗ trợ.

### Thay đổi và bản thử

- `domain/hamster_actions.py`: Drink Break loop, ba lượt; Tiny Kiss giữ
  không loop, một lượt. `packages/companion.py` tính thời lượng từ
  `passes × số frame / FPS`, không hardcode ba giây cho mọi bộ ảnh.
- Hợp đồng `hamster-action-contract.md` cập nhật tương ứng. Validator vẫn
  từ chối manifest có loop sai catalog, không âm thầm sửa khi nạp.
- Xuất bản riêng `build/itachi-h2-drink-3-loops`: chỉ manifest Drink Break
  đổi `loop: false` thành `true`; toàn bộ 67 PNG khớp SHA-256 với nguồn.
  Không sửa ảnh/alpha, file petpack, settings/thư viện thật hoặc renderer.
- `tools/prepare_h2_drink_preview.py` tái lập bản xuất vào thư mục **mới**;
  từ chối ghi đè. Bộ nguồn cũ loop false không nạp trực tiếp với catalog mới.

Máy hiện tại thiếu Python 3.11 mà `.venv/Scripts/python.exe` tham chiếu
(lệnh đó FAIL). Đã dùng Python 3.13 cài sẵn với PySide6 6.12.0 trong
site-packages hiện có; không cài dependency hoặc sửa `.venv`.

```powershell
$env:PYTHONPATH = 'src;.venv/Lib/site-packages'
$env:QT_QPA_PLATFORM = 'windows'
# Dùng output mới nếu thư mục bản thử đã tồn tại:
py -3.13 tools/prepare_h2_drink_preview.py --source samples/itachi-h2-companion/itachi-companion --output build/itachi-h2-drink-3-loops-v2
py -3.13 -m pet_app.main --companion-dir build/itachi-h2-drink-3-loops --profile-dir build/h2-drink-preview-profile
```

### Kiểm tra đã chạy

| Kiểm tra | Kết quả |
| --- | --- |
| Domain/metadata: chuỗi ba vòng đầy đủ, request lặp không reset, kéo/cancel, loop sai bị từ chối | PASS |
| Export: giữ nguyên nguồn/PNG, từ chối ghi đè | PASS |
| Qt native: kích hoạt menu, ba vòng rồi idle, đổi sang Kiss/sleep, kéo hủy | PASS |
| `py -3.13 -m unittest discover -s tests -p 'test_companion*.py' -v` | 21 PASS; native 75 lượt vẽ đầu đầy đủ, 144 OS hit-test đúng |
| Suite đầy đủ trước khi thêm test export | 125 test: 123 PASS, 1 FAIL, 1 SKIP (symlink) |
| Chạy riêng `test_native_render_qt.py` để kiểm tra lại lỗi suite | FAIL như suite: 6/1296 OS hit-route sai; 153 lượt vẽ đầu đầy đủ, 0 đổi mask trong paint |
| `--smoke-test` nền và `--companion-dir build/itachi-h2-drink-3-loops --profile-dir build/h2-drink-cli-profile --smoke-test` | PASS, native Windows |
| `compileall -q src tools/prepare_h2_drink_preview.py`, `git diff --check` | PASS |

Lượt kiểm tra riêng dùng PetWindow native, nạp bản H2 qua pipeline worker,
kích hoạt sáu hành động và cấp delta frame có kiểm soát: Wheel Run 6 s,
Drink Break 3 s, Nap Time 8 s, Pancake Pose 5 s, Tiny Kiss 1 s,
Desk Supervisor 6 s; tất cả về idle. Chuỗi Drink là `[0..7] × 3`, Kiss
`[0..7] × 1`. [Số liệu](measurements/hamster-h2-drink-three-loops.json).
Đây là kiểm tra lập trình với delta giả, không phải buổi dùng thử trực quan
hoặc phép đo độ mượt/thời gian thực. Hai smoke CLI thực sự dùng cờ nêu trên.

Lỗi native nền chưa được quy nguyên nhân; chạy riêng vẫn tái hiện. Không sửa
renderer/mask trong task nhịp Drink Break, không đảo trạng thái FIX-01 lịch sử
hoặc coi lỗi mới là đã xử lý. Log suite local: `build/drink-suite.log`.

### Còn chờ để chốt H2.5 và mở H3

H2.5 **BLOCKED**: cần chủ dự án duyệt chất lượng sáu hành động và kiểm tra
lại OS hit-test nền chưa đạt. H2.1–H2.4 giữ các điều kiện nghiệm thu nguồn/
chất lượng chưa có bằng chứng xác nhận; không tự suy việc có file là duyệt ảnh.

Trên Windows, thoát các bản app khác rồi chạy lệnh preview phía trên:

1. Chọn từng hành động, xem trên nền sáng/tối; thử 120/180/240 px, hai hướng,
   kiểm tra cắt đạo cụ, rung anchor, alpha và vùng nhận chuột. Nền caro/phiên
   duyệt ảnh riêng còn chưa thử trong phiên này.
2. Chọn Drink Break một lần: thấy ba vòng trong khoảng ba giây rồi Idle.
   Kéo ở vòng thứ hai hoặc chọn hành động khác phải ngắt ngay.
3. Tiny Kiss chỉ một lượt; Wheel Run tại chỗ. Kiểm tra pause/ẩn/hiện không
   nhảy thời gian, menu và kéo không giành focus.
4. Ghi nhận chất lượng sáu clip và các lỗi còn thấy; chưa đánh dấu kiểm tra
   người dùng PASS. Sau nghiệm thu H2.5 mới tiếp tục H3.1–H3.3 theo TASKS.md.

Không build portable trong phiên này; bản 0.4.1 cũ không có thay đổi này.

## Xác nhận H2.5 — 2026-11-07

Chủ dự án: “cho drink break có thể lặp lại. duyệt H2.5 và tiếp tục H3”.
Ghi nhận H2.5 DONE theo duyệt cá nhân này; chấp nhận bộ H2 hiện có để triển
khai H3. Không suy xác nhận này thành PASS riêng cho mọi mục alpha/DPI/
focus hoặc lỗi OS hit-test nền đã báo. Lỗi 6/1296 vẫn giữ để theo dõi riêng,
không làm mất hiệu lực quyền tiếp tục H3 của chủ dự án.

Drink Break giữ ba vòng mỗi lần chọn, có thể chọn lại ngay khi về idle;
lịch tự động H3 có thể chọn lại sau cooldown. Chọn cùng clip khi đang phát
giữ elapsed để tránh reset timeline; không đổi thành uống vô hạn.
