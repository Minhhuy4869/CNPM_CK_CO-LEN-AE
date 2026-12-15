import cv2
import numpy as np


def doc_anh_sang_opencv(anh_dau_vao):
    """Đổi ảnh từ nhiều dạng đầu vào (đường dẫn, file upload, bytes hoặc mảng numpy) sang ảnh BGR."""
    if anh_dau_vao is None:
        return None

    if isinstance(anh_dau_vao, np.ndarray):
        return anh_dau_vao

    if isinstance(anh_dau_vao, str):
        return cv2.imread(anh_dau_vao)

    if isinstance(anh_dau_vao, bytes):
        mang_byte = np.frombuffer(anh_dau_vao, dtype=np.uint8)
        return cv2.imdecode(mang_byte, cv2.IMREAD_COLOR)

    if hasattr(anh_dau_vao, "read"):
        du_lieu = anh_dau_vao.read()
        if hasattr(anh_dau_vao, "seek"):
            anh_dau_vao.seek(0)
        if isinstance(du_lieu, str):
            du_lieu = du_lieu.encode("utf-8")
        mang_byte = np.frombuffer(du_lieu, dtype=np.uint8)
        return cv2.imdecode(mang_byte, cv2.IMREAD_COLOR)

    return None


def doi_kich_thuoc_anh(anh, chieu_rong=640, chieu_cao=480):
    if anh is None:
        return None
    return cv2.resize(anh, (chieu_rong, chieu_cao))


def loc_nhieu_anh(anh):
    if anh is None:
        return None
    return anh


def tien_xu_ly_anh(anh_goc):
    anh = doc_anh_sang_opencv(anh_dau_vao=anh_goc)
    if anh is None:
        return None
    return loc_nhieu_anh(anh)