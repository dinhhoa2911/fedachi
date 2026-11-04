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
│   ├── images/
│   │   └── m2-library.png
│   └── folder-structure.md
├── tools/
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
    └── test_sample_assets.py
```

## File ở thư mục gốc

| File | Vai trò |
| --- | --- |
| `AGENTS.md` | Quy tắc phát triển, ranh giới module và lệnh kiểm tra dành cho agent. |
| `TASKS.md` | Task, phụ thuộc, trạng thái và bằng chứng cho dự án cá nhân; phiên này dừng sau M2. |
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
| `folder-structure.md` | Cây thư mục và nơi đặt từng loại thay đổi. |

## Mã nguồn — `src/pet_app/`

| File hoặc thư mục | Trách nhiệm |
| --- | --- |
| `main.py` | Điểm khởi chạy, đường dẫn cấu hình, `--pet-dir` chọn thư mục local và `--smoke-test`. |
| `settings.py` | Cài đặt JSON tương thích M1, thêm ID thú cưng được chọn trong thư viện. |
| `domain/behavior.py` | Trạng thái đứng/đi/ngủ/kéo, thời gian chuyển trạng thái và hướng đi; độc lập với Qt. |
| `domain/animation.py` | Timeline, chỉ số frame và phép tính điểm neo; không cần Qt. |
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

## Công cụ — `tools/`

`generate_sample_pet.py` tạo lại bộ PNG mẫu bằng thư viện chuẩn Python, không gọi AI hoặc tải tài nguyên bên ngoài.

`build_sample_petpack.py` đóng bộ mẫu thành ZIP với timestamp cố định; samples/ có gói để thử và hướng dẫn nguồn/quyền sử dụng.

## Dữ liệu phát sinh khi chạy

- `.venv/` được script chạy tạo trong thư mục dự án khi cần; không đưa vào Git.
- `__pycache__/` và metadata package được Python hoặc công cụ cài đặt tạo tự động.
- `settings.json` nằm trong thư mục cấu hình người dùng do Qt xác định, không nằm trong mã nguồn. Xem `README.md` để biết vị trí thường gặp trên Windows.
- `AppLocalDataLocation/library/` chứa `pets/pet-<uuid>/`, `.staging/stage-<uuid>/` và `.library.lock`; không đưa dữ liệu cá nhân này vào repository.

M2 bổ sung nhập/chọn/xóa gói hoàn toàn local và giữ chức năng M1. M3–M6 nằm trong backlog; không xây dịch vụ backend, tài khoản, thanh toán hoặc website.
