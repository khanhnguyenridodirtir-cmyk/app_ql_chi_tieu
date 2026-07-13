# ui/transfer_screen.py
from tkinter import Frame, Label, Button, Entry, StringVar, ttk, messagebox

class TransferScreenWindow:
    def __init__(self, parent_container, show_home_callback, db):
        self.frame = Frame(parent_container, bg="#0B0E14")
        self.show_home_callback = show_home_callback
        self.db = db
        
        self.setup_ui()

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

    def pack_forget(self):
        self.frame.pack_forget()

    def refresh_accounts(self):
        """Cập nhật lại danh sách tài khoản mỗi khi mở màn hình này"""
        accounts = list(self.db.get_all_accounts().keys())
        self.from_acc_cb['values'] = accounts
        self.to_acc_cb['values'] = accounts

    def setup_ui(self):
        # --- HEADER ---
        nav_frame = Frame(self.frame, bg="#1A1D24", height=60)
        nav_frame.pack(fill="x")
        nav_frame.pack_propagate(False) 
        
        Button(nav_frame, text="◀ Trở về", bg="#2B313D", fg="white", font=("Arial", 11, "bold"),
               bd=0, cursor="hand2", padx=15, pady=5,
               command=self.show_home_callback).pack(side="left", padx=15, pady=12)
        
        Label(nav_frame, text="🔄 CHUYỂN TIỀN NỘI BỘ", bg="#1A1D24", fg="white", font=("Arial", 14, "bold")).pack(side="left", padx=20)

        # --- FORM CHUYỂN TIỀN ---
        form_frame = Frame(self.frame, bg="#1A1D24", padx=30, pady=30)
        form_frame.pack(pady=40)

        # 1. Từ tài khoản
        Label(form_frame, text="Từ tài khoản:", bg="#1A1D24", fg="#8B949E", font=("Arial", 12)).grid(row=0, column=0, sticky="w", pady=10)
        self.from_acc_cb = ttk.Combobox(form_frame, state="readonly", font=("Arial", 12), width=25)
        self.from_acc_cb.grid(row=0, column=1, pady=10, padx=10)

        # 2. Đến tài khoản
        Label(form_frame, text="Đến tài khoản:", bg="#1A1D24", fg="#8B949E", font=("Arial", 12)).grid(row=1, column=0, sticky="w", pady=10)
        self.to_acc_cb = ttk.Combobox(form_frame, state="readonly", font=("Arial", 12), width=25)
        self.to_acc_cb.grid(row=1, column=1, pady=10, padx=10)

        # 3. Số tiền (Tự động phẩy)
        Label(form_frame, text="Số tiền:", bg="#1A1D24", fg="#8B949E", font=("Arial", 12)).grid(row=2, column=0, sticky="w", pady=10)
        self.amount_var = StringVar()
        self.amount_var.trace_add("write", self.format_amount)
        self.amount_entry = Entry(form_frame, textvariable=self.amount_var, font=("Arial", 12), width=27, bg="#0B0E14", fg="#FFFFFF", insertbackground="white", bd=1, relief="solid")
        self.amount_entry.grid(row=2, column=1, pady=10, padx=10)

        # 4. Ghi chú
        Label(form_frame, text="Ghi chú:", bg="#1A1D24", fg="#8B949E", font=("Arial", 12)).grid(row=3, column=0, sticky="w", pady=10)
        self.note_entry = Entry(form_frame, font=("Arial", 12), width=27)
        self.note_entry.insert(0, "Chuyển tiền nội bộ")
        self.note_entry.grid(row=3, column=1, pady=10, padx=10)

        # Nút Xác nhận
        Button(form_frame, text="✔️ Xác Nhận Chuyển", bg="#00FF00", fg="black", font=("Arial", 12, "bold"),
               cursor="hand2", command=self.execute_transfer).grid(row=4, column=0, columnspan=2, pady=30, ipadx=50, ipady=5)

    def format_amount(self, *args):
        current_text = self.amount_var.get()
        digits = ''.join(filter(str.isdigit, current_text))
        if digits:
            formatted = "{:,}".format(int(digits))
            if current_text != formatted:
                self.amount_var.set(formatted)
        elif current_text != "":
            self.amount_var.set("")

    def execute_transfer(self):
        from_acc = self.from_acc_cb.get()
        to_acc = self.to_acc_cb.get()
        amount_str = self.amount_entry.get().replace(",", "").replace(".", "").strip()
        note = self.note_entry.get()

        if not from_acc or not to_acc:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn đầy đủ tài khoản nguồn và đích!")
            return
        if from_acc == to_acc:
            messagebox.showwarning("Lỗi logic", "Tài khoản nguồn và đích không được trùng nhau!")
            return
        try:
            amount = float(amount_str)
            if amount <= 0: raise ValueError
        except:
            messagebox.showwarning("Lỗi số tiền", "Vui lòng nhập số tiền hợp lệ!")
            return

        if self.db.transfer_money(from_acc, to_acc, amount, note):
            messagebox.showinfo("Thành công", f"Đã chuyển {amount:,.0f} đ\nTừ {from_acc} sang {to_acc}!")
            self.amount_entry.delete(0, 'end') # Xóa form sau khi thành công
            self.show_home_callback()
        else:
            messagebox.showerror("Lỗi", "Chuyển tiền thất bại!")