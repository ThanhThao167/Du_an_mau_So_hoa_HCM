-- =====================================================================
-- Tạo tài khoản CHỈ ĐƯỢC ĐỌC (SELECT) cho trang web tra cứu – chạy bằng tài khoản root trong HeidiSQL.
-- Trang web dùng tài khoản này nên khách không thể sửa, xóa dữ liệu (biện pháp bảo mật hệ CSDL).
-- Trước khi chạy: thay NhomXX_tracuu bằng tên CSDL của nhóm và đổi mật khẩu.
-- Ghi đúng tên CSDL, tài khoản, mật khẩu vào .streamlit/secrets.toml (tệp này KHÔNG đưa lên GitHub).
-- =====================================================================
CREATE USER IF NOT EXISTS 'nhom_xem'@'localhost' IDENTIFIED BY 'doi_mat_khau_nay';
GRANT SELECT ON NhomXX_tracuu.* TO 'nhom_xem'@'localhost';
FLUSH PRIVILEGES;

-- Kiểm tra: đăng nhập HeidiSQL bằng nhom_xem rồi thử UPDATE hoặc DELETE → phải bị từ chối (lỗi 1142).
