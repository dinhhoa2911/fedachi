# H1 — Sửa vùng vẽ native, bản 0.4.1

Chủ dự án quan sát pet từ M3 đôi lúc bị thủng vùng trong suốt và thích cách
M2 hiển thị hơn. Đây là quan sát, không tự quy lỗi cho ảnh hoặc cache.
Sau chẩn đoán, chủ dự án đã xác nhận sửa chuẩn bị frame/mask trước paint.
M5 tiếp tục tạm dừng đến khi chủ dự án thử xong; không rollback toàn bộ M3.

## Thay đổi

`PetWindow._refresh_frame` chuẩn bị/cập nhật cache trên GUI thread, công bố
hình mới, cập nhật native mask rồi yêu cầu `update(self.rect())`. Qt tính vùng
vẽ sau khi mask mới đã có. `paintEvent` chỉ vẽ pixmap đã chuẩn bị; không đổi
mask hoặc chọn frame. Menu đổi hành động, timer, thay bộ, show/resize,
reconcile màn hình và kéo/thả đều chuẩn bị hình trước lượt vẽ.

Giữ cache, timeline, pause/ẩn/sleep, worker thư viện, focus flags và PNG.
Không thêm lệnh xóa nền bằng màu hoặc sửa alpha ảnh. Mask hiện vẫn là native
window shape, có ảnh hưởng cả hiển thị và nhận chuột; không coi nó là alpha
hoặc hit-test độc lập. Kiểm tra từng cơ chế riêng.

## Bằng chứng

Chẩn đoán trước sửa đã đối chiếu M2 `6c05cea` và code trước sửa trên cùng
PySide6 6.12.0: 1.152 lượt render/100 PNG ở 120/180/240, hai hướng và các
hành động, pixel giống nhau. Một số PNG có alpha 0 khép kín sẵn; không sửa
chúng để che lỗi render. Sau sửa, SHA-256 của cả bốn petpack trong samples
vẫn khớp chẩn đoán trước sửa; ảnh đi kèm không thay đổi.

Kiểm tra `tools/check_native_render.py` thực chạy Qt **windows** QPA:

| Phép đo | Đối chứng code 0.4.0 | Source 0.4.1 | Portable 0.4.1 |
| --- | ---: | ---: | ---: |
| Lượt vẽ đầu tiên của hình mới | 106 | 106 | 106 |
| Đổi mask bên trong paint | 106 | 0 | 0 |
| Lượt đầu thiếu vùng mask mới | 102 | 0 | 0 |
| Điểm hit-test sai | 32/1296 | 0/1296 | 0/1296 |

Đối chứng dùng code nguyên bản từ app của portable 0.4.0 và cùng `.venv`
PySide6 hiện có, không sửa bản cũ. Exit 1 là kết quả mong đợi để chứng minh
test bắt được hồi quy. [Báo cáo đối chứng](measurements/native-render-control-0.4.0.json).

Đo `QPaintEvent.region()` với mask mới ngay tại **lượt vẽ đầu tiên**, không
gọi grab/render bổ sung để vô tình vẽ bù. Kiểm tra `WindowFromPoint` tại điểm
trong/ngoài mask, với cửa sổ thử bên dưới; không chỉ kiểm tra `mask.contains`.
Hit-test chỉ truy vấn OS, không phát click bằng SendInput; kéo dùng QtTest
nhắm vào widget tạm.
Kiểm tra cả hai hướng, frame, idle/walk/sleep/drag, 120/180/240,
kéo khi pause rồi thả/resume. Tất cả profile/library là thư mục tạm.

Source PASS với itachi và chibi-companion. Native unittest chạy mẫu đi kèm
cũng PASS (153 lượt đầu, không thiếu vùng). Portable dùng runtime riêng,
PATH chỉ System32, PYTHONHOME/PYTHONPATH sai; vẫn PASS với itachi.

- [Source itachi](measurements/native-render-source-0.4.1.json)
- [Source chibi](measurements/native-render-chibi-source-0.4.1.json)
- [Portable native](measurements/native-render-portable-0.4.1.json)
- [Kiểm tra exe và dữ liệu](m4-portable-check-0.4.1.json)

Suite offscreen: 97 test, **95 PASS / 2 SKIP** (host không cho tạo symlink;
native regression được tách ra chạy với windows QPA). Native regression:
1 PASS. Source smoke và compileall PASS. Các test cũ đã cập nhật để đổi
trạng thái qua đường chuẩn bị frame mới; thêm test paint không gọi setMask
hoặc render frame. Build đi kèm QtTest và công cụ native trong diagnostics/
để có thể kiểm tra lại đúng runtime; app không tự chạy công cụ này.

## Cách chạy đúng bản mới

Thoát bản cũ qua menu khay. Mở `dist/FetiDachi-0.4.1/FetiDachi.exe`, hoặc
giải nén `dist/FetiDachi-0.4.1-windows-x64.zip` rồi mở exe trong thư mục
**FetiDachi-0.4.1**. Giữ cả app/, runtime/ và diagnostics/ đi kèm.
`build-info.json` và metadata exe ghi 0.4.1; bản cũ ở FetiDachi-0.4.0.
Không chạy hai bản cùng lúc. Identity Itachi/DesktopPet và AppData cũ giữ
nguyên; không bật startup, không chép profile thật vào bundle.

ZIP 33.230.059 byte, CRC và SHA256SUMS toàn bộ PASS. SHA-256 ZIP:
`0f0c91c00e9390e44843aaf3c698dcc971e2cddf6061e5fee054876dd77a85b7`.
[Metadata bản bàn giao](measurements/portable-release-0.4.1.json).

Build và kiểm tra nguồn trước, portable sau:

```powershell
$env:PYTHONPATH = 'src'
$env:QT_QPA_PLATFORM = 'windows'
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_native_render_qt.py -q
.\.venv\Scripts\python.exe tools/check_native_render.py --petpack samples/itachi.petpack --report build/native-source.json
.\.venv\Scripts\python.exe tools/build_portable.py --output dist/FetiDachi-0.4.1
```

Builder từ chối output đã tồn tại; chọn tên mới khi cần build tiếp.
Để lặp lại kiểm tra native bằng runtime portable (tại thư mục portable):

```powershell
$env:QT_QPA_PLATFORM = 'windows'
.\runtime\python.exe -I -B diagnostics/check_native_render.py --report "$env:TEMP\pet-native-0.4.1.json"
```

## Checklist chủ dự án xác nhận

- [ ] Đã thoát bản cũ và mở đúng 0.4.1; thú cưng và settings cũ vẫn có.
- [ ] Quan sát cùng pet từng thấy lỗi, ở nền desktop sáng và tối: đứng/đi/ngủ
  qua nhiều vòng; phần thân không bị thủng mới hoặc lưu vết frame trước.
- [ ] Đổi hành động nhanh, quay đầu ở biên, kích thước 120/180/240:
  không mất mảng hình sau thay đổi.
- [ ] Kéo/thả, cả lúc pause; resume tiếp tục bình thường.
- [ ] Nhấp ngoài hình pet thao tác được cửa sổ bên dưới; nhấp/kéo vào pet
  vẫn nhận đúng. Không nhầm lỗ alpha vốn có trong PNG với lỗi mới.
- [ ] Ẩn/hiện, đổi pet, luôn nổi, thoát/mở lại không làm lỗi trở lại.
- [ ] Thử sleep/lock, nhiều màn hình/mixed-DPI nếu có; ghi chưa thử nếu thiếu
  phần cứng. Dùng một buổi và ghi lại hành động/kích thước khi lỗi tái xuất.

Các phép đo native chứng minh hồi quy vùng vẽ được bắt và vượt qua ở môi
trường kiểm tra, **chưa phải xác nhận trực quan hết mọi lỗ/ghosting**.
Chưa có máy Windows sạch, mixed-DPI và buổi thử dài hạn. Chờ chủ dự án
xác nhận checklist; H1 chưa đánh dấu nghiệm thu hoàn tất, M5 chưa tiếp tục.

## Xác nhận bổ sung — 2026-11-05

Chủ dự án xác nhận: “lỗi thủng hình đã được fix”. FIX-01 (tên hiện tại của
mục sửa vùng vẽ từng gọi H1) được ghi DONE trong TASKS.md, gỡ điều kiện chờ
FIX-01 của H1.4 hamster. Các mô tả chờ xác nhận phía trên là lịch sử trước
xác nhận này. Không suy ra máy sạch, mixed-DPI, sleep/lock hoặc dùng dài hạn
đều PASS; các ca đó giữ nguyên trạng thái chưa xác minh.
