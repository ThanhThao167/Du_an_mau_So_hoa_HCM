# Ví dụ dữ liệu bảng mở rộng của 5 hướng

Các tệp trong thư mục này chỉ để **xem định dạng** và chạy thử trang mẫu. Mỗi tệp có đủ các cột
mà trang mẫu của hướng cần, lấy từ tệp DuLieu_13_Bang.xlsx. Nhóm tự làm trang thì chỉ bắt buộc cột `MaTL`.

| Tệp | Hướng | Các cột trang mẫu cần |
|---|---|---|
| `H1_mo_rong.json` | H1 Trạm tra cứu | MaTK, TuKhoa, DongNghia, MaTL |
| `H2_mo_rong.json` | H2 Quét là biết | MaLT, TenLT, ThuTu, MaTL |
| `H3_mo_rong.json` | H3 Web học tập | MaBH, TenBai, Lop, MaTL |
| `H4_mo_rong.json` | H4 Trợ lí hỏi đáp | MaCH, CauHoi, TuKhoa, MaTL |
| `H5_mo_rong.json` | H5 Quản lí kho | NgayKK, MaTL, TinhTrang, TinhTrangQR |

Muốn chạy thử: chép tệp của hướng mình ra `data/mo_rong.json`. Khi làm thật, **xóa tệp ví dụ** và xuất
`data/mo_rong.json` từ HeidiSQL bằng dữ liệu của nhóm. Tên bài học ở H3 chỉ là ví dụ, nhóm thay bằng bài học thật.
