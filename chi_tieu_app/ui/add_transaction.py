from tkinter import Frame, Label, Entry, Button, Text, ttk, messagebox
from tkinter import StringVar
class AddTransactionWindow:
    def __init__(self, parent_container, show_home_callback, db):
        self.frame = Frame(parent_container, bg="#FFFFFF") 
        self.show_home_callback = show_home_callback
        self.db = db # Nhận kết nối database từ MainWindow
        
        self.setup_ui()

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

    def pack_forget(self):
        self.frame.pack_forget()

    def refresh_accounts(self):
        """Cập nhật lại danh sách tài khoản từ DB vào Combobox"""
        accounts = self.db.get_all_accounts()
        self.account_cb['values'] = list(accounts.keys())
        if accounts:
            self.account_cb.current(0)

    def setup_ui(self):
        # 1. Navigation Bar
        nav_frame = Frame(self.frame, bg="#FFFFFF", height=60)
        nav_frame.pack(fill="x", pady=10)
        nav_frame.pack_propagate(False)
        
        Button(nav_frame, text="⬅️ Quay Về", bg="#FFFFFF", fg="#333333", 
               font=("Arial", 11, "bold"), bd=0, activebackground="#F0F0F0", cursor="hand2",
               command=self.show_home_callback).pack(side="left", padx=20, pady=15)
        
        Label(nav_frame, text="THÊM GIAO DỊCH MỚI", bg="#FFFFFF", fg="#1A73E8", 
              font=("Arial", 16, "bold"), anchor="center").pack(side="left", expand=True)

        ttk.Separator(self.frame, orient="horizontal").pack(fill="x", padx=40)

        # 2. Form Container
        form_frame = Frame(self.frame, bg="#FFFFFF")
        form_frame.pack(fill="both", expand=True, padx=50, pady=(20, 30))
        form_frame.grid_columnconfigure(0, weight=1)

        def create_label(text, row):
            Label(form_frame, text=text, bg="#FFFFFF", fg="#333333", 
                  font=("Arial", 11), anchor="w").grid(row=row, column=0, sticky="w", pady=(10, 5))

        # Loại giao dịch (Chi tiêu hay Thu nhập)
        create_label("Loại giao dịch:", 0)
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TCombobox", fieldbackground="#F5F5F7", background="#F5F5F7", borderwidth=0)
        
        self.type_cb = ttk.Combobox(form_frame, font=("Arial", 13), state="readonly", style="TCombobox")
        self.type_cb['values'] = ("Chi tiêu (Trừ tiền)", "Thu nhập (Cộng tiền)")
        self.type_cb.current(0)
        self.type_cb.grid(row=1, column=0, sticky="ew", ipady=8, padx=1)

        # Tên số tiền
        create_label("Tiêu đề:", 2)
        self.title_entry = Entry(form_frame, font=("Arial", 13), bg="#F5F5F7", fg="#000000", relief="flat", bd=0)
        self.title_entry.grid(row=3, column=0, sticky="ew", ipady=8, padx=1)

        # Số tiền
        create_label("Số tiền:", 4)

        # 1. Tạo một biến theo dõi dữ liệu nhập vào
        self.amount_var = StringVar()
        # 2. Gắn hàm 'format_amount' để tự động chạy mỗi khi bạn gõ thêm 1 số
        self.amount_var.trace_add("write", self.format_amount)
        
        # 3. Gắn biến amount_var vào Entry
        self.amount_entry = Entry(form_frame, textvariable=self.amount_var, font=("Arial", 13), bg="#F5F5F7", fg="#000000", relief="flat", bd=0)
        self.amount_entry.grid(row=5, column=0, sticky="ew", ipady=8, padx=1)

        # Tài khoản nhận/nguồn
        create_label("Tài khoản / Nguồn tiền:", 6)
        self.account_cb = ttk.Combobox(form_frame, font=("Arial", 13), state="readonly", style="TCombobox")
        self.account_cb.grid(row=7, column=0, sticky="ew", ipady=8, padx=1)

        # Ghi chú
        create_label("Ghi chú:", 8)
        self.note_entry = Text(form_frame, font=("Arial", 13), bg="#F5F5F7", fg="#000000", relief="flat", bd=0, height=3)
        self.note_entry.grid(row=9, column=0, sticky="ew", pady=(0, 10), padx=1)

        # Nút Lưu
        Button(form_frame, text="Lưu Giao Dịch", font=("Arial", 13, "bold"), bg="#1A73E8", fg="#FFFFFF", 
               activebackground="#0E59D2", activeforeground="#FFFFFF", relief="flat", cursor="hand2",
               command=self.save_transaction).grid(row=10, column=0, sticky="ew", pady=(20, 0), ipady=12)

    def save_transaction(self):
        title = self.title_entry.get().strip()
        raw_amount = self.amount_entry.get()
        amount_str = raw_amount.replace(",", "").strip()
        account = self.account_cb.get()

        trans_type_text = self.type_cb.get()

        note = self.note_entry.get("1.0", "end-1c").strip()
        #print(f"Dữ liệu gốc: '{raw_amount}' | Sau khi dọn dẹp: '{amount_str}'")
        # Ánh xạ text sang giá trị lưu database
        trans_type = "expense" if "Chi tiêu" in trans_type_text else "income"

        # 1. Kiểm tra đầu vào hợp lệ (Validation)
        if not title:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập tiêu đề giao dịch!")
            return
        
        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Lỗi số tiền", "Vui lòng nhập số tiền hợp lệ (lớn hơn 0)!")
            return

        if not account:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn tài khoản!")
            return

        # 2. Gọi hàm lưu vào Database
        success = self.db.add_transaction(title, amount, account, trans_type, note)

        # 3. Thông báo và làm mới giao diện
        if success:
            messagebox.showinfo("Thành công", "Đã lưu giao dịch thành công!")
            # Xóa trắng form để lần sau mở lên không bị dính chữ cũ
            self.title_entry.delete(0, 'end')
            self.amount_entry.delete(0, 'end')
            self.note_entry.delete('1.0', 'end')
            # Quay về màn hình chính (màn hình chính sẽ tự động cập nhật số dư mới)
            self.show_home_callback()
        else:
            messagebox.showerror("Lỗi", "Có lỗi xảy ra khi lưu vào CSDL.")
    def format_amount(self, var_name, index, mode):
        """Hàm tự động thêm dấu phẩy khi gõ số tiền"""
        # Lấy giá trị hiện tại người dùng vừa gõ
        current_text = self.amount_var.get()
        
        # 1. Lọc bỏ toàn bộ dấu phẩy cũ và các chữ cái (chỉ giữ lại số)
        # Ví dụ: "1,000a" -> "1000"
        digits = ''.join(filter(str.isdigit, current_text))
        
        if digits:
            # 2. Định dạng lại số cho chuẩn: 1000 -> "1,000"
            formatted_text = "{:,}".format(int(digits))
            
            # 3. CHỐT CHẶN CHỐNG VÒNG LẶP VÔ TẬN:
            # Chỉ cập nhật ô chữ nếu text mới khác với text hiện tại đang hiển thị
            if current_text != formatted_text:
                self.amount_var.set(formatted_text)
        else:
            # Nếu người dùng xóa hết, không còn số nào thì để trống
            if current_text != "":
                self.amount_var.set("")
    