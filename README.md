# Tra cứu tư liệu – Không gian văn hóa Hồ Chí Minh

Web mẫu cho dự án STEM Tin học 11 *“Số hóa Không gian văn hóa Hồ Chí Minh”*, Trường THPT Marie Curie, TP. Hồ Chí Minh.
Nhóm em chép web này về, thay dữ liệu và tên, làm thêm một trang riêng là có web của nhóm.

**Web chạy thử (dự án mẫu của GV):** https://duanmausohoahcm-fq3enhwasbfrjjhqnuaxqj.streamlit.app/

```
Tệp Excel → CSDL trong HeidiSQL → 2 tệp JSON trong thư mục data → kho GitHub của nhóm → Streamlit → điện thoại
```

Web đang chứa 17 tư liệu, đúng bằng dữ liệu mẫu trong tệp `DuLieu_13_Bang.xlsx`.

## 1. Làm web của nhóm

Hướng dẫn chi tiết, có hình từng việc: bước 7 (đưa web lên mạng) và bước 8 (biến web mẫu thành ứng dụng của nhóm) trong tệp `HuongDan_WebMau.pdf` thầy cô phát.

1. Đăng nhập GitHub, bấm **Use this template → Create a new repository**, đặt tên `NhomXX_TraCuu`. Chỉ để **Public** sau khi thầy cô đã cho phép đưa dữ liệu lên mạng.
2. Vào thư mục `data`, bấm **Add file → Upload files**, kéo `tu_lieu.json` và `mo_rong.json` của nhóm vào, bấm **Commit changes**.
3. Mở `giao_dien.py`, bấm hình cây bút, sửa tên web, tên nhóm, mục tiêu, người dùng ở đầu tệp. Bấm **Commit changes...**, rồi bấm **Commit changes** lần nữa để lưu.
4. Trong `app_pages`, mở tệp mẫu của hướng, chép toàn bộ. Tạo tệp mới tên `trang_rieng.py` trong `app_pages`, dán vào. Web tự hiện thêm mục “Trang của nhóm”.
5. Vào https://share.streamlit.io, đăng nhập bằng GitHub. Lần đầu, bấm **Workspaces → Connect GitHub account → Authorize streamlit**. Sau đó bấm **Create app**, chọn làm từ GitHub, chọn kho của nhóm, nhánh `main`, tệp `streamlit_app.py`, bấm **Deploy**.
6. Trên web, mở trang Chi tiết của từng tư liệu để tải mã QR, in ra và dán cạnh tư liệu.

Sửa dữ liệu thì sửa trong HeidiSQL, xuất lại JSON rồi tải lên đè tệp cũ. Khoảng một phút sau web tự cập nhật.

Chạy trên máy (khi mạng yếu): **Code → Download ZIP**, giải nén, nhấp đúp `chay_web.bat`.

## 2. Hai tệp dữ liệu

**`data/tu_lieu.json`**, xuất từ khung nhìn `v_tra_cuu`, mỗi tư liệu một dòng:

| Cột | Ghi gì |
|---|---|
| `MaTL` | Mã tư liệu `Khu-Loại-Số`, ví dụ `C-HV-002` |
| `TenTL`, `TenLoai` | Tên tư liệu, tên loại |
| `ViTri` | Tên khu và chỗ cụ thể trong khu |
| `MoTa`, `NguonXacMinh` | Mô tả học sinh tự viết, nguồn |
| `NamSuKien`, `LinkSo` | Năm, link trong mã QR. Không có cũng được |

Nhóm có thêm cột khác (ví dụ `NhanVat`) thì web tự hiện cột đó ở trang Chi tiết. Hai loại cột sau được web hiện thành bộ lọc: `MaGD` cùng `TenGD` (giai đoạn, kèm tệp `data/giai_doan.json` gồm `MaGD, TenGD, TuNam, DenNam`), và `ChuDe` (các chủ đề cách nhau bằng dấu `;`).

**`data/mo_rong.json`**, xuất từ khung nhìn `v_mo_rong`, dữ liệu cho trang riêng:

| Hướng | Tệp mẫu trong `app_pages` | Các cột | Mỗi dòng là |
|---|---|---|---|
| H1 Trạm tra cứu | `_vi_du_H1_tram_tra_cuu.py` | `MaTK, TuKhoa, DongNghia, MaTL` | một từ khóa dẫn tới một tư liệu |
| H2 Quét là biết | `_vi_du_H2_lo_trinh.py` | `MaLT, TenLT, ThuTu, MaTL` | một điểm dừng của một lộ trình |
| H3 Web học tập | `_vi_du_H3_hoc_tap.py` | `MaBH, TenBai, Lop, MaTL` | một tư liệu dùng cho một bài |
| H4 Trợ lí hỏi đáp | `_vi_du_H4_hoi_dap.py` | `MaCH, CauHoi, TuKhoa, MaTL` | một tư liệu trả lời một câu hỏi |
| H5 Quản lí kho | `_vi_du_H5_kiem_ke.py` | `NgayKK, MaTL, TinhTrang, TinhTrangQR` | một tư liệu trong một đợt kiểm kê |

Lưu ý khi ghi dữ liệu:

- H1: `DongNghia` viết không dấu, các cách gọi cách nhau bằng `/`, ví dụ `ben nha rong/ben cang sai gon`.
- H2: `ThuTu` không trùng trong một lộ trình. Mã QR mở thẳng một lộ trình: thêm `?lt=LT1` vào cuối địa chỉ trang.
- H4: `TuKhoa` viết không dấu. Từ cùng nghĩa cách nhau bằng `/`, ý khác nhau cách nhau bằng `;`, ví dụ `ra di/xuat phat; cang/ben`. Trợ lí chỉ trả lời theo câu hỏi có trong kho, không phải AI tự viết câu trả lời.
- H5: `TinhTrang` là Tốt, Hư hỏng hoặc Thất lạc. `TinhTrangQR` là Hoạt động, Hỏng hoặc Chưa có.

Thư mục `data/vi_du_mo_rong` có sẵn 5 tệp mẫu của 5 hướng. Tệp nào thiếu cột thì web báo rõ tên cột còn thiếu.

## 3. Được sửa tệp nào?

| Muốn đổi | Sửa ở đâu |
|---|---|
| Tên web, tên nhóm, mục tiêu, người dùng | Các dòng đầu trong `giao_dien.py` |
| Kết quả hiện dạng thẻ, hàng hay bảng | `KIEU_DANH_SACH` trong `giao_dien.py` |
| Trang riêng của nhóm | `app_pages/trang_rieng.py` |
| Trang mở ra đầu tiên, tên trang riêng, chỗ đặt menu, bề rộng | 4 dòng “để đến bước 8” trong `giao_dien.py` |
| Dải đầu trang | Phần nằm giữa “PHẦN NHÌN” và “HẾT PHẦN NHÌN” trong `giao_dien.py` |
| Màu, phông chữ | `.streamlit/config.toml`, chép bộ màu trong tệp `MauSac_Web.txt` |
| Ảnh tư liệu | Tải vào `assets`, tên ảnh là mã tư liệu, ví dụ `C-HV-002.jpg` |

Không sửa `streamlit_app.py`, `du_lieu.py`, `tra_cuu.py`, `chi_tiet.py`, `thong_ke.py`. Hỏng một trong các tệp này thì cả web dừng.

## 4. Quy tắc

- Nội dung về Bác lấy từ pano, sách, mã QR và có ghi nguồn. Không để AI tự viết.
- Được nhờ AI viết lệnh tạo CSDL và sửa trang riêng. Nhóm phải thử lại, đối chiếu dữ liệu và giải thích được.
- Không đưa lên mạng: mật khẩu, tệp `secrets.toml`, tên người dùng thử, ảnh chưa được phép công bố.

## 5. Dành cho giáo viên

- `kiem_tra_du_lieu.bat` kiểm tra nhanh các tệp trong `data`: thiếu cột, mã trùng, ô để trống, mã không khớp.
- `tien_ich/tao_tai_khoan_chi_doc.sql` và `.streamlit/secrets.toml.example`: dùng khi muốn web trên máy đọc thẳng MySQL. Không bắt buộc.

## Nguồn

- Ảnh chân dung trên banner: [Ho_Chi_Minh_1946.jpg](https://commons.wikimedia.org/wiki/File:Ho_Chi_Minh_1946.jpg), Wikimedia Commons, phạm vi công cộng tại Việt Nam. Muốn chạy không cần mạng: lưu ảnh này thành `assets/anh_bac.jpg`.
- 17 tư liệu mẫu ghi theo pano, mô hình tại Không gian văn hóa Hồ Chí Minh của trường.

Tài liệu dùng cho mục đích giáo dục trong nhà trường.
