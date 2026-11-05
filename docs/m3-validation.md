# Kiểm kê, bằng chứng và bàn giao M3

Mốc đang thực hiện: M3. Dừng trước M4. Không thay thư viện/settings cá nhân để kiểm thử; không sửa các gói cá nhân `itachi.petpack`/`chibi-companion.petpack`. Bằng chứng M1/M2 được giữ nguyên trong tài liệu tương ứng.

## Kiểm kê trước khi sửa

| Phần | Đã có từ M1/M2 | Khoảng trống M3 |
| --- | --- | --- |
| Menu | Đứng/đi/ngủ, tự đổi hành động, luôn nổi, kích thước, nhập/thư viện, về màn hình chính, thoát | Nhóm cài đặt, pause/resume, ẩn/hiện từ khay |
| Settings | x/y, size, on_top, selected_pet_id; tương thích cũ và CLI | automatic chưa được lưu; không thêm ẩn/pause vào settings lâu dài |
| Thời gian | monotonic và dt di chuyển tối đa 0,1 s | Paint dùng elapsed thời gian thực, có thể nhảy frame khi bị gián đoạn |
| Màn hình | availableGeometry, clamp theo tâm và primary fallback | Chưa theo dõi thêm/rút màn hình, thay vùng làm việc/DPI |
| Focus/chuột | NoFocus/WindowDoesNotAcceptFocus, alpha mask, kéo thủ công | Cần kiểm tra Windows trực tiếp và chính sách lock/sleep |
| Tài nguyên | Cache ảnh, nhả bộ cũ, decode QImage worker, QPixmap GUI | Chưa có số liệu CPU/RAM, timer còn chạy khi không cần, chưa có log xoay vòng |
| Thư viện | Nhập/chọn/xóa, staging, rollback, khóa ghi, close chờ worker | Giữ nguyên trong M3; chỉ sửa hồi quy nếu có bằng chứng |

Git ban đầu có AGENTS.md/TASKS.md do chủ dự án cập nhật và gói chibi-companion mới; không hoàn tác các thay đổi đó. PySide6 6.12.0 có trong .venv.

## Trạng thái bàn giao

| Task | Trạng thái | Bằng chứng và phần còn chờ |
| --- | --- | --- |
| M3.1 | DONE | Nhóm cài đặt cũ; lưu automatic; pause/ẩn là cờ tạm; khi hiện giữ pause; mở mới luôn hiện/chạy; thiếu khay không được ẩn, mất khay tự hiện. 3 test runtime và cuối phiên 9 test Qt điều khiển/cache pass. |
| M3.2 | DONE | Work-area logical theo giao/độ gần, tọa độ âm/gap, clamp/fit, screen hooks. 5 test placement/Qt signal pass. Clause thiếu phần cứng được ghi riêng: chưa thử nhiều màn hình/mixed-DPI thật. |
| M3.3 | BLOCKED | Đã có đồng hồ gap guard và xử lý power/WTS lock trên Windows; 1 test decoder + test handler/flags/mask/drag offscreen pass. Chưa có kết quả gõ trong editor, click-through, sleep/lock native thực nên chưa đạt nghiệm thu trực tiếp Windows. |
| M3.4 | DONE | Đo trước/sau bằng process API Windows, 120 s idle + 30 lần đổi bộ; giảm render dư, timer ngừng khi pause/ẩn; log có giới hạn và không chứa raw error. Giới hạn offscreen/pet mẫu được giữ rõ bên dưới. |
| M3.5 | BLOCKED | Cần chủ dự án dùng thử một buổi làm việc và xác nhận. Không tự đánh dấu PASS; không còn task code độc lập đủ điều kiện trong M3. Dừng trước M4. |

## Hành vi và kiểm tra tự động

- SessionClock chỉ tích lũy thời gian đang chạy, không lấy wall elapsed trực tiếp để vẽ. Gap >2 giây bị bỏ, dt tối đa 0,1 s. Pause đóng băng di chuyển/tự đổi/timeline, vẫn mở menu và kéo được; resume đặt lại mốc.
- Ẩn từ menu khay dừng animation timer; watchdog 5 s có thể khôi phục nếu mất khay. Hiện lại giữ pause trước đó. Không lưu hidden/paused/suspended, không tự ẩn khi mở app.
- automatic được lưu, settings cũ vẫn tương thích. Giữ --pet-dir và mọi chức năng thư viện M2. Đổi luôn nổi khi ẩn không làm tự hiện; reset về màn hình chính sẽ hiện lại.
- Placement dùng Qt logical availableGeometry, không nhân DPR. Reconcile khi topology/work area/logicalDPI/QWindow.screenChanged đổi. Có fit khi work area nhỏ hơn canvas. Không dùng bounding rectangle ảo chứa khoảng trống giữa màn hình.
- Native Windows đăng ký WTS cho phiên hiện tại, giải đăng ký trước khi đổi flag có thể tạo lại HWND và lúc đóng. Power/session flags riêng: wake không tự bỏ lock, unlock không bỏ pause người dùng. Không coi việc sang editor là lock. Offscreen không đăng ký API này; hỗ trợ native chưa được nghiệm thu.
- Tick chỉ yêu cầu update khi frame key đổi; ảnh/mask cache bị invalid bởi generation, state/frame, hướng hoặc size. Paint không đọc đĩa. Test đổi hướng/resize/nạp lại bộ và tick cùng frame pass.
- Log ở AppLocalDataLocation/logs/errors.log, 256 KiB/file và 2 bản cũ. Formatter chỉ nhận event code có sẵn và exception type, bỏ message/args/traceback/stack; test ghi secret giả không xuất hiện trong file. Read-only log directory không làm app sập. Log trên profile smoke nằm trong temp.

Lệnh suite hồi quy đã chạy trên `.venv`:

```powershell
$env:PYTHONPATH = 'src'
$env:QT_QPA_PLATFORM = 'offscreen'
.\.venv\Scripts\python.exe -m unittest discover -s tests -q
.\.venv\Scripts\python.exe -m compileall -q src tests tools
.\.venv\Scripts\python.exe -m pet_app.main --smoke-test
.\.venv\Scripts\python.exe -m pet_app.main --smoke-test --pet-dir src/pet_app/assets/sample-cat
.\.venv\Scripts\python.exe -m pet_app.main --smoke-test --pet-dir tests/missing-pet
Remove-Item Env:QT_QPA_PLATFORM
```

Suite: **89 test, 88 PASS, 1 SKIP** (không có quyền tạo symlink thật), 22,679 s tại lần chạy đầy đủ đầu tiên. Ba smoke subprocess đều exit 0; compileall pass. Log libpng trong ca payload hỏng và log_unavailable trong test permission là ca âm có chủ đích. Không có kết quả GitHub CI mới. Những kết quả M1/M2 cũ không bị xóa hoặc ghi đè.

Hậu kiểm bổ sung: mở menu sẽ đăng ký lại khay nếu shell trở lại và bật lại thao tác ẩn; không thêm polling thường trực khi đang hiện. Test khay trở lại đã pass. Suite đầy đủ cuối: **90 test, 89 PASS, 1 SKIP**, 23,089 s; ba smoke chạy lại exit 0 và compileall pass. 10 test domain/screens/system-events/diagnostics cũng pass trên Python hệ thống không có Qt, xác nhận các phần đó không import PySide6. Khác biệt số test được giữ theo thứ tự thực hiện.

## Đo tài nguyên trước khi tối ưu

Tool [measure_runtime.py](../tools/measure_runtime.py) dùng profile/temp library, chỉ pet mẫu 180px/37 PNG, không thay pet cá nhân. CPU = process_time/wall_time, **100% tương đương một logical CPU**, khác cách Task Manager có thể chuẩn hóa theo cả máy. RAM = GetProcessMemoryInfo Working Set/Private Usage (MiB), không phải chỉ Python heap. QPA offscreen, host chung, không phải benchmark môi trường khép kín.

| Đợt 5 giây | CPU trước | CPU sau, probe v2 | Paint trước → sau | Animation tick trước → sau |
| --- | ---: | ---: | ---: | ---: |
| Idle | 3,125% | 3,125% | 107 → 60 | 107 → 106 |
| Walk | 2,500% | 2,181% | 106 → 60 | 106 → 106 |
| Pause | Chưa có | 0,000% | — → 1 lần đóng băng | — → 0 |
| Hidden | 0,000% | 0,000% | 0 → 0 | 106 → 0 |

Các đoạn ngắn có nhiễu và độ phân giải process CPU hạn chế, nên **không kết luận CPU giảm theo tỷ lệ paint** hoặc hidden tuyệt đối không tiêu tốn tài nguyên. Watchdog khay thật được kiểm tra riêng; tool ẩn cửa sổ trực tiếp với cờ clock vì offscreen không có khay thật.

- Đo ổn định sau thay đổi: idle **120,0 s**, CPU trung bình **1,875%** một core, 2.532 tick / 1.441 paint, Private Usage **31,641–31,750 MiB**.
- 30 lần thay bộ sau warmup: Private Usage **31,742–32,586 MiB**, Working Set **46,797–47,547 MiB**, không tăng đơn điệu; không còn wrapper frame cũ theo weakref tại các mốc đo. Chưa thấy rò rỉ app trong phạm vi này; không suy ra không rò trong mọi tình huống.
- RAM không nhất thiết hạ ngay sau khi bỏ bộ cũ do allocator/cache/OS. Không dùng riêng quan sát đó để kết luận rò rỉ.
- Đợt đo đầu khai báo lại ctypes Structure mỗi lần lấy mẫu; pointer-type cache giữ các kiểu đó, tự làm tăng RAM của **bộ đo**. Đã chuyển type/API sang module-level (probe_version 2), đo lại; dùng v2 cho kết luận RAM. Không xóa hai file v1 để giữ lịch sử bằng chứng.

File số liệu:

- [m3-before.json](measurements/m3-before.json): baseline M2, trước khi sửa timer/render; probe v1.
- [m3-after.json](measurements/m3-after.json): đợt sau thay đổi đầu tiên, probe v1; không dùng để kết luận RAM app.
- [m3-after-stable.json](measurements/m3-after-stable.json): kết quả đã sửa bộ đo v2 ở trên.

Tạo phép đo riêng, không ghi đè bằng chứng đã có:

```powershell
$env:PYTHONPATH = 'src'
$env:QT_QPA_PLATFORM = 'offscreen'
.\.venv\Scripts\python.exe tools/measure_runtime.py --seconds 5 --long-seconds 120 --output docs/measurements/my-run.json
```

Đây là 120 giây với mẫu, không phải một buổi làm việc hoặc phép đo pet cá nhân nặng. Chưa đo native mixed-DPI/driver/GPU hoặc CPU/RAM cả ngày. Không tối ưu nén texture/atlas hay viết lại bộ phát khi chưa có bằng chứng cần thiết.

## Checklist Windows để chủ dự án thử

Không đặt QT_QPA_PLATFORM=offscreen khi thử trực tiếp. Chạy từ thư mục dự án:

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m pet_app.main
```

1. **Lưu cài đặt:** trong Cài đặt, đổi size/luôn nổi/tự đổi hành động; thoát/mở lại kiểm tra giữ đúng. Pet phải luôn hiện và không pause sau mở lại.
2. **Pause:** chọn đi, bật Tạm dừng; chờ 20–30 s, mở menu/kéo; không tự đi/đổi pose. Bỏ chọn Tạm dừng, không nhảy tới vị trí/frame xa.
3. **Ẩn/hiện:** thử cả khi đang chạy và đang pause; khay còn menu hiện lại/thoát. Nhấp đúp khay, hoặc Đưa về màn hình chính; pause phải giữ đúng. Chỉ khi có khay mới ẩn được.
4. **Focus/chuột (M3.3):** gõ liên tục trong editor khác khi pet đi/đổi frame/đổi hướng; không bị mất bàn phím. Nhấp vùng trong suốt phải đến app bên dưới; kéo vào vùng thân pet bình thường. Mở thư viện do bạn bấm thì được nhận focus.
5. **Sleep/lock (M3.3):** thử sleep/resume và Win+L/unlock, cả chạy lẫn pause/ẩn. App không bù thời gian đã chờ; wake không bỏ pause. Nếu có `session_notifications_failed` trong errors.log, ghi nhận native hook chưa hoạt động trên máy đó, không tự coi test đã pass.
6. **Màn hình/DPI:** kéo qua màn hình có tọa độ âm/DPI khác nhau, thay taskbar/work area/độ phân giải, rút màn hình chứa pet; pet phải về vùng còn thao tác được, không scale tọa độ hai lần. Nếu không có thiết bị, đánh dấu chưa thử.
7. **Hồi quy M2:** nhập/chọn/đổi/xóa bằng thư viện, thử lúc pause hoặc ẩn, --pet-dir và mở lại giữ ID. Thoát khi worker bận vẫn hủy/cleanup sạch.
8. **Dùng một buổi (M3.5):** dùng pet cá nhân như thường lệ, ghi CPU/RAM ở idle/walk/sau nhiều lần đổi gói cùng lỗi/thời điểm nếu có. Không gửi ảnh/tên/file cá nhân hoặc khóa vào log. Chỉ chủ dự án xác nhận trải nghiệm có chấp nhận được.

Ghi mỗi mục PASS/FAIL/chưa thử và mô tả kết quả thực tế. M3.3 và M3.5 vẫn BLOCKED cho tới khi có kết quả người dùng; không tự tiếp tục M4.

## Tài liệu API đã đối chiếu

Context7 không khả dụng theo ràng buộc chạy ngoài sandbox trong phiên giới hạn quyền, nên dùng tài liệu chính thức: [Qt QScreen](https://doc.qt.io/qtforpython-6/PySide6/QtGui/QScreen.html), [WTSRegisterSessionNotification](https://learn.microsoft.com/en-us/windows/win32/api/wtsapi32/nf-wtsapi32-wtsregistersessionnotification), [WM_WTSSESSION_CHANGE](https://learn.microsoft.com/en-us/windows/win32/termserv/wm-wtssession-change), [WM_POWERBROADCAST](https://learn.microsoft.com/en-us/windows/win32/power/wm-powerbroadcast), [GetProcessMemoryInfo](https://learn.microsoft.com/en-us/windows/win32/api/psapi/nf-psapi-getprocessmemoryinfo). Bằng chứng test và đo ở trên được tách khỏi tuyên bố trải nghiệm native.

## Xác nhận bổ sung của chủ dự án — 2026-11-05

Chủ dự án: “Tôi đã dùng thử M3 trên Windows và thấy ổn, chấp nhận chuyển sang M4.” Ghi nhận nghiệm thu có giới hạn cho máy và cách sử dụng hiện tại; M3.5 được gỡ chặn để thực hiện M4. Không xóa các trạng thái/bằng chứng lịch sử phía trên.

Chưa có xác nhận riêng từng ca: focus khi gõ editor, click-through, sleep/resume, lock/unlock, mixed-DPI/nhiều màn hình/rút màn hình, cả buổi theo dõi CPU/RAM. Không đổi chúng thành PASS từ một xác nhận chung. M3.3 giữ phần chưa xác nhận rõ; việc chuyển M4 đã được chủ dự án cho phép.

## Hồi quy hiển thị H1 — 2026-11-05

Chủ dự án bổ sung quan sát: thích M2 hơn; từ M3 đôi lúc có vùng trong suốt
bất thường bên trong pet. Không phủ nhận xác nhận chuyển mốc trước đó hoặc
tự coi đây là lỗi ảnh. Sau chẩn đoán và xác nhận phương án, bản 0.4.1 chuẩn bị
frame/mask trước paint, giữ các chức năng M3 khác. Native regression bắt lỗi
vùng vẽ ở đối chứng 0.4.0 và PASS ở source/portable 0.4.1. Xem
[bằng chứng và checklist H1](render-regression-0.4.1.md). Còn chờ chủ dự án
xác nhận trực quan; M5 tạm dừng trong thời gian đó.
