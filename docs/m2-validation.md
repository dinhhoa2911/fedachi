# Bằng chứng và bàn giao M2 — Dùng cá nhân trên Windows

M2.1–M2.8 hoàn thành phần triển khai và kiểm tra tự động. Giữ các chức năng M1, dừng trước M3. Không xây dịch vụ backend, tài khoản, thanh toán, cửa hàng hoặc website; không gọi API trả phí và không thêm dependency ngoài PySide6 hiện có.

## Môi trường và phạm vi kiểm chứng

Python 3.11.0, PySide6 6.12.0 trong `.venv`, Windows. Test widget/thread chạy bằng `QT_QPA_PLATFORM=offscreen`, dữ liệu trong thư mục temp. Không nhập hoặc xóa thú cưng thật của người dùng. Smoke cũng dùng settings và thư viện temp riêng. M1 giữ bằng chứng lịch sử trong [m1-validation.md](m1-validation.md).

Context7 không khả dụng theo ràng buộc chạy ngoài sandbox của phiên này; đã đối chiếu bằng tài liệu chính thức [Qt QThread](https://doc.qt.io/qtforpython-6/PySide6/QtCore/QThread.html), [QImageReader](https://doc.qt.io/qtforpython-6/PySide6/QtGui/QImageReader.html) và [Python zipfile](https://docs.python.org/3/library/zipfile.html). Các kết quả bên dưới dựa trên test chạy thật, không dựa riêng vào tài liệu.

## Bằng chứng theo task

| Task | Triển khai và kiểm tra |
| --- | --- |
| M2.1 | Chốt manifest v1/ZIP/giới hạn, UUID nội bộ, AppLocalDataLocation, ID trùng case-insensitive. Hai gói mẫu có 38 file, manifest gốc, CRC đúng. Product/architecture/AGENTS đã theo định hướng cá nhân. |
| M2.2 | 9 test archive pass: đường dẫn, ADS/device/tên Windows/case/NFC, file-directory collision, symlink/FIFO, mã hóa/kiểu nén, giới hạn header và byte thực, hủy, CRC/DEFLATE hỏng, directory entry và dọn stage. |
| M2.3 | 6 test importer pass: commit, duplicate/case/mẫu, thiếu frame/manifest lỗi/PNG dư, decoder lỗi, rename lỗi, hủy, dọn stage, khóa ghi. QImage giải mã thật phát hiện payload PNG hỏng. |
| M2.4 | 3 test library pass: list/get, mở lại, metadata/version/preview, phân biệt mẫu, bỏ qua staging/gói hỏng, listing không giải mã hoạt ảnh và không cần Qt. |
| M2.5 | 4 test dialog/worker pass: picker hủy, nhập/chọn signal, chặn overlap, lỗi ID, GUI heartbeat, callback đúng GUI thread, close khi worker validate chờ hủy và dọn stage. |
| M2.6–M2.7 | 10 test activation/GUI và 4 test delete pass: đổi/lưu/mở lại/nhả cache, lỗi giữ bộ cũ, settings cũ, CLI, fallback, anchor khác nhau, cấm QPixmap worker, xóa active/inactive/hủy/lỗi, bảo vệ mẫu/phạm vi/reparse, quarantine và dọn lại. Luồng nhập → Sử dụng → mở lại → Xóa chạy qua nút UI, file picker/confirmation được mô phỏng có chủ đích. |
| M2.8 | Toàn bộ hồi quy M1+M2, compileall, 3 smoke, link local và render thư viện; checklist Windows chưa làm được ghi riêng. |

## Lệnh đã chạy và kết quả

Từ thư mục `desktop-pet`:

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

- Lần chạy suite cuối: **70 test, 69 PASS, 1 SKIP**, 27,746 giây; không có failure. Skip là test tạo symlink thật vì host không cho tạo symlink. Archive chứa symlink và guard reparse vẫn có test; guard filesystem có phần được mô phỏng, chưa khẳng định đã thử junction Windows thực tế.
- Compileall pass. Ba smoke đã được gọi bằng subprocess và kiểm tra từng mã thoát: đều **exit 0**; thư mục lỗi có thông báo và fallback code. CI được cập nhật chạy cùng ba ca nhưng chưa có kết quả CI GitHub.
- Suite trước khi bổ sung ba test cuối cũng chạy trên Python hệ thống không có Qt: 67 test, 41 pass, 26 skip (Qt/symlink). Các module domain/metadata/archive/library không bắt buộc import Qt; decode ảnh chỉ cần Qt khi nhập hoặc kích hoạt thật.
- Các log `libpng error`, `Cannot decode`, `read only` trong suite là ca lỗi được tạo có chủ đích; assertion kiểm tra app giữ trạng thái hoặc rollback đúng.
- Hai gói `samples/*.petpack` được tạo lại bằng tool chuẩn, zipfile.testzip không phát hiện CRC lỗi; mỗi gói có 38 entry đúng nguồn M1. Mẫu ID `sample-cat` được bảo vệ; `mochi-demo` dùng để nhập thành công.

## Sửa lỗi tìm được khi triển khai

- QImageReader giữ QFile trong traceback của PNG hỏng, gây WinError 32 lúc rollback. Đã đóng device trước khi báo lỗi; test hủy/decoder hỏng không để stage dang dở.
- Tách prepare QImage ở worker và adopt QPixmap ở GUI; adopt kiểm tra thread. Swap lỗi không đổi bộ cũ, swap thành công bỏ cache cũ. Không thêm xử lý đĩa vào paint loop.
- Main tắt quit-on-last-window-closed: đóng cửa sổ thư viện không làm thú cưng/khay thoát. Close app khi worker bận yêu cầu hủy và chờ finished, không terminate thread.
- Xóa có điểm gỡ đăng ký rõ ràng: lỗi rename giữ gói cũ, lỗi dọn sau rename giữ phần còn lại trong stage cách ly; UI báo đúng kết quả và mẫu vẫn hoạt động.

## Kiểm tra bố cục

Đã render và xem [ảnh cửa sổ thư viện](images/m2-library.png), 520×440, hai thú cưng, preview/tên/nguồn/version và nút nhập/sử dụng/xóa đọc được, không cắt nút. Plugin offscreen không có font hệ thống tự động, nên riêng script render đã nạp Segoe UI có sẵn trên máy; không đưa file font vào dự án và không thay font native của app. Đây là kiểm tra bố cục offscreen, không phải nghiệm thu tương tác Windows thật.

## Dữ liệu và các giới hạn được giữ rõ

- Thư viện: `AppLocalDataLocation/library`, thường `%LOCALAPPDATA%\Itachi\DesktopPet\library`; gói trong `pets/pet-<uuid>/`, stage trong `.staging/stage-<uuid>/`. `.library.lock` điều phối ghi/dọn, không phải single-instance guard cho toàn bộ app.
- Chưa ghi đè/cập nhật gói cùng ID. Không giải mã tất cả frame khi mở danh sách; metadata lỗi bị bỏ qua, payload ảnh lỗi được phát hiện khi kích hoạt.
- `--pet-dir` chỉ ưu tiên khi mở phiên, không tự ghi đè selected_pet_id. Chủ động chọn Sử dụng trong UI là một lựa chọn mới được lưu. Xóa gói CLI đang dùng vẫn giữ lựa chọn khác đã lưu khi phù hợp.
- Nếu commit nhập đã hoàn tất trước khi nhấn hủy/thoát, gói hợp lệ được giữ; không có gói nửa chừng được đăng ký.
- Chưa đo hiệu năng dài hạn, chưa thử máy nhiều màn hình/DPI và chưa có bản Windows độc lập không cần Python. Đây là các mốc sau, không triển khai trong M2.

## Các bước bạn cần thử trực tiếp trên Windows

Chạy từ thư mục dự án, không để `QT_QPA_PLATFORM=offscreen` trong terminal:

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m pet_app.main
```

1. Chuột phải mèo/khay → Thư viện thú cưng. Đóng/mở lại cửa sổ thư viện: mèo và khay vẫn chạy, chữ/preview/nút đọc được trên DPI của bạn.
2. Nhập `samples/mochi-demo.petpack`, nhấn Sử dụng, đổi kích thước, kéo/thả và chọn đứng/đi/ngủ; kiểm tra điểm chạm đất, lật và độ mượt bằng mắt.
3. Thoát app rồi mở lại: giữ Mochi Demo, vị trí/kích thước/luôn nổi. Nhập lại cùng gói: lỗi trùng ID và gói cũ vẫn dùng được. Hủy picker không đổi danh sách.
4. Xóa gói không đang dùng rồi nhập lại; kích hoạt và thử xóa gói đang dùng. Hủy xác nhận trước để kiểm tra không có thay đổi, sau đó xác nhận và kiểm tra về mẫu. Mẫu không có nút xóa khả dụng.
5. Thử `--pet-dir src/pet_app/assets/sample-cat` khi đã lưu một gói khác; đóng/mở bình thường phải khôi phục gói đã lưu. Gói hỏng/mất cần fallback hoặc báo lỗi mà không làm sập app.
6. Nhập gói lớn hợp lệ: kéo mèo/menu vẫn đáp ứng; thử hủy và Thoát khi đang nhập. Kết quả phải là gói hoàn chỉnh hoặc không có gói mới, không thấy mục dang dở trong thư viện.
7. Gõ trong editor khi mèo đi: không mất focus. Kiểm tra click-through vùng trong suốt, hai màn hình/DPI, các biên và sleep/resume theo checklist M1 còn lại. Theo dõi CPU/RAM khi chạy lâu; agent chưa tự xác nhận các mục này.

Nếu PowerShell chặn run.ps1, lệnh Python trực tiếp ở trên không cần thay đổi execution policy. Tài liệu sản phẩm và kiến trúc hiện chỉ theo app cá nhân offline. Dừng sau M2, không tự thực hiện M3–M6.
