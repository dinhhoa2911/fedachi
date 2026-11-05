# M4 — Portable Windows cá nhân, 2026-11-05

Bản vá hiển thị mới nhất là **0.4.1**, tại `dist/FetiDachi-0.4.1/` và ZIP
cùng phiên bản. Xem [bằng chứng/checklist bản vá](render-regression-0.4.1.md).
Các thông số 0.4.0 dưới đây giữ làm lịch sử M4; không dùng nhầm bản cũ khi
nghiệm thu lỗi vùng vẽ.

Chủ dự án xác nhận dùng thử M3 ổn và chấp nhận chuyển M4. Xác nhận này
không biến từng mục chưa thử trong [M3](m3-validation.md) thành PASS.
M4 đã có bản bàn giao; vẫn chờ thử bản đóng gói trên Windows sạch và dùng
trực tiếp hằng ngày. M5 chưa bắt đầu.

## Chạy bản portable

Giải nén `dist/FetiDachi-0.4.0-windows-x64.zip`, mở thư mục
`FetiDachi-0.4.0`, nhấp đúp `FetiDachi.exe`. Giữ nguyên cả `app/`,
`runtime/`, file exe và các file đi kèm. Không cần cài Python, pip hay
PySide6 trên máy đích. Yêu cầu Windows 10/11 x64 với .NET Framework 4.x
của Windows; chưa kiểm tra trên máy/VM sạch độc lập.

Thoát bản đang chạy từ khay trước khi chuyển bản chương trình. Thư viện,
settings vẫn dùng identity `Itachi/DesktopPet` và đường dẫn Qt AppData cũ:
`AppConfigLocation/settings.json`, `AppLocalDataLocation/library`.
Không chuyển dữ liệu vào thư mục portable, không ghi đè hoặc thay gói cá nhân.
Không tạo registry/startup/shortcut. M4.2 giữ SKIPPED; chưa có single-instance
toàn app, vì vậy chỉ mở một bản mỗi lần.

## Sao lưu và khôi phục

Thoát app trước khi sao lưu để settings trên đĩa là bản mới nhất. Mở PowerShell
trong thư mục portable và chọn đường dẫn backup mới:

```powershell
.\FetiDachi.exe --backup-to "$env:USERPROFILE\Desktop\pet-backup-01.fetibak"
```

Backup chỉ chứa các trường settings được hỗ trợ và tài nguyên của thú cưng
đã nhập. Không chứa log, staging, file tùy ý, API key hoặc bí mật thêm vào
settings. Mẫu đi kèm không cần sao lưu. SHA-256 phát hiện hỏng dữ liệu,
không phải chữ ký xác thực nguồn. Backup chứa ảnh cá nhân nên cần tự giữ kín.

Khôi phục vào **thư mục profile chưa tồn tại**, rồi mở với cùng tham số:

```powershell
.\FetiDachi.exe --restore-from "$env:USERPROFILE\Desktop\pet-backup-01.fetibak" --profile-dir "$env:LOCALAPPDATA\FetiDachi-Recovered-01"
.\FetiDachi.exe --profile-dir "$env:LOCALAPPDATA\FetiDachi-Recovered-01"
```

Không dùng lại tên profile đã tồn tại, kể cả thư mục rỗng. Khôi phục kiểm tra
schema, hash, danh sách entry và toàn bộ petpack/PNG trước khi commit nguyên tử;
lỗi dọn staging và giữ nguyên profile hiện tại. Giới hạn backup 512 MiB
(cả file và tổng entry ngoài ZIP), petpack 100 MiB, metadata 1 MiB,
tối đa 1000 thú cưng và 2 GiB dữ liệu giải nén bên trong petpack.
Lựa chọn, kích thước, vị trí và chế độ đã lưu được phục hồi; pause/ẩn là tạm thời.

## Build và rollback

Build local bằng Python 3.11 Windows x64 trong `.venv` hiện có:

```powershell
.\.venv\Scripts\python.exe tools/build_portable.py --output dist/FetiDachi-0.4.0
.\.venv\Scripts\python.exe tools/validate_portable.py dist/FetiDachi-0.4.0 --report docs/m4-portable-check.json
```

Builder từ chối output đã tồn tại: giữ bản cũ và chọn tên output mới khi build lại.
Dùng CPython/PySide6 local, PE import/dependency closure và launcher C# GUI.
Không tải dependency khi build. PyInstaller không cài được do truy cập mạng;
thử tải bằng Computer Use đã dừng vì không xác minh được URL Edge, không tiếp
tục browser. Công cụ có sẵn đủ tạo bản portable local.

Bundle có icon, sample-cat, license, `build-info.json`, `SHA256SUMS.txt`
và `CACH-CHAY.txt`; không có .venv, mã nguồn dự án ngoài package chạy hoặc
các petpack cá nhân trong samples. Phiên bản ứng dụng và launcher là 0.4.0.
Để rollback chương trình, thoát app rồi chạy cả thư mục bản cũ đã giữ lại;
không chép đè từng file runtime. Nếu cần rollback dữ liệu, khôi phục backup
vào profile mới như trên. M4 không thay schema settings hoặc petpack v1.

## Bằng chứng thực chạy

- Suite: `PYTHONPATH=src`, `QT_QPA_PLATFORM=offscreen`,
  `.venv/Scripts/python.exe -m unittest discover -s tests -q`:
  **95 test, 94 PASS, 1 SKIP**, 67.590 s. SKIP do host không cho tạo symlink;
  các dòng libpng lỗi và log permission là fixture lỗi có chủ ý.
- Năm test backup: roundtrip, lọc bí mật, chống ghi đè, hash/entry lỗi,
  lỗi commit và giới hạn ZIP đều PASS.
- [Báo cáo exe](m4-portable-check.json): PASS với PATH chỉ System32,
  PYTHONHOME/PYTHONPATH trỏ sai và CWD độc lập. Python isolated;
  module/plugin và python311/Qt6Core/Gui/Widgets DLL đều trong bundle.
- Exe: nhập, decode, kích hoạt, lưu/mở lại, CLI không đổi ID đã lưu,
  xóa đang dùng/fallback và dọn staging PASS. Xác nhận xóa được mô phỏng
  trên cửa sổ thử; không phải kiểm tra thao tác nhấp chuột của người dùng.
- Backup/restore qua exe giữ lựa chọn/settings/tài nguyên, từ chối profile
  đã tồn tại; hash profile nguồn không đổi. Toàn bộ dùng profile tạm.
- Copy sang thư mục khác có dấu/khoảng trắng và mở cùng profile vẫn đúng.
  Đây là thay thư mục cùng bản 0.4.0, chưa phải thử nâng cấp schema tương lai.
- Smoke cả Qt offscreen và Windows native PASS; không thay thế nghiệm thu
  Explorer, focus, click-through hoặc dùng dài hạn.
- `compileall -q src tests tools` PASS. Bundle 176 file, 76.240.758 byte.
  ZIP 32.981.250 byte, CRC toàn bộ PASS; SHA256SUMS trong bundle khớp toàn bộ.
  ZIP SHA-256:
  `e964c44a9e938e856275d0b6aa4b4c26e4eff9af8ef3dbafc1dcaa6bacc9765f`.

## Checklist bàn giao còn chờ

- [ ] Giải nén trên Windows x64 không cài Python; nhấp đúp exe từ Explorer.
- [ ] Bản exe đọc đúng thư viện và settings cá nhân hiện có; thử đổi thú cưng,
  cài đặt rồi thoát/mở lại. Không xóa thú cưng cần giữ để kiểm thử.
- [ ] Nhập một gói thử riêng, chọn và xóa có xác nhận; kiểm tra menu/khay/Thoát.
- [ ] Thử backup rồi restore vào profile mới, so sánh lựa chọn/cài đặt/tài nguyên.
- [ ] Thoát, chuyển sang thư mục chương trình mới và kiểm tra dữ liệu vẫn còn.
- [ ] Dùng một buổi; kiểm tra focus/nhấp xuyên, khóa/mở khóa, sleep/resume;
  mixed-DPI và rút/cắm màn hình nếu có phần cứng. Các mục M3 chưa thử vẫn chờ.

M4.1 và M4.4 giữ BLOCKED tại phần nghiệm thu Windows thực còn thiếu;
M4.3 DONE, M4.2 SKIPPED. Không tự bật startup, không triển khai M5.
