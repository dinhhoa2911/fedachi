# H4 — Keyboard Buddy, 2026-11-07

**Cập nhật hiện hành:** xem mục “Sửa dừng nhanh và lọc modifier” cuối tài
liệu. Phần header-only/2 giây và số liệu ban đầu dưới đây là bằng chứng
lịch sử trước phản hồi dùng thử; không còn là chính sách listener hiện tại.

## Phạm vi và tiến độ

Chủ dự án “tạm duyệt h3.3 và tiếp tục”; ghi nhận H3.3 được chấp nhận có
giới hạn để làm H4 trên nhánh `hamster-companion`. Không biến các ca
Windows/hiệu năng chưa thử hoặc lỗi hit-test nền thành PASS. Giữ nguyên
toàn bộ thay đổi/ảnh nguồn chưa commit có sẵn; không build portable/H5.

H4.1 DONE. H4.2 có listener hoạt động ở mức đăng ký/hủy native nhưng còn
BLOCKED chờ gõ/shortcut thật; H4.3 có loader/UI/fixture, còn BLOCKED vì thiếu
ảnh Itachi Keyboard Buddy được duyệt và chờ H4.2. H4.4 BLOCKED ở các ca
Windows nhập liệu thật/duyệt hình; code và các kiểm tra độc lập đã thực hiện.

## Nguồn API và quyết định

Đã đọc skill find-docs, dùng Context7 resolve Windows API (kết quả đầu không
phù hợp), resolve Win32 rồi docs chính thức. Đối chiếu trực tiếp Microsoft:

- [RegisterRawInputDevices](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-registerrawinputdevices): đăng ký trước khi nhận WM_INPUT, chỉ một HWND/device class trong tiến trình; REMOVE cần target NULL.
- [RAWINPUTDEVICE](https://learn.microsoft.com/en-us/windows/win32/api/winuser/ns-winuser-rawinputdevice): INPUTSINK nhận nền; không dùng NOLEGACY/NOHOTKEYS.
- [GetRawInputData](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getrawinputdata): RID_HEADER chỉ lấy header, không lấy payload RAWKEYBOARD.
- [WM_INPUT](https://learn.microsoft.com/en-us/windows/win32/inputdev/wm-input): giữ xử lý mặc định cho cleanup; nativeEvent đọc header rồi trả False cho Qt.

Chọn đăng ký Generic Desktop/Keyboard (1/6), INPUTSINK trên HWND pet đang
có, không tạo hook/thread nền/dependency mới. Callback chỉ đọc loại thiết
bị từ header, bỏ header ngay, gom timestamp/count vào mailbox thread-safe
có dung lượng hằng số; count cap 4096, không hàng đợi từng event. Không đọc
scan code, virtual key, ký tự hoặc tên thiết bị/window. Không dùng API
phát phím/clipboard/network, không thay shortcut/focus/quyền administrator.

Suy luận từ cơ chế header-only: count là số sự kiện bàn phím (có thể gồm
cả nhấn, nhả và repeat), không phải số ký tự/phím chính xác. Không phân biệt
phím nào, không dùng làm thống kê nội dung. Khả năng nhận phím từ ứng dụng
nâng quyền, IME, RDP/secure desktop chưa được kiểm chứng; không hứa quan sát
mọi ứng dụng và không yêu cầu admin để bù giới hạn.

## Hành vi và tài nguyên

- Domain `KeyboardBuddy`: mặc định tắt, nhận delta/count chuẩn hóa;
  typing_started/active/stopped, idle sau 2 s, tốc độ 1–1,5x, không reset
  timeline ở mỗi event. GUI drain theo tick ~33 ms, bỏ sample cũ >0,5 s.
- Mode giữ vị trí, ngừng quyền scheduler/walk. Setting automatic giữ đúng
  giá trị cũ và không ghi bật/tắt mode vào settings. Auto UI bị khóa khi
  mode bật; tắt mode trả quyền theo lựa chọn cũ sau khoảng chờ H3.
- Menu action manual được phát đến hết, listener ngừng trong lượt đó rồi
  khởi động lại sạch. Chọn đứng/đi/ngủ từ menu tắt mode. Kéo ngừng listener,
  thả nghe hoạt động mới tại vị trí mới. Pause/ẩn/lock/sleep/worker bận
  ngừng đăng ký; resume bỏ mailbox/timeline cũ. Đổi pet/thoát tắt mode và
  giải phóng clip/listener. Đổi cờ luôn nổi dừng trước khi HWND đổi.
- Optional mapping local `keyboard: {idle, type}` trỏ tới hai thư mục clip
  v1 slot idle, loop true, canvas/anchor và tổng budget chung. Không thêm
  action vào manifest v1, không sửa importer ZIP hoặc companion cũ.
  Reader cũ từ chối trường keyboard mới; xem hợp đồng để phân biệt phiên bản.
- Bộ Itachi H2 không có mapping/ảnh này: menu Keyboard Buddy không bật
  được và có lý do thiếu clip, không giả phản ứng bằng base idle.
- `tools/build_keyboard_fixture.py` tạo output mới từ renderer CC0 hiện có,
  bàn phím và chân chuyển động bằng code. Không gọi AI/mạng hoặc sửa ảnh
  Itachi. Fixture 180×180, anchor [90,154], 8 frame/8 FPS cho mỗi keyboard
  clip, dùng cùng canvas cả chuỗi. Đã mở xem một frame: là mèo kỹ thuật,
  không phải Itachi hoặc nghiệm thu hình ảnh cuối. Validator/decode chung
  kiểm tra cả chuỗi; khác nhau các nhịp chân, không scale/crop từng frame.

## Kiểm tra đã chạy

Runtime như các phiên trước: Python 3.13 có sẵn + PySide6 6.12.0 trong
site-packages `.venv`; launcher `.venv/Scripts/python.exe` thiếu Python 3.11
đích. Không cài dependency hoặc sửa môi trường. Profile/thư viện đều tạm.

```powershell
$env:PYTHONPATH = 'src;.;.venv/Lib/site-packages'
$env:QT_QPA_PLATFORM = 'windows'
py -3.13 -S -m unittest discover -s tests -p test_keyboard_buddy.py -v
py -3.13 -m unittest discover -s tests -p 'test_companion*.py' -v
py -3.13 -m unittest discover -s tests -v
py -3.13 -m unittest discover -s tests -p test_companion_qt.py -v
py -3.13 -m pet_app.main --companion-dir build/keyboard-buddy-h4-fixture --profile-dir build/h4-smoke-profile --smoke-test
py -3.13 -m compileall -q src tools/build_keyboard_fixture.py
git diff --check
```

| Kiểm tra | Kết quả |
| --- | --- |
| Domain/count/mailbox và callback header bằng API giả, cả `-S` | 5 PASS |
| Metadata companion (mapping đủ/loop/path/shared budget/cũ) | 11 PASS trong suite |
| Qt companion native Windows sau sửa thông báo lỗi | 19 PASS |
| Listener native thật, bật/tắt đăng ký 5 lần, target được giải phóng | PASS; chưa phải bằng chứng đã nhận phím thật |
| Toàn suite | 146 test: 144 PASS, 1 FAIL, 1 SKIP |
| Smoke fixture, compileall, diff check | PASS |

FAIL vẫn là native hit-test nền đã thấy ở H2/H3: 6/1296 điểm sai; 153 lượt
vẽ đầu đầy đủ, 0 đổi mask trong paint. SKIP vì không tạo được symlink.
Không sửa renderer hoặc giảm tiêu chí để che lỗi. Log local:
`build/hamster-h4-suite.log`. Qt companion riêng: 75 lượt vẽ đầu đủ vùng,
144 điểm OS hit-test đúng. Code thông báo được chỉnh sau suite rồi chạy lại
19 test Qt PASS; tốc độ idle được đặt lại 1x và chạy lại 5 test domain PASS.

Test nguồn giả: typing liên tục giữ timeline và vị trí, 2 s ngừng về idle,
pause/ẩn/lock bỏ event cũ, manual/drag đổi listener đúng, đổi pet tắt mode,
automatic giữ đúng cả false/true, listener lỗi có thông báo và desktop còn
phát action được. Callback test xác nhận command chỉ là RID_HEADER; không
đọc payload hoặc sinh phím. Đã sửa lúc hoàn tất manual để listener được
khôi phục ngay trong tick hoàn tất, không chờ thêm một tick.

## Đo ngắn

[Số liệu native](measurements/hamster-h4-runtime.json), dùng Probe/observe
của `tools/measure_runtime.py`, cùng fixture/profile tạm/180 px, ba lượt
~5 s. Listener thật chỉ đăng ký trong hai lượt bật; typing tạo **count giả**
vào mailbox mỗi 50 ms, không phát phím vào hệ điều hành.

| Mode | CPU (% một lõi) | Private đầu → cuối (MiB) |
| --- | ---: | ---: |
| Tắt | 2,184 | 40,457 → 40,574 |
| Bật, yên | 1,247 | 40,574 → 40,789 |
| Bật, count typing giả | 1,563 | 40,789 → 40,789 |

Không thấy tăng bất thường trong probe ngắn; chưa kết luận leak, độ mượt,
hiệu năng khi gõ thật hoặc dùng lâu. Không so tốc độ theo tỷ lệ CPU này.

## Chạy và kiểm tra Windows còn chờ

```powershell
$env:PYTHONPATH = 'src;.;.venv/Lib/site-packages'
$env:QT_QPA_PLATFORM = 'windows'
# Chỉ chạy dòng tạo khi chưa có; output tồn tại sẽ bị từ chối:
py -3.13 tools/build_keyboard_fixture.py --output build/keyboard-buddy-h4-fixture
py -3.13 -m pet_app.main --companion-dir build/keyboard-buddy-h4-fixture --profile-dir build/hamster-h4-preview-profile
```

Thoát các app pet khác, vào **Cài đặt → Keyboard Buddy** để bật. Mode
không tự bật ở startup. Cần người dùng thử:

1. Gõ tiếng Việt trong editor và trình duyệt bằng IME đang dùng; pet gõ,
   ngừng khoảng 2 s về keyboard idle, vị trí không trôi. Xác nhận nội dung
   nhập không mất/nhân đôi và app đang gõ giữ focus.
2. Ctrl+C/V/Z, Alt+Tab, giữ phím, gõ nhanh. Đối chiếu ứng dụng khi mode tắt/
   bật; không ghi nội dung hoặc tên ứng dụng vào báo cáo tự động.
3. Bật/tắt nhiều lần, pause/ẩn/hiện, lock/unlock, sleep/resume, kéo/thả,
   menu action và đổi pet; không phát lại hoạt động trước gián đoạn.
4. Auto trước đó bật và tắt đều phục hồi đúng khi tắt mode. Mở lại app
   mode tắt. Thử app nâng quyền chỉ ghi nhận giới hạn, không nâng quyền pet.
5. Dùng lâu hơn để đo CPU/RAM, kiểm tra mask/focus/mixed-DPI riêng.
6. Cung cấp/duyệt hai clip Itachi cùng geometry; fixture hiện tại chưa thay
   thế bước nghiệm thu tài nguyên cuối.

Chưa đánh dấu bất kỳ ca nhập liệu thật/duyệt ảnh nào PASS. Dừng tại H4,
chưa mở H5 và chưa build portable.

## Sửa dừng nhanh và lọc modifier — 2026-11-07

Chủ dự án đã thử fixture thật và báo: ngừng gõ nhưng mèo còn gõ vài nhịp,
giữ Ctrl vẫn gõ. Đây là bằng chứng listener bản trước nhận hoạt động bàn
phím thực, đồng thời xác nhận hai hành vi cần sửa; không suy các ca IME/
shortcut/focus khác thành PASS.

Nguyên nhân trong code: domain có timeout 2 s, nguồn header-only đếm cả
modifier, key-up và repeat. Thay đổi hiện hành:

- `STOP_DELAY = 0.2` cho quiet timeout và gate bỏ mẫu cũ của GUI. Bình
  thường về keyboard idle sau khoảng 0,2 s cộng độ trễ tick (~33 ms), không
  đợi kết thúc cả chuỗi frame. Không hứa timing chính xác nếu Windows bận.
- Listener vẫn đọc header để loại mouse/HID, rồi chỉ với keyboard mới
  đọc packet kích thước giới hạn để phân loại Flags/VKey. Chỉ key-down
  hợp lệ được gom; bỏ key-up và Ctrl/Shift/Alt/Win, gồm generic/trái/phải.
  Phím thường có repeat vẫn tính hoạt động. Trong Ctrl+C, C có thể tạo nhịp
  nhưng Ctrl không tạo nhịp riêng; không chặn hoặc sửa shortcut.
- Dữ liệu packet chỉ tồn tại trong callback và bị xóa bằng memset trong
  finally, cả khi đọc lỗi. Không giữ keycode, phím đang giữ hoặc danh sách
  phím; không giải mã ký tự/đọc cửa sổ/ghi log payload. Chỉ timestamp/count
  rời listener, domain vẫn hoàn toàn không biết phím nào được nhấn.
- Packet size ngoài giới hạn bị từ chối trước khi copy/allocate; lỗi
  nguồn vẫn đi theo luồng thông báo/tắt mode đã có.

Tra tài liệu mới bằng Context7 (resolve Win32 rồi docs), đối chiếu
[RAWKEYBOARD](https://learn.microsoft.com/en-us/windows/win32/api/winuser/ns-winuser-rawkeyboard)
cho cấu trúc và RI_KEY_BREAK/VKey. Không dùng phần ví dụ Microsoft tạo
chuỗi debug/key name; chỉ dùng thông tin cần để lọc rồi bỏ ngay.

Kiểm tra đã chạy:

| Kiểm tra | Kết quả mới |
| --- | --- |
| `py -3.13 -S -m unittest discover -s tests -p test_keyboard_buddy.py -v` | 6 PASS |
| `py -3.13 -m unittest discover -s tests -v` với Windows QPA | 147 test: 145 PASS, 1 FAIL, 1 SKIP |
| Smoke fixture với profile `build/h4-modifier-fix-smoke` | PASS |
| `compileall -q src`, `git diff --check` | PASS |

Test fake API: modifier trái/phải/generic, flags make/break/extended, nhả
phím thường không kéo dài nhịp, repeat phím thường còn đếm; giữ Ctrl sau
khi gõ không refresh deadline; buffer mọi packet đã đọc đều được xóa.
Domain kiểm tra vẫn type ở 0,19 s, về idle khi vượt 0,2 s. Qt kiểm tra
dừng sau timeout ngắn và sample cũ không làm khởi động gõ lại. Đăng ký/hủy
Raw Input native, pause/ẩn/lock/manual/kéo/đổi pet còn PASS trong suite.

FAIL duy nhất giữ nguyên: hit-test nền 6/1296 điểm; 153 lượt vẽ đầu đủ
vùng, 0 đổi mask trong paint. SKIP vì không tạo symlink. Native companion
riêng 75 lượt đầu đủ vùng/144 hit-test đúng. Log local:
`build/hamster-h4-modifier-fix-suite.log`. Không đo lại CPU/RAM cho callback
mới, số probe header-only phía trên không đại diện hiệu năng bộ lọc mới.

Khởi động lại cùng bản nguồn/fixture bằng lệnh đã bàn giao, bật Keyboard
Buddy rồi thử: gõ và dừng; giữ riêng Ctrl trái/phải, Shift, Alt, Win; gõ
Ctrl+C/V/Z; giữ phím thường và gõ tiếng Việt. Cần xác nhận không còn gõ dư
khó chịu và nhập liệu không bị ảnh hưởng. H4.2/H4.4 vẫn BLOCKED chờ thử
lại bản sửa, H4.3 còn chờ ảnh Keyboard Buddy Itachi được duyệt; chưa mở H5.
