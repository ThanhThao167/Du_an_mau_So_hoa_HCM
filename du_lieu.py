"""Đọc dữ liệu cho trang tra cứu.

Có 2 nguồn, tự chọn theo thứ tự:
1. MySQL (khi có cấu hình [connections.tracuu] trong .streamlit/secrets.toml):
   chạy trực tiếp các câu SQL bên dưới – giống hệt khi chạy trong HeidiSQL.
2. Tệp JSON trong thư mục data/ (xuất từ HeidiSQL: chuột phải lưới kết quả →
   Export grid rows → JSON). Dùng khi đưa web lên mạng, không có MySQL.
"""

import io
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd
import streamlit as st

THU_MUC_DATA = Path(__file__).parent / "data"

# Truy vấn JOIN chính của nhóm đã được lưu thành VIEW v_tra_cuu (các cột cần có: xem README mục 2)
SQL_TRA_CUU = "SELECT * FROM v_tra_cuu ORDER BY MaTL"
SQL_GIAI_DOAN = "SELECT MaGD, TenGD, TuNam, DenNam FROM GIAI_DOAN ORDER BY MaGD"

# Các cột của VIEW v_tra_cuu:
# - Cột web cần (COT_LOI): phải đúng tên (đặt tên bằng AS nếu tên cột của nhóm khác).
# - Cột có thì web hiện thêm (COT_TUY_CHON): nhóm dùng cột nào thì đặt đúng tên cột đó.
# - Cột riêng: nhóm tự nghĩ ra, tự đặt tên. Web hiện ở trang Chi tiết, mục "Thông tin thêm của nhóm".
COT_LOI = ["MaTL", "TenTL", "TenKhongDau", "TenLoai", "ViTri", "MoTa", "NguonXacMinh", "LinkSo"]
COT_TU_THEM = ["TenKhongDau", "LinkSo"]  # VIEW của nhóm không có 2 cột này thì web tự thêm
COT_TUY_CHON = ["MaGD", "TenGD", "ChuDe", "NamSuKien", "DiaDanh"]
COT_TIM = ["TenTL", "DiaDanh", "MoTa", "ChuDe", "MaTL"]  # các cột dùng để tìm kiếm (cột nào có thì dùng)

MAU_MA_TU_LIEU = re.compile(r"[A-Z]-[A-Z]{2}-\d{3}")


def bo_dau(chuoi: str) -> str:
    """'Pác Bó' -> 'pac bo'. Chữ đ/Đ không tự tách dấu nên phải đổi riêng."""
    chuoi = str(chuoi or "").replace("đ", "d").replace("Đ", "D")
    chuoi = unicodedata.normalize("NFD", chuoi)
    chuoi = "".join(c for c in chuoi if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", chuoi.lower()).strip()


def la_ma_tu_lieu(chuoi: str) -> bool:
    return bool(MAU_MA_TU_LIEU.fullmatch(str(chuoi or "").strip().upper()))


def _co_cau_hinh_mysql() -> bool:
    try:
        return "tracuu" in st.secrets.get("connections", {})
    except Exception:  # chưa có tệp secrets.toml
        return False


def _doc_json(ten_tep: str) -> pd.DataFrame:
    """Đọc tệp JSON xuất từ HeidiSQL (chấp nhận cả danh sách dòng lẫn {"tên": [dòng...]})."""
    du_lieu = json.loads((THU_MUC_DATA / ten_tep).read_text(encoding="utf-8-sig"))
    if isinstance(du_lieu, dict):
        du_lieu = next((v for v in du_lieu.values() if isinstance(v, list)), [])
    return pd.DataFrame(du_lieu)


def _dau_tep(ten_tep: str) -> int:
    """Thời điểm sửa tệp. Tệp đổi thì dấu này đổi, web đọc lại ngay thay vì dùng bản đã nhớ."""
    tep = THU_MUC_DATA / ten_tep
    return tep.stat().st_mtime_ns if tep.exists() else 0


@st.cache_data(ttl="1h", show_spinner=False)
def _tai_tu_json(dau: tuple[int, int]) -> tuple[pd.DataFrame, pd.DataFrame]:
    # giai_doan.json: bảng GIAI_DOAN dùng chung (8 dòng). Thiếu tệp thì web vẫn chạy, chỉ ẩn biểu đồ giai đoạn
    giai_doan = _doc_json("giai_doan.json") if (THU_MUC_DATA / "giai_doan.json").exists() else pd.DataFrame()
    return _doc_json("tu_lieu.json"), giai_doan


def co_cot(tl: pd.DataFrame, cot: str) -> bool:
    """Cột có trong dữ liệu và có ít nhất một giá trị – dùng để quyết định hiện hay ẩn phần giao diện."""
    return cot in tl.columns and bool(tl[cot].map(co_gia_tri).any())


def co_gia_tri(gia_tri) -> bool:
    return str(gia_tri).strip() not in ("", "<NA>", "None", "nan")


def cot_rieng(tl: pd.DataFrame) -> list[str]:
    """Các cột riêng nhóm tự thêm vào VIEW."""
    return [c for c in tl.columns if c not in COT_LOI + COT_TUY_CHON and not c.startswith("_") and c != "DsChuDe"]


@st.cache_data(ttl="1h", show_spinner=False)
def _doc_them(ten_tep: str, dau: int) -> pd.DataFrame:
    return _doc_json(ten_tep)


def doc_them(ten_tep: str) -> pd.DataFrame:
    """Đọc thêm một tệp JSON trong data/ – dữ liệu bảng mở rộng của hướng nhóm chọn (vd. mo_rong.json)."""
    return _doc_them(ten_tep, _dau_tep(ten_tep))


def _kiem_tra_cot_loi(tu_lieu: pd.DataFrame) -> None:
    thieu = [c for c in COT_LOI if c not in tu_lieu.columns]
    if thieu:
        st.error(
            f"Tệp tu_lieu.json (VIEW v_tra_cuu) còn thiếu cột: **{', '.join(thieu)}**. "
            f"VIEW phải có đủ các cột: {', '.join(c for c in COT_LOI if c not in COT_TU_THEM)} – đặt tên bằng AS nếu tên cột của nhóm khác, "
            "rồi xuất lại JSON.",
            title="Dữ liệu còn thiếu cột",
            icon=":material/error:",
        )
        st.stop()


def _chuan_bi(tu_lieu: pd.DataFrame) -> pd.DataFrame:
    tu_lieu = tu_lieu.copy()
    if "TenTL" in tu_lieu.columns:
        for cot in COT_TU_THEM:
            if cot not in tu_lieu.columns:
                tu_lieu[cot] = tu_lieu["TenTL"].map(bo_dau) if cot == "TenKhongDau" else ""
    _kiem_tra_cot_loi(tu_lieu)
    tl = tu_lieu
    for cot in tl.columns:
        if cot != "NamSuKien":
            tl[cot] = tl[cot].fillna("").astype(str)
    if "NamSuKien" in tl.columns:
        tl["NamSuKien"] = pd.to_numeric(tl["NamSuKien"], errors="coerce").astype("Int64")
    chu_de = tl["ChuDe"] if "ChuDe" in tl.columns else pd.Series("", index=tl.index)
    tl["DsChuDe"] = chu_de.map(lambda s: [c.strip() for c in s.split(";") if c.strip()])
    # Chuỗi bỏ dấu để tìm kiếm: tên + địa danh + mô tả + chủ đề + mã (cột nào có thì ghép)
    tl["_tim"] = tl[[c for c in COT_TIM if c in tl.columns]].agg(" ".join, axis=1).map(bo_dau)
    tl["_ten"] = tl["TenTL"].map(bo_dau)
    tl["_khu"] = tl["MaTL"].str.split("-").str[0]  # mã [Khu]-[Loại]-[Số] nên luôn biết khu
    thu_tu = ["MaGD", "MaTL"] if "MaGD" in tl.columns else ["MaTL"]  # có giai đoạn thì xếp theo dòng thời gian
    return tl.sort_values(thu_tu).reset_index(drop=True)


def tai_du_lieu() -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """Trả về (tư liệu, danh mục giai đoạn, nguồn: 'mysql' hoặc 'json')."""
    if _co_cau_hinh_mysql():
        try:
            conn = st.connection("tracuu", type="sql")
            tu_lieu = conn.query(SQL_TRA_CUU, ttl="5m")
            try:
                giai_doan = conn.query(SQL_GIAI_DOAN, ttl="1h")
            except Exception:  # lược đồ của nhóm không có bảng GIAI_DOAN
                giai_doan = pd.DataFrame()
            return _chuan_bi(tu_lieu), giai_doan, "mysql"
        except Exception as loi:  # MySQL chưa bật, sai mật khẩu...
            st.toast(f"Không kết nối được MySQL, dùng tệp JSON. ({type(loi).__name__})", icon=":material/warning:")
    tu_lieu, giai_doan = _tai_tu_json((_dau_tep("tu_lieu.json"), _dau_tep("giai_doan.json")))
    return _chuan_bi(tu_lieu), giai_doan, "json"


def tim_kiem(tl: pd.DataFrame, tu_khoa: str) -> pd.DataFrame:
    """Tìm không dấu, mọi từ phải xuất hiện; tư liệu khớp tên được xếp lên đầu.

    So trọn từ, để gõ "nhà" không ra "nhất". Riêng từ cuối chỉ cần khớp phần đầu, vì người xem còn đang gõ.
    """
    cac_tu = [t for t in (x.strip("“”‘’\"'.,;:!?()") for x in bo_dau(tu_khoa).split(" ")) if t]
    if not cac_tu:
        return tl
    khoa = " ".join(cac_tu)
    mau = [re.compile(rf"\b{re.escape(t)}" + ("" if t is cac_tu[-1] else r"\b")) for t in cac_tu]
    khop = lambda s: all(m.search(s) for m in mau)
    ket_qua = tl[tl["_tim"].map(khop)].copy()
    ket_qua["_hang"] = ket_qua["_ten"].map(lambda s: 0 if khoa in s else (1 if khop(s) else 2))
    return ket_qua.sort_values(["_hang", "MaTL"])


def lien_ket_chi_tiet(ma: str) -> str | None:
    """Địa chỉ mở thẳng trang chi tiết của một tư liệu (dùng để tạo mã QR)."""
    url = getattr(st.context, "url", None)
    if not url:
        return None
    phan = urlsplit(url)
    return f"{phan.scheme}://{phan.netloc}/chi-tiet?ma={ma}"


def anh_qr(noi_dung: str) -> bytes:
    import qrcode

    bo_nho = io.BytesIO()
    qrcode.make(noi_dung, box_size=8, border=2).save(bo_nho, format="PNG")
    return bo_nho.getvalue()
