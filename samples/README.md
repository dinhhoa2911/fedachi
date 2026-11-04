# Gói mẫu để thử M2

- [mochi-demo.petpack](mochi-demo.petpack): cùng ảnh mèo mẫu, ID `mochi-demo`, có thể nhập bằng giao diện để thử chọn/mở lại/xóa.
- [sample-cat.petpack](sample-cat.petpack): bản đóng gói nguyên gốc của mẫu đi kèm. ID `sample-cat` được bảo vệ nên app từ chối nhập do trùng ID; dùng để thử ca lỗi trùng.

Cả hai dùng 36 PNG và preview tạo bằng code của dự án, CC0-1.0 theo [SOURCE.md](../src/pet_app/assets/sample-cat/SOURCE.md). Không tải từ bên thứ ba, không gọi API AI. Chất lượng hình ảnh chỉ phục vụ kiểm thử.

Tạo lại ở thư mục dự án bằng Python chuẩn:

```powershell
python tools/build_sample_petpack.py
python tools/build_sample_petpack.py samples/mochi-demo.petpack --pet-id mochi-demo --name 'Mochi Demo'
```

App không sửa hoặc xóa file `.petpack` gốc khi nhập/xóa thú cưng trong thư viện. Không có thao tác ghi đè gói cùng ID.
