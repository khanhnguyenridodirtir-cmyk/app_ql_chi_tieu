# ui/manage_accounts.py
from tkinter import Frame, Label, Button, Entry, StringVar, ttk, messagebox

# Bảng màu chuẩn
BG_MAIN = "#0B0E14"       
BG_PANEL = "#161A25"      
TEXT_MAIN = "#F8FAFC"     
TEXT_MUTED = "#8B949E"    

class ManageAccountsWindow:
    def __init__(self, parent_container, show_home_callback, db):
        self.frame = Frame(parent_container, bg=BG_MAIN)
        self.show_home_callback = show_home_callback
        self.db = db
        
        self.setup_ui()

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

    def pack_forget(self):
        self.frame.pack_forget()

    def setup_ui(self):
        # ================= HEADER =================
        nav_frame = Frame(self.frame, bg=BG_PANEL, height=65)
        nav_frame.pack(fill="x")
        nav_frame.pack_propagate(False) 
        
        Button(nav_frame, text="◀ Trở về", bg="#2B313D", fg=TEXT_MAIN, font=("Arial", 11, "bold"), 
               bd=0, cursor="hand2", padx=15, pady=5, activebackground="#3B4252", activeforeground="white",
               command=self.show_home_callback).pack(side="left", padx=15, pady=15)
               
        Label(nav_frame, text="⚙️ QUẢN LÝ TÀI KHOẢN", bg=BG_PANEL, fg=TEXT_MAIN, 
              font=("Arial", 15, "bold")).pack(side="left", padx=20)

        # ================= CHIA ĐÔI MÀN HÌNH =================
        content_frame = Frame(self.frame, bg=BG_MAIN)
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # --- NỬA TRÁI: FORM THÊM TÀI KHOẢN MỚI ---
        form_frame = Frame(content_frame, bg=BG_PANEL, padx=20, pady=20, width=350)
        form_frame.pack(side="left", fill="y", padx=(0, 20))
        form_frame.pack_propagate(False) # Cố định chiều rộng
        
        Label(form_frame, text="➕ THÊM TÀI KHOẢN MỚI", bg=BG_PANEL, fg="#00E676", font=("Arial", 13, "bold")).pack(pady=(0, 20))

        # 1. Tên tài khoản
        Label(form_frame, text="Tên tài khoản (VD: Ví Momo):", bg=BG_PANEL, fg=TEXT_MUTED, font=("Arial", 11)).pack(anchor="w", pady=(10, 5))
        self.name_entry = Entry(form_frame, font=("Arial", 12), width=30, bg=BG_MAIN, fg=TEXT_MAIN, insertbackground="white", bd=1, relief="solid")
        self.name_entry.pack(fill="x")

        # 2. Loại tài khoản
        Label(form_frame, text="Phân loại:", bg=BG_PANEL, fg=TEXT_MUTED, font=("Arial", 11)).pack(anchor="w", pady=(15, 5))
        self.type_cb = ttk.Combobox(form_frame, state="readonly", font=("Arial", 12))
        self.type_cb['values'] = ["Tiền mặt", "Ngân hàng", "Ví điện tử", "Thẻ tín dụng", "Tiết kiệm"]
        self.type_cb.current(0)
        self.type_cb.pack(fill="x")

        # 3. Số dư ban đầu
        Label(form_frame, text="Số dư ban đầu (VNĐ):", bg=BG_PANEL, fg=TEXT_MUTED, font=("Arial", 11)).pack(anchor="w", pady=(15, 5))
        self.balance_var = StringVar()
        self.balance_var.trace_add("write", self.format_balance)
        self.balance_entry = Entry(form_frame, textvariable=self.balance_var, font=("Arial", 12), bg=BG_MAIN, fg=TEXT_MAIN, insertbackground="white", bd=1, relief="solid")
        self.balance_entry.pack(fill="x")

        # 4. Ghi chú (Số tài khoản)
        Label(form_frame, text="Ghi chú / Số tài khoản:", bg=BG_PANEL, fg=TEXT_MUTED, font=("Arial", 11)).pack(anchor="w", pady=(15, 5))
        self.note_entry = Entry(form_frame, font=("Arial", 12), bg=BG_MAIN, fg=TEXT_MAIN, insertbackground="white", bd=1, relief="solid")
        self.note_entry.pack(fill="x")

        # Nút Lưu
        Button(form_frame, text="💾 LƯU TÀI KHOẢN", bg="#1D4ED8", fg="white", font=("Arial", 12, "bold"),
               cursor="hand2", bd=0, activebackground="#2563EB", pady=10, 
               command=self.save_account).pack(fill="x", pady=30)


        # --- NỬA PHẢI: DANH SÁCH TÀI KHOẢN ĐANG CÓ ---
        list_frame = Frame(content_frame, bg=BG_MAIN)
        list_frame.pack(side="right", fill="both", expand=True)

        header_list = Frame(list_frame, bg=BG_MAIN)
        header_list.pack(fill="x", pady=(0, 10))
        Label(header_list, text="🏦 DANH SÁCH TÀI KHOẢN HOẠT ĐỘNG", bg=BG_MAIN, fg=TEXT_MAIN, font=("Arial", 13, "bold")).pack(side="left")
        Button(header_list, text="🔒 Ẩn / Khóa TK đã chọn", bg="#E11D48", fg="white", font=("Arial", 10, "bold"), bd=0, cursor="hand2", padx=10,
               command=self.archive_selected).pack(side="right")

        # Bảng Treeview
        columns = ("name", "balance", "type", "note")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        self.tree.heading("name", text="TÊN TÀI KHOẢN")
        self.tree.column("name", width=150, anchor="w")
        self.tree.heading("balance", text="SỐ DƯ HIỆN TẠI")
        self.tree.column("balance", width=150, anchor="e")
        self.tree.heading("type", text="PHÂN LOẠI")
        self.tree.column("type", width=120, anchor="center")
        self.tree.heading("note", text="GHI CHÚ / STK")
        self.tree.column("note", width=200, anchor="w")
        
        self.tree.pack(fill="both", expand=True)
        Label(form_frame, text="⚠ VÙNG NGUY HIỂM", bg=BG_PANEL, fg="#FFA500", font=("Arial", 10, "bold")).pack(pady=(20, 5))
        
        Button(form_frame, text="🧨 RESET DATA", bg="#450a0a", fg="#f87171", font=("Arial", 10, "bold"),
               cursor="hand2", bd=1, relief="solid", highlightbackground="#ef4444",
               command=self.confirm_reset).pack(fill="x", pady=5)
    # ================= LOGIC XỬ LÝ =================
    def load_data(self):
        """Tải danh sách tài khoản lên bảng"""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            accounts = self.db.get_all_active_accounts()
            for acc in accounts:
                name, balance, acc_type, note = acc
                balance_str = f"{balance:,.0f} ₫"
                # Hiện dữ liệu lên bảng
                self.tree.insert("", "end", values=(name, balance_str, acc_type, note))
        except Exception as e:
            print(f"Lỗi tải tài khoản: {e}")

    def format_balance(self, *args):
        """Tự động phẩy số tiền"""
        current_text = self.balance_var.get()
        digits = ''.join(filter(str.isdigit, current_text))
        if digits:
            formatted = "{:,}".format(int(digits))
            if current_text != formatted:
                self.balance_var.set(formatted)
        elif current_text != "":
            self.balance_var.set("")

    def save_account(self):
        """Lưu tài khoản mới"""
        name = self.name_entry.get().strip()
        acc_type = self.type_cb.get()
        balance_str = self.balance_entry.get().replace(",", "").replace(".", "").strip()
        note = self.note_entry.get().strip()

        if not name:
            messagebox.showwarning("Lỗi", "Vui lòng nhập tên tài khoản!")
            return
        
        balance = 0.0
        if balance_str:
            try:
                balance = float(balance_str)
            except:
                messagebox.showwarning("Lỗi", "Số dư ban đầu không hợp lệ!")
                return

        # Gọi Database lưu
        success, msg = self.db.add_new_account(name, balance, acc_type, note)
        if success:
            messagebox.showinfo("Thành công", msg)
            self.name_entry.delete(0, 'end')
            self.balance_entry.delete(0, 'end')
            self.note_entry.delete(0, 'end')
            self.load_data() # Làm mới bảng
        else:
            messagebox.showerror("Thất bại", msg)

    def archive_selected(self):
        """Khóa/Ẩn tài khoản"""
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("Chú ý", "Bạn chưa chọn tài khoản nào để khóa!")
            return
            
        # Lấy tên tài khoản (Cột số 0)
        item_data = self.tree.item(selected_items[0], 'values')
        acc_name = item_data[0]
        
        msg = f"Bạn có chắc muốn Khóa/Ẩn tài khoản '{acc_name}' không?\n(Lịch sử giao dịch cũ vẫn sẽ được giữ nguyên)"
        if messagebox.askyesno("Xác nhận Khóa", msg):
            if self.db.archive_account(acc_name):
                messagebox.showinfo("Thành công", f"Đã khóa tài khoản {acc_name}!")
                self.load_data()
            else:
                messagebox.showerror("Lỗi", "Không thể khóa tài khoản này!")
    def confirm_reset(self):
        # Xác nhận lớp 1
        if messagebox.askyesno("XÁC NHẬN CỰC LỚN", "Hành động này sẽ xóa sạch TOÀN BỘ tài khoản và lịch sử giao dịch.\n\nBạn có chắc chắn không?"):
            # Xác nhận lớp 2 (Cho chắc ăn)
            if messagebox.askretrycancel("CẢNH BÁO CUỐI CÙNG", "Dữ liệu sẽ không thể khôi phục sau khi xóa!"):
                if self.db.reset_database():
                    messagebox.showinfo("Đã Reset", "Hệ thống đã được làm mới hoàn toàn!")
                    self.load_data() # Cập nhật lại bảng (lúc này sẽ trống trơn)
                    self.show_home_callback() # Đẩy người dùng về Home để thấy sự thay đổi