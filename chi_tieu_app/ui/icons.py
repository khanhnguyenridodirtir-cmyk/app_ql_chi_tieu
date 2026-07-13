import os
import sys
from PIL import Image, ImageTk

def resource_path(relative_path):
    """ Lấy đường dẫn tuyệt đối đến tài nguyên, hỗ trợ cả dev và PyInstaller """
    try:
        # Khi đóng gói .exe, PyInstaller dùng _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        # Khi chạy file .py bình thường
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

# --- THÊM HÀM NÀY ĐỂ LẤY ĐƯỜNG DẪN ICON CỬA SỔ ---
def get_window_icon_path():
    """ Trả về đường dẫn tuyệt đối đến file .ico để làm icon cửa sổ """
    return resource_path(os.path.join("assets", "icon", "Icon_avatar_app.ico"))

ICON_SIZE = (150, 150)  
ICONS = {}

def load_icons():
    global ICONS
    icon_list = {
        "receipe": "icon_receipe.png",
        "line_chart": "icon_line_chart.png",
        "money": "icon_money.png",
        "wallet": "icon_wallet.png",
    }
    for key, filename in icon_list.items():
        try:
            ICONS[key] = load_and_resize(filename)
        except Exception as e:
            print(f"⚠️ Không thể load icon {filename}: {e}")
            ICONS[key] = None

def load_and_resize(filename):
    path = resource_path(os.path.join("assets", "icon", filename))
    if not os.path.exists(path):
        raise FileNotFoundError(f"Không tìm thấy icon tại: {path}")
    img = Image.open(path)
    img = img.resize(ICON_SIZE, Image.LANCZOS)
    return ImageTk.PhotoImage(img)

def get_icon(name):
    return ICONS.get(name)