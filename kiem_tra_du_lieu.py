"""KIỂM TRA DỮ LIỆU TRƯỚC MỐC 2 – chạy trước khi nộp và trước khi tải dữ liệu lên GitHub.

Cách chạy: nhấp đúp kiem_tra_du_lieu.bat, hoặc gõ  python kiem_tra_du_lieu.py
Kết quả in ra màn hình và lưu vào tệp ket_qua_kiem_tra.txt (nộp kèm truy_van.sql và các tệp JSON).

Công cụ chỉ ĐỌC các tệp trong data/, không sửa gì. Gặp LỖI thì sửa trong CSDL (HeidiSQL) rồi xuất lại JSON,
không sửa tay tệp JSON. CẢNH BÁO là điểm nên xem lại, không chặn việc nộp bài.

Những gì được kiểm tra (tên các cột: xem README mục 2):
- tu_lieu.json: đủ các cột web cần, MaTL không trùng và đúng quy ước [Khu]-[Loại]-[3 chữ số], các cột bắt buộc
  không để trống. TenKhongDau, LinkSo thiếu thì web tự thêm. Cột thêm: nhóm dùng cột nào thì kiểm tra cột đó.
  Cột riêng của nhóm: chỉ liệt kê để đối chiếu với phiếu 3.
- giai_doan.json: chỉ cần khi nhóm dùng giai đoạn (MaGD, TenGD), khi đó phải đủ GD1–GD8.
- mo_rong.json: bắt buộc cột MaTL, mọi MaTL phải có trong tu_lieu.json. Dùng trang mẫu thì phải đủ cột của trang mẫu.
"""

import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

THU_MUC = Path(__file__).parent
THU_MUC_DATA = THU_MUC / "data"
TEP_KET_QUA = THU_MUC / "ket_qua_kiem_tra.txt"

COT_LOI = ["MaTL", "TenTL", "TenKhongDau", "TenLoai", "ViTri", "MoTa", "NguonXacMinh", "LinkSo"]  # web cần, phải đủ
COT_TUY_CHON = ["MaGD", "TenGD", "ChuDe", "NamSuKien", "DiaDanh"]  # có thì web hiện thêm, phải đúng tên
COT_TU_THEM = ["TenKhongDau", "LinkSo"]  # thiếu 2 cột này thì web tự thêm, không tính là lỗi
COT_KHONG_TRONG = ["MaTL", "TenTL", "TenKhongDau", "TenLoai", "ViTri", "MoTa", "NguonXacMinh", "MaGD", "TenGD"]
MA_LOAI = {"TR": "Tranh ảnh", "SA": "Sách", "VD": "Video", "AM": "Âm thanh", "VB": "Văn bản", "HV": "Hiện vật"}
MAU_MA = re.compile(r"[A-Z]-[A-Z]{2}-\d{3}")

# Các cột mà trang mẫu của 5 hướng cần. Nhóm tự làm trang thì không phải theo
HUONG = {
    "H1 Trạm tra cứu": ["MaTK", "TuKhoa", "DongNghia", "MaTL"],
    "H2 Quét là biết": ["MaLT", "TenLT", "ThuTu", "MaTL"],
    "H3 Web học tập": ["MaBH", "TenBai", "Lop", "MaTL"],
    "H4 Trợ lí hỏi đáp": ["MaCH", "CauHoi", "TuKhoa", "MaTL"],
    "H5 Quản lí kho": ["NgayKK", "MaTL", "TinhTrang", "TinhTrangQR"],
}

loi: list[str] = []
canh_bao: list[str] = []
thong_tin: list[str] = []


def bo_dau(chuoi) -> str:
    """'Pác Bó' -> 'pac bo' (giống hàm bo_dau của web)."""
    chuoi = str(chuoi or "").replace("đ", "d").replace("Đ", "D")
    chuoi = unicodedata.normalize("NFD", chuoi)
    chuoi = "".join(c for c in chuoi if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", chuoi.lower()).strip()


def chi_chu_so(chuoi) -> str:
    """Bỏ dấu câu để so sánh TenKhongDau với TenTL mà không bắt lỗi vì dấu gạch, dấu phẩy."""
    return re.sub(r"[^a-z0-9]+", " ", bo_dau(chuoi)).strip()


def trong(gia_tri) -> bool:
    return gia_tri is None or str(gia_tri).strip() in ("", "None", "null", "nan")


def doc_json(ten: str) -> list[dict] | None:
    tep = THU_MUC_DATA / ten
    if not tep.exists():
        return None
    try:
        du_lieu = json.loads(tep.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        loi.append(f"{ten}: không đọc được JSON (dòng {e.lineno}). Xuất lại từ HeidiSQL: Export grid rows → JSON.")
        return []
    if isinstance(du_lieu, dict):  # HeidiSQL đôi khi bọc danh sách trong {"tên bảng": [...]}
        du_lieu = next((v for v in du_lieu.values() if isinstance(v, list)), [])
    if not isinstance(du_lieu, list) or not all(isinstance(d, dict) for d in du_lieu):
        loi.append(f"{ten}: không đúng dạng danh sách các dòng. Xuất lại từ HeidiSQL: Export grid rows → JSON.")
        return []
    return du_lieu


def liet_ke(ds, toi_da=8) -> str:
    ds = list(ds)
    return ", ".join(map(str, ds[:toi_da])) + (f" … (+{len(ds) - toi_da})" if len(ds) > toi_da else "")


# ---------------------------------------------------------------- giai_doan.json
def kiem_tra_giai_doan(gd: list[dict] | None) -> dict:
    if gd is None:
        loi.append("Thiếu tệp data/giai_doan.json (xuất từ: SELECT MaGD, TenGD, TuNam, DenNam FROM GIAI_DOAN ORDER BY MaGD).")
        return {}
    ma = [str(d.get("MaGD", "")).strip() for d in gd]
    if len(gd) != 8:
        loi.append(f"giai_doan.json có {len(gd)} dòng, phải đủ 8 giai đoạn GD1–GD8.")
    thieu = [f"GD{i}" for i in range(1, 9) if f"GD{i}" not in ma]
    if thieu:
        loi.append(f"giai_doan.json thiếu mã giai đoạn: {liet_ke(thieu)}.")
    trung = [m for m, n in Counter(ma).items() if n > 1]
    if trung:
        loi.append(f"giai_doan.json trùng mã giai đoạn: {liet_ke(trung)}.")
    return {str(d.get("MaGD", "")).strip(): d for d in gd}


# ---------------------------------------------------------------- tu_lieu.json
def kiem_tra_tu_lieu(tl: list[dict] | None, giai_doan: dict) -> set[str]:
    if tl is None:
        loi.append("Thiếu tệp data/tu_lieu.json (xuất từ: SELECT * FROM v_tra_cuu ORDER BY MaTL).")
        return set()
    if not tl:
        loi.append("tu_lieu.json không có dòng nào. Mở VIEW v_tra_cuu trong HeidiSQL xem có dữ liệu không rồi xuất lại.")
        return set()

    cot = list(tl[0].keys())
    thieu = [c for c in COT_LOI if c not in cot and c not in COT_TU_THEM]
    if thieu:
        loi.append(f"tu_lieu.json thiếu cột: {liet_ke(thieu)}. VIEW phải có đủ các cột: {liet_ke(c for c in COT_LOI if c not in COT_TU_THEM)}.")
    if ("MaGD" in cot) != ("TenGD" in cot):
        loi.append("tu_lieu.json: đã dùng giai đoạn thì phải có cả hai cột MaGD và TenGD.")
    tuy_chon = [c for c in COT_TUY_CHON if c in cot]
    rieng = [c for c in cot if c not in COT_LOI + COT_TUY_CHON]
    thong_tin.append(f"Cột web hiện thêm: {liet_ke(tuy_chon) or 'không có'}. Cột riêng của nhóm: {liet_ke(rieng) or 'không có'}. "
                     "Đối chiếu với các cột nhóm đã thêm ở phiếu 3.")
    gan_giong = [f"{c} (có phải {t}?)" for c in rieng for t in COT_TUY_CHON if c.lower().replace("_", "") == t.lower()]
    if gan_giong:
        canh_bao.append(f"Tên cột gần giống tên cột của web nên web không nhận ra: {liet_ke(gan_giong)}.")

    ma = [str(d.get("MaTL", "")).strip() for d in tl]
    trung = [m for m, n in Counter(ma).items() if n > 1]
    if trung:
        loi.append(f"MaTL bị trùng (mỗi tư liệu phải đúng 1 dòng – VIEW cần GROUP BY t.MaTL): {liet_ke(trung)}.")
    sai_ma = [m for m in ma if m and not MAU_MA.fullmatch(m)]
    if sai_ma:
        loi.append(f"MaTL sai quy ước [Khu]-[Loại]-[3 chữ số], ví dụ A-TR-007: {liet_ke(sai_ma)}.")

    for c in COT_KHONG_TRONG:
        if c in cot:
            de_trong = [m or "(không mã)" for m, d in zip(ma, tl) if trong(d.get(c))]
            if de_trong:
                loi.append(f"Cột {c} đang để trống ở: {liet_ke(de_trong)}.")

    lech_ten = [m for m, d in zip(ma, tl)
                if "TenKhongDau" in cot and not trong(d.get("TenTL")) and chi_chu_so(d.get("TenKhongDau")) != chi_chu_so(d.get("TenTL"))]
    if lech_ten:
        loi.append(f"TenKhongDau không khớp TenTL đã bỏ dấu (sửa tên mà quên sửa cột không dấu?): {liet_ke(lech_ten)}.")

    lech_loai = [m for m, d in zip(ma, tl)
                 if MAU_MA.fullmatch(m) and MA_LOAI.get(m.split("-")[1]) not in (None, str(d.get("TenLoai", "")).strip())]
    if lech_loai:
        canh_bao.append(f"Mã loại trong MaTL không khớp TenLoai (TR tranh ảnh, SA sách, VD video, AM âm thanh, VB văn bản, HV hiện vật): {liet_ke(lech_loai)}.")

    if giai_doan:
        sai_gd = [m for m, d in zip(ma, tl) if not trong(d.get("MaGD")) and str(d["MaGD"]).strip() not in giai_doan]
        if sai_gd:
            loi.append(f"MaGD không có trong giai_doan.json: {liet_ke(sai_gd)}.")
        lech_ten_gd = [m for m, d in zip(ma, tl)
                       if str(d.get("MaGD", "")).strip() in giai_doan
                       and str(d.get("TenGD", "")).strip() != str(giai_doan[str(d["MaGD"]).strip()].get("TenGD", "")).strip()]
        if lech_ten_gd:
            loi.append(f"TenGD không khớp tên trong giai_doan.json: {liet_ke(lech_ten_gd)}.")
        ngoai_khoang = []
        for m, d in zip(ma, tl):
            g = giai_doan.get(str(d.get("MaGD", "")).strip())
            nam = d.get("NamSuKien")
            if g is None or trong(nam):
                continue
            try:
                nam, tu, den = int(nam), int(g.get("TuNam") or 0), int(g.get("DenNam") or 9999)
            except (TypeError, ValueError):
                continue
            if not tu <= nam <= den:
                ngoai_khoang.append(f"{m} ({nam}, {g['MaGD']})")
        if ngoai_khoang:
            canh_bao.append(f"NamSuKien nằm ngoài khoảng năm của giai đoạn đã gán – xem lại MaGD: {liet_ke(ngoai_khoang, 5)}.")

    sai_nam = [m for m, d in zip(ma, tl) if not trong(d.get("NamSuKien")) and not str(d["NamSuKien"]).strip().isdigit()]
    if sai_nam:
        loi.append(f"NamSuKien phải là số năm hoặc để trống: {liet_ke(sai_nam)}.")

    mau = [m for m, d in zip(ma, tl) if "DỮ LIỆU MẪU" in str(d.get("NguonXacMinh", "")).upper()]
    if mau:
        canh_bao.append(f"{len(mau)} tư liệu vẫn ghi nguồn “DỮ LIỆU MẪU” – đây còn là dữ liệu mẫu, chưa phải dữ liệu của nhóm.")

    khu = Counter(m.split("-")[0] for m in ma if MAU_MA.fullmatch(m))
    thong_tin.append(f"tu_lieu.json: {len(tl)} tư liệu, theo khu: "
                     + ", ".join(f"khu {k}: {n}" for k, n in sorted(khu.items())) + ".")
    thong_tin.append("Đối chiếu số dòng với HeidiSQL: SELECT COUNT(*) FROM v_tra_cuu;")
    if len(tl) < 15:
        canh_bao.append(f"Mới có {len(tl)} tư liệu, nhóm cần ít nhất 15 tư liệu của khu.")
    return set(ma)


# ---------------------------------------------------------------- mo_rong.json
def kiem_tra_mo_rong(mr: list[dict] | None, ma_duyet: set[str]) -> None:
    if mr is None:
        canh_bao.append("Chưa có data/mo_rong.json (bảng mở rộng của hướng). Mốc 2 yêu cầu có tệp này.")
        return
    if not mr:
        loi.append("mo_rong.json không có dòng nào.")
        return
    cot = set(mr[0].keys())
    if "MaTL" not in cot:
        loi.append("mo_rong.json thiếu cột MaTL. Đây là cột duy nhất luôn bắt buộc, dùng để nối với tư liệu.")
        return
    huong = max(HUONG, key=lambda h: len(cot & set(HUONG[h])))
    can = HUONG[huong]
    thieu = [c for c in can if c not in cot]
    if thieu:  # không đủ cột của trang mẫu nào: coi là cấu trúc nhóm tự thiết kế
        thong_tin.append(f"mo_rong.json: {len(mr)} dòng, cấu trúc riêng của nhóm, gồm các cột: {liet_ke(mr[0].keys(), 12)}.")
        if len(cot) < 2:
            canh_bao.append("mo_rong.json chỉ có cột MaTL, chưa có dữ liệu riêng của nhóm.")
        if len(thieu) < len(can) - 1:
            canh_bao.append(f"Nếu nhóm dùng trang mẫu {huong} thì còn thiếu cột: {liet_ke(thieu)}. Nhóm tự làm trang thì bỏ qua.")
    else:
        thong_tin.append(f"mo_rong.json: {len(mr)} dòng, đủ cột cho trang mẫu {huong}.")

    ngoai = sorted({str(d["MaTL"]).strip() for d in mr} - ma_duyet)
    if ngoai and ma_duyet:
        loi.append(f"mo_rong.json có MaTL không nằm trong tu_lieu.json (chưa duyệt hoặc không tồn tại): {liet_ke(ngoai)}. "
                   "Câu xuất cần JOIN v_tra_cuu.")
    if thieu:
        return  # các kiểm tra dưới đây chỉ dành cho trang mẫu

    def so(cot_ma):
        return Counter(str(d[cot_ma]).strip() for d in mr)

    if huong.startswith("H1"):
        if len(so("MaTK")) < 10:
            canh_bao.append(f"H1 mới có {len(so('MaTK'))} từ khóa, tối thiểu 10 từ khóa có từ đồng nghĩa.")
        khong_dn = sorted({str(d["MaTK"]) for d in mr if trong(d.get("DongNghia"))})
        if khong_dn:
            canh_bao.append(f"H1: từ khóa chưa có từ đồng nghĩa: {liet_ke(khong_dn)}.")
    elif huong.startswith("H2"):
        lt = so("MaLT")
        if len(lt) < 2 or min(lt.values()) < 5:
            canh_bao.append(f"H2 cần ít nhất 2 lộ trình, mỗi lộ trình ít nhất 5 tư liệu; hiện có: "
                            + ", ".join(f"{k}: {n}" for k, n in lt.items()) + ".")
        trung = [k for k, n in Counter((str(d["MaLT"]), str(d["ThuTu"])) for d in mr).items() if n > 1]
        if trung:
            loi.append(f"H2: ThuTu bị trùng trong cùng lộ trình: {liet_ke(f'{a} điểm {b}' for a, b in trung)}.")
        sai = sorted({str(d["ThuTu"]) for d in mr if not str(d["ThuTu"]).strip().isdigit()})
        if sai:
            loi.append(f"H2: ThuTu phải là số: {liet_ke(sai)}.")
    elif huong.startswith("H3"):
        if len(so("MaBH")) < 3:
            canh_bao.append(f"H3 mới có {len(so('MaBH'))} bài học có tư liệu, tối thiểu 3 bài học.")
    elif huong.startswith("H4"):
        if len(so("MaCH")) < 10:
            canh_bao.append(f"H4 mới có {len(so('MaCH'))} câu hỏi mẫu, tối thiểu 10 câu.")
        it_nhom = sorted({str(d["MaCH"]) for d in mr if len([n for n in str(d["TuKhoa"]).split(";") if n.strip()]) < 2})
        if it_nhom:
            canh_bao.append(f"H4: câu hỏi chỉ có 1 nhóm từ khóa (dễ trả lời nhầm câu bẫy): {liet_ke(it_nhom)}. "
                            "Các nhóm cách nhau bằng “;”, từ đồng nghĩa trong nhóm cách nhau bằng “/”.")
    elif huong.startswith("H5"):
        dot = so("NgayKK")
        if len(dot) < 2:
            canh_bao.append(f"H5 mới có {len(dot)} đợt kiểm kê, tối thiểu 2 đợt toàn khu.")
        sai_ngay = sorted({str(d["NgayKK"]) for d in mr if not re.fullmatch(r"\d{4}-\d{2}-\d{2}.*", str(d["NgayKK"]))})
        if sai_ngay:
            loi.append(f"H5: NgayKK phải theo dạng YYYY-MM-DD: {liet_ke(sai_ngay)}.")
        trung = [k for k, n in Counter((str(d["NgayKK"]), str(d["MaTL"])) for d in mr).items() if n > 1]
        if trung:
            loi.append(f"H5: một tư liệu có nhiều dòng trong cùng một đợt: {liet_ke(f'{b} ({a})' for a, b in trung)}.")


def main() -> int:
    tu_lieu = doc_json("tu_lieu.json")
    dung_gd = bool(tu_lieu) and "MaGD" in tu_lieu[0]
    giai_doan = kiem_tra_giai_doan(doc_json("giai_doan.json")) if dung_gd else {}
    if tu_lieu and not dung_gd:
        thong_tin.append("Nhóm không dùng bảng giai đoạn, không cần tệp giai_doan.json.")
    ma_duyet = kiem_tra_tu_lieu(tu_lieu, giai_doan)
    kiem_tra_mo_rong(doc_json("mo_rong.json"), ma_duyet)

    dong = ["KẾT QUẢ KIỂM TRA DỮ LIỆU (kiem_tra_du_lieu.py)", "=" * 48]
    dong += [f"  · {t}" for t in thong_tin]
    dong += ["", f"LỖI – phải sửa trong CSDL rồi xuất lại JSON ({len(loi)}):"]
    dong += [f"  ✗ {t}" for t in loi] or ["  (không có)"]
    dong += ["", f"CẢNH BÁO – nên xem lại ({len(canh_bao)}):"]
    dong += [f"  ! {t}" for t in canh_bao] or ["  (không có)"]
    dong += ["", "ĐẠT – dữ liệu đủ cột, đúng mã, có thể nộp." if not loi else "CHƯA ĐẠT – còn lỗi, sửa rồi chạy lại."]
    bao_cao = "\n".join(dong)

    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    print(bao_cao)
    TEP_KET_QUA.write_text(bao_cao + "\n", encoding="utf-8")
    print(f"\nĐã lưu kết quả vào {TEP_KET_QUA.name}.")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
