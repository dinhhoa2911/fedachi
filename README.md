# Itachi Desktop Pet

Ứng dụng thú cưng desktop bằng Python + PySide6 để sử dụng cá nhân trên Windows. Thú cưng và thư viện chạy offline sau khi cài dependency; không cần tài khoản hoặc server.

## Chạy trên Windows

Bản portable mới nhất 0.4.1 (sửa vùng vẽ/mask): giải nén `dist/FetiDachi-0.4.1-windows-x64.zip`, giữ cả
thư mục và mở `FetiDachi.exe`. Không cần cài Python; dùng lại AppData,
thư viện và settings cũ. Không tự bật khởi động cùng Windows.
Xem [cách chạy, backup/restore, build và checklist M4](docs/m4-validation.md).
Xem [bằng chứng sửa hiển thị và checklist 0.4.1](docs/render-regression-0.4.1.md).
M5 tạm dừng đến khi chủ dự án thử xong bản sửa.

Các lệnh dưới đây dành cho chạy từ mã nguồn.

Cần Python 3.11 trở lên. Trong PowerShell tại thư mục dự án:

```powershell
.\run.ps1
```

Lần đầu cần mạng để tải PySide6. Các lần sau chạy offline. Nếu PowerShell chặn script, dùng cách cài thủ công:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\desktop-pet.exe
```

`requirements.txt` cài app cùng các dependency trong `pyproject.toml`, gồm PySide6 và các thành phần Qt đi kèm. Cần Python 3.11 trở lên; không cần tải Pillow, FFmpeg, Redis hoặc dịch vụ AI. Test domain/metadata và công cụ tạo PNG dùng thư viện chuẩn; test tích hợp Qt dùng PySide6 đã cài.

Nếu `.venv` đã có PySide6 và PowerShell chặn `run.ps1`, chạy trực tiếp từ mã nguồn, không cần thay đổi execution policy:

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m pet_app.main
```

Giữ chuột trái để kéo mèo. Chuột phải vào mèo hoặc khay để chọn đứng/đi/ngủ, thư viện và các điều khiển tạm thời. Trong **Cài đặt** có tự đổi hành động, luôn nổi và kích thước. Tự đổi hành động bật thì lựa chọn thủ công tồn tại 4–9 giây. Vị trí/kích thước/luôn nổi/chế độ tự động và ID thư viện được lưu trong AppConfigLocation (Windows thường dưới AppData/Local/Itachi/DesktopPet).

## Điều khiển hằng ngày — M3

- **Tạm dừng**: chọn để dừng di chuyển, tự đổi hành động và timeline; chọn lại để tiếp tục. Vẫn mở menu và kéo thủ công được. Tiếp tục không cộng dồn thời gian đã chờ.
- **Ẩn thú cưng / Hiện thú cưng**: dùng từ menu khay, hoặc nhấp đúp biểu tượng khay để hiện. Khi ẩn, timer animation dừng; hiện lại giữ trạng thái pause trước đó. Không cho ẩn nếu không có khay, và tự hiện lại nếu phát hiện khay mất.
- **Đưa thú cưng về màn hình chính**: giữ chức năng cũ và hiện lại nếu đang ẩn. Mở app lại luôn hiện và không pause; hai trạng thái tạm không được lưu vào settings.
- Theo dõi thêm/rút màn hình, work area và DPI bằng Qt logical geometry; không nhân DPR vào tọa độ hai lần. Có thể thu nhỏ nếu vùng làm việc nhỏ hơn canvas. Chưa xác nhận mixed-DPI trên phần cứng thật.
- Khi nhận thông điệp sleep/lock Windows, app đóng băng đồng hồ phiên; wake/unlock đặt lại mốc, vẫn giữ pause/ẩn của bạn. Hook native, focus và click-through cần kiểm tra Windows theo [checklist M3](docs/m3-validation.md).

Log lỗi ở `AppLocalDataLocation/logs/errors.log`, xoay tối đa 256 KiB mỗi file với 2 bản cũ. File chỉ ghi mã sự kiện và loại lỗi, không lưu tên/ảnh/đường dẫn cá nhân, nội dung exception, token hoặc traceback. Lỗi chi tiết của thao tác thư viện vẫn hiển thị tại cửa sổ đang dùng. Log không ghi được cũng không làm app dừng.

## Phạm vi hiện có

- Cửa sổ trong suốt, không viền; cấu hình tránh nhận focus.
- Mèo mẫu phát từ 36 PNG trong suốt cho đứng/đi/ngủ; renderer code được giữ làm fallback khi bộ local không hợp lệ.
- Bộ hành vi đứng/đi/ngủ/kéo tách khỏi Qt; đi ngang và quay đầu ở biên màn hình.
- Menu, khay hệ thống, đổi kích thước, lưu JSON và khôi phục cửa sổ bị lạc màn hình.
- Mask theo hình vẽ cho phần ngoài nhân vật nhấp xuyên.
- Nhập ZIP `.petpack` có kiểm tra dữ liệu/đường dẫn, thư viện local có preview, kích hoạt và lưu lựa chọn, xóa có xác nhận.

Nhân vật mẫu dùng để kiểm chứng kỹ thuật, chưa phải chất lượng hình ảnh cuối cùng. Đã có bản portable `.exe` 0.4.1; công cụ chuẩn hóa frame M5 chưa triển khai. Backend dịch vụ, tài khoản, thanh toán, cửa hàng và website không thuộc định hướng cá nhân; AI là tùy chọn về sau và không được gọi mặc định.

## Thư viện cá nhân — M2

1. Chuột phải vào mèo hoặc khay → **Nhập .petpack…** hoặc **Thư viện thú cưng…**.
2. Chọn [samples/mochi-demo.petpack](samples/mochi-demo.petpack) để thử. Nhập xong chọn **Sử dụng**; lựa chọn được lưu ngay và khôi phục ở lần mở sau.
3. Chọn gói đã nhập → **Xóa…** và xác nhận. Nếu đang dùng, app chuyển về mẫu trước khi xóa. Không xóa được mẫu đi kèm.

Hủy picker không đổi dữ liệu. Nhập trùng ID (không phân biệt hoa thường), ZIP lỗi hoặc PNG hỏng bị từ chối và giữ thư viện cũ. App xử lý giải nén/giải mã ở worker, chặn thao tác chồng nhau, có tiến độ và hủy. Đóng cửa sổ thư viện chỉ ẩn cửa sổ đó; chọn Thoát từ mèo/khay sẽ hủy tác vụ đang chạy và đợi dọn staging. Nếu commit đã hoàn tất, gói hợp lệ được giữ lại.

Thư viện nằm ở `AppLocalDataLocation/library`, Windows thường là `%LOCALAPPDATA%\Itachi\DesktopPet\library`. Gói đã nhập ở `pets/pet-<uuid>/`; `.staging/` chứa dữ liệu tạm và được dọn dưới khóa ghi. Không cần database. Gói mất/hỏng được bỏ qua hoặc fallback về mẫu; nếu Windows khóa file lúc xóa, phần còn lại được cách ly để dọn sau, không đưa vào danh sách.

[Gói sample-cat](samples/sample-cat.petpack) giữ ID mẫu nên bị từ chối do trùng ID; dùng `mochi-demo` cho lần thử nhập. Xem [samples/README.md](samples/README.md), [định dạng gói](docs/petpack-format.md) và [bằng chứng M2](docs/m2-validation.md).

## Tiến độ M1

M1 đã tích hợp bộ phát PNG với behavior và cửa sổ. Ảnh được nạp trước vào cache; đổi hướng lật quanh điểm neo; đổi kích thước giữ điểm neo với sai số tối đa nửa pixel do tọa độ cửa sổ nguyên, trừ trường hợp clamp sát biên. Thiếu walk/sleep/drag thì hiển thị idle. Theo dõi [TASKS.md](TASKS.md) và [bằng chứng M1](docs/m1-validation.md).

Mặc định app khôi phục lựa chọn thư viện, hoặc dùng PNG mẫu nếu chưa chọn. Để ưu tiên một thư mục local lúc mở app:

```powershell
.\run.ps1 --pet-dir 'D:\Pets\Mochi'
```

Thư mục phải chứa manifest và PNG theo [định dạng v1](docs/petpack-format.md). Nếu thư mục CLI lỗi, app ghi mã `pet_load_failed` vào log và dùng renderer code như M1. `--pet-dir` áp dụng cho phiên hiện tại, không tự nhập gói hoặc ghi đè ID thư viện đã lưu. Nếu bạn chủ động chọn Sử dụng trong thư viện thì đó là lựa chọn mới được lưu.

Tạo lại PNG mẫu bằng thư viện chuẩn Python:

```powershell
python tools/generate_sample_pet.py
```

Nguồn và quyền sử dụng: [SOURCE.md](src/pet_app/assets/sample-cat/SOURCE.md). Đây là tài nguyên tạm phục vụ kiểm thử kỹ thuật.

## Kiểm tra

Kiểm tra logic không cần PySide6:

```powershell
$env:PYTHONPATH = 'src'
python -m unittest discover -s tests -v
```

Sau khi cài dependencies, kiểm tra Qt khởi động và thoát:

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m pet_app.main --smoke-test
```

Checklist thủ công: kéo qua các màn hình/DPI; thử sát bốn biên; nhấp phần trong suốt vào ứng dụng phía sau; gõ trong editor khi mèo đi; đổi luôn nổi; chọn ba trạng thái; khởi động lại kiểm tra cài đặt; thay đổi màn hình; thoát từ khay.

Kết quả mới nhất M1–M3: 90 test, 89 pass, 1 skip symlink; 3 smoke và compileall pass. M3.1/M3.2/M3.4 xong phần code và bằng chứng; M3.3/M3.5 chờ kiểm tra Windows trực tiếp và một buổi dùng thử. Số liệu CPU/RAM được đo với mẫu và offscreen, không phải nghiệm thu hiệu năng pet cá nhân. Xem [m3-validation.md](docs/m3-validation.md); bằng chứng M1/M2 được giữ riêng, chưa có kết quả chạy CI từ GitHub.

Tham khảo API cửa sổ: [Qt QWidget](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QWidget.html).
