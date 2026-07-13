# ui/transaction_list.py
from tkinter import Frame, Label, Button, ttk, messagebox

# --- BẢNG MÀU CHUẨN SÀN CHỨNG KHOÁN (TRADING THEME) ---
BG_MAIN = "#0B0E14"       # Đen tuyền đáy biển (Nền chính)
BG_PANEL = "#161A25"      # Xám than (Thanh công cụ & Header bảng)
TEXT_MAIN = "#F8FAFC"     # Trắng sáng (Chữ chính)
TEXT_MUTED = "#8B949E"    # Xám nhạt (Chữ phụ)
COLOR_UP = "#00E676"      # Xanh Neon (Tăng trưởng/Thu nhập)
COLOR_DOWN = "#FF3D00"    # Đỏ rực (Giảm/Chi tiêu)
ROW_SELECTED = "#1E293B"  # Xám xanh (Khi click bôi đen dòng)

class TransactionListWindow:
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
               
        Label(nav_frame, text="📈 BẢNG ĐIỆN TỬ GIAO DỊCH", bg=BG_PANEL, fg=TEXT_MAIN, 
              font=("Arial", 15, "bold")).pack(side="left", padx=20)
              
        Button(nav_frame, text="🗑 XÓA ĐÃ CHỌN", bg="#E11D48", fg=TEXT_MAIN, font=("Arial", 10, "bold"), 
               bd=0, cursor="hand2", padx=15, pady=5, activebackground="#BE123C", activeforeground="white",
               command=self.delete_selected).pack(side="right", padx=15, pady=15)
        
        # ================= THANH CÔNG CỤ (FILTER) =================
        tool_frame = Frame(self.frame, bg=BG_MAIN)
        tool_frame.pack(fill="x", padx=15, pady=15)
        
        Label(tool_frame, text="🔍 Bộ lọc Ghi chú:", bg=BG_MAIN, fg=TEXT_MUTED, font=("Arial", 11, "bold")).pack(side="left", padx=(0, 10))
        
        self.note_filter_cb = ttk.Combobox(tool_frame, font=("Arial", 11), state="readonly", width=25)
        self.note_filter_cb.pack(side="left")
        self.note_filter_cb.bind("<<ComboboxSelected>>", lambda e: self.load_data())

        # ================= CẤU HÌNH GIAO DIỆN BẢNG (TREEVIEW) =================
        style = ttk.Style()
        style.theme_use("clam")
        
        # Định dạng tổng thể của bảng
        style.configure("Treeview", 
                        background=BG_MAIN, 
                        fieldbackground=BG_MAIN, 
                        foreground=TEXT_MAIN, 
                        rowheight=45,          # Tăng chiều cao dòng cho thoáng và hiện đại
                        font=('Arial', 12),
                        borderwidth=0)
                        
        # Định dạng Tiêu đề các cột
        style.configure("Treeview.Heading", 
                        background=BG_PANEL, 
                        foreground=TEXT_MUTED, 
                        font=('Arial', 11, 'bold'), 
                        padding=5,
                        borderwidth=0)
                        
        # Màu nền khi chọn 1 dòng (Highlight)
        style.map("Treeview", background=[('selected', ROW_SELECTED)])

        # ================= KHỞI TẠO CỘT =================
        columns = ("date", "title", "amount", "account", "note")
        self.tree = ttk.Treeview(self.frame, columns=columns, show="headings", height=15)
        
        self.tree.heading("date", text="🕒 THỜI GIAN")
        self.tree.column("date", width=160, anchor="center")
        
        self.tree.heading("title", text="📝 TIÊU ĐỀ")
        self.tree.column("title", width=250, anchor="w")
        
        self.tree.heading("amount", text="💰 BIẾN ĐỘNG")
        self.tree.column("amount", width=180, anchor="e")
        
        self.tree.heading("account", text="🏦 TÀI KHOẢN")
        self.tree.column("account", width=150, anchor="center")
        
        self.tree.heading("note", text="🏷 GHI CHÚ")
        self.tree.column("note", width=200, anchor="w")
        
        self.tree.pack(fill="both", expand=True, padx=15, pady=(0, 20))
        
        # --- Đăng ký các Tag màu sắc (Quan trọng) ---
        self.tree.tag_configure('income', foreground=COLOR_UP)   # Chữ Xanh Neon
        self.tree.tag_configure('expense', foreground=COLOR_DOWN) # Chữ Đỏ Neon
        
        # Tag nền kẻ sọc (Zebra)
        self.tree.tag_configure('oddrow', background="#10131A")   # Màu nền lẻ hơi sáng hơn xíu
        self.tree.tag_configure('evenrow', background=BG_MAIN)    # Màu nền chẵn đen tuyền

    # ================= LOGIC TẢI DỮ LIỆU =================
    def load_data(self):
        # 1. Cập nhật dữ liệu cho thanh Combobox Lọc
        try:
            notes = self.db.get_all_notes()
        except:
            notes = []
        self.note_filter_cb['values'] = ["Tất cả"] + notes
        if not self.note_filter_cb.get():
            self.note_filter_cb.current(0)

        # 2. Xóa sạch bảng cũ
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        selected_note = self.note_filter_cb.get()
        
        # 3. Nạp dữ liệu mới
        try:
            transactions = self.db.get_transactions_by_note(selected_note)
            
            for index, trans in enumerate(transactions):
                trans_id, date, title, amount, account, type_db, note = trans
                
                # Logic hiển thị Số tiền + Mũi tên (Phong cách chứng khoán)
                if type_db == "income":
                    amount_str = f"▲ +{amount:,.0f} ₫"
                    text_color_tag = 'income'
                else:
                    amount_str = f"▼ -{amount:,.0f} ₫"
                    text_color_tag = 'expense'
                
                # Logic tính dòng chẵn lẻ để kẻ sọc nền
                bg_tag = 'evenrow' if index % 2 == 0 else 'oddrow'

                # Đưa lên bảng với tổ hợp Tag: (Màu chữ, Màu nền)
                self.tree.insert("", "end", iid=str(trans_id), 
                                 values=(date[:16], title, amount_str, account, note), 
                                 tags=(text_color_tag, bg_tag))
        except Exception as e:
            print(f"Lỗi tải dữ liệu: {e}")

    # ================= LOGIC XÓA =================
    def delete_selected(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("Chú ý", "Bạn chưa chọn giao dịch nào trên bảng điện tử!")
            return
            
        real_db_ids = [item for item in selected_items]
            
        if messagebox.askyesno("Xác nhận Hệ thống", f"Hủy vĩnh viễn {len(real_db_ids)} lệnh giao dịch này?"):
            if self.db.delete_multiple_transactions(real_db_ids):
                messagebox.showinfo("Thành công", f"Đã hủy {len(real_db_ids)} lệnh giao dịch!")
                self.load_data() 
            else:
                messagebox.showerror("Lỗi", "Không thể can thiệp vào cơ sở dữ liệu!")