"""Phần giao diện dùng chung: banner đầu trang, màu và biểu tượng theo loại tư liệu."""

import base64
import re
from html import escape
from pathlib import Path

import streamlit as st

# ===== NHÓM SỬA 5 DÒNG NÀY. Tên sản phẩm, tên nhóm, mục tiêu hiện trên cùng ở mọi trang =====
TEN_UNG_DUNG = "Tra cứu tư liệu – Không gian văn hóa HCM"
TEN_NHOM = "Dự án mẫu của GV"
MUC_TIEU = "Giúp người xem gõ một từ là biết tư liệu nằm ở đâu."  # chép câu mục đích ở phiếu 1 của sổ tay
NGUOI_DUNG = "Khách tham quan, giáo viên, học sinh"
KIEU_DANH_SACH = "thẻ"  # cách hiện kết quả ở trang Tra cứu: "thẻ", "hàng" hoặc "bảng"
# ----- Bốn dòng dưới để đến bước 8 -----
TEN_TRANG_RIENG = "Trang của nhóm"  # tên trang riêng hiện trên menu, ví dụ "Lộ trình"
TRANG_MO_DAU = "Tra cứu"  # mở web thấy trang nào trước: "Tra cứu" hoặc "Trang riêng"
VI_TRI_MENU = "trên"  # "trên" hoặc "bên trái"
BE_RONG = "rộng"  # "rộng" (máy tính) hoặc "hẹp" (hợp với điện thoại)

# Chân dung Chủ tịch Hồ Chí Minh (khoảng 1946) – Wikimedia Commons, phạm vi công cộng tại Việt Nam.
# Muốn chạy không cần mạng: lưu ảnh vào assets/anh_bac.jpg, trang sẽ tự dùng ảnh trên máy.
ANH_BAC_URL = "https://upload.wikimedia.org/wikipedia/commons/1/1c/Ho_Chi_Minh_1946.jpg"
NGUON_ANH = "Ảnh chân dung: Wikimedia Commons (phạm vi công cộng tại Việt Nam)."


def nguon_anh(ten: str) -> str:
    """Ảnh assets/<ten>.jpg để đưa vào thẻ <img>, ví dụ nguon_anh("C-HV-002"). Chưa có ảnh thì trả về chuỗi rỗng."""
    tep = Path(__file__).parent / "assets" / f"{ten}.jpg"
    return "data:image/jpeg;base64," + base64.b64encode(tep.read_bytes()).decode() if tep.exists() else ""


LOAI = {  # tên loại: (biểu tượng, màu nhãn)
    "Tranh ảnh": (":material/photo:", "blue"),
    "Sách": (":material/menu_book:", "green"),
    "Video": (":material/smart_display:", "red"),
    "Âm thanh": (":material/music_note:", "violet"),
    "Văn bản": (":material/description:", "orange"),
    "Hiện vật": (":material/museum:", "gray"),
}

# ===== PHẦN NHÌN: nhóm được thiết kế lại dau_trang() và banner() cho hợp với người dùng của mình =====
_CSS = """
<style>
.dt{border-left:6px solid;border-radius:10px;padding:12px 18px}
.dt b{font-size:1.35rem;line-height:1.3}.dt small{display:block;font-weight:600;opacity:.8}.dt p{margin:4px 0 0}
.bn{display:flex;gap:28px;align-items:center;padding:26px 32px;border-radius:18px;position:relative;overflow:hidden;
 background:radial-gradient(circle at 88% 15%,rgba(255,213,79,.28),transparent 42%),
            linear-gradient(120deg,color-mix(in srgb,var(--m) 60%,#000) 0%,var(--m) 85%);
 color:#fff;box-shadow:0 10px 28px rgba(0,0,0,.2)}
.bn img{width:128px;height:160px;object-fit:cover;object-position:top;border-radius:12px;
 border:3px solid #FFD54F;box-shadow:0 6px 18px rgba(0,0,0,.35);flex-shrink:0}
.bn .eb{font-size:.78rem;letter-spacing:.14em;color:#FFE082;font-weight:600;text-transform:uppercase}
.bn h1{margin:.3rem 0 .4rem;padding:0;font-size:2.35rem;line-height:1.15;font-weight:800;color:#FFD54F;
 text-shadow:0 2px 0 rgba(0,0,0,.18)}
.bn .sub{font-size:1.02rem;color:#FFF3E0;max-width:46rem;line-height:1.5}
.bn .chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.bn .chips span{background:rgba(255,255,255,.13);border:1px solid rgba(255,213,79,.55);padding:3px 12px;
 border-radius:999px;font-size:.85rem;font-weight:600}
.bn .sl{margin-top:12px;font-size:.82rem;color:#FFE082;font-style:italic}
@media (max-width:640px){.bn{flex-direction:column;text-align:center;padding:22px 18px;gap:16px}
 .bn h1{font-size:1.65rem}.bn .chips{justify-content:center}}
</style>
"""


def _nguon_anh() -> str:
    return nguon_anh("anh_bac") or ANH_BAC_URL


def dau_trang() -> None:
    """Dải trên cùng của mọi trang: sản phẩm của nhóm nào, mục tiêu gì, cho ai dùng. Gọi trong streamlit_app.py."""
    chinh, nen = st.get_option("theme.primaryColor"), st.get_option("theme.secondaryBackgroundColor")  # màu trong config.toml
    st.html(
        _CSS
        + f"""<div class="dt" style="border-color:{chinh};background:{nen}"><small>Sản phẩm của {escape(TEN_NHOM)}</small><b>{escape(TEN_UNG_DUNG)}</b>
<p><b style="font-size:1em">Mục tiêu:</b> {escape(MUC_TIEU)}</p><p><b style="font-size:1em">Dành cho:</b> {escape(NGUOI_DUNG)}</p></div>"""
    )


def banner(tieu_de: str, phu_de: str, thong_so: list[str] | None = None) -> None:
    # nền banner theo màu chính trong config.toml; web nền tối thì theo màu nền phụ
    mau = st.get_option("theme.secondaryBackgroundColor" if st.get_option("theme.base") == "dark" else "theme.primaryColor")
    chips = "".join(f"<span>{escape(s)}</span>" for s in (thong_so or []))
    st.html(
        _CSS
        + f"""
<div class="bn" style="--m:{mau}">
  <img src="{_nguon_anh()}" alt="Chân dung Chủ tịch Hồ Chí Minh">
  <div>
    <div class="eb">Không gian văn hóa Hồ Chí Minh · Trường THPT Marie Curie</div>
    <h1>{escape(tieu_de)}</h1>
    <div class="sub">{escape(phu_de)}</div>
    {f'<div class="chips">{chips}</div>' if chips else ''}
    <div class="sl">Sống, chiến đấu, lao động và học tập theo gương Bác Hồ vĩ đại</div>
  </div>
</div>"""
    )


# ===== HẾT PHẦN NHÌN =====


def ma_youtube(link: str) -> str | None:
    m = re.search(r"(?:v=|youtu\.be/)([\w-]{11})", link or "")
    return m.group(1) if m else None


def nhan_loai(ten_loai: str) -> None:
    bieu_tuong, mau = LOAI.get(ten_loai, (":material/category:", "gray"))
    st.badge(ten_loai, icon=bieu_tuong, color=mau)


def chan_trang(nguon: str) -> None:
    st.divider()
    st.caption(
        f"Dữ liệu: {'MySQL (trực tiếp)' if nguon == 'mysql' else 'tệp JSON xuất từ HeidiSQL'} · "
        f"{TEN_UNG_DUNG} – {TEN_NHOM} · Dự án STEM Tin học 11 · " + NGUON_ANH
    )
