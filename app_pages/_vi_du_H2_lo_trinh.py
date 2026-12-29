"""TRANG KHỞI ĐẦU CHO HƯỚNG H2 – Quét là biết (HS, khách đi tham quan theo lộ trình bằng điện thoại).

Ý tưởng: mỗi lộ trình là một chuỗi tư liệu theo thứ tự (bảng LO_TRINH và bảng nối LO_TRINH_TU_LIEU có cột ThuTu:
1 lộ trình gồm nhiều tư liệu, 1 tư liệu thuộc nhiều lộ trình – liên kết n–n). Khách chọn lộ trình rồi bấm
Tiếp theo / Quay lại để đi từng điểm, luôn thấy mình đang ở “Điểm 2/6” và tư liệu nằm ở đâu.

Dữ liệu: data/mo_rong.json xuất từ HeidiSQL bằng câu nhóm tự viết trên các bảng của nhóm. Trang này cần các cột:
    MaLT, TenLT, ThuTu, MaTL (mỗi dòng: một điểm dừng của một lộ trình)
Điểm được đánh số theo vị trí sau khi sắp ThuTu (không dùng thẳng ThuTu), nên không bị lệch khi có tư liệu chưa duyệt.
Chạy thử: chép data/vi_du_mo_rong/H2_mo_rong.json thành data/mo_rong.json.

Mã QR mở thẳng một lộ trình: thêm ?lt=<MaLT> vào đường dẫn trang, ví dụ …/trang-rieng?lt=LT1.

Cách dùng: chép tệp này thành app_pages/trang_rieng.py, web tự hiện thêm trang “Trang của nhóm”.
Tệp đã chạy được ở mức tối thiểu. Nhóm thiết kế lại theo phác thảo đã chốt, ví dụ: ảnh tư liệu, bản đồ vị trí,
lời dẫn cho từng điểm.
"""

import streamlit as st

from du_lieu import co_gia_tri, doc_them, tai_du_lieu
from giao_dien import TEN_UNG_DUNG, chan_trang, nhan_loai

tu_lieu, giai_doan, nguon = tai_du_lieu()

# Trang này dùng tiêu đề gọn thay cho banner lớn: người dùng cầm điện thoại phải thấy ngay nút Tiếp theo,
# không phải cuộn trước mỗi lần bấm.
st.title(":material/route: Đi theo lộ trình")
st.caption(f"{TEN_UNG_DUNG} · Bấm Tiếp theo để đi từng điểm, mỗi điểm cho biết tư liệu nằm ở đâu.")

try:
    mo_rong = doc_them("mo_rong.json")
except FileNotFoundError:
    st.info("Chưa có tệp data/mo_rong.json – hãy xuất bảng LO_TRINH nối LO_TRINH_TU_LIEU từ HeidiSQL.", icon=":material/info:")
    st.stop()

# Ghép lộ trình với tư liệu (giống JOIN), sắp theo ThuTu rồi đánh số điểm theo vị trí
diem = (
    mo_rong.assign(ThuTu=lambda b: b["ThuTu"].astype(int))
    .merge(tu_lieu, on="MaTL", how="inner")
    .sort_values(["MaLT", "ThuTu"])
)
lo_trinh = diem.drop_duplicates("MaLT")[["MaLT", "TenLT"]]
ten_lt = dict(zip(lo_trinh["MaLT"], lo_trinh["TenLT"]))
if not ten_lt:
    st.warning("Các lộ trình chưa có tư liệu nào.", icon=":material/warning:")
    st.stop()

# Trạng thái: lộ trình đang đi, vị trí điểm
if "h2_vi_tri" not in st.session_state:
    st.session_state.h2_vi_tri = 0
    ma_qr = st.query_params.get("lt")  # mở từ mã QR của một lộ trình
    st.session_state.h2_lt = ma_qr if ma_qr in ten_lt else next(iter(ten_lt))


def doi_lo_trinh() -> None:
    st.session_state.h2_vi_tri = 0


def di(buoc: int) -> None:
    st.session_state.h2_vi_tri += buoc


chon_lt = st.selectbox if len(ten_lt) > 4 else st.segmented_control
chon_lt("Lộ trình", options=list(ten_lt), format_func=ten_lt.get, key="h2_lt", on_change=doi_lo_trinh)
ma_lt = st.session_state.h2_lt or next(iter(ten_lt))

cac_diem = diem[diem["MaLT"] == ma_lt].reset_index(drop=True)
so_diem = len(cac_diem)
vi_tri = min(max(st.session_state.h2_vi_tri, 0), so_diem - 1)
tl = cac_diem.iloc[vi_tri]

st.progress((vi_tri + 1) / so_diem, text=f"Điểm {vi_tri + 1}/{so_diem}")

with st.container(border=True):
    st.subheader(tl["TenTL"])
    nhan_loai(tl["TenLoai"])
    st.markdown(f":material/location_on: **Ở đâu:** {tl['ViTri']}")
    st.write(tl["MoTa"])
    if co_gia_tri(tl.get("LinkSo", "")):
        st.link_button("Mở bản số", tl["LinkSo"], icon=":material/open_in_new:", width="stretch")
    st.caption(f"Mã {tl['MaTL']} · Nguồn: {tl['NguonXacMinh']}")

with st.container(horizontal=True):
    st.button("Quay lại", icon=":material/arrow_back:", on_click=di, args=(-1,), disabled=vi_tri == 0, width="stretch")
    st.button("Tiếp theo", icon=":material/arrow_forward:", on_click=di, args=(1,),
              disabled=vi_tri == so_diem - 1, type="primary", width="stretch")

if vi_tri == so_diem - 1:
    st.success("Bạn đã đi hết lộ trình.", icon=":material/flag:")

with st.expander("Tất cả các điểm của lộ trình", icon=":material/list:"):
    for i, d in cac_diem.iterrows():
        st.markdown(f"{i + 1}. **{d['TenTL']}** – {d['ViTri']}")


# ---------------- GIAO DIỆN RIÊNG: nhóm thiết kế thêm theo phác thảo (ảnh, lời dẫn, bản đồ vị trí...) ----------------

chan_trang(nguon)
