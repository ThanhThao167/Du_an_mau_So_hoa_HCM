"""Web tra cứu tư liệu – Không gian văn hóa Hồ Chí Minh (khung mẫu chung của GV).

Chạy: streamlit run streamlit_app.py
"""

from pathlib import Path

import streamlit as st

from giao_dien import BE_RONG, TEN_TRANG_RIENG, TEN_UNG_DUNG, TRANG_MO_DAU, VI_TRI_MENU, dau_trang

st.set_page_config(page_title=TEN_UNG_DUNG, page_icon=":material/menu_book:", layout="centered" if BE_RONG == "hẹp" else "wide")

# Trang riêng của nhóm: chép tệp _vi_du_Hx của hướng thành app_pages/trang_rieng.py là web tự hiện thêm trang này
co_trang_rieng = (Path(__file__).parent / "app_pages/trang_rieng.py").exists()
rieng_truoc = co_trang_rieng and TRANG_MO_DAU != "Tra cứu"

cac_trang = [
    st.Page("app_pages/tra_cuu.py", title="Tra cứu", icon=":material/search:", default=not rieng_truoc, url_path="tra-cuu" if rieng_truoc else None),
    st.Page("app_pages/chi_tiet.py", title="Chi tiết tư liệu", icon=":material/description:", url_path="chi-tiet"),
    st.Page("app_pages/thong_ke.py", title="Thống kê kho", icon=":material/bar_chart:", url_path="thong-ke"),
]
if co_trang_rieng:
    trang_rieng = st.Page("app_pages/trang_rieng.py", title=TEN_TRANG_RIENG, icon=":material/star:", default=rieng_truoc, url_path=None if rieng_truoc else "trang-rieng")
    cac_trang.insert(0 if rieng_truoc else len(cac_trang), trang_rieng)

trang = st.navigation(cac_trang, position="sidebar" if VI_TRI_MENU == "bên trái" else "top")
if st.get_option("theme.base") == "dark":  # web nền tối dùng nút màu sáng nên chữ trên nút phải tối
    st.html('<style>[data-testid^="stBase"][data-testid$="-primary"] *{color:#1A1005}</style>')
dau_trang()  # tên sản phẩm, tên nhóm, mục tiêu – hiện trên cùng ở mọi trang
trang.run()
