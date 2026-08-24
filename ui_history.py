import customtkinter as ctk
from tkinter import ttk
import sqlite3
from config import COLOR_TEXT

class LichSuChiTiet(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.current_ma_kh = None
        
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(20, 10))
        ctk.CTkButton(header, text="← Quay lại", width=90, height=35, font=("Arial", 13), fg_color="gray70", text_color="black", hover_color="gray80", command=self.go_back).pack(side="left", padx=(0, 20))
        self.lbl_title = ctk.CTkLabel(header, text="LỊCH SỬ GIAO DỊCH", font=("Arial", 20, "bold"), text_color=COLOR_TEXT)
        self.lbl_title.pack(side="left")
        
        self.table_wrapper = ctk.CTkFrame(self, fg_color="white", corner_radius=15)
        self.table_wrapper.pack(fill="both", expand=True, padx=30, pady=(10, 20))
        
        style = ttk.Style()
        style.configure("Treeview", background="white", foreground="black", fieldbackground="white", rowheight=40, font=("Arial", 13), borderwidth=0)
        style.configure("Treeview.Heading", background="#f0f7ff", foreground="#0056b3", font=("Arial", 13, "bold"), borderwidth=0, relief="flat")
        
        # Thêm các Cột Tên KH và SĐT
        self.tree = ttk.Treeview(self.table_wrapper, columns=("ThoiGian", "TenKH", "SDT", "Loai", "NoiDung", "ThayDoi", "DiemSau", "Nguoi"), show="headings")
        self.tree.heading("ThoiGian", text="Thời gian")
        self.tree.heading("TenKH", text="Khách hàng")
        self.tree.heading("SDT", text="SĐT")
        self.tree.heading("Loai", text="Loại giao dịch")
        self.tree.heading("NoiDung", text="Nội dung")
        self.tree.heading("ThayDoi", text="Thay đổi điểm")
        self.tree.heading("DiemSau", text="Điểm sau giao dịch")
        self.tree.heading("Nguoi", text="Người thực hiện")
        
        self.tree.column("ThoiGian", width=130, anchor="center")
        self.tree.column("TenKH", width=140, anchor="w")
        self.tree.column("SDT", width=100, anchor="center")
        self.tree.column("Loai", width=120, anchor="center")
        self.tree.column("NoiDung", width=180)
        self.tree.column("ThayDoi", width=100, anchor="center")
        self.tree.column("DiemSau", width=120, anchor="center")
        self.tree.column("Nguoi", width=100, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=15, pady=15)

    def go_back(self):
        if self.current_ma_kh: self.controller.show_frame("QuanLyKhachHang")
        else: self.controller.show_frame("TrangChu")

    def load_data(self, ma_kh=None, ten=None):
        self.current_ma_kh = ma_kh
        for row in self.tree.get_children(): self.tree.delete(row)
        conn = sqlite3.connect("khachhang_v2.db")
        cursor = conn.cursor()
        
        # JOIN bảng Khách hàng để lấy tên và SĐT
        query = """SELECT l.thoi_gian, COALESCE(k.ho_ten, 'KH Đã xóa'), COALESCE(k.sdt, 'N/A'), l.loai, l.noi_dung, l.thay_doi_diem, l.diem_sau, l.nguoi_thuc_hien 
                   FROM LichSu l LEFT JOIN KhachHang k ON l.ma_kh = k.ma_kh """
                   
        if ma_kh:
            self.lbl_title.configure(text=f"LỊCH SỬ CỦA KHÁCH HÀNG: {ma_kh} - {ten}")
            cursor.execute(query + "WHERE l.ma_kh=? ORDER BY l.id DESC", (ma_kh,))
        else:
            self.lbl_title.configure(text="LỊCH SỬ GIAO DỊCH TOÀN HỆ THỐNG")
            cursor.execute(query + "ORDER BY l.id DESC")
            
        rows = cursor.fetchall()
        conn.close()
        for row in rows:
            dau = "+" if row[5] > 0 else ""
            td_str = f"{dau}{row[5]}" if row[5] != 0 else "0"
            self.tree.insert("", "end", values=(row[0], row[1], row[2], row[3], row[4], td_str, row[6], row[7]))