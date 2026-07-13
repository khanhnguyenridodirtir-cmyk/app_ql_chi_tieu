# main.py
import ctypes
from models.database import DatabaseHelper
from ui.main_window import MainWindow

try:
    # Đặt một tên định danh duy nhất (ví dụ 'company.appname.version')
    myappid = 'myfinance.app.v1' 
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except Exception as e:
    print(f"Lỗi thiết lập App ID: {e}")

def main():
    db = DatabaseHelper()
    app = MainWindow(db)
    app.run()

if __name__ == "__main__":
    main()