import streamlit as st

from du_lieu import SQL_TRA_CUU, co_cot, la_ma_tu_lieu, lien_ket_chi_tiet, tai_du_lieu, tim_kiem
from giao_dien import KIEU_DANH_SACH, LOAI, banner, chan_trang, ma_youtube, nhan_loai

TRANG_CHI_TIET = "app_pages/chi_tiet.py"
TAT_CA = "Tất cả"


def xoa_bo_loc():
    st.session_state["q"] = ""
    st.session_state.pop("loai", None)  # về mặc định "Tất cả"
    st.session_state["gd"] = None
    st.session_state["cd"] = None


tu_lieu, giai_doan, nguon = tai_du_lieu()
CO_GD, CO_CD = co_cot(tu_lieu, "MaGD"), co_cot(tu_lieu, "ChuDe")  # cột phụ: có thì hiện bộ lọc, không có thì ẩn

# Danh sách giai đoạn: lấy từ giai_doan.json nếu có, không thì lấy từ chính các tư liệu
if CO_GD and giai_doan.empty:
    giai_doan = tu_lieu.assign(TenGD=tu_lieu.get("TenGD", tu_lieu["MaGD"]))[["MaGD", "TenGD"]].drop_duplicates()

thong_so = [f"{len(tu_lieu)} tư liệu", f"{(tu_lieu['TenLoai'] == 'Video').sum()} video"]
if CO_GD:
    thong_so.append(f"{len(giai_doan)} giai đoạn")
thong_so.append(f"{tu_lieu['_khu'].nunique()} khu trưng bày")
banner(
    "KHÔNG GIAN VĂN HÓA HỒ CHÍ MINH",
    "Tra cứu nhanh tranh ảnh, sách, video và hiện vật về cuộc đời, sự nghiệp Chủ tịch Hồ Chí Minh.",
    thong_so,
)

tu_khoa = st.text_input(
    "Tìm tư liệu",
    key="q",
    bind="query-params",
    type="search",
    live=True,
    icon=":material/search:",
    placeholder="Gõ có dấu hay không dấu: pac bo, ben nha rong, thieu nhi… hoặc nhập mã A-TR-002",
    label_visibility="collapsed",
)

# Gõ đúng mã tư liệu -> mở thẳng trang chi tiết (giống quét mã QR)
if la_ma_tu_lieu(tu_khoa) and tu_khoa.strip().upper() in set(tu_lieu["MaTL"]):
    st.switch_page(TRANG_CHI_TIET, query_params={"ma": tu_khoa.strip().upper()})

dem_loai = tu_lieu["TenLoai"].value_counts()
loai = st.pills(
    "Loại tư liệu",
    [TAT_CA, *LOAI],
    default=TAT_CA,
    format_func=lambda x: f":material/apps: Tất cả ({len(tu_lieu)})"
    if x == TAT_CA
    else f"{LOAI[x][0]} {x} ({dem_loai.get(x, 0)})",
    key="loai",
)
ma_gd = chu_de = None
if CO_GD or CO_CD:
    cot_loc = iter(st.columns(CO_GD + CO_CD))
    if CO_GD:
        ten_gd = dict(zip(giai_doan["MaGD"], giai_doan["TenGD"]))
        ma_gd = next(cot_loc).selectbox(
            "Giai đoạn",
            list(ten_gd),
            index=None,
            format_func=lambda ma: f"{ma} · {ten_gd[ma]}",
            placeholder="Tất cả giai đoạn",
            key="gd",
            bind="query-params",
        )
    if CO_CD:
        ds_chu_de = sorted({c for ds in tu_lieu["DsChuDe"] for c in ds})
        chu_de = next(cot_loc).selectbox(
            "Chủ đề", ds_chu_de, index=None, placeholder="Tất cả chủ đề", key="cd", bind="query-params"
        )

# Lọc nhiều tầng: từ khóa → loại → giai đoạn → chủ đề
ket_qua = tim_kiem(tu_lieu, tu_khoa)
if loai and loai != TAT_CA:
    ket_qua = ket_qua[ket_qua["TenLoai"] == loai]
if ma_gd:
    ket_qua = ket_qua[ket_qua["MaGD"] == ma_gd]
if chu_de:
    ket_qua = ket_qua[ket_qua["DsChuDe"].map(lambda ds: chu_de in ds)]

with st.container(horizontal=True, vertical_alignment="center"):
    st.markdown(f"#### :red[{len(ket_qua)}] / {len(tu_lieu)} tư liệu")
    st.space("stretch")
    st.button("Xóa bộ lọc", icon=":material/filter_alt_off:", on_click=xoa_bo_loc, type="tertiary")

if ket_qua.empty:
    st.info(
        "Thử gõ ít từ hơn hoặc bỏ bớt bộ lọc. Nếu chắc chắn tư liệu có trong không gian, "
        "hãy báo nhóm để bổ sung vào kho dữ liệu.",
        title="Không tìm thấy tư liệu phù hợp",
        icon=":material/search_off:",
    )


def hien_the(ds):
    """Kiểu "thẻ": 3 cột, hợp với màn hình rộng và tư liệu có hình."""
    cot = st.columns(3)
    for i, (_, tl) in enumerate(ds.iterrows()):
        with cot[i % 3].container(border=True, height="stretch"):
            ma_video = ma_youtube(tl["LinkSo"])
            if ma_video:
                st.image(f"https://img.youtube.com/vi/{ma_video}/mqdefault.jpg", alt=f"Ảnh thu nhỏ video {tl['TenTL']}")
            nhan_loai(tl["TenLoai"])
            st.markdown(f"**{tl['TenTL']}**")
            st.caption(f"{tl['MaTL']} · {tl['TenGD']}" if tl.get("TenGD") else tl["MaTL"])
            st.markdown(f":material/location_on: {tl['ViTri']}")
            with st.container(horizontal=True):
                st.page_link(TRANG_CHI_TIET, label="Chi tiết", icon=":material/info:", query_params={"ma": tl["MaTL"]})
                if tl["LinkSo"]:
                    st.link_button(
                        "Xem video" if ma_video else "Mở tư liệu số",
                        tl["LinkSo"],
                        icon=":material/play_circle:" if ma_video else ":material/open_in_new:",
                        type="tertiary",
                    )


def hien_hang(ds):
    """Kiểu "hàng": mỗi tư liệu một dòng lớn, vị trí nổi bật, hợp với màn hình đặt tại chỗ và điện thoại."""
    for _, tl in ds.iterrows():
        with st.container(border=True):
            st.markdown(f"**{tl['TenTL']}**  \n:material/location_on: {tl['ViTri']}")
            with st.container(horizontal=True, vertical_alignment="center"):
                nhan_loai(tl["TenLoai"])
                st.page_link(TRANG_CHI_TIET, label=f"Chi tiết {tl['MaTL']}", icon=":material/info:", query_params={"ma": tl["MaTL"]})


def hien_bang(ds):
    """Kiểu "bảng": nhiều tư liệu trên một màn hình, sắp xếp được theo cột, hợp với người quản lí và giáo viên."""
    cot = [c for c in ["MaTL", "TenTL", "TenLoai", "TenGD", "ViTri", "NguonXacMinh"] if c in ds.columns]
    st.dataframe(
        ds[cot].assign(ChiTiet=ds["MaTL"].map(lambda ma: lien_ket_chi_tiet(ma) or f"/chi-tiet?ma={ma}")),
        hide_index=True,
        column_config={
            "MaTL": "Mã", "TenTL": "Tư liệu", "TenLoai": "Loại", "TenGD": "Giai đoạn", "ViTri": "Ở đâu", "NguonXacMinh": "Nguồn",
            "ChiTiet": st.column_config.LinkColumn("Chi tiết", display_text="Mở"),
        },
        alt="Bảng kết quả tra cứu",
    )


if not ket_qua.empty:
    {"hàng": hien_hang, "bảng": hien_bang}.get(KIEU_DANH_SACH, hien_the)(ket_qua)

with st.expander("Dữ liệu trên trang này lấy từ đâu?", icon=":material/database:"):
    if nguon == "mysql":
        st.markdown("Đang đọc **trực tiếp từ MySQL** bằng câu lệnh:")
    else:
        st.markdown(
            "Đang đọc **tệp `data/tu_lieu.json`** – kết quả của câu lệnh dưới đây, "
            "xuất từ HeidiSQL (chuột phải lưới kết quả → Export grid rows → JSON):"
        )
    st.code(SQL_TRA_CUU, language="sql")
    st.caption(
        "v_tra_cuu là khung nhìn (VIEW) ghép các bảng của nhóm, gồm các cột web cần "
        "(MaTL, TenTL, TenLoai, ViTri, MoTa, NguonXacMinh) và các cột nhóm tự thêm."
    )

chan_trang(nguon)
