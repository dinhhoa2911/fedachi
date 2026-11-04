# Bằng chứng kiểm tra M1

M1.1–M1.6 đã hoàn thành phần triển khai và kiểm tra tự động. Dừng trước M2. Kiểm tra trải nghiệm Windows thực được bàn giao riêng bên dưới; chưa khẳng định độ mượt, focus hoặc hiệu năng dài hạn.

## Môi trường và gỡ chặn

Python 3.11 trong `.venv` của dự án hiện có **PySide6 6.12.0** do người dùng cài. Không cần tải lại. Python hệ thống vẫn không có Qt, nên phải dùng `.venv/Scripts/python.exe`. Những lần trước bị chặn mạng không còn là blocker cho M1.

Context7 không chạy được theo yêu cầu ngoài sandbox của phiên giới hạn quyền; đã đối chiếu API bằng tài liệu chính thức [QImageReader](https://doc.qt.io/qtforpython-6/PySide6/QtGui/QImageReader.html), [QPainter](https://doc.qt.io/qtforpython-6/PySide6/QtGui/QPainter.html), [QTest](https://doc.qt.io/qtforpython-6/PySide6/QtTest/QTest.html) và [QWidget](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QWidget.html).

## Code đã đối chiếu

- Manifest v1, bộ đọc độc lập Qt và mẫu 36 PNG + preview có sẵn từ M1.1–M1.3.
- `desktop/animation_player.py`: cache pixmap, decode PNG trước khi dùng, swap thành công bỏ bộ cũ, swap lỗi giữ bộ hiện tại, fallback code nếu chưa có bộ hợp lệ; không đọc ảnh khi paint.
- `desktop/window.py`: khởi tạo player, mặc định dùng PNG mẫu, đồng bộ state/hướng, giữ anchor khi resize và clear cache lúc đóng.
- `main.py`: `--pet-dir` chọn thư mục local. Thư mục lỗi báo trong terminal và dùng renderer code. Không lưu lựa chọn CLI, không nhập ZIP.
- Test mới phát hiện resize liên tiếp tích lũy sai số làm tròn 0,67 pixel. Đã sửa bằng cách giữ mục tiêu anchor chính xác giữa các lần resize, lấy lại mục tiêu nếu cửa sổ đã đi/kéo hoặc bị clamp. Test sau sửa pass với dung sai 0,51 pixel.

## Kiểm tra đã chạy

Từ thư mục `desktop-pet`:

```powershell
$env:PYTHONPATH = 'src'
$env:QT_QPA_PLATFORM = 'offscreen'
.\.venv\Scripts\python.exe -m unittest discover -s tests -q
.\.venv\Scripts\python.exe -m pet_app.main --smoke-test
.\.venv\Scripts\python.exe -m pet_app.main --smoke-test --pet-dir src/pet_app/assets/sample-cat
.\.venv\Scripts\python.exe -m pet_app.main --smoke-test --pet-dir tests/missing-pet
.\.venv\Scripts\python.exe -m compileall -q src tests tools
Remove-Item Env:QT_QPA_PLATFORM
```

Kết quả thực tế:

- **34 test: 33 PASS, 1 SKIP**, không có failure. Test symlink bị skip vì Windows không cho tạo symlink. 11 test Qt thực sự chạy, không skip vì thiếu dependency.
- 5 test player: decode, 37 pixmap trong cache, không đọc đĩa qua bộ đọc Python khi paint, timeline/drag fallback, đối chiếu pixel lật ngang, swap/clear và bỏ tham chiếu frame cũ. PNG payload hỏng được Qt từ chối; log libpng trong ca âm là kết quả mong đợi.
- 6 test window: state và resize anchor; mouse press/release qua QTest; đi và quay tại biên; thư mục lỗi fallback; local pet chỉ có idle; mask loại góc trong suốt và nhận vùng thân.
- Test domain/metadata/PNG mẫu vẫn pass: thứ tự, FPS, loop/non-loop, fallback, kiểu/giới hạn/đường dẫn, CRC và dữ liệu ảnh, cùng đáy y=154. Không cần Qt cho các module domain và metadata.
- Ba smoke case mặc định/chỉ định mẫu/thư mục lỗi đều **exit 0**, xác nhận riêng từng subprocess. Case lỗi có thông báo `Pet resources:` và thoát sạch bằng fallback.
- Compileall PASS. Chưa chạy CI trên GitHub.
- `run.ps1 --smoke-test` bị execution policy của Windows chặn trước khi script chạy. Không thay đổi policy. Chạy module trực tiếp như trên đã pass; đây là giới hạn launcher PowerShell của máy, không phải lỗi bộ phát Qt.

## Cách chạy để kiểm tra trực tiếp

PowerShell tại thư mục dự án, sau khi đóng các phiên demo cũ:

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m pet_app.main
```

Không đặt `QT_QPA_PLATFORM=offscreen` khi quan sát desktop. Nếu terminal đã có biến đó, xóa bằng `Remove-Item Env:QT_QPA_PLATFORM` trước khi chạy. Có thể thêm `--pet-dir 'D:\Pets\Mochi'` để dùng thư mục local hợp lệ.

## Checklist Windows còn cần người dùng xác nhận

- Tắt tự đổi hành động, lần lượt chọn đứng/đi/ngủ: quan sát PNG, vòng lặp, nhấp nháy alpha và đổi pose. Mẫu tạo bằng code chưa đại diện chất lượng hình ảnh sản phẩm.
- Kéo rồi thả: hiển thị idle fallback khi kéo và về idle khi thả; không nhảy vị trí khó chịu.
- Đổi hướng và kích thước 120/180/240 nhiều lần: điểm chạm đất ổn định, không cắt hình; sát biên có thể dịch do clamp.
- Gõ trong editor lúc mèo tự đi: không mất focus; nhấp vùng ngoài nhân vật tới ứng dụng phía sau; kiểm tra luôn nổi, menu, khay và thoát.
- Hai màn hình với DPI khác nhau, các biên màn hình, ngắt màn hình, sleep/resume và khởi động lại để kiểm tra cài đặt.
- Theo dõi CPU/RAM khi để chạy lâu. Test cache đã pass không thay thế đo hiệu năng hệ thống.
- Nếu có quyền tạo symlink, chạy lại test bị skip để xác nhận từ chối symlink trên filesystem thật.

Không còn blocker dependency cho M1. Importer ZIP, thư viện thú cưng, bộ cài, backend và AI vẫn ngoài phạm vi phiên này.
