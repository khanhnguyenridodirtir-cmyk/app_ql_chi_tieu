import sqlite3
from datetime import datetime
import os
import sys
class DatabaseHelper:
    def __init__(self, db_name="finance_data.db"):
        # 1. Xác định thư mục chứa file thực thi (.exe hoặc .py)
        if getattr(sys, 'frozen', False):
            # Nếu là file .exe, ta muốn database nằm cùng thư mục với file .exe
            application_path = os.path.dirname(sys.executable)
        else:
            # Nếu là file .py, nằm cùng thư mục với file main.py
            application_path = os.path.dirname(os.path.abspath(sys.argv[0]))

        # 2. Tạo đường dẫn đầy đủ đến file DB
        self.db_path = os.path.join(application_path, db_name)

        # Kết nối tới file cơ sở dữ liệu (nếu chưa có, nó sẽ tự tạo mới)
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        self.create_tables()
        #self.init_default_accounts()

    def create_tables(self):
        """Tạo cấu trúc 2 bảng: Tài khoản và Giao dịch"""
        # Bảng 1: Tài khoản (ĐÃ ĐƯỢC NÂNG CẤP)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                name TEXT PRIMARY KEY,
                balance REAL NOT NULL,
                type TEXT DEFAULT 'cash',      -- Loại: 'cash' (tiền mặt), 'bank' (ngân hàng), 'wallet' (ví), 'credit' (thẻ tín dụng)
                status TEXT DEFAULT 'active',  -- Trạng thái: 'active' (đang dùng), 'hidden' (đã lưu trữ/ẩn)
                note TEXT                      -- Ghi chú thêm (VD: Số tài khoản, Chi nhánh...)
            )
        ''')
        
        # Bảng 2: Giao dịch (Giữ nguyên)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                account_name TEXT NOT NULL,
                type TEXT NOT NULL, -- 'income' (thu), 'expense' (chi), 'transfer' (chuyển khoản)
                note TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_name) REFERENCES accounts (name)
            )
        ''')
        self.conn.commit()
    def init_default_accounts(self):
        """Tạo sẵn vài tài khoản mặc định nếu database trống"""
        self.cursor.execute("SELECT COUNT(*) FROM accounts")
        if self.cursor.fetchone()[0] == 0:
            default_accounts = [("Tiền mặt", 5000000), ("Vietcombank", 15000000), ("Momo", 2000000)]
            self.cursor.executemany("INSERT INTO accounts (name, balance) VALUES (?, ?)", default_accounts)
            self.conn.commit()
    ##
    def get_all_accounts(self):
        """Lấy danh sách tài khoản và số dư để hiển thị lên màn hình Home"""
        self.cursor.execute("SELECT name, balance FROM accounts")
        rows = self.cursor.fetchall()
        # Chuyển đổi list dạng [('Tiền mặt', 5000), ...] thành Dictionary {'Tiền mặt': 5000, ...}
        return {row[0]: row[1] for row in rows}

    def add_transaction(self, title, amount, account_name, trans_type, note):
        """Lưu giao dịch và Cập nhật lại số dư tài khoản"""
        try:
            # 1. Lưu lịch sử vào bảng transactions
            self.cursor.execute('''
                INSERT INTO transactions (title, amount, account_name, type, note)
                VALUES (?, ?, ?, ?, ?)
            ''', (title, amount, account_name, trans_type, note))

            # 2. Cập nhật số dư trong bảng accounts
            if trans_type == 'expense':
                self.cursor.execute("UPDATE accounts SET balance = balance - ? WHERE name = ?", (amount, account_name))
            elif trans_type == 'income':
                self.cursor.execute("UPDATE accounts SET balance = balance + ? WHERE name = ?", (amount, account_name))

            self.conn.commit()
            return True
        except Exception as e:
            print(f"Lỗi khi lưu dữ liệu: {e}")
            self.conn.rollback() # Hoàn tác nếu có lỗi
            return False
    def get_all_notes(self):
        """Lấy danh sách các ghi chú không trùng lặp để cho vào bộ lọc"""
        # Lấy các ghi chú khác rỗng (không bị null và không phải chuỗi trống)
        self.cursor.execute("SELECT DISTINCT note FROM transactions WHERE note IS NOT NULL AND note != ''")
        rows = self.cursor.fetchall()
        return [row[0] for row in rows]

    def get_transactions_by_note(self, note_filter="Tất cả"):
        # TÔI ĐÃ SỬA CHỮ 'account' THÀNH 'account_name' Ở DÒNG DƯỚI ĐÂY:
        query = "SELECT rowid, date, title, amount, account_name, type, note FROM transactions"
        
        if note_filter != "Tất cả":
            query += " WHERE note = ?"
            self.cursor.execute(query + " ORDER BY date DESC", (note_filter,))
        else:
            self.cursor.execute(query + " ORDER BY date DESC")
            
        return self.cursor.fetchall()
    def close(self):
        self.conn.close()
    def delete_transaction(self, trans_id):
        try:
            # Dùng rowid thay cho id
            self.cursor.execute("DELETE FROM transactions WHERE rowid = ?", (trans_id,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Lỗi khi xóa: {e}")
            return False
    def delete_multiple_transactions(self, id_list):
        """Xóa nhiều giao dịch cùng lúc chỉ với 1 lần gọi Database"""
        if not id_list:
            return False
            
        try:
            # Tạo chuỗi dấu chấm hỏi tương ứng số lượng ID: "?, ?, ?"
            placeholders = ', '.join('?' for _ in id_list)
            
            # Câu lệnh SQL sẽ thành: DELETE FROM transactions WHERE rowid IN (?, ?, ?)
            query = f"DELETE FROM transactions WHERE rowid IN ({placeholders})"
            
            self.cursor.execute(query, id_list)
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Lỗi khi xóa hàng loạt: {e}")
            return False
    def transfer_money(self, from_account, to_account, amount, note="Chuyển tiền nội bộ"):
        """Thực hiện chuyển tiền giữa 2 tài khoản"""
        try:
            # 1. Trừ tiền ở tài khoản nguồn (Ghi nhận 1 khoản Chi)
            self.add_transaction(f"Chuyển sang {to_account}", amount, from_account, "expense", note)
            
            # 2. Cộng tiền vào tài khoản đích (Ghi nhận 1 khoản Thu)
            self.add_transaction(f"Nhận từ {from_account}", amount, to_account, "income", note)
            
            return True
        except Exception as e:
            print(f"Lỗi khi chuyển tiền: {e}")
            return False
    def add_new_account(self, name, balance, acc_type="cash", note=""):
        """Thêm một tài khoản hoàn toàn mới vào hệ thống"""
        try:
            self.cursor.execute(
                "INSERT INTO accounts (name, balance, type, status, note) VALUES (?, ?, ?, 'active', ?)",
                (name, balance, acc_type, note)
            )
            self.conn.commit()
            return True, "Thêm tài khoản thành công!"
        except sqlite3.IntegrityError:
            return False, "Tên tài khoản này đã tồn tại!"
        except Exception as e:
            return False, f"Lỗi không xác định: {e}"

    def get_all_active_accounts(self):
        """Chỉ lấy ra danh sách các tài khoản đang hoạt động (không bị ẩn)"""
        self.cursor.execute("SELECT name, balance, type, note FROM accounts WHERE status = 'active'")
        # Trả về list các tuple: [('Ví Momo', 500000, 'wallet', 'Số điện thoại cá nhân'), ...]
        return self.cursor.fetchall()
        
    def archive_account(self, name):
        """Chuyển trạng thái tài khoản thành 'hidden' (Ẩn) thay vì xóa hoàn toàn"""
        try:
            self.cursor.execute("UPDATE accounts SET status = 'hidden' WHERE name = ?", (name,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Lỗi khi ẩn tài khoản: {e}")
            return False
    def reset_database(self):
        """Xóa sạch mọi thứ và tạo lại database mới tinh"""
        import os
        db_path = "finance_data.db" # Tên file db của bạn
        
        try:
            self.conn.close() # Phải đóng kết nối trước mới xóa được file
            if os.path.exists(db_path):
                os.remove(db_path)
            
            # Khởi tạo lại kết nối và bảng
            self.conn = sqlite3.connect(db_path)
            self.cursor = self.conn.cursor()
            self.create_tables()
            return True
        except Exception as e:
            print(f"Lỗi khi reset: {e}")
            return False
    def resource_path(relative_path):
    #""" Lấy đường dẫn tuyệt đối, tương thích với cả lúc chạy code và lúc đã đóng gói .exe """
        try:
        # PyInstaller tạo ra một thư mục tạm và lưu trữ đường dẫn trong _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
        # Nếu không phải đóng gói, lấy đường dẫn thư mục hiện tại
            base_path = os.path.abspath(".")

        return os.path.join(base_path, relative_path)
# Test thử file database nếu chạy trực tiếp
if __name__ == "__main__":
    db = DatabaseHelper()
    print("Danh sách tài khoản ban đầu:", db.get_all_accounts())
    
    # Giả lập 1 chi tiêu: Uống trà sữa 50k bằng Momo
    print("Đang lưu giao dịch...")
    db.add_transaction("Uống Phúc Long", 50000, "Momo", "expense", "Ghi chú test")
    
    print("Danh sách tài khoản sau khi chi:", db.get_all_accounts())
    db.close()