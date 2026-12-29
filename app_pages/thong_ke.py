import altair as alt
import pandas as pd
import streamlit as st

from du_lieu import co_cot, tai_du_lieu
from giao_dien import banner, chan_trang

tu_lieu, giai_doan, nguon = tai_du_lieu()
MAU_CHINH = st.get_option("theme.primaryColor") or "#B71C1C"  # biểu đồ theo màu chủ đạo trong .streamlit/config.toml
CO_GD = co_cot(tu_lieu, "MaGD")  # thống kê theo giai đoạn chỉ hiện khi VIEW của nhóm có cột MaGD

banner("THỐNG KÊ KHO TƯ LIỆU", "Giúp nhà trường biết mảng, loại tư liệu nào còn ít để bổ sung.")

theo_loai = tu_lieu.groupby("TenLoai").size().rename("SoTuLieu").reset_index()
theo_khu = tu_lieu.groupby("_khu").size().rename("SoTuLieu").reset_index()

if CO_GD:
    # Đếm theo giai đoạn – giữ cả giai đoạn chưa có tư liệu (giống LEFT JOIN + GROUP BY)
    if giai_doan.empty:  # không có giai_doan.json: chỉ biết các giai đoạn đã có tư liệu
        giai_doan = tu_lieu.assign(TenGD=tu_lieu.get("TenGD", tu_lieu["MaGD"]))[["MaGD", "TenGD"]].drop_duplicates()
    dem_gd = tu_lieu.groupby("MaGD").size()
    theo_gd = giai_doan.assign(SoTuLieu=giai_doan["MaGD"].map(dem_gd).fillna(0).astype(int)).sort_values("MaGD")
    it_nhat = theo_gd.loc[theo_gd["SoTuLieu"].idxmin()]

with st.container(horizontal=True):
    st.metric("Số tư liệu", len(tu_lieu), border=True, height="stretch")
    st.metric("Số khu trưng bày", len(theo_khu), border=True, height="stretch")
    if CO_GD:
        st.metric(
            "Giai đoạn ít tư liệu nhất",
            f"{it_nhat['MaGD']}: {it_nhat['SoTuLieu']}",
            border=True,
            height="stretch",
            help=it_nhat["TenGD"],
        )
    else:
        it_loai = theo_loai.loc[theo_loai["SoTuLieu"].idxmin()]
        st.metric("Loại ít tư liệu nhất", f"{it_loai['TenLoai']}: {it_loai['SoTuLieu']}", border=True, height="stretch")

if CO_GD:
    with st.container(border=True):
        st.subheader("Số tư liệu theo giai đoạn")
        bieu_do = (
            alt.Chart(theo_gd)
            .mark_bar(color=MAU_CHINH, cornerRadiusEnd=4)
            .encode(
                x=alt.X("SoTuLieu:Q", title="Số tư liệu", axis=alt.Axis(tickMinStep=1)),
                y=alt.Y("MaGD:N", title=None, sort=None, axis=alt.Axis(labelPadding=8)),
                tooltip=[alt.Tooltip("TenGD:N", title="Giai đoạn"), alt.Tooltip("SoTuLieu:Q", title="Số tư liệu")],
            )
            .properties(padding={"left": 12})
        )
        st.altair_chart(bieu_do, alt="Biểu đồ cột ngang: số tư liệu theo từng giai đoạn")
        st.dataframe(
            theo_gd[["MaGD", "TenGD", "SoTuLieu"]],
            hide_index=True,
            column_config={"MaGD": "Mã", "TenGD": "Giai đoạn", "SoTuLieu": st.column_config.NumberColumn("Số tư liệu")},
            alt="Bảng số tư liệu theo giai đoạn",
        )

with st.container(border=True):
    st.subheader("Số tư liệu theo loại")
    st.bar_chart(theo_loai, x="TenLoai", y="SoTuLieu", color=MAU_CHINH, x_label="Loại", y_label="Số tư liệu", alt="Biểu đồ cột: số tư liệu theo loại")

with st.expander("Câu SQL và gợi ý", icon=":material/code:"):
    if CO_GD:
        # Không in câu SQL ở đây: thống kê theo giai đoạn chính là truy vấn Q4 mà mỗi nhóm phải tự viết
        st.markdown(
            "**Thống kê theo giai đoạn (Q4):** nhóm tự viết. Gợi ý: dùng phép nối nào để hiện cả giai đoạn "
            "có 0 tư liệu? Đếm cột nào để giai đoạn trống ra 0 chứ không ra 1?"
        )
    st.code(
        """SELECT TenLoai, COUNT(*) AS SoTuLieu
FROM v_tra_cuu
GROUP BY TenLoai
ORDER BY SoTuLieu;""",
        language="sql",
    )
    st.caption(f"Nguồn dữ liệu hiện tại: {'MySQL' if nguon == 'mysql' else 'tệp JSON xuất từ HeidiSQL'}.")

chan_trang(nguon)
