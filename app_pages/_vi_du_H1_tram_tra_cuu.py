"""TRANG KHỞI ĐẦU CHO HƯỚNG H1 – Trạm tra cứu (khách tham quan tại chỗ, tìm bằng từ mình quen dùng).

Ý tưởng: khách thường không gõ đúng tên tư liệu mà gõ từ quen thuộc ("nha rong", "ben cang sai gon"...).
Bảng TU_KHOA của nhóm lưu mỗi từ khóa kèm các từ đồng nghĩa; trạm tra cứu khớp câu khách gõ với từ khóa
và từ đồng nghĩa, rồi trả về các tư liệu nối với từ khóa đó (bảng nối TU_LIEU_TU_KHOA), luôn kèm VỊ TRÍ.

Dữ liệu: data/mo_rong.json xuất từ HeidiSQL bằng câu nhóm tự viết trên các bảng của nhóm. Trang này cần các cột:
    MaTK, TuKhoa, DongNghia, MaTL (mỗi dòng: một từ khóa ứng với một tư liệu)
Cột DongNghia: các từ đồng nghĩa viết không dấu, cách nhau bởi dấu /  (ví dụ: nha rong/ben cang sai gon).
Chạy thử: chép data/vi_du_mo_rong/H1_mo_rong.json thành data/mo_rong.json.

Cách dùng: chép tệp này thành app_pages/trang_rieng.py, web tự hiện thêm trang “Trang của nhóm”.
Tệp đã chạy được ở mức tối thiểu. Nhóm thiết kế lại theo phác thảo đã chốt, ví dụ: nút gợi ý các từ khóa
hay gặp, chế độ chữ thật lớn, nút "Tìm lại" để khách sau dùng tiếp.
"""

import re

import streamlit as st

from du_lieu import bo_dau, doc_them, tai_du_lieu, tim_kiem
from giao_dien import banner, chan_trang

tu_lieu, giai_doan, nguon = tai_du_lieu()

st.html(
    "<style>.st-key-tram input{font-size:1.6rem !important;padding:14px !important}"
    ".tram-kq{font-size:1.25rem;line-height:1.5;padding:14px 18px;border-radius:12px;"
    "border:2px solid #c62828;margin-bottom:12px}.tram-kq b{font-size:1.4rem}"
    ".tram-kq .vt{color:#a51616;font-weight:700}</style>"
)
banner("TRẠM TRA CỨU", "Gõ điều bạn muốn xem, có dấu hay không dấu đều được. Trạm chỉ cho bạn tư liệu nằm ở đâu.")

try:
    mo_rong = doc_them("mo_rong.json")
except FileNotFoundError:
    st.info("Chưa có tệp data/mo_rong.json – hãy xuất bảng TU_KHOA nối TU_LIEU_TU_KHOA từ HeidiSQL.", icon=":material/info:")
    st.stop()

# Mỗi từ khóa: danh sách cụm từ để so khớp (tên từ khóa + các từ đồng nghĩa, đều bỏ dấu)
tu_khoa = (
    mo_rong.groupby(["MaTK", "TuKhoa", "DongNghia"], as_index=False)["MaTL"]
    .agg(list)
    .assign(DsCum=lambda b: b.apply(
        lambda r: [bo_dau(r["TuKhoa"])] + [bo_dau(c) for c in str(r["DongNghia"]).split("/") if c.strip()], axis=1))
)


def khop_tu_khoa(cau: str) -> list[str]:
    """Trả về mã tư liệu của mọi từ khóa có ít nhất một cụm xuất hiện trọn vẹn trong câu khách gõ."""
    cau = " " + re.sub(r"\W+", " ", bo_dau(cau)) + " "
    ma = []
    for dong in tu_khoa.itertuples():
        if any(f" {cum} " in cau for cum in dong.DsCum):
            ma += [m for m in dong.MaTL if m not in ma]
    return ma


hoi = st.text_input("Bạn muốn xem gì?", key="tram", placeholder="Ví dụ: bến cảng Nhà Rồng", label_visibility="collapsed")

if hoi:
    ds_ma = khop_tu_khoa(hoi)
    ket_qua = tu_lieu[tu_lieu["MaTL"].isin(ds_ma)]
    if ket_qua.empty:  # không khớp từ khóa nào: thử tìm thường theo tên, mô tả
        ket_qua = tim_kiem(tu_lieu, hoi).head(5)
    if ket_qua.empty:
        st.warning("Trạm chưa tìm thấy. Bạn thử từ khác hoặc hỏi thủ thư nhé.", icon=":material/search_off:")
    for tl in ket_qua.itertuples():
        st.html(f"<div class='tram-kq'><b>{tl.TenTL}</b><br><span class='vt'>Ở đâu: {tl.ViTri}</span>"
                f"<br><small>Mã {tl.MaTL}</small></div>")

# ---------------- GIAO DIỆN RIÊNG: nhóm thiết kế thêm theo phác thảo (gợi ý từ khóa, chữ lớn, Tìm lại...) ----------------

chan_trang(nguon)
