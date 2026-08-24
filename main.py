import customtkinter as ctk
from datetime import datetime
import sqlite3
from tkinter import messagebox
from config import init_db, COLOR_BG, COLOR_BLUE
from ui_home import TrangChu
from ui_customers import QuanLyKhachHang
from ui_history import LichSuChiTiet
from ui_cashier import ThuNgan
from ui_products import DanhSachSanPham
from ui_gifts import QuanLyQuaTang  

ctk.set_appearance_mode("Light")
ENABLE_TEST_MODE = True  

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Quản Lý Tích Điểm Khách Hàng")
        self.geometry("1280x800") 
        self.configure(fg_color=COLOR_BG)
        
        init_db()
        self.init_gift_db() 
        self.upgrade_db_schema()

        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="white")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(pady=(30, 40))
        ctk.CTkLabel(logo_frame, text="🏥", font=("Arial", 28)).pack(side="left", padx=(0, 10))
        ctk.CTkLabel(logo_frame, text="ShopeePharma", font=("Arial", 20, "bold"), text_color="#1a4fb0").pack(side="left")

        self.btn_home = self.create_nav_button("🏠  Tổng Quát", "TrangChu")
        self.btn_mgr = self.create_nav_button("👥  Quản Lý", "QuanLyKhachHang")
        self.btn_hist = self.create_nav_button("🕒  Lịch Sử", "LichSuChiTiet")
        self.btn_cash = self.create_nav_button("🛒  Thu Ngân", "ThuNgan")
        self.btn_prod = self.create_nav_button("💊  Sản Phẩm", "DanhSachSanPham")
        self.btn_gift = self.create_nav_button("🎁  Quà Tặng", "QuanLyQuaTang") 

        if ENABLE_TEST_MODE:
            ctk.CTkFrame(self.sidebar, fg_color="transparent").pack(expand=True, fill="both")
            self.btn_del_test = ctk.CTkButton(self.sidebar, text="Xóa DL Test", height=35, font=("Arial", 13, "bold"), fg_color="#dc3545", hover_color="#c82333", command=self.remove_test_data)
            self.btn_del_test.pack(fill="x", padx=20, pady=(0, 20), side="bottom")
            self.btn_add_test = ctk.CTkButton(self.sidebar, text="Nạp DL Test", height=35, font=("Arial", 13, "bold"), fg_color="#28a745", hover_color="#218838", command=self.inject_test_data)
            self.btn_add_test.pack(fill="x", padx=20, pady=(0, 10), side="bottom")

        self.main_area = ctk.CTkFrame(self, corner_radius=0, fg_color=COLOR_BG)
        self.main_area.pack(side="right", fill="both", expand=True)

        self.topbar = ctk.CTkFrame(self.main_area, height=60, corner_radius=0, fg_color="transparent")
        self.topbar.pack(fill="x", pady=10, padx=30)
        
        self.lbl_clock = ctk.CTkLabel(self.topbar, text="", font=("Arial", 14, "bold"), text_color="#333", fg_color="white", corner_radius=20, padx=20, pady=10)
        self.lbl_clock.pack(side="right")
        self.update_clock() 

        self.container = ctk.CTkFrame(self.main_area, fg_color="transparent")
        self.container.pack(fill="both", expand=True)
        
        self.frames = {}
        for F in (TrangChu, QuanLyKhachHang, LichSuChiTiet, ThuNgan, DanhSachSanPham, QuanLyQuaTang):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")
            
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        self.show_frame("TrangChu")

    def upgrade_db_schema(self):
        conn = sqlite3.connect("khachhang_v2.db")
        cur = conn.cursor()
        try: cur.execute("ALTER TABLE KhachHang ADD COLUMN chi_tieu_tich_luy INTEGER DEFAULT 0")
        except: pass
        try: cur.execute("ALTER TABLE Thuoc ADD COLUMN cong_ty TEXT DEFAULT ''")
        except: pass
        try: cur.execute("ALTER TABLE Thuoc ADD COLUMN phan_loai TEXT DEFAULT 'Không kê đơn'")
        except: pass
        try: cur.execute("ALTER TABLE Thuoc ADD COLUMN thanh_phan TEXT DEFAULT ''")
        except: pass
        try: cur.execute("ALTER TABLE Thuoc ADD COLUMN so_luong INTEGER DEFAULT 100")
        except: pass
        try: cur.execute("ALTER TABLE KhachHang ADD COLUMN thang_cap_nhat TEXT")
        except: pass
        conn.commit()
        conn.close()

    def init_gift_db(self):
        conn = sqlite3.connect("khachhang_v2.db")
        conn.cursor().execute("""CREATE TABLE IF NOT EXISTS QuaTang (id INTEGER PRIMARY KEY AUTOINCREMENT, ten_qua TEXT, diem_doi INTEGER, so_luong INTEGER)""")
        conn.commit()
        conn.close()

    def create_nav_button(self, text, page_name):
        btn = ctk.CTkButton(self.sidebar, text=text, font=("Arial", 15, "bold"), height=45, fg_color="transparent", text_color="#7a828a", anchor="w", hover_color="#f0f4f9", command=lambda: self.show_frame(page_name))
        btn.pack(fill="x", padx=20, pady=5)
        return btn

    def show_frame(self, page_name, *args):
        for btn in [self.btn_home, self.btn_mgr, self.btn_hist, self.btn_cash, self.btn_prod, self.btn_gift]:
            btn.configure(fg_color="transparent", text_color="#7a828a")
        btn_map = {"TrangChu": self.btn_home, "QuanLyKhachHang": self.btn_mgr, "LichSuChiTiet": self.btn_hist, "ThuNgan": self.btn_cash, "DanhSachSanPham": self.btn_prod, "QuanLyQuaTang": self.btn_gift}
        if page_name in btn_map: btn_map[page_name].configure(fg_color="#6f42c1", text_color="white")
        frame = self.frames[page_name]
        frame.tkraise()
        if hasattr(frame, 'load_data'): frame.load_data(*args)

    def update_clock(self):
        now = datetime.now()
        time_str = now.strftime("%A, %d/%m/%Y   |   %H:%M:%S")
        days_vn = {"Monday":"Thứ 2", "Tuesday":"Thứ 3", "Wednesday":"Thứ 4", "Thursday":"Thứ 5", "Friday":"Thứ 6", "Saturday":"Thứ 7", "Sunday":"Chủ nhật"}
        for en, vn in days_vn.items(): time_str = time_str.replace(en, vn)
        self.lbl_clock.configure(text=time_str)
        self.after(1000, self.update_clock) 

    def inject_test_data(self):
        conn = sqlite3.connect("khachhang_v2.db")
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM KhachHang WHERE ma_kh LIKE 'TEST%'")
        if cursor.fetchone()[0] > 0:
            messagebox.showinfo("Thông báo", "Dữ liệu test đã được nạp rồi!")
            conn.close()
            return
        now = datetime.now()
        thang_ht = now.strftime("%m/%Y")
        test_customers = [
            ("TEST001", "Khách Test 1", "0900000001", 0, thang_ht, 0),
            ("TEST002", "Khách Test 2", "0900000002", 65, thang_ht, 4500000),
            ("TEST003", "Khách Test 3", "0900000003", 320, thang_ht, 12000000)
        ]
        for kh in test_customers: cursor.execute("INSERT INTO KhachHang (ma_kh, ho_ten, sdt, diem, thang_cap_nhat, chi_tieu_tich_luy) VALUES (?, ?, ?, ?, ?, ?)", kh)
        gifts = [("Khẩu trang Test", 50, 100), ("Nước yến Test", 150, 20)]
        cursor.executemany("INSERT INTO QuaTang (ten_qua, diem_doi, so_luong) VALUES (?, ?, ?)", gifts)
        conn.commit()
        conn.close()
        messagebox.showinfo("Thành công", "Đã nạp Khách và Quà Test thành công!")
        for frame in self.frames.values():
            if hasattr(frame, 'load_data'): frame.load_data()

    def remove_test_data(self):
        conn = sqlite3.connect("khachhang_v2.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM KhachHang WHERE ma_kh LIKE 'TEST%'")
        cursor.execute("DELETE FROM QuaTang WHERE ten_qua LIKE '%Test%'")
        cursor.execute("DELETE FROM LichSu WHERE ma_kh LIKE 'TEST%'")
        cursor.execute("DELETE FROM DonHang WHERE ma_kh LIKE 'TEST%'")
        conn.commit()
        conn.close()
        messagebox.showinfo("Thành công", "Đã dọn dẹp sạch sẽ toàn bộ dữ liệu Test!")
        for frame in self.frames.values():
            if hasattr(frame, 'load_data'): frame.load_data()

if __name__ == "__main__":
    app = App()
    app.mainloop()