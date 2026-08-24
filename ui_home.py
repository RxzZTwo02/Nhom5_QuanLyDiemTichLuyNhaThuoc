import customtkinter as ctk
from tkinter import ttk
import sqlite3
from datetime import datetime

class TrangChu(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        self.grid_columnconfigure(0, weight=7, uniform="col") 
        self.grid_columnconfigure(1, weight=3, uniform="col")      
        self.grid_rowconfigure(0, weight=1) 

        # --- TRÁI: TỔNG ĐIỂM + KHÁCH HÀNG MỚI ---
        left_frame = ctk.CTkFrame(self, fg_color="transparent")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(30, 10), pady=10)
        
        self.card_top10 = ctk.CTkFrame(left_frame, fg_color="white", corner_radius=15)
        self.card_top10.pack(fill="both", expand=True, pady=(0, 15))
        top10_header = ctk.CTkFrame(self.card_top10, fg_color="transparent")
        top10_header.pack(fill="x", padx=20, pady=15)
        ctk.CTkLabel(top10_header, text="Tổng điểm tích luỹ", font=("Arial", 16, "bold"), text_color="#333").pack(side="left")
        self.scroll_top10 = ctk.CTkScrollableFrame(self.card_top10, fg_color="transparent")
        self.scroll_top10.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.card_recent = ctk.CTkFrame(left_frame, fg_color="white", corner_radius=15)
        self.card_recent.pack(fill="both", expand=True)
        recent_header = ctk.CTkFrame(self.card_recent, fg_color="transparent")
        recent_header.pack(fill="x", padx=20, pady=15)
        ctk.CTkLabel(recent_header, text="Khách hàng đăng ký gần đây", font=("Arial", 16, "bold"), text_color="#333").pack(side="left")
        self.cb_filter = ctk.CTkComboBox(recent_header, values=["Hôm nay", "Tháng này", "Năm nay"], width=100, height=25, fg_color="#f0f4f9", text_color="#333", border_width=0, command=self.load_recent_customers)
        self.cb_filter.set("Tháng này")
        self.cb_filter.pack(side="left", padx=10)
        
        # ĐÃ SỬA: Dùng Treeview cho thẳng cột
        style = ttk.Style()
        style.configure("Home.Treeview.Heading", font=("Arial", 12, "bold"), foreground="#a1a1a1", background="white")
        style.configure("Home.Treeview", font=("Arial", 13), rowheight=35, borderwidth=0)
        self.tree_recent = ttk.Treeview(self.card_recent, columns=("MaKH", "HoTen", "DangKy", "SDT"), show="headings", style="Home.Treeview")
        self.tree_recent.heading("MaKH", text="Mã KH")
        self.tree_recent.heading("HoTen", text="Họ tên")
        self.tree_recent.heading("DangKy", text="Ngày đăng ký")
        self.tree_recent.heading("SDT", text="SĐT")
        self.tree_recent.column("MaKH", width=80, anchor="center")
        self.tree_recent.column("HoTen", width=180)
        self.tree_recent.column("DangKy", width=120, anchor="center")
        self.tree_recent.column("SDT", width=120, anchor="center")
        self.tree_recent.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # --- PHẢI: LỊCH SỬ ---
        self.card_noti = ctk.CTkFrame(self, fg_color="white", corner_radius=15)
        self.card_noti.grid(row=0, column=1, padx=(10, 30), pady=10, sticky="nsew")
        noti_header = ctk.CTkFrame(self.card_noti, fg_color="transparent")
        noti_header.pack(fill="x", padx=20, pady=15)
        ctk.CTkLabel(noti_header, text="Lịch Sử", font=("Arial", 16, "bold"), text_color="#333").pack(side="left")
        ctk.CTkButton(noti_header, text="View", width=50, height=25, fg_color="#f0f4f9", text_color="#6f42c1", hover_color="#e2e6ea", command=lambda: controller.show_frame("LichSuChiTiet")).pack(side="right")
        self.scroll_noti = ctk.CTkScrollableFrame(self.card_noti, fg_color="transparent")
        self.scroll_noti.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def load_data(self):
        self.load_top10()
        self.load_notifications()
        self.load_recent_customers(self.cb_filter.get())

    def load_top10(self):
        for w in self.scroll_top10.winfo_children(): w.destroy()
        conn = sqlite3.connect("khachhang_v2.db")
        cursor = conn.cursor()
        cursor.execute("SELECT ho_ten, sdt, diem FROM KhachHang ORDER BY diem DESC LIMIT 10")
        rows = cursor.fetchall()
        conn.close()

        icons = ["🏆", "🥈", "🥉", "🏅", "🏅", "🏅", "🏅", "🏅", "🏅", "🏅"]
        for i, row in enumerate(rows):
            f = ctk.CTkFrame(self.scroll_top10, fg_color="transparent")
            f.pack(fill="x", pady=8, padx=10)
            ctk.CTkLabel(f, text=icons[i], font=("Arial", 18)).pack(side="left", padx=(0, 10))
            info_f = ctk.CTkFrame(f, fg_color="transparent")
            info_f.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(info_f, text=row[0], font=("Arial", 13, "bold"), text_color="#333", anchor="w").pack(fill="x")
            ctk.CTkLabel(info_f, text=f"{row[2]:,.0f} điểm", font=("Arial", 11), text_color="#a1a1a1", anchor="w").pack(fill="x")
            ctk.CTkLabel(f, text=row[1][-4:], font=("Arial", 12, "bold"), text_color="#6f42c1").pack(side="right") 

    def load_notifications(self):
        for w in self.scroll_noti.winfo_children(): w.destroy()
        conn = sqlite3.connect("khachhang_v2.db")
        cursor = conn.cursor()
        cursor.execute("SELECT l.thoi_gian, l.loai, l.noi_dung, COALESCE(k.ho_ten, l.ma_kh) FROM LichSu l LEFT JOIN KhachHang k ON l.ma_kh = k.ma_kh ORDER BY l.id DESC LIMIT 15")
        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            f = ctk.CTkFrame(self.scroll_noti, fg_color="#f8f9fa", corner_radius=10, border_width=1, border_color="#dce1e6")
            f.pack(fill="x", pady=5, padx=5)
            header_f = ctk.CTkFrame(f, fg_color="transparent")
            header_f.pack(fill="x", padx=15, pady=(10, 2))
            ctk.CTkLabel(header_f, text=row[3], font=("Arial", 13, "bold"), text_color="#333").pack(side="left")
            ctk.CTkLabel(header_f, text=row[0][-5:], font=("Arial", 11), text_color="#a1a1a1").pack(side="right") 
            ctk.CTkLabel(f, text=f"[{row[1]}] {row[2]}", font=("Arial", 12), text_color="#666", wraplength=200, justify="left", anchor="w").pack(fill="x", padx=15, pady=(0, 10))

    def load_recent_customers(self, filter_val):
        for row in self.tree_recent.get_children(): self.tree_recent.delete(row)
        now = datetime.now()
        if filter_val == "Hôm nay": like_str = now.strftime("%d/%m/%Y") + "%"
        elif filter_val == "Tháng này": like_str = "%/" + now.strftime("%m/%Y") + "%"
        else: like_str = "%/" + now.strftime("%Y") + "%"

        conn = sqlite3.connect("khachhang_v2.db")
        cursor = conn.cursor()
        cursor.execute("SELECT k.ma_kh, k.ho_ten, k.sdt, l.thoi_gian FROM KhachHang k JOIN LichSu l ON k.ma_kh = l.ma_kh WHERE l.loai='Tạo khách hàng' AND l.thoi_gian LIKE ? ORDER BY l.id DESC", (like_str,))
        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            sdt_masked = f"{row[2][:4]}***{row[2][-3:]}" if len(row[2])>=10 else row[2]
            self.tree_recent.insert("", "end", values=(row[0], row[1], row[3][:10], sdt_masked))