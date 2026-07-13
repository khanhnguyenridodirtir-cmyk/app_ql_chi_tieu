# ui/main_window.py
import os
from tkinter import Tk, Label, Button, Frame
from ui.add_transaction import AddTransactionWindow
from ui.transaction_list import TransactionListWindow
from ui.transfer_screen import TransferScreenWindow
from ui.manage_account import ManageAccountsWindow
from tkinter import PhotoImage
from ui.icons import resource_path
from ui.icons import get_window_icon_path # Import hàm vừa tạo
class MainWindow:
    def __init__(self, db):
        
        # 1. Khởi tạo cửa sổ trước
        self.root = Tk() 
        self.root.title("Quản Lý Chi Tiêu")
        
        # --- GẮN LOGO VÀO CỬA SỔ ---
        try:
             # 1. Lấy đường dẫn file PNG (không dùng .ico ở đây)
            # Đảm bảo file Icon_avatar_app.png có tồn tại trong assets/icon/
            path_png = resource_path(os.path.join("assets", "icon", "Icon_avatar_app.png"))
    
            # 2. Tạo đối tượng ảnh
            img = PhotoImage(file=path_png)
    
            # 3. Lệnh "cưỡng ép" icon cho cửa sổ và Taskbar
            # Tham số True giúp icon này áp dụng cho mọi cửa sổ con sau này
            self.root.iconphoto(True, img)
    
        except Exception as e:
            print(f"Lỗi iconphoto: {e}")

        self.db = db
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Container chứa mọi thứ
        self.main_container = Frame(self.root, bg="#121212") 
        self.main_container.pack(fill="both", expand=True)

        # Frame dành riêng cho Home Screen (để dễ xóa/ẩn)
        self.home_frame = Frame(self.main_container, bg="#121212")

        # KHỞI TẠO CÁC MÀN HÌNH CON
        self.add_transaction_screen = AddTransactionWindow(self.main_container, self.show_home_screen, self.db)
        self.transaction_list_screen = TransactionListWindow(self.main_container, self.show_home_screen, self.db)
        self.transfer_screen = TransferScreenWindow(self.main_container, self.show_home_screen, self.db)
        self.manage_accounts_screen = ManageAccountsWindow(self.main_container, self.show_home_screen, self.db)
        self.show_home_screen()

    def clear_container(self):
        """Ẩn tất cả các màn hình đi"""
        self.home_frame.pack_forget()
        self.add_transaction_screen.pack_forget()
        self.transaction_list_screen.pack_forget()
        self.transfer_screen.pack_forget()
        self.manage_accounts_screen.pack_forget()
    def show_home_screen(self):
        self.clear_container()
        self.home_frame.pack(fill="both", expand=True)
        
        # Xóa sạch các widget cũ trên Home để vẽ lại (Cập nhật số dư mới)
        for widget in self.home_frame.winfo_children():
            widget.destroy()

        self.accounts = self.db.get_all_accounts()

        # --- Header ---
        header_frame = Frame(self.home_frame, bg="#121212")
        header_frame.pack(fill="x", pady=(20, 10))
        Label(header_frame, text="Chào mừng trở lại!", bg="#121212", fg="#FFFFFF", font=("Arial", 22, "bold")).pack()
        Label(header_frame, text="Quản lý chi tiêu của bạn trở nên thật dễ dàng", bg="#121212", fg="#A0AEC0", font=("Arial", 14)).pack()

        # --- Tổng quan tài sản ---
        total_balance = sum(self.accounts.values()) if self.accounts else 0
        balance_frame = Frame(self.home_frame, bg="#1E293B", bd=0)
        balance_frame.pack(pady=20, padx=50, fill="x")
        Label(balance_frame, text="Tổng tài sản hiện tại", bg="#1E293B", fg="#94A3B8", font=("Arial", 14)).pack(pady=(20, 5))
        Label(balance_frame, text=f"{total_balance:,.0f} VNĐ", bg="#1E293B", fg="#FFFFFF", font=("Arial", 32, "bold")).pack(pady=(0, 20))

        # --- Danh sách Tài khoản ---
        accounts_frame = Frame(self.home_frame, bg="#121212")
        accounts_frame.pack(pady=10, padx=50, fill="x")
        Label(accounts_frame, text="Tài khoản của bạn", bg="#121212", fg="#FFFFFF", font=("Arial", 16, "bold"), anchor="w").pack(fill="x", pady=(0, 10))
        
        row_frame = Frame(accounts_frame, bg="#121212")
        row_frame.pack(fill="x")
        
        col = 0
        for acc_name, balance in self.accounts.items():
            acc_card = Frame(row_frame, bg="#0F172A", highlightbackground="#334155", highlightthickness=1)
            acc_card.grid(row=0, column=col, padx=(0, 15), ipadx=20, ipady=15)
            Label(acc_card, text=acc_name, bg="#0F172A", fg="#94A3B8", font=("Arial", 12)).pack(anchor="w")
            Label(acc_card, text=f"{balance:,.0f} đ", bg="#0F172A", fg="#FFFFFF", font=("Arial", 16, "bold")).pack(anchor="w", pady=(5, 0))
            col += 1

        # --- Các nút chức năng chính ---
        button_frame = Frame(self.home_frame, bg="#121212")
        button_frame.pack(pady=40)

        def create_btn(parent, text, command, bg_color="#1D4ED8"):
            return Button(parent, text=text, bg=bg_color, fg="#FFFFFF", font=("Arial", 13, "bold"),
                          activebackground="#2563EB", activeforeground="#FFFFFF", bd=0, cursor="hand2",
                          width=16, height=2, command=command)

        create_btn(button_frame, "➕ Thêm Giao Dịch", self.open_add_transaction).grid(row=0, column=0, padx=10, pady=10)
        create_btn(button_frame, "🔄 Chuyển Tiền", self.open_transfer).grid(row=0, column=1, padx=10, pady=10)
        create_btn(button_frame, "⚙️ Quản Lý TK", self.manage_accounts, bg_color="#334155").grid(row=0, column=2, padx=10, pady=10)
        create_btn(button_frame, "📊 Xem Báo Cáo", self.view_reports, bg_color="#0F172A").grid(row=1, column=0, padx=10, pady=10)
        create_btn(button_frame, "🧾 Lịch Sử", self.open_history, bg_color="#0F172A").grid(row=1, column=1, padx=10, pady=10)

    # ================= ĐIỀU HƯỚNG =================
    def open_add_transaction(self):
        self.clear_container()
        self.add_transaction_screen.refresh_accounts() 
        self.add_transaction_screen.pack(fill="both", expand=True)

    def open_transfer(self):
        self.clear_container()
        self.transfer_screen.refresh_accounts()
        self.transfer_screen.pack(fill="both", expand=True)

    def open_history(self):
        self.clear_container()
        self.transaction_list_screen.load_data()
        self.transaction_list_screen.pack(fill="both", expand=True)

    def manage_accounts(self):
        print("Sẽ làm tính năng này sau!")
    def view_reports(self):
        print("Sẽ làm tính năng này sau!")
    def manage_accounts(self):
        self.clear_container()
        self.manage_accounts_screen.load_data() # Kéo dữ liệu mới nhất
        self.manage_accounts_screen.pack(fill="both", expand=True)
    def on_closing(self):
        self.db.close()
        self.root.destroy()

    def run(self):
        self.root.mainloop()