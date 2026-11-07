# H3 — Lịch hành vi tự động, 2026-11-07

## Phạm vi và xác nhận

Chủ dự án đã duyệt H2.5 và yêu cầu tiếp tục H3. Nhánh thực tế
`hamster-companion`; giữ toàn bộ thay đổi chưa commit và bộ ảnh ngoài Git
có sẵn. H2.5 DONE theo duyệt cá nhân, không suy thành PASS lỗi native nền,
quyền phát hành tài nguyên hoặc nghiệm thu các trường hợp Windows chưa thử.

H3.1/H3.2 đã hoàn tất kỹ thuật, gồm cập nhật chuyển trực tiếp bên dưới.
H3.3 **BLOCKED** chờ chủ dự án chấp nhận
nhịp chuyển thực tế; không triển khai H4/Keyboard Buddy hoặc build portable.

## Hành vi thực tế

- `domain/hamster_scheduler.py`: scheduler độc lập Qt, RNG có thể thay và
  thời gian từ delta đang hoạt động. Trọng số/cooldown theo
  [hợp đồng](hamster-action-contract.md): Wheel 3/30 s, Drink 2/45 s,
  Nap 1/90 s, Pancake 2/35 s, Supervisor 2/30 s; cooldown tính từ bắt đầu.
- Nghỉ 8–15 giây hoạt động khi nạp/bật tự động/sau kết thúc/thao tác tay.
  Chọn trong clip có thật, không liên tiếp cùng action nếu hỗ trợ nhiều
  action tự động. Bộ chỉ có một action được chọn lại sau cooldown/khoảng nghỉ.
  Tiny Kiss không được chọn tự động.
- Drink Break vẫn ba vòng theo số frame/FPS (bộ H2: ba giây). Người dùng
  chọn lại sau khi kết thúc được ngay, không bị cooldown manual. Request
  cùng clip đang chạy giữ elapsed, không restart frame đầu.
- Window không tick Behavior nền khi có companion. Một tùy chọn
  `automatic` cũ điều khiển scheduler phù hợp với pet; menu đổi nhãn
  “Tự đổi hành động hamster”. Không thêm field settings hoặc đổi identity.
- Manual giữ quyền đến hết hoặc bị ngắt. Kéo/đổi action/đổi pet hủy được;
  thả tạo khoảng nghỉ mới. Tắt tự động hủy clip automatic về idle, giữ clip
  manual. Đổi pet v1 bỏ scheduler và dùng lại hành vi nền cũ.
- Pause/ẩn/lock/sleep không cấp delta; không bù thời gian. Nhấp đúp trái
  chỉ phát Kiss lúc thả nếu không kéo quá ngưỡng Qt; menu phải và khay giữ
  hành vi cũ. Không thay renderer/mask hoặc PNG.

Đối chiếu [QWidget events](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QWidget.html)
và [QApplication.startDragDistance](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QApplication.html)
bằng Context7 (resolve Qt for Python rồi docs). Dùng release để tránh
release thứ hai hủy Kiss vừa bật, và ngưỡng kéo để hủy yêu cầu Kiss.

## Kết quả kiểm tra thực sự chạy

Runtime: Python 3.13 cài sẵn, PySide6 6.12.0 trong site-packages `.venv`.
Launcher `.venv/Scripts/python.exe` vẫn thiếu Python 3.11 đích như đã ghi
ở H2; không sửa môi trường hoặc cài dependency. Mọi profile/thư viện thử
đều tạm hoặc trong `build/`, không dùng AppData cá nhân.

```powershell
$env:PYTHONPATH = 'src;.;.venv/Lib/site-packages'
$env:QT_QPA_PLATFORM = 'windows'
py -3.13 -m unittest discover -s tests -p 'test_hamster*.py' -v
py -3.13 -m unittest discover -s tests -p test_companion_qt.py -v
py -3.13 -m unittest discover -s tests -v
py -3.13 -S -m unittest discover -s tests -p 'test_hamster*.py' -v
py -3.13 -m pet_app.main --companion-dir build/itachi-h2-drink-3-loops --profile-dir build/h3-cli-smoke-profile --smoke-test
py -3.13 -m pet_app.main --smoke-test
py -3.13 -m compileall -q src tools/measure_hamster_runtime.py
git diff --check
```

| Kiểm tra | Kết quả |
| --- | --- |
| Domain action/scheduler, cả không site-packages | 12 PASS |
| Qt companion native Windows | 14 PASS, 75 lượt vẽ đầu đủ vùng, 144 OS hit-test đúng |
| Suite đầy đủ | 133 test: 131 PASS, 1 FAIL, 1 SKIP |
| Smoke nền và companion CLI | PASS |
| Compileall, diff check | PASS |

Domain dùng delta/RNG giả: trọng số, tránh lặp liền, thiếu capability,
cooldown Drink và chọn manual lại ngay, trì hoãn sau can thiệp tay, delta
không hợp lệ. Qt dùng fixture kỹ thuật: một scheduler, ưu tiên manual,
bật/tắt/lưu automatic, pause/ẩn/lock, nhấp đúp/thả/kéo/phải, đổi pet và
giải phóng clip. Các test H2 ba vòng Drink/một vòng Kiss vẫn PASS.

FAIL duy nhất là `test_native_render_qt`: OS hit-route sai 6/1296 điểm,
giống phiên H2; 153 lượt vẽ đầu đầy đủ, 0 đổi mask trong paint. Giữ riêng
để điều tra, không tuyên bố đã sửa. SKIP: máy không cho tạo symlink.
Log suite local: `build/hamster-h3-suite.log`.

## Đo CPU/RAM cùng bộ H2

```powershell
py -3.13 tools/measure_hamster_runtime.py --companion-dir build/itachi-h2-drink-3-loops --seconds 20 --output docs/measurements/hamster-h3-runtime.json
```

Cùng tiến trình, cùng 67 PNG preload, 180 px, native Windows, profile tạm;
manual luân phiên clip khi lượt trước kết thúc, automatic theo lịch thật
(RNG seed 7). Hai chế độ không có cùng chuỗi/thời gian hoạt động, nên không
suy scheduler tự làm CPU giảm theo tỷ lệ từ so sánh này.

| Chế độ | Thời gian | CPU (% một lõi) | Private đầu → cuối (MiB) |
| --- | ---: | ---: | ---: |
| Manual | khoảng 20 s | 5,078 | 51,418 → 52,195 |
| Automatic | khoảng 20 s | 2,579 | 52,195 → 52,195 |

[Số liệu mẫu RAM/tick/paint](measurements/hamster-h3-runtime.json).
Không thấy tăng bất thường trong lượt ngắn này; chưa chứng minh dùng dài
hạn, leak hoặc độ mượt. Không giải phóng/đọc lại PNG trên mỗi frame.

## Bản thử và phần còn chờ

Thoát bản nguồn/portable khác rồi chạy:

```powershell
$env:PYTHONPATH = 'src;.;.venv/Lib/site-packages'
$env:QT_QPA_PLATFORM = 'windows'
py -3.13 -m pet_app.main --companion-dir build/itachi-h2-drink-3-loops --profile-dir build/hamster-h3-preview-profile
```

Nếu chưa có bản xuất, dùng `tools/prepare_h2_drink_preview.py` theo lệnh
trong tài liệu H2, output mới. Không nạp trực tiếp manifest Drink loop false.

Chủ dự án cần thử/chấp nhận để chốt H3.3:

1. Bật Tự đổi hành động hamster, để chạy vài phút: khoảng nghỉ và tần suất
   có dễ chịu không; Drink có quay lại, không có Tiny Kiss tự phát.
2. Chọn Drink hai lần riêng biệt: mỗi lần ba vòng rồi idle; giữa clip kéo
   hoặc chọn action khác phải ngắt. Lịch không giành lại ngay sau thao tác.
3. Nhấp đúp trái rồi thả: Kiss một lượt. Nhấp đúp rồi kéo: kéo được, không
   Kiss. Kiểm tra menu phải/nhấp đúp khay, focus ở editor hoặc trình duyệt.
4. Pause/ẩn/hiện/khóa-mở máy: không nhảy frame/vị trí hoặc dồn action.
   Tắt tự động, đổi sang pet v1 rồi trở lại companion; kiểm tra lựa chọn lưu.
5. Theo dõi CPU/RAM lâu hơn; ghi riêng DPI/nhiều màn hình chưa có điều kiện.

Chưa có xác nhận người dùng cho nhịp H3; không đánh dấu các mục trên PASS.
H2.5 được duyệt không thay thế nghiệm thu H3.3. Dừng tại H3.

## Cập nhật chuyển trực tiếp — 2026-11-07

Theo phản hồi “đổi động tác là thay đổi luôn chứ không quay về động tác đứng
rồi đổi”, bỏ khoảng Idle bắt buộc giữa hai clip khi có action kế tiếp đủ
điều kiện. Khi clip vừa hết và tự động bật, scheduler chọn với
`immediate=True`: bỏ gate khoảng nghỉ, vẫn giữ cooldown/capability và tránh
lặp liền. Window công bố clip mới trước khi chuẩn bị/vẽ frame; không công
bố base Idle trong quá trình bàn giao. Menu A → B cũng có test bảo đảm
không gọi refresh với nguồn base Idle.

Khoảng nghỉ 8–15 giây vẫn dùng sau nạp/bật tự động/lệnh cơ bản/kéo-thả.
Nếu không có clip đủ cooldown, tự động tắt hoặc worker bận, clip hoàn thành
vẫn về Idle chờ; không phát lại Tiny Kiss hoặc Drink quá số lượt đã chốt.
Những mô tả “nghỉ sau mọi lượt” ở phần kiểm tra ban đầu phía trên là lịch sử,
được thay bằng chính sách này. Số CPU/RAM/suite ban đầu chưa đo lại cho
nhịp chuyển mới, không dùng để kết luận hiệu năng của nhịp mới.

Kiểm tra mới đã chạy (cùng runtime và QPA Windows nêu trên):

- `test_hamster*.py`: **13 PASS**, gồm chuyển trực tiếp bỏ khoảng nghỉ
  nhưng vẫn từ chối action thiếu/đang cooldown.
- `test_companion_qt.py`: **15 PASS**, gồm ghi lại mọi nguồn render khi
  menu Wheel → Drink và khi hết lượt Wheel → Drink tự động: chỉ có nguồn
  Drink, elapsed bắt đầu 0, không có nguồn Idle. Native: 75 lượt đầu đủ
  vùng, 144 điểm OS hit-test đúng. Kéo/pause/Kiss/một scheduler vẫn PASS.
- Smoke `--companion-dir build/itachi-h2-drink-3-loops --profile-dir
  build/h3-direct-switch-smoke --smoke-test`: **PASS**.
- `compileall -q src`, `git diff --check`: **PASS**.

Chưa chạy lại toàn suite hoặc đo dài hạn vì thay đổi tập trung vào quyết
định chuyển clip; lỗi hit-test nền trước đó vẫn giữ nguyên trạng thái.
Windows cần thử Wheel → Drink/Nap khi tự động bật, và chọn menu giữa clip,
để xác nhận chuyển trực tiếp phù hợp. H3.3 vẫn chờ nghiệm thu người dùng.

## Cập nhật khoảng nghỉ với ba động tác cơ bản — 2026-11-07

Theo phản hồi mới, thay chính sách chuyển thẳng tự động của mục phía trên:
khôi phục khoảng nghỉ 8–15 giây giữa hai action hamster, dùng `idle`,
`walk`, `sleep` thay vì cố định Idle. Khi clip kết thúc mà tự động bật,
`begin_break()` đặt gate thời gian rồi chọn ngẫu nhiên một trạng thái cơ
bản. Mỗi trạng thái cơ bản giữ 4–9 giây hoạt động; khi còn chờ, chọn trạng
thái khác lần trước. Không bắt buộc phát đủ cả ba trong mỗi khoảng ngắn.
Hết khoảng nghỉ và đủ cooldown mới chọn action hamster kế tiếp. Nếu tất
cả còn cooldown, tiếp tục luân phiên cơ bản. Đi dùng vận tốc/biên hiện có,
ngủ và đứng tại chỗ.

Chỉ `HamsterScheduler` quyết định cả action lẫn trạng thái trong khoảng
nghỉ; không tick Behavior nền. Chọn menu đổi ngay, không đợi khoảng nghỉ.
Lệnh đứng/đi/ngủ thủ công hoặc kéo-thả tạo thời gian giữ 8–15 giây trước
khi lịch được quyền chọn tiếp. Tắt tự động không tự quay vòng. Pause/ẩn/
lock không cộng thời gian. Clip hữu hạn và gói v1 giữ hợp đồng cũ, thiếu
clip cơ bản vẫn dùng fallback v1.

Kiểm tra thực sự chạy sau thay đổi:

- `py -3.13 -S -m unittest discover -s tests -p 'test_hamster*.py' -v`:
  **14 PASS**; RNG/delta giả chứng minh chọn được cả ba trạng thái, không
  đổi trước hạn, khoảng nghỉ/cooldown không bị rút ngắn, manual được giữ.
- `py -3.13 -m unittest discover -s tests -p test_companion_qt.py -v`:
  **15 PASS** native Windows. Test menu vẫn chuyển thẳng; sau clip tự động
  đi vào khoảng nghỉ WALK, vị trí thay đổi; đổi sang SLEEP thì vị trí giữ
  nguyên; chỉ phát Drink khi gate mở. Behavior.tick bị chặn trong test để
  chứng minh không có scheduler nền song song. Pause/ẩn/lock/drag/Kiss/đổi
  pet còn PASS. Native: 75 lượt vẽ đầu đủ vùng, 144 điểm OS hit-test đúng.
- Smoke native `--companion-dir build/itachi-h2-drink-3-loops --profile-dir
  build/h3-basic-break-smoke --smoke-test`: **PASS**.
- `compileall -q src`, `git diff --check`: **PASS**.

Lần chạy đầu test RNG giả chưa bao phủ WALK vì cách chọn chỉ số của fixture;
đã sửa fixture thành chuỗi có kiểm soát idle/walk/sleep và chạy lại PASS.

Không chạy lại toàn suite/đo hiệu năng cho nhịp mới; các số cũ phía trên là
lịch sử. Lỗi native nền cũ vẫn chưa giải quyết. Chủ dự án cần để chạy tự
động vài phút, kiểm tra khoảng nghỉ có đứng/đi/ngủ, việc đi trong biên và
nhịp chuyển có phù hợp. H3.3 vẫn chờ duyệt; dừng trước H4.

## Tạm duyệt H3.3 — 2026-11-07

Chủ dự án: “tạm duyệt h3.3 và tiếp tục”. Ghi nhận H3.3 DONE theo chấp nhận
có giới hạn để tiếp tục H4. Không suy thành PASS riêng lỗi hit-test nền,
độ mượt/focus/mixed-DPI hoặc đo dài hạn; toàn bộ bằng chứng và các mục
chưa xác minh phía trên được giữ là lịch sử/giới hạn, không tự đổi PASS.
