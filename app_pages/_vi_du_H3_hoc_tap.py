"""TRANG KHỞI ĐẦU CHO HƯỚNG H3 – Web học tập (GV, HS tìm tư liệu cho tiết Lịch sử).

Ý tưởng: bảng BAI_HOC và bảng nối BAI_HOC_TU_LIEU (1 bài dùng nhiều tư liệu, 1 tư liệu dùng cho nhiều bài –
liên kết n–n). GV chọn bài, thấy ngay các tư liệu của bài xếp theo dòng thời gian, kèm vị trí và nguồn,
rồi tải danh mục về dùng khi soạn bài.

Dữ liệu: data/mo_rong.json xuất từ HeidiSQL bằng câu nhóm tự viết trên các bảng của nhóm. Trang này cần các cột:
    MaBH, TenBai, Lop, MaTL (mỗi dòng: một tư liệu dùng cho một bài)
Câu xuất chỉ chứa bài đã có tư liệu. Tìm bài còn thiếu tư liệu làm bằng truy vấn đặc trưng Q5
trên HeidiSQL (LEFT JOIN, COUNT). Muốn web hiện cả bài còn trống thì xuất thêm danh mục bài học riêng.
Chạy thử: chép data/vi_du_mo_rong/H3_mo_rong.json thành data/mo_rong.json.

Cách dùng: chép tệp này thành app_pages/trang_rieng.py, web tự hiện thêm trang “Trang của nhóm”.
Tệp đã chạy được ở mức tối thiểu. Nhóm thiết kế lại theo phác thảo đã chốt, ví dụ: lọc theo lớp, gợi ý tư liệu
cùng giai đoạn, in danh mục cho HS.
"""

import altair as alt
import streamlit as st

from du_lieu import co_cot, doc_them, lien_ket_chi_tiet, tai_du_lieu
from giao_dien import banner, chan_trang

tu_lieu, giai_doan, nguon = tai_du_lieu()

banner("HỌC TẬP VỚI TƯ LIỆU", "Chọn bài học để xem các tư liệu dùng được cho bài, xếp theo dòng thời gian, kèm vị trí và nguồn.")

try:
    mo_rong = doc_them("mo_rong.json")
except FileNotFoundError:
    st.info("Chưa có tệp data/mo_rong.json – hãy xuất bảng BAI_HOC nối BAI_HOC_TU_LIEU từ HeidiSQL.", icon=":material/info:")
    st.stop()

# Ghép bài học với tư liệu (giống JOIN qua bảng nối n–n)
bang = mo_rong.astype({"Lop": str}).merge(tu_lieu, on="MaTL", how="inner")
bai = bang.groupby(["MaBH", "TenBai", "Lop"], as_index=False).agg(SoTuLieu=("MaTL", "nunique")).sort_values("MaBH")
if bai.empty:
    st.warning("Các bài học chưa có tư liệu nào.", icon=":material/warning:")
    st.stop()

cac_lop = sorted(bai["Lop"].unique())
if len(cac_lop) > 1:
    lop = st.segmented_control("Lớp", cac_lop, default=cac_lop[0], format_func=lambda x: f"Lớp {x}")
    bai = bai[bai["Lop"] == (lop or cac_lop[0])]

nhan_bai = {r.MaBH: f"{r.TenBai} · lớp {r.Lop} · {r.SoTuLieu} tư liệu" for r in bai.itertuples()}
ma_bh = st.selectbox("Bài học", list(nhan_bai), format_func=nhan_bai.get)
ds = bang[bang["MaBH"] == ma_bh].drop_duplicates("MaTL")
ds = ds.sort_values([c for c in ["NamSuKien", "MaGD"] if co_cot(ds, c)] + ["MaTL"], na_position="last")

with st.container(horizontal=True):
    st.metric("Số tư liệu của bài", len(ds), border=True)
    if co_cot(ds, "MaGD"):
        st.metric("Số giai đoạn", ds["MaGD"].nunique(), border=True)
    if co_cot(ds, "NamSuKien"):
        nam = ds["NamSuKien"].dropna()
        st.metric("Khoảng thời gian", f"{nam.min()}–{nam.max()}" if len(nam) else "—", border=True)

# Dòng thời gian: mỗi chấm là một tư liệu có năm sự kiện
co_nam = ds.dropna(subset=["NamSuKien"]) if co_cot(ds, "NamSuKien") else ds.iloc[0:0]
if not co_nam.empty:
    with st.container(border=True):
        st.subheader("Dòng thời gian")
        st.altair_chart(
            alt.Chart(co_nam.assign(Nam=co_nam["NamSuKien"].astype(int)))
            .mark_circle(size=160)
            .encode(
                x=alt.X("Nam:Q", title="Năm", scale=alt.Scale(zero=False), axis=alt.Axis(format="d")),
                y=alt.Y("TenLoai:N", title=None),
                color=alt.Color("TenLoai:N", legend=None),
                tooltip=[alt.Tooltip("TenTL:N", title="Tư liệu"), alt.Tooltip("Nam:Q", title="Năm", format="d"),
                         alt.Tooltip("ViTri:N", title="Ở đâu")],
            ),
            width="stretch",
        )

st.subheader("Tư liệu của bài")
cot_hien = [c for c in ["NamSuKien", "TenTL", "TenLoai", "ViTri", "NguonXacMinh", "MaTL"] if c in ds.columns]
# Cột liên kết mở trang chi tiết của từng tư liệu (cùng địa chỉ với mã QR)
lien_ket = ds["MaTL"].map(lambda ma: lien_ket_chi_tiet(ma) or f"/chi-tiet?ma={ma}")
st.dataframe(
    ds[cot_hien].assign(ChiTiet=lien_ket),
    hide_index=True,
    column_config={
        "NamSuKien": st.column_config.NumberColumn("Năm", format="%d"),
        "TenTL": "Tư liệu",
        "TenLoai": "Loại",
        "ViTri": "Ở đâu",
        "NguonXacMinh": "Nguồn",
        "MaTL": "Mã",
        "ChiTiet": st.column_config.LinkColumn("Chi tiết", display_text="Mở"),
    },
    alt="Danh sách tư liệu của bài học",
)
st.download_button(
    "Tải danh mục tư liệu của bài (CSV)",
    ds[cot_hien].to_csv(index=False).encode("utf-8-sig"),
    file_name=f"tu_lieu_{ma_bh}.csv",
    mime="text/csv",
    icon=":material/download:",
)

with st.expander("Số tư liệu mỗi bài học", icon=":material/table_chart:"):
    st.dataframe(bai[["MaBH", "TenBai", "Lop", "SoTuLieu"]], hide_index=True, alt="Số tư liệu của mỗi bài học")
    st.caption("Chỉ gồm bài đã có tư liệu. Bài còn thiếu tư liệu tìm bằng truy vấn Q5 trên HeidiSQL.")

# ---------------- GIAO DIỆN RIÊNG: nhóm thiết kế thêm theo phác thảo (lọc theo lớp, gợi ý tư liệu cùng giai đoạn...) ----------------

chan_trang(nguon)
