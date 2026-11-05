# Hamster H1 — Bằng chứng, 2026-11-05

**Cập nhật mới nhất:** H1.4 đã tích hợp và kiểm tra sau khi FIX-01 được chủ
dự án xác nhận; H1.1–H1.4 DONE trong TASKS.md. Các mục BLOCKED bên dưới
giữ làm lịch sử. Kết quả/lệnh chạy hiện tại ở phần H1.4 cuối tài liệu.

Đã đọc AGENTS.md, README.md, TASKS.md cập nhật của chủ dự án; xác minh nhánh
`hamster-companion`, HEAD `ce22da5`, nền `9deebab`/M4 0.4.1. Giữ các chỉnh
sửa hướng dẫn có sẵn của chủ dự án và hai petpack cá nhân chưa commit.
TASKS.md là tiến độ duy nhất; mục lục hamster cũ không giữ bảng trạng thái.

## H1.1 — Hợp đồng

Kiểm kê: Behavior chỉ idle/walk/sleep/drag, Timeline dùng thời gian và fallback
base; validator v1 từ chối tên action mới; importer từ chối file không tham
chiếu. Player preload ảnh, renderer đã chuẩn bị mask trước paint từ 0.4.1.

Chọn [companion local 1](hamster-action-contract.md): cấu hình riêng gọi rõ,
khai báo species, base và các clip v1 độc lập. Không thay format_version,
ZIP/importer, settings hoặc CLI. Keys actions hợp lệ là khả năng duy nhất,
không suy loài từ ID. Desktop chưa tự nạp cấu hình. ZIP vận chuyển/backup
companion và cầu nối GUI phải chốt sau cổng H1.4, trước khi dùng trong H2/H5.

## H1.2 — Domain

`domain/hamster_actions.py`: sáu action, loop/hữu hạn, về idle; thứ tự manual
> keyboard > automatic, request lặp không reset elapsed; thiếu action trả
false. Pause/ẩn/lock/sleep có cờ riêng, bỏ delta trong lúc dừng. Kéo hủy
action, thả về idle; cancel khi bỏ controller. Không có hook, scheduler mới,
RNG chưa cần vì chưa chọn tự động; thời gian test bằng delta kiểm soát được.
Không thay Behavior hoặc renderer nền.

8 test domain PASS: hoàn thành, ưu tiên, ngắt, tài nguyên thiếu, cờ dừng độc
lập, delta lỗi, legacy Behavior. `python -S` (không site-packages/PySide6)
cũng 8 PASS.

## H1.3 — Fixture và metadata

`tools/build_hamster_fixture.py` tạo base mẫu CC0 và bốn frame Wheel Run có
bánh xe/spoke procedural. Đó là mèo kỹ thuật để test plumbing, **không phải
ảnh Itachi cuối**. Có SOURCE.md, không ảnh cá nhân, AI hoặc tải mạng. Chỉ
tạo output mới, từ chối ghi đè cả thư mục đã tồn tại.

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe tools/build_hamster_fixture.py --output build/hamster-h1-fixture
```

Đã tạo `build/hamster-h1-fixture/` (Git ignored): 41 PNG, 5.313.600 byte RGBA,
canvas 180x180, anchor [90,154], clip 4 frame/8 FPS/loop. Tất cả PNG decode
đầy đủ, có alpha; frame thay đổi, góc trong suốt, trung tâm có hình. Model
phát wheel_run 6 giây rồi idle. [Báo cáo fixture](measurements/hamster-h1-fixture.json).

8 test companion PASS: schema/species/version/path/duplicate JSON, thiếu file,
loop/canvas/anchor/FPS/framecount, budget cộng gộp, metadata size, decode lỗi
payload sau IHDR và output đã tồn tại. `python -S` chạy 7 PASS/1 SKIP decoder
Qt. Kế thừa kiểm tra path/symlink/header/giới hạn v1; không bỏ decoder.

## Kiểm tra nền vừa chạy

```powershell
$env:PYTHONPATH = 'src'
$env:QT_QPA_PLATFORM = 'offscreen'
.\.venv\Scripts\python.exe -m unittest discover -s tests -q
.\.venv\Scripts\python.exe -m pet_app.main --smoke-test
.\.venv\Scripts\python.exe -m compileall -q src tests tools
$env:QT_QPA_PLATFORM = 'windows'
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_native_render_qt.py -q
```

Suite: **113 test, 111 PASS, 2 SKIP**, 26.378 s; skip do quyền tạo symlink
và native test yêu cầu windows QPA riêng. Native riêng **1 PASS**: 153 lượt
đầu đầy đủ, 0 đổi mask trong paint, 0/1296 điểm OS hit-test sai, kéo khi pause
và resume PASS. Đây là kiểm tra lại **nền mẫu**, chưa phải hamster GUI.
Smoke/compileall PASS. Libpng/log permission trong suite là fixture lỗi dự
kiến. Không đổi desktop/player, validator/importer v1, settings/main hoặc
PNG nguồn; không truy cập profile/thư viện thật.

## H1.4 — Chờ điều kiện

BLOCKED theo TASKS.md: “H1.2, H1.3 và xác nhận trực quan FIX-01”. Chưa nhận
xác nhận trực quan nên không thêm menu, phát action qua desktop, tích hợp
sidecar, đổi version hoặc build portable hamster. H2–H5 và M5–M6 không chạy.
Kết quả native/offscreen trên không tự gỡ chặn FIX-01/M4.

Để chủ dự án kiểm tra FIX-01 bằng **portable nền 0.4.1**:

- [ ] Thoát bản cũ, mở dist/FetiDachi-0.4.1/FetiDachi.exe.
- [ ] Cùng pet từng lỗi, quan sát đứng/đi/ngủ nhiều vòng, nền sáng/tối.
- [ ] Đổi hành động/hướng/kích thước; kiểm tra thân không thủng mới/ghosting.
- [ ] Kéo/thả, pause/resume, ẩn/hiện và nhấp ngoài hình vẫn thao tác bên dưới.
- [ ] Ghi kết quả và các ca chưa thử (mixed-DPI/sleep/lock/dùng dài hạn).

Sau xác nhận có thể tiếp tục H1.4; H1 chưa nghiệm thu trọn mốc. Checklist
hamster trong desktop chỉ bàn giao sau khi tích hợp được phép.

## Cập nhật xác nhận — 2026-11-05

Chủ dự án đã xác nhận lỗi thủng hình được sửa. TASKS.md ghi FIX-01 DONE,
H1.4 TODO và đủ phụ thuộc; phần BLOCKED ở trên là lịch sử bàn giao H1 trước
xác nhận. Chưa triển khai thêm code trong phiên định dạng tài liệu này.
Các ca Windows chưa được thử riêng vẫn giữ giới hạn; H1 chưa DONE toàn mốc.

## H1.4 — Tích hợp desktop đã hoàn thành

### Nạp và điều khiển

CLI mới `--companion-dir` trỏ rõ root có companion.json; loại trừ
`--pet-dir`. Chỉ có hiệu lực trong phiên, không lưu path/capability vào
settings, không nhập companion vào thư viện/backup v1. Worker đọc hợp đồng
và giải mã QImage với budget cộng gộp; GUI tạo các AnimationPlayer preload.
Nạp lỗi giữ bộ trước, hiện thông báo tại cửa sổ thư viện; đóng app khi worker
bận dùng cơ chế hủy/chờ sẵn có. Không đổi schema manifest hoặc PNG nguồn.

Menu **Hành động hamster** chỉ hiện các clip đã nạp, fixture chỉ có Wheel
Run. Khi action active, Behavior nền không tick hoặc đi ngang; clip chạy
6 giây hoạt động rồi về idle và trả quyền cho chế độ nền trước đó. Lặp cùng
request không reset timeline; thiếu action trả false. Pause/ẩn/lock/sleep
giữ elapsed và bỏ thời gian chờ; kéo hoặc lệnh đứng/đi/ngủ hủy action.
Chọn pet v1 giải phóng clip và ẩn menu, lưu lựa chọn như cũ.

Window chọn nguồn render là base hoặc clip đã cache; key gồm action, frame,
hướng và kích thước. Hình/mask chuẩn bị trước update toàn rect; paintEvent
chỉ vẽ pixmap. Tray vẫn dùng preview base, nhấp đúp khay giữ chức năng cũ.

### Kiểm tra thực chạy

```powershell
$env:PYTHONPATH = 'src'
$env:QT_QPA_PLATFORM = 'offscreen'
.\.venv\Scripts\python.exe -m unittest discover -s tests -q
$env:QT_QPA_PLATFORM = 'windows'
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_companion_qt.py -q
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_native_render_qt.py -q
.\.venv\Scripts\python.exe -m compileall -q src tests tools
```

- Suite mới: **123 test, 120 PASS, 3 SKIP**, 56.153 s. SKIP: symlink bị hạn
  chế quyền; hai native test yêu cầu windows QPA riêng.
- Companion Qt Windows native: **10 PASS**, 15.101 s. Bao gồm CLI smoke,
  menu/capability, chạy tại chỗ/về idle, không decode mỗi tick, pause/ẩn/lock,
  kéo, base command, đổi pet/nhả frame, hướng/resize/alpha và lỗi nạp.
- Hồi quy native companion: **81 lượt vẽ đầu đầy đủ**, 0 đổi mask trong
  paint, **144 điểm WindowFromPoint đúng** trên cửa sổ pet và cửa sổ thử bên
  dưới. Kéo dùng QtTest trên widget tạm, hit-test OS chỉ truy vấn.
- Native nền riêng: **1 PASS**, 153 lượt đầu đủ vùng, 0 đổi mask trong
  paint, 0/1296 điểm hit-test sai. Gói v1 và --pet-dir hồi quy qua suite cũ.
- CLI smoke tự chạy --companion-dir với profile tạm, giữ ID đã lưu; hai cờ
  nguồn đồng thời bị parser từ chối (exit 2). Compileall PASS.
- Chạy thêm đúng fixture sẵn có `build/hamster-h1-fixture` qua CLI với
  `--companion-dir ... --smoke-test`, Qt Windows native: exit 0, dùng profile
  tạm. Worker chuẩn bị 41 ảnh thành công. [Báo cáo H1.4 và hash mã nguồn](measurements/hamster-h1-desktop.json).

Những phép thử dùng thư mục/profile tạm; không thay settings, thư viện hoặc
ảnh thật. Libpng error trong test payload hỏng là kết quả cố ý. Mọi kết quả
Windows native ở đây là kiểm thử tự động, chưa phải duyệt hình Itachi cuối
hoặc buổi dùng dài hạn. FIX-01 có xác nhận riêng của chủ dự án từ trước.

### Lệnh để chủ dự án thử fixture

PowerShell tại `D:\DH\Itachi\desktop-pet` (thoát app cũ trước):

```powershell
$env:PYTHONPATH = 'src'
$env:QT_QPA_PLATFORM = 'windows'
if (-not (Test-Path 'build\hamster-h1-fixture')) {
    .\.venv\Scripts\python.exe tools/build_hamster_fixture.py --output build/hamster-h1-fixture
}
.\.venv\Scripts\python.exe -m pet_app.main --companion-dir build/hamster-h1-fixture --profile-dir build/hamster-h1-preview-profile
```

Nếu fixture đã tồn tại, dùng lại; generator không ghi đè. Nếu đã tự sửa
fixture, chọn output mới và đổi cả đường dẫn --companion-dir để giữ bản cũ.
Chờ thông báo nạp thành công/cửa sổ thư viện ẩn đi, rồi chuột phải pet hoặc
khay → **Hành động hamster → Wheel Run**. Profile thử ở build/, tách AppData.
Đây là mã nguồn nhánh hamster-companion; **portable 0.4.1 cũ không có cờ
này**, không có bản portable mới trong H1.4.

### Checklist trực quan còn để người dùng thử

- [ ] Menu chỉ có Wheel Run; chọn và thấy clip bánh xe khác base, tại chỗ,
  sau khoảng 6 giây hoạt động về idle. Fixture là mèo kỹ thuật, không phải
  hình Itachi cuối hoặc bộ sáu action H2.
- [ ] Pause/ẩn khi đang chạy; chờ rồi hiện/resume, tiếp tục phần còn lại.
- [ ] Kéo/thả lúc chạy hoặc pause hủy clip, không tự bật lại Wheel Run.
- [ ] Đổi hướng/kích thước 120/180/240, quan sát điểm neo/thủng hình/ghosting;
  phần ngoài hình vẫn nhấp xuyên, phần hình kéo được.
- [ ] Chọn pet v1 từ thư viện, menu hamster biến mất và pet cũ chạy bình thường.
- [ ] Thoát/mở lại với lệnh trên để dùng companion; mở bình thường thì quay
  về lựa chọn thư viện đã lưu, không tự ghi companion vào thư viện.

H1 kết thúc tại đây. Chưa triển khai H2–H5, scheduler hamster tự động,
Keyboard Buddy, ZIP companion hoặc build mới. Giữ các giới hạn máy sạch,
mixed-DPI, sleep/resume thực và sử dụng dài hạn chưa thử riêng.

API menu được đối chiếu [Qt QMenu](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QMenu.html)
(menuAction để ẩn/vô hiệu submenu) và dùng lại pipeline worker/player nền.

## Xác nhận dùng thử H1 — 2026-11-05

Chủ dự án: “Tôi đã thử H1 và thấy ổn. Cho phép chuyển sang H2 trên nhánh
hamster-companion.” Ghi nhận chấp nhận H1 theo trải nghiệm đã thử, không suy
ra từng ca chưa được báo riêng là PASS. Giữ các giới hạn máy sạch, mixed-DPI,
sleep/lock thực và dùng dài hạn; chỉ chuyển phạm vi sang H2.1 duyệt preview,
không tự triển khai toàn bộ bộ ảnh hoặc H3/Keyboard Buddy.
