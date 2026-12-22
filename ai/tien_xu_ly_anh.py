import cv2
import numpy as np


def doc_anh_sang_opencv(anh_dau_vao):
    """Đổi ảnh từ nhiều dạng đầu vào (đường dẫn, file upload, bytes hoặc ndarray) sang ảnh BGR."""
    if anh_dau_vao is None:
        return None

    if isinstance(anh_dau_vao, np.ndarray):
        anh = anh_dau_vao
    elif isinstance(anh_dau_vao, str):
        anh = cv2.imread(anh_dau_vao, cv2.IMREAD_COLOR)
    elif isinstance(anh_dau_vao, bytes):
        mang_byte = np.frombuffer(anh_dau_vao, dtype=np.uint8)
        anh = cv2.imdecode(mang_byte, cv2.IMREAD_COLOR)
    elif hasattr(anh_dau_vao, "read"):
        du_lieu = anh_dau_vao.read()
        if hasattr(anh_dau_vao, "seek"):
            anh_dau_vao.seek(0)
        if isinstance(du_lieu, str):
            du_lieu = du_lieu.encode("utf-8")
        mang_byte = np.frombuffer(du_lieu, dtype=np.uint8)
        anh = cv2.imdecode(mang_byte, cv2.IMREAD_COLOR)
    else:
        return None

    if anh is None or anh.size == 0:
        return None

    if anh.ndim == 2:
        return cv2.cvtColor(anh, cv2.COLOR_GRAY2BGR)
    if anh.ndim == 3 and anh.shape[2] == 4:
        return cv2.cvtColor(anh, cv2.COLOR_BGRA2BGR)
    return anh


def tien_xu_ly_anh(anh_goc):
    return doc_anh_sang_opencv(anh_dau_vao=anh_goc)