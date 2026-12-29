"""KHUNG TRỐNG – trang riêng nhóm tự làm từ đầu, với các cột do nhóm tự đặt.

Chọn 1 trong 2 cách:
- Cách 1, dùng trang mẫu: chép tệp _vi_du_Hx của hướng, câu xuất mo_rong.json phải đủ các cột trang mẫu cần (README mục 4).
- Cách 2, tự làm trang: dùng tệp này. mo_rong.json chỉ bắt buộc có cột MaTL, các cột còn lại nhóm tự quyết định.

Cách dùng tệp này:
1. Chép thành app_pages/trang_rieng.py (bỏ dấu _ ở đầu tên).
2. Viết câu truy vấn trên các bảng riêng của nhóm, nối với v_tra_cuu.
   Chạy trong HeidiSQL → Export grid rows → JSON → lưu thành data/mo_rong.json.
3. Web tự hiện thêm trang “Trang của nhóm”, không phải sửa streamlit_app.py.
4. Sửa phần "GIAO DIỆN RIÊNG" bên dưới theo phác thảo đã được GV chốt.
"""

import streamlit as st

from du_lieu import doc_them, tai_du_lieu
from giao_dien import banner, chan_trang

tu_lieu, giai_doan, nguon = tai_du_lieu()

banner("TRANG CỦA NHÓM", "Mô tả ngắn: trang này giúp ai, làm được việc gì.")

try:
    mo_rong = doc_them("mo_rong.json")
except FileNotFoundError:
    st.info("Chưa có tệp data/mo_rong.json – hãy xuất dữ liệu bảng mở rộng từ HeidiSQL.", icon=":material/info:")
    st.stop()

if "MaTL" not in mo_rong.columns:
    st.error("Tệp data/mo_rong.json chưa có cột MaTL nên không nối được với tư liệu.", icon=":material/error:")
    st.stop()

# Ghép bảng mở rộng với tư liệu theo MaTL – giống phép JOIN trong SQL
bang = mo_rong.merge(tu_lieu[["MaTL", "TenTL", "ViTri", "LinkSo"]], on="MaTL", how="inner")

# ---------------- GIAO DIỆN RIÊNG (sửa phần này) ----------------
st.subheader("Dữ liệu bảng mở rộng của nhóm")
st.dataframe(bang, hide_index=True, alt="Bảng mở rộng ghép với tư liệu")
st.caption(f"{len(bang)} dòng · đọc từ data/mo_rong.json")
# -----------------------------------------------------------------

chan_trang(nguon)
