# Itachi Desktop Pet — Hamster Companion

Ứng dụng desktop bằng Python + PySide6 để sử dụng cá nhân trên Windows. Nhánh hamster-companion mở rộng nền M4 với hành vi hamster và Keyboard Buddy. Thư viện và thú cưng chạy offline; không cần tài khoản hoặc server.

## Trạng thái hiện tại

- Nền desktop đã có bộ phát PNG, hành vi đứng/đi/ngủ/kéo, menu, khay, settings và thư viện .petpack.
- Bản portable gần nhất: 0.4.1, sửa hồi quy vùng vẽ/mask. Chủ dự án đã xác nhận lỗi “thủng” hình được sửa; FIX-01 DONE.
- Nền nhánh được ghi trong báo cáo là M4 0.4.1, commit 9deebab; kiểm tra Git thực tế trước khi dùng làm mốc so sánh.
- H2.5 đã duyệt, H3.3 được tạm duyệt để tiếp tục. H4 đã có Keyboard Buddy tùy chọn với fixture kỹ thuật; chờ kiểm tra gõ thật và ảnh Keyboard Buddy của Itachi. Xem TASKS.md và tài liệu nghiệm thu H4.
- TASKS.md là nguồn duy nhất về phạm vi và tiến độ. M5–M6 của roadmap chính tạm dừng.
- Không tự bật startup; M4.2 giữ SKIPPED.

## Chạy bản portable hiện có

Giải nén toàn bộ dist/FetiDachi-0.4.1-windows-x64.zip, giữ cả thư mục rồi mở FetiDachi.exe. Không chạy từ trong ZIP và không chép riêng EXE. Không cần Python cài sẵn; app dùng lại AppData và thư viện cũ theo identity hiện có.

Đây là bản nền 0.4.1, không tự có tính năng mới của nhánh hamster. Sau khi hoàn thành tính năng phải build bản mới để thử.

Xem docs/m4-validation.md về build/backup/restore và docs/render-regression-0.4.1.md về lỗi vùng vẽ. Chỉ coi mục kiểm tra Windows sạch hoặc dùng thử dài hạn là đạt khi có kết quả thực.

## Chạy từ mã nguồn trên Windows

Cần Python 3.11 trở lên. Mở PowerShell trong thư mục gốc dự án:

```powershell
.\run.ps1
```

Nếu script bị chặn, cài và chạy trực tiếp:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m pet_app.main
```

Nếu .venv đã có dependency, chỉ cần hai lệnh cuối. Dùng .venv trong chính repository, tránh nhầm môi trường ở thư mục cha. Lần đầu cần mạng để cài dependency; sử dụng pet đã có không cần mạng. Không mặc định cài Pillow, FFmpeg, model AI hoặc dịch vụ khác. Nếu nhánh cần dependency mới, ghi rõ vào cấu hình và hướng dẫn.

Không chạy đồng thời bản nguồn và portable khi đối chiếu hiển thị hoặc thao tác dữ liệu.

## Điều khiển hiện có

- Giữ chuột trái để kéo; chuột phải vào nhân vật hoặc khay để mở menu.
- Chọn đứng/đi/ngủ. Khi tự động bật, lựa chọn thủ công tồn tại khoảng 4–9 giây theo nền hiện tại.
- Cài đặt gồm kích thước, luôn nổi và tự đổi hành động.
- Tạm dừng đóng băng di chuyển, chuyển trạng thái tự động và timeline; vẫn mở menu, kéo được.
- Ẩn/hiện qua khay; nhấp đúp khay để hiện. Hiện lại giữ pause trước đó. Không cho ẩn khi không có khay.
- Đưa thú cưng về màn hình chính giúp tìm lại cửa sổ.
- Mở lại app luôn hiện và không pause; trạng thái ẩn/pause không được lưu.
- Các trường hợp focus, click-through, sleep/lock, nhiều màn hình và mixed-DPI cần kiểm tra Windows thật theo tài liệu nghiệm thu.

## Thư viện cá nhân

1. Chuột phải → Nhập .petpack… hoặc Thư viện thú cưng….
2. Nhập samples/mochi-demo.petpack, chọn Sử dụng.
3. Muốn xóa, chọn gói → Xóa… và xác nhận. Xóa gói đang dùng sẽ chuyển về mẫu trước. Mẫu đi kèm không được xóa.

Gói trùng ID không phân biệt hoa/thường, ZIP lỗi hoặc PNG hỏng bị từ chối. Nhập/giải mã chạy worker; đóng app sẽ hủy tác vụ và đợi dọn staging khi phù hợp. Gói đã commit thành công được giữ.

Thư viện thường tại %LOCALAPPDATA%\Itachi\DesktopPet\library\; settings dùng AppConfigLocation theo identity hiện có. Không đổi identity khi thêm hamster. Các gói người/chibi vẫn phải dùng được.

sample-cat.petpack giữ ID mẫu nên bị từ chối nhập do trùng ID. Xem samples/README.md, docs/petpack-format.md và docs/m2-validation.md.

Ưu tiên thư mục tài nguyên cho một phiên chạy:

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m pet_app.main --pet-dir 'D:\Pets\Itachi'
```

--pet-dir không tự nhập gói hay ghi đè ID đã lưu. Nếu chọn Sử dụng trong thư viện, lựa chọn chủ động đó được lưu. Thư mục lỗi dùng fallback theo nền hiện có.

## Hamster Companion — Phạm vi dự kiến

### Duyệt ngoại hình H2.1

Mở [preview local](build/hamster-h2-review/index.html) hoặc
[ảnh tổng quan](build/hamster-h2-review/itachi-review-r1.png).
Nguồn tham chiếu là preview có sẵn trong `samples/itachi.petpack`; chưa tìm
thấy ảnh gốc riêng. Các ô là sơ đồ đạo cụ với cùng ảnh đó, chưa phải sáu pose
hoặc hoạt ảnh. [Đặc tả](docs/hamster-h2-design.md) và
[bằng chứng H2.1](docs/hamster-h2-validation.md) ghi thông số, budget và phần
cần chủ dự án duyệt tại thời điểm H2.1. Đây là preview lịch sử; H2.5 hiện đã
được duyệt, H3 đang được kiểm tra, Keyboard Buddy chưa triển khai.

### Thử Wheel Run của H1 bằng mã nguồn

Tại thư mục gốc `D:\DH\Itachi\desktop-pet`, thoát các bản app đang chạy rồi
chạy PowerShell dưới đây. Fixture đã có từ H1.3 thì dùng lại; bộ tạo từ chối
ghi đè thư mục cũ. Profile thử nằm riêng trong `build/`, không dùng AppData thật.

```powershell
$env:PYTHONPATH = 'src'
$env:QT_QPA_PLATFORM = 'windows'
if (-not (Test-Path 'build\hamster-h1-fixture')) {
    .\.venv\Scripts\python.exe tools/build_hamster_fixture.py --output build/hamster-h1-fixture
}
.\.venv\Scripts\python.exe -m pet_app.main --companion-dir build/hamster-h1-fixture --profile-dir build/hamster-h1-preview-profile
```

Chờ nạp xong, chuột phải vào pet/khay → **Hành động hamster → Wheel Run**.
Clip chạy tại chỗ khoảng 6 giây hoạt động rồi về idle. Pause/ẩn/lock giữ
tiến độ; kéo hoặc chọn đứng/đi/ngủ hủy clip. Lỗi nạp hiện trong cửa sổ thư
viện và giữ bộ cũ; chỉ có menu sau khi capability được nạp đầy đủ.

`--companion-dir` dành cho bản nguồn nhánh này, không dùng đồng thời với
`--pet-dir`. Companion không được nhập vào thư viện v1 hoặc lưu vào settings;
chọn pet từ thư viện sẽ tắt companion. [Bằng chứng/checklist H1](docs/hamster-h1-validation.md).
Portable **0.4.1 hiện có chưa chứa tích hợp H1.4**; chưa build bản mới.

### Bộ hành động đích (H2 trở đi)

Thử bản sửa Drink Break H2 (2026-11-07): xem lệnh xuất companion riêng và
chạy `--companion-dir` trong [bằng chứng H2](docs/hamster-h2-validation.md).
Drink Break phát ba vòng theo frame/FPS rồi về idle, Tiny Kiss một lượt.
Bộ local nguồn có Drink Break `loop: false` cần xuất lại theo hợp đồng mới;
không dùng trực tiếp bộ cũ với runtime mới. Chủ dự án đã duyệt H2.5.

### Lịch tự động H3

Chạy bản local từ PowerShell (runtime hiện có trên máy này):

```powershell
$env:PYTHONPATH = 'src;.;.venv/Lib/site-packages'
$env:QT_QPA_PLATFORM = 'windows'
py -3.13 -m pet_app.main --companion-dir build/itachi-h2-drink-3-loops --profile-dir build/hamster-h3-preview-profile
```

Trong Cài đặt, bật/tắt **Tự đổi hành động hamster**. Lịch chọn năm hành động
có clip, có cooldown và tránh chọn liên tiếp cùng action. Giữa hai lượt có
khoảng nghỉ 8–15 giây; trong khoảng đó chọn đứng, đi hoặc ngủ, có thể đổi
động tác cơ bản sau 4–9 giây. Nếu chưa có action đủ cooldown thì tiếp tục
các động tác cơ bản, không cố định ở đứng. Chọn action bằng menu vẫn đổi ngay.
Tiny Kiss chỉ menu hoặc nhấp đúp trái rồi thả nếu không kéo. Drink
Break vẫn ba vòng mỗi lượt, có thể chọn lại sau đó. Chọn thủ công giữ quyền
đến hết lượt; kéo/đổi hành động ngắt được. Gói v1 giữ hành vi tự động cũ.
[Bằng chứng và checklist H3](docs/hamster-h3-validation.md).

Nhân vật ưu tiên là Itachi. Đạo cụ được vẽ sẵn trong frame ở bản đầu; chưa xây hệ thống đạo cụ vật lý riêng.

| Hành động | Nội dung | Kích hoạt dự kiến |
| --- | --- | --- |
| Wheel Run | Chạy trong bánh xe | Tự động hoặc menu |
| Drink Break | Uống từ bình nước | Tự động hoặc menu |
| Nap Time | Cuộn người ngủ trên đệm | Tự động hoặc menu |
| Pancake Pose | Nằm bẹp thư giãn | Tự động hoặc menu |
| Tiny Kiss | Động tác hôn về phía người dùng | Menu hoặc nhấp đúp nhân vật |
| Desk Supervisor | Đứng quan sát với trang phục tùy bộ ảnh | Tự động hoặc menu |

Các hành động này cần code điều phối và tài nguyên riêng. Gói Itachi chỉ có idle/walk/sleep vẫn là gói cơ bản, không tự có đủ hành động trên.

Chỉ hiển thị hành động thực sự được gói hỗ trợ. Gói cũ không có phần mở rộng tiếp tục chạy bình thường. Hợp đồng mở rộng phải được chốt trong H1 trước khi tạo bộ tài nguyên cuối.

## Keyboard Buddy — Bản thử H4

Keyboard Buddy là chế độ hamster phản ứng theo nhịp gõ, chưa phải mô phỏng bàn phím đầy đủ hay hiển thị từng ký tự.

- Mặc định tắt; chỉ theo dõi bàn phím khi người dùng bật chế độ.
- Itachi ngồi tại vị trí chọn, không tự đi lang thang.
- Gõ phím làm hamster phát động tác gõ/nhún chân; ngừng gõ khoảng 0,2 giây thì về idle. Giữ riêng Ctrl/Shift/Alt/Win không tính là gõ.
- Gom sự kiện và giới hạn nhịp cập nhật; không reset timeline sau mỗi phím.
- Không chặn, sửa, phát lại phím hoặc giành focus.
- Chỉ giữ thời điểm và số lượng sự kiện trong bộ nhớ; không lưu ký tự, tên cửa sổ hoặc nội dung đang nhập.
- Pause/ẩn/khóa máy tạm ngừng theo dõi; tắt chế độ, đổi sang pet không hỗ trợ hoặc thoát app phải giải phóng listener.
- Không tự nâng quyền. Nếu không quan sát được một ứng dụng, báo giới hạn thay vì yêu cầu quyền admin mặc định.

Nguồn Windows dùng Raw Input, lọc tạm sự kiện nhấn xuống và phím bổ trợ,
xóa ngay buffer chứa mã phím; chỉ chuyển thời điểm/số lượng sang domain,
không đọc ký tự hoặc lưu/log mã phím. Menu **Cài đặt → Keyboard Buddy** chỉ
bật được khi companion khai báo đủ hai clip. Bộ Itachi H2 hiện thiếu clip
này nên hiển thị lý do và không giả phát bằng idle.

Thử bằng fixture CC0 riêng (mèo kỹ thuật, chưa phải ảnh Itachi cuối):

```powershell
$env:PYTHONPATH = 'src;.;.venv/Lib/site-packages'
$env:QT_QPA_PLATFORM = 'windows'
# Chỉ tạo nếu chưa có; công cụ từ chối ghi đè output:
py -3.13 tools/build_keyboard_fixture.py --output build/keyboard-buddy-h4-fixture
py -3.13 -m pet_app.main --companion-dir build/keyboard-buddy-h4-fixture --profile-dir build/hamster-h4-preview-profile
```

Mode tắt mỗi lần mở app. Bật thì giữ vị trí, ngừng lịch tự động mà vẫn giữ
lựa chọn đã lưu; tắt thì trả quyền theo lựa chọn cũ. Menu action thủ công
tạm ngừng listener đến hết lượt; chọn đứng/đi/ngủ từ menu tắt mode. Pause/
ẩn/lock/kéo tạm ngừng listener, resume bỏ sự kiện cũ. Lỗi listener hiện
trong menu, không làm mất chức năng desktop. Chưa hứa quan sát được app
nâng quyền hoặc secure desktop; không tự yêu cầu administrator.
[Kết quả và checklist bàn phím thật](docs/hamster-h4-validation.md).

## Kiểm tra

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pet_app.main --smoke-test
```

Test domain/metadata không cần Qt; test Qt có thể SKIP khi môi trường không đáp ứng. Kiểm thử dùng profile/thư viện tạm, không xóa hoặc ghi đè dữ liệu thật.

Bằng chứng được giữ theo từng mốc trong TASKS.md. Báo cáo sửa 0.4.1 ghi suite 97 test: 95 PASS, 2 SKIP; native regression riêng 1 PASS. Đây là số liệu báo cáo lịch sử, không phải kết quả chạy lại của nhánh hamster.

Ưu tiên kiểm tra lỗi thủng hình trên nền sáng/tối khi đổi hành động, hướng, kích thước, pause/ẩn/hiện; phân biệt alpha tài nguyên và mask cửa sổ. Offscreen không chứng minh trải nghiệm Windows đã đạt.

Sau H4 cần kiểm tra gõ tiếng Việt, phím tắt, giữ phím và thao tác trong editor/trình duyệt. Kết quả chưa thử phải ghi rõ.

## Dữ liệu và log

Log nền tại AppLocalDataLocation/logs/errors.log, xoay 256 KiB mỗi file và hai bản cũ. Giữ chính sách chỉ ghi mã sự kiện/loại lỗi; không ghi nội dung bàn phím, ảnh, token hoặc dữ liệu cá nhân. Sao lưu bằng luồng M4 hiện có theo docs/m4-validation.md.

## Tiến độ và tài liệu

- TASKS.md: roadmap hamster, phạm vi hiện tại và lịch sử M1–M6.
- AGENTS.md: nguyên tắc phát triển dùng chung.
- docs/architecture.md: kiến trúc thực tế.
- docs/petpack-format.md: định dạng gói thực tế.
- docs/render-regression-0.4.1.md: bằng chứng bản sửa hiển thị.
- docs/hamster-product.md: được đối chiếu/cập nhật trong H1.

tasks/HAMSTER_TASKS.md là mục lục trỏ về TASKS.md, không có bảng tiến độ riêng. Hợp đồng local: [docs/hamster-action-contract.md](docs/hamster-action-contract.md); bằng chứng/lệnh tạo fixture: [docs/hamster-h1-validation.md](docs/hamster-h1-validation.md). Fixture là tài nguyên kỹ thuật, chưa phải petpack hamster có thể nhập hoặc ảnh Itachi cuối; nguồn có `--companion-dir`, portable 0.4.1 cũ không có tích hợp này.

Nguồn bộ mẫu: src/pet_app/assets/sample-cat/SOURCE.md. Tạo lại PNG mẫu bằng python tools/generate_sample_pet.py. Không chạy công cụ tạo lại trên tài nguyên cá nhân.
