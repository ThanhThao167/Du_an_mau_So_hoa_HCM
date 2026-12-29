import streamlit as st

from du_lieu import anh_qr, co_gia_tri, cot_rieng, lien_ket_chi_tiet, tai_du_lieu
from giao_dien import banner, chan_trang, ma_youtube, nhan_loai


def chon_tu_lieu(ma: str):
    st.session_state["ma"] = ma


tu_lieu, _, nguon = tai_du_lieu()

banner("CHI TIẾT TƯ LIỆU", "Quét mã QR đặt cạnh tư liệu trong không gian để mở thẳng trang này.")

ma = st.text_input(
    "Mã tư liệu",
    key="ma",
    bind="query-params",
    placeholder="Ví dụ: A-TR-002",
    icon=":material/qr_code_2:",
    help="Mã theo quy ước [Khu]-[Loại]-[Số thứ tự], ví dụ A-TR-002.",
)
ma = (ma or "").strip().upper()

if not ma:
    st.info("Nhập mã tư liệu, hoặc quay lại trang Tra cứu và bấm “Chi tiết”.", icon=":material/info:")
    st.stop()

dong = tu_lieu[tu_lieu["MaTL"] == ma]
if dong.empty:
    st.warning(
        "Mã không đúng quy ước [Khu]-[Loại]-[Số], hoặc tư liệu chưa được duyệt.",
        title=f"Không có tư liệu mã {ma}",
        icon=":material/error:",
    )
    st.page_link("app_pages/tra_cuu.py", label="Về trang tra cứu", icon=":material/arrow_back:")
    st.stop()

tl = dong.iloc[0]
st.header(f":red[{tl['TenTL']}]")

cot_trai, cot_phai = st.columns([2, 1], gap="large")
with cot_trai:
    with st.container(horizontal=True):
        nhan_loai(tl["TenLoai"])
        for cd in tl["DsChuDe"]:
            st.badge(cd, icon=":material/sell:", color="yellow")

    ma_video = ma_youtube(tl["LinkSo"])
    if ma_video:
        st.video(tl["LinkSo"])

    # Giai đoạn, năm, địa danh: có giá trị thì mới hiện
    dong_thong_tin = [f":material/location_on: **Vị trí:** {tl['ViTri']}"]
    if co_gia_tri(tl.get("TenGD", "")):
        dong_thong_tin.append(f":material/history: **Giai đoạn:** {tl['TenGD']}")
    if co_gia_tri(tl.get("NamSuKien", "")):
        dong_thong_tin.append(f":material/event: **Năm:** {tl['NamSuKien']}")
    if co_gia_tri(tl.get("DiaDanh", "")):
        dong_thong_tin.append(f":material/place: **Địa danh:** {tl['DiaDanh']}")
    st.markdown("  \n".join(dong_thong_tin))
    if tl["MoTa"]:
        st.write(tl["MoTa"])
    if tl["NguonXacMinh"]:
        st.caption(f":material/verified: Nguồn: {tl['NguonXacMinh']}")
    # Cột riêng nhóm tự thêm vào VIEW, ví dụ NhanVat, DoTuoi – hiện nguyên tên cột
    them = {c: tl[c] for c in cot_rieng(tu_lieu) if co_gia_tri(tl[c])}
    if them:
        with st.expander("Thông tin thêm của nhóm", icon=":material/add_notes:"):
            st.markdown("  \n".join(f"**{c}:** {v}" for c, v in them.items()))
    if tl["LinkSo"]:
        st.link_button(
            "Xem trên YouTube" if ma_video else "Mở tư liệu số",
            tl["LinkSo"],
            icon=":material/open_in_new:",
            type="primary",
        )

with cot_phai:
    lien_ket = lien_ket_chi_tiet(tl["MaTL"])
    if lien_ket:
        with st.container(border=True, horizontal_alignment="center"):
            st.markdown("**Mã QR của tư liệu**")
            st.image(anh_qr(lien_ket), width=180, alt=f"Mã QR mở trang chi tiết tư liệu {tl['MaTL']}")
            st.caption(lien_ket)
            st.download_button(
                "Tải mã QR để in",
                anh_qr(lien_ket),
                file_name=f"QR_{tl['MaTL']}.png",
                mime="image/png",
                icon=":material/download:",
            )

# Gợi ý tư liệu liên quan: cùng giai đoạn (giống một truy vấn con: cùng MaGD, khác MaTL);
# dữ liệu không có giai đoạn thì gợi ý tư liệu chung chủ đề, không có cả hai thì không gợi ý
khac = tu_lieu["MaTL"] != tl["MaTL"]
if co_gia_tri(tl.get("MaGD", "")):
    lien_quan, tieu_de = tu_lieu[khac & (tu_lieu["MaGD"] == tl["MaGD"])], "Tư liệu liên quan cùng giai đoạn"
else:
    lien_quan = tu_lieu[khac & tu_lieu["DsChuDe"].map(lambda ds: bool(set(ds) & set(tl["DsChuDe"])))]
    tieu_de = "Tư liệu liên quan cùng chủ đề"
if not lien_quan.empty:
    st.subheader(tieu_de)
    for _, k in lien_quan.iterrows():
        st.button(
            f"{k['MaTL']} · {k['TenTL']}",
            key=f"lq_{k['MaTL']}",
            on_click=chon_tu_lieu,
            args=(k["MaTL"],),
            icon=":material/arrow_forward:",
            type="tertiary",
        )

chan_trang(nguon)
