"""TRANG KHỞI ĐẦU CHO HƯỚNG H5 – Quản lí kho (thủ thư, Đoàn trường kiểm kê tư liệu và mã QR).

Ý tưởng: mỗi đợt kiểm kê, nhóm ghi tình trạng từng tư liệu và tình trạng mã QR
(một đợt có nhiều dòng kiểm kê, một tư liệu được kiểm kê qua nhiều đợt). Trang này lập báo cáo tự động.

Dữ liệu: data/mo_rong.json xuất từ HeidiSQL bằng câu nhóm tự viết trên các bảng của nhóm. Trang này cần các cột:
    NgayKK, MaTL, TinhTrang, TinhTrangQR (mỗi dòng: một tư liệu trong một đợt)
NgayKK (kiểu DATE) là ngày của đợt, mọi dòng của một đợt có cùng ngày.
Nếu nhóm lưu ngày ở bảng đợt kiểm kê riêng thì câu xuất phải JOIN thêm bảng đó để lấy NgayKK.
Giá trị gợi ý: TinhTrang ∈ {Tốt, Hư hỏng, Thất lạc} · TinhTrangQR ∈ {Hoạt động, Hỏng, Chưa có}.
Chạy thử: chép data/vi_du_mo_rong/H5_mo_rong.json thành data/mo_rong.json.

Cách dùng: chép tệp này thành app_pages/trang_rieng.py, web tự hiện thêm trang “Trang của nhóm”.
Tệp đã chạy được ở mức tối thiểu. Nhóm thiết kế lại theo phác thảo đã chốt, ví dụ: so sánh hai đợt kiểm kê,
lọc theo khu, biểu đồ đẹp hơn.
"""

import altair as alt
import streamlit as st

from du_lieu import co_cot, doc_them, tai_du_lieu
from giao_dien import banner, chan_trang

tu_lieu, giai_doan, nguon = tai_du_lieu()

banner("KIỂM KÊ KHO TƯ LIỆU", "Báo cáo tình trạng tư liệu và mã QR theo từng đợt kiểm kê, cho thủ thư và Đoàn trường.")

try:
    mo_rong = doc_them("mo_rong.json")
except FileNotFoundError:
    st.info("Chưa có tệp data/mo_rong.json – hãy xuất dữ liệu kiểm kê từ HeidiSQL.", icon=":material/info:")
    st.stop()

dot = st.selectbox("Đợt kiểm kê", sorted(mo_rong["NgayKK"].astype(str).unique(), reverse=True))
kk = mo_rong[mo_rong["NgayKK"].astype(str) == dot].merge(tu_lieu[["MaTL", "TenTL", "ViTri"]], on="MaTL", how="inner")
qr_hong = kk[kk["TinhTrangQR"] != "Hoạt động"]

with st.container(horizontal=True):
    st.metric("Tư liệu đã kiểm kê", len(kk), border=True)
    st.metric("Mã QR cần sửa", len(qr_hong), border=True)
    st.metric("Tư liệu hư hỏng, thất lạc", int((kk["TinhTrang"] != "Tốt").sum()), border=True)

with st.container(border=True):
    st.subheader("Tình trạng mã QR")
    dem = kk.groupby("TinhTrangQR").size().rename("SoTuLieu").reset_index()
    st.altair_chart(
        alt.Chart(dem).mark_bar().encode(x=alt.X("SoTuLieu:Q", title="Số tư liệu"), y=alt.Y("TinhTrangQR:N", title=None)),
        width="stretch",
    )

st.subheader("Danh sách mã QR cần sửa")
st.dataframe(qr_hong[["MaTL", "TenTL", "ViTri", "TinhTrangQR"]], hide_index=True)

if co_cot(tu_lieu, "MaGD") and not giai_doan.empty:  # mảng còn thiếu: giai đoạn có ít tư liệu (giống LEFT JOIN + COUNT)
    st.subheader("Giai đoạn còn ít tư liệu")
    dem_gd = tu_lieu.groupby("MaGD").size()
    thieu = giai_doan.assign(SoTuLieu=giai_doan["MaGD"].map(dem_gd).fillna(0).astype(int)).sort_values("SoTuLieu").head(3)
    st.dataframe(thieu[["MaGD", "TenGD", "SoTuLieu"]], hide_index=True)

st.download_button("Tải báo cáo đợt này (CSV)", kk.to_csv(index=False).encode("utf-8-sig"),
                   file_name=f"kiem_ke_{dot}.csv", mime="text/csv")

# ---------------- GIAO DIỆN RIÊNG: nhóm thiết kế thêm theo phác thảo (so sánh 2 đợt, lọc theo khu...) ----------------

chan_trang(nguon)
