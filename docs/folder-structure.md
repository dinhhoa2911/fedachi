# Cấu trúc thư mục

Cấu trúc hiện tại của base app desktop pet. Cây dưới đây không liệt kê các file tự sinh như `__pycache__`, môi trường `.venv` hoặc metadata khi cài package.

```text
desktop-pet/
├── AGENTS.md
├── README.md
├── TASKS.md
├── pyproject.toml
├── requirements.txt
├── run.ps1
├── .gitignore
├── .github/
│   └── workflows/
│       └── ci.yml
├── docs/
│   ├── product.md
│   ├── architecture.md
│   ├── petpack-format.md
│   ├── m1-validation.md
│   ├── m2-validation.md
│   ├── m3-validation.md
│   ├── measurements/
│   │   ├── m3-before.json
│   │   ├── m3-after.json
│   │   └── m3-after-stable.json
│   ├── images/
│   │   └── m2-library.png
│   └── folder-structure.md
├── tools/
│   ├── measure_runtime.py
│   ├── build_sample_petpack.py
│   └── generate_sample_pet.py
├── samples/
│   ├── README.md
│   ├── sample-cat.petpack
│   └── mochi-demo.petpack
├── src/
│   └── pet_app/
│       ├── __init__.py
│       ├── main.py
│       ├── settings.py
│       ├── diagnostics.py
│       ├── assets/
│       │   └── sample-cat/
│       │       ├── SOURCE.md
│       │       ├── manifest.json
│       │       ├── preview.png
│       │       └── animations/
│       │           ├── idle/    # 12 PNG
│       │           ├── walk/    # 12 PNG
│       │           └── sleep/   # 12 PNG
│       ├── packages/
│       │   ├── __init__.py
│       │   ├── manifest.py
│       │   ├── archive.py
│       │   ├── images.py
│       │   └── library.py
│       ├── domain/
│       │   ├── __init__.py
│       │   ├── animation.py
│       │   ├── runtime.py
│       │   ├── screens.py
│       │   ├── system_events.py
│       │   └── behavior.py
│       └── desktop/
│           ├── __init__.py
│           ├── window.py
│           ├── code_renderer.py
│           ├── jobs.py
│           ├── library_dialog.py
│           └── animation_player.py
└── tests/
    ├── test_core.py
    ├── test_manifest.py
    ├── test_animation.py
    ├── test_player_qt.py
    ├── test_window_qt.py
    ├── package_fixtures.py
    ├── test_archive.py
    ├── test_importer.py
    ├── test_library.py
    ├── test_library_dialog_qt.py
    ├── test_activation_qt.py
    ├── test_delete.py
    ├── test_runtime.py
    ├── test_daily_controls_qt.py
    ├── test_screens.py
    ├── test_screens_qt.py
    ├── test_system_events.py
    ├── test_diagnostics.py
    └── test_sample_assets.py
```

## File ở thư mục gốc

| File | Vai trò |
| --- | --- |
| `AGENTS.md` | Quy tắc phát triển, ranh giới module và lệnh kiểm tra dành cho agent. |
| `TASKS.md` | Task, phụ thuộc và bằng chứng; phiên hiện tại dừng trước M4, không tự nghiệm thu Windows thủ công. |
| `README.md` | Hướng dẫn cài đặt, chạy app, thao tác và giới hạn hiện tại. |
| `pyproject.toml` | Metadata dự án, dependency PySide6, cấu hình đóng gói và lệnh `desktop-pet`. |
| `requirements.txt` | Điểm cài đặt bằng pip; tham chiếu project để cài app và dependency từ pyproject.toml. |
| `run.ps1` | Tạo môi trường Python nếu thiếu, cài dependency khi cần và chạy app trên Windows. |
| `.gitignore` | Loại môi trường Python, cache và kết quả build khỏi Git. |
| `.github/workflows/ci.yml` | Cấu hình CI cài package, chạy unit test và Qt smoke test trên Windows. Workflow có hiệu lực khi `desktop-pet` là thư mục gốc của repository GitHub. |

## Tài liệu — `docs/`

| File | Nội dung |
| --- | --- |
| `product.md` | Mục tiêu sản phẩm, phạm vi base và điều kiện nghiệm thu. |
| `architecture.md` | Trách nhiệm module, cách phối hợp và các quyết định kỹ thuật hiện tại. |
| `petpack-format.md` | Manifest v1 và quy tắc thư mục local; yêu cầu ZIP cho M2 được tách riêng. |
| `m1-validation.md` | Bằng chứng nghiệm thu tự động và checklist kiểm tra trực quan Windows cho M1. |
| `m2-validation.md` | Bằng chứng import/thư viện/GUI/khôi phục/xóa và checklist Windows cuối M2. |
| `m3-validation.md` | Kiểm kê M1/M2, bằng chứng M3, giới hạn phép đo và checklist Windows đang chờ. |
| `measurements/` | Số liệu process từ phép đo riêng với profile temp và pet mẫu, không chứa dữ liệu cá nhân. |
| `folder-structure.md` | Cây thư mục và nơi đặt từng loại thay đổi. |

## Mã nguồn — `src/pet_app/`

| File hoặc thư mục | Trách nhiệm |
| --- | --- |
| `main.py` | Điểm khởi chạy, đường dẫn cấu hình, `--pet-dir` chọn thư mục local và `--smoke-test`. |
| `settings.py` | Cài đặt JSON tương thích M1, thêm ID thú cưng được chọn trong thư viện. |
| `domain/behavior.py` | Trạng thái đứng/đi/ngủ/kéo, thời gian chuyển trạng thái và hướng đi; độc lập với Qt. |
| `domain/animation.py` | Timeline, chỉ số frame và phép tính điểm neo; không cần Qt. |
| `domain/runtime.py` | Đồng hồ phiên cho pause/hidden/sleep, không lưu cờ tạm. |
| `domain/screens.py` | Chọn/clamp work area logical, không import Qt. |
| `domain/system_events.py` | Giải mã thông điệp session/power thành sự kiện đơn giản. |
| `diagnostics.py` | Log xoay vòng có giới hạn, chỉ mã lỗi và loại exception. |
| `packages/manifest.py` | Đọc/kiểm tra manifest và header PNG trong thư mục local, độc lập với Qt. |
| `packages/archive.py` | Kiểm tra ZIP, tên Windows và giải nén/dọn stage có giới hạn, độc lập Qt. |
| `packages/library.py` | Metadata thư viện, import/commit/rollback, khóa ghi và xóa gói local. |
| `packages/images.py` | Giải mã PNG thành QImage cho worker, không tạo QPixmap. |
| `assets/sample-cat/` | Bộ PNG tạm tạo bằng code cùng metadata và nguồn/quyền sử dụng. |
| `desktop/window.py` | Cửa sổ trong suốt, vòng lặp cập nhật, di chuyển, kéo thả, menu, khay hệ thống và vùng nhận chuột. |
| `desktop/animation_player.py` | Bộ phát PNG nạp sẵn cache, thay bộ, lật hướng và fallback; tích hợp vào window. |
| `desktop/code_renderer.py` | Renderer code dùng khi không có bộ PNG hợp lệ. |
| `desktop/library_dialog.py` | Cửa sổ thư viện native Qt: preview/nhập/chọn/xóa, tiến độ và lỗi. |
| `desktop/jobs.py` | Worker QThread có hủy, chuyển kết quả về GUI và chờ xong trước khi thoát. |
| Các file `__init__.py` | Đánh dấu các thư mục là Python package. |

Khi sửa quy tắc hành vi, đặt logic trong `domain/`. Khi sửa cách hiển thị hoặc tương tác trên màn hình, làm việc trong `desktop/`. Giữ `domain/` độc lập với PySide6 để kiểm thử mà không mở cửa sổ.

## Kiểm thử — `tests/`

`test_core.py` kiểm tra behavior và settings. `test_manifest.py` kiểm tra metadata và dữ liệu không hợp lệ; `test_animation.py` kiểm tra timeline/anchor; `test_sample_assets.py` kiểm tra PNG bằng thư viện chuẩn. Các test này không cần Qt. `test_player_qt.py` dành cho decode/cache/thay bộ/hướng/fallback; `test_window_qt.py` kiểm tra tích hợp cửa sổ, resize, sự kiện kéo, đi/quay đầu và mask. Các test Qt tự skip có lý do nếu thiếu PySide6. Xem `m1-validation.md` để biết kết quả và phần cần thử thủ công.

M2 thêm test_archive/importer/library/delete cho ZIP, giới hạn, rollback, metadata và phạm vi xóa; test_library_dialog_qt/activation_qt cho worker/GUI/settings/CLI/khởi động lại và luồng nhập → chọn → xóa. package_fixtures.py tạo dữ liệu thử từ mẫu local. Xem m2-validation.md để biết kết quả mới nhất.

M3 thêm test_runtime/screens/system_events/diagnostics cho logic độc lập Qt; test_daily_controls_qt/screens_qt cho pause/ẩn/menu/frame-cache và topology/DPI mô phỏng. Không coi test offscreen là nghiệm thu focus hoặc sleep/resume thật.

## Công cụ — `tools/`

`generate_sample_pet.py` tạo lại bộ PNG mẫu bằng thư viện chuẩn Python, không gọi AI hoặc tải tài nguyên bên ngoài.

`build_sample_petpack.py` đóng bộ mẫu thành ZIP với timestamp cố định; samples/ có gói để thử và hướng dẫn nguồn/quyền sử dụng.

`measure_runtime.py` chạy profile temp, đo CPU process/RAM Windows, đếm paint/tick và kiểm tra frame cũ qua weakref sau nhiều lần nạp mẫu; không dùng hoặc thay thư viện cá nhân.

## Dữ liệu phát sinh khi chạy

- `.venv/` được script chạy tạo trong thư mục dự án khi cần; không đưa vào Git.
- `__pycache__/` và metadata package được Python hoặc công cụ cài đặt tạo tự động.
- `settings.json` nằm trong thư mục cấu hình người dùng do Qt xác định, không nằm trong mã nguồn. Xem `README.md` để biết vị trí thường gặp trên Windows.
- `AppLocalDataLocation/library/` chứa `pets/pet-<uuid>/`, `.staging/stage-<uuid>/` và `.library.lock`; không đưa dữ liệu cá nhân này vào repository.
- `AppLocalDataLocation/logs/` có errors.log và 2 bản xoay vòng, không nằm trong source/petpack.

M4 thêm `paths.py` (profile mặc định/riêng), `backup.py` (sao lưu/khôi phục có kiểm tra), `portable_check.py` (self-check dữ liệu tạm), `assets/app.ico` và `tests/test_backup.py`.

`packaging/Launcher.cs` là launcher GUI Windows; `run_app.py` là entry bundled; `CACH-CHAY.txt` được đóng kèm. `tools/build_portable.py` tạo runtime độc lập trong `dist/`; `tools/validate_portable.py` thử exe, profile và backup ở thư mục tạm. `build/` chứa metadata compiler; `dist/` chứa thư mục portable và ZIP, cả hai được bỏ qua trong Git. Không đặt thư viện cá nhân vào đây.

`docs/m4-validation.md` ghi cách chạy/build/rollback/checklist; `docs/m4-portable-check.json` là kết quả kiểm tra exe. M4 còn nghiệm thu Windows thủ công theo TASKS.md. Dừng trước M5; không xây dịch vụ backend, tài khoản, thanh toán hoặc website.

H1 thêm `tools/check_native_render.py` và `tests/test_native_render_qt.py`:
kiểm tra native paint region và OS hit routing bằng cửa sổ/profile tạm.
Portable 0.4.1 có `diagnostics/check_native_render.py` cùng QtTest để kiểm tra
đúng runtime. `docs/render-regression-0.4.1.md` và measurements/ ghi bằng
chứng/checklist. M5 tạm dừng đến khi chủ dự án thử xong bản sửa hiển thị.
