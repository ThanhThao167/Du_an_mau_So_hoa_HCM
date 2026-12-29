"""VÍ DỤ CHO HƯỚNG H4 – Trợ lí hỏi đáp KHÔNG dùng AI tạo sinh, không cần API key.

Trợ lí chỉ trả lời bằng tư liệu có trong CSDL, nên không tự tạo ra nội dung mới:
1. Bỏ dấu câu hỏi của khách:        "Bác ra đi ở bến nào?" -> "bac ra di o ben nao?"
2. Cột TuKhoa của bảng CAU_HOI gồm các NHÓM từ khóa cách nhau bởi dấu ; – các từ đồng nghĩa
   trong cùng một nhóm cách nhau bởi dấu /. Ví dụ:  ra di/xuat phat; nha rong/ben cang sai gon; cuu nuoc
   Một nhóm được tính là khớp khi câu của khách chứa trọn vẹn một từ bất kì trong nhóm.
3. Chọn câu hỏi mẫu khớp nhiều nhóm nhất. Chỉ trả lời khi khớp ít nhất NGUONG_KHOP nhóm
   (câu mẫu có ít nhóm hơn thì phải khớp hết) – nhờ vậy câu "bẫy" chỉ chứa một từ chung
   như "bac ho" không lấy nhầm tư liệu. Trả lời bằng các tư liệu nối với câu mẫu
   (bảng CAU_HOI_TU_LIEU), luôn kèm mã và vị trí. Chưa đủ ngưỡng -> "chưa có thông tin".
   Nhiều câu mẫu khớp ngang nhau -> hiện tất cả các câu đó để khách chọn, không tự chọn bừa một câu.
   Ngưỡng càng cao thì càng ít trả lời nhầm nhưng dễ bỏ sót câu hỏi đúng: hãy thử với câu "bẫy"
   và câu hỏi thật rồi chọn ngưỡng theo kết quả thử.

Dữ liệu: data/mo_rong.json xuất từ HeidiSQL bằng câu nhóm tự viết trên các bảng của nhóm. Trang này cần các cột:
    MaCH, CauHoi, TuKhoa, MaTL (mỗi dòng: một tư liệu trả lời cho một câu hỏi mẫu)
Chạy thử: chép data/vi_du_mo_rong/H4_mo_rong.json thành data/mo_rong.json.

Cách dùng: chép tệp này thành app_pages/trang_rieng.py, web tự hiện thêm trang “Trang của nhóm”.
"""

import re

import streamlit as st

from du_lieu import bo_dau, doc_them, tai_du_lieu
from giao_dien import banner, chan_trang

NGUONG_KHOP = 2  # số nhóm từ khóa tối thiểu phải khớp mới trả lời – nhóm đổi theo kết quả dùng thử

tu_lieu, giai_doan, nguon = tai_du_lieu()

banner("TRỢ LÍ HỎI ĐÁP", "Hỏi bằng câu tự nhiên – trợ lí chỉ trả lời bằng tư liệu trong kho, kèm mã và vị trí.")

try:
    mo_rong = doc_them("mo_rong.json")
except FileNotFoundError:
    st.info("Chưa có tệp data/mo_rong.json – hãy xuất bảng CAU_HOI nối CAU_HOI_TU_LIEU từ HeidiSQL.", icon=":material/info:")
    st.stop()

def tach_nhom_tu_khoa(tu_khoa: str) -> list[list[str]]:
    """'ra di/xuat phat; nha rong' -> [['ra di', 'xuat phat'], ['nha rong']] (đã bỏ dấu)."""
    return [
        [bo_dau(tu) for tu in nhom.split("/") if tu.strip()]
        for nhom in str(tu_khoa).split(";")
        if nhom.strip()
    ]


# Mỗi câu hỏi mẫu: các nhóm từ khóa (bỏ dấu) và danh sách mã tư liệu trả lời
cau_mau = (
    mo_rong.groupby(["MaCH", "CauHoi", "TuKhoa"], as_index=False)["MaTL"]
    .agg(list)
    .assign(DsNhom=lambda b: b["TuKhoa"].map(tach_nhom_tu_khoa))
)


def tra_loi(cau_hoi: str) -> list[tuple[str, list[str]]]:
    """Trả về các (câu hỏi mẫu, danh sách mã tư liệu) khớp nhiều nhóm nhất; chưa đủ ngưỡng thì trả về [].

    Nếu nhiều câu mẫu khớp ngang nhau, trả về TẤT CẢ để khách tự chọn – trợ lí không tự chọn bừa một câu.
    """
    cau = " " + re.sub(r"\W+", " ", bo_dau(cau_hoi)) + " "  # bỏ dấu câu, thêm cách hai đầu
    # khớp trọn từ: "ra di" không khớp "tra dia"; mỗi nhóm đồng nghĩa chỉ tính 1 lần
    diem = cau_mau["DsNhom"].map(lambda ds: sum(any(f" {tu} " in cau for tu in nhom) for nhom in ds))
    nguong = cau_mau["DsNhom"].map(lambda ds: min(NGUONG_KHOP, len(ds)))
    du_nguong = diem[(diem >= nguong) & (diem > 0)]
    if du_nguong.empty:
        return []
    da_duyet = set(tu_lieu["MaTL"])
    ket_qua = []
    for chi_so in du_nguong[du_nguong == du_nguong.max()].index:  # mọi câu đồng hạng cao nhất
        dong = cau_mau.loc[chi_so]
        ds_ma = [ma for ma in dong["MaTL"] if ma in da_duyet]  # chỉ tư liệu có trên web
        if ds_ma:
            ket_qua.append((dong["CauHoi"], ds_ma))
    return ket_qua


if "lich_su" not in st.session_state:
    st.session_state.lich_su = []

with st.expander("Câu hỏi mẫu trong kho", icon=":material/help:"):
    for cau in cau_mau["CauHoi"]:
        st.markdown(f"- {cau}")

for vai, noi_dung in st.session_state.lich_su:
    with st.chat_message(vai):
        st.markdown(noi_dung)

if hoi := st.chat_input("Ví dụ: Bác ra đi tìm đường cứu nước từ bến nào?"):
    cac_cau = tra_loi(hoi)
    if cac_cau:
        phan = []
        if len(cac_cau) > 1:
            phan.append(f"Câu hỏi của bạn khớp ngang nhau với {len(cac_cau)} câu trong kho, bạn xem câu nào đúng ý nhé:")
        for cau_khop, ds_ma in cac_cau:
            dong = tu_lieu[tu_lieu["MaTL"].isin(ds_ma)]
            phan.append(f"Câu trong kho: *{cau_khop}*\n\n" + "\n".join(
                f"- **{tl.MaTL}** · {tl.TenTL} – {tl.ViTri}" for tl in dong.itertuples()
            ))
        tra = "\n\n".join(phan)
    else:
        tra = "Xin lỗi, kho tư liệu chưa có thông tin cho câu hỏi này. Bạn thử hỏi cách khác hoặc hỏi thủ thư nhé."
    st.session_state.lich_su += [("user", hoi), ("assistant", tra)]
    st.rerun()

chan_trang(nguon)
