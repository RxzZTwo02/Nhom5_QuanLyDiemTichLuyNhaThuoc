import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
from config import COLOR_BLUE, COLOR_TEXT

class QuanLyQuaTang(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(20, 0))
        ctk.CTkLabel(header, text="🎁 QUẢN LÝ QUÀ TẶNG", font=("Arial", 20, "bold"), text_color=COLOR_TEXT).pack(side="left")

        self.tabview = ctk.CTkTabview(self, fg_color="white", segmented_button_selected_color=COLOR_BLUE)
        self.tabview.pack(fill="both", expand=True, padx=30, pady=(10, 20))
        
        self.tab_kho = self.tabview.add("Quản lý Kho Quà")
        self.tab_doi = self.tabview.add("Đổi điểm Khách Hàng")

        self.setup_tab_kho()
        self.setup_tab_doi_qua()
        
        self.bind("<Button-1>", lambda e: self.hide_popups())
        self.tab_doi.bind("<Button-1>", lambda e: self.hide_popups())

    def setup_tab_kho(self):
        self.tab_kho.grid_columnconfigure(0, weight=6)
        self.tab_kho.grid_columnconfigure(1, weight=4)
        self.tab_kho.grid_rowconfigure(0, weight=1)

        self.table_wrapper = ctk.CTkFrame(self.tab_kho, fg_color="transparent")
        self.table_wrapper.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        style = ttk.Style()
        style.configure("Treeview.Heading", background="#f0f7ff", foreground="#0056b3", font=("Arial", 13, "bold"))
        style.configure("Treeview", rowheight=35, font=("Arial", 13))

        self.tree = ttk.Treeview(self.table_wrapper, columns=("ID", "Ten", "Diem", "SL"), show="headings", displaycolumns=("Ten", "Diem", "SL"))
        self.tree.heading("Ten", text="Tên Quà Tặng")
        self.tree.heading("Diem", text="Điểm Đổi")
        self.tree.heading("SL", text="Số Lượng Kho")
        self.tree.column("Ten", width=250)
        self.tree.column("Diem", width=120, anchor="center")
        self.tree.column("SL", width=120, anchor="center")
        self.tree.pack(fill="both", expand=True, pady=10)
        self.tree.bind("<<TreeviewSelect>>", self.on_select_kho)

        self.form_frame = ctk.CTkFrame(self.tab_kho, fg_color="#f8f9fa", corner_radius=10, border_width=1, border_color="#dce1e6")
        self.form_frame.grid(row=0, column=1, sticky="nsew", pady=10)

        ctk.CTkLabel(self.form_frame, text="THÔNG TIN THIẾT LẬP", font=("Arial", 15, "bold"), text_color=COLOR_BLUE).pack(pady=(20, 15))

        self.ent_ten = self.create_input_field("Tên món quà *", "Ví dụ: Bộ ly thủy tinh")
        self.ent_diem = self.create_input_field("Số điểm cần để đổi *", "Ví dụ: 150")
        self.ent_sl = self.create_input_field("Số lượng nhập kho *", "Ví dụ: 50")

        self.btn_add = ctk.CTkButton(self.form_frame, text="Thêm Mới", height=40, font=("Arial", 13, "bold"), fg_color="#28a745", hover_color="#218838", command=self.add_gift)
        self.btn_add.pack(fill="x", padx=30, pady=(15, 10))
        self.btn_edit = ctk.CTkButton(self.form_frame, text="Cập Nhật", height=40, font=("Arial", 13, "bold"), fg_color=COLOR_BLUE, state="disabled", command=self.edit_gift)
        self.btn_edit.pack(fill="x", padx=30, pady=(0, 10))
        self.btn_del = ctk.CTkButton(self.form_frame, text="Xóa", height=40, font=("Arial", 13, "bold"), fg_color="#dc3545", hover_color="#c82333", state="disabled", command=self.delete_gift)
        self.btn_del.pack(fill="x", padx=30, pady=(0, 10))
        ctk.CTkButton(self.form_frame, text="Làm mới", height=40, font=("Arial", 13, "bold"), fg_color="#6c757d", hover_color="#5a6268", command=self.clear_form).pack(fill="x", padx=30, pady=(0, 10))

        self.selected_id = None

    def create_input_field(self, label_text, placeholder):
        ctk.CTkLabel(self.form_frame, text=label_text, font=("Arial", 13)).pack(anchor="w", padx=30, pady=(10, 2))
        ent = ctk.CTkEntry(self.form_frame, height=35, font=("Arial", 13), placeholder_text=placeholder)
        ent.pack(fill="x", padx=30)
        return ent

    def setup_tab_doi_qua(self):
        search_frame = ctk.CTkFrame(self.tab_doi, fg_color="transparent")
        search_frame.pack(pady=20)
        ctk.CTkLabel(search_frame, text="Tìm khách hàng:", font=("Arial", 14, "bold")).pack(side="left", padx=10)
        self.search_kh_var = ctk.StringVar()
        self.search_kh_var.trace_add("write", self.handle_search_kh)
        self.ent_search_kh = ctk.CTkEntry(search_frame, textvariable=self.search_kh_var, placeholder_text="Nhập SĐT hoặc Tên...", width=350, height=40, font=("Arial", 13))
        self.ent_search_kh.pack(side="left")
        self.suggestion_box_kh = ctk.CTkFrame(self, width=350, fg_color="white", corner_radius=8, border_width=1, border_color="#0056b3")
        
        self.info_frame = ctk.CTkFrame(self.tab_doi, fg_color="#f8f9fa", width=500, height=250, corner_radius=15)
        self.info_frame.pack(pady=10)
        self.info_frame.pack_propagate(False)
        
        self.lbl_ten_kh = ctk.CTkLabel(self.info_frame, text="Họ tên: ---", font=("Arial", 15))
        self.lbl_ten_kh.pack(anchor="w", padx=30, pady=(20, 10))
        self.lbl_sdt_kh = ctk.CTkLabel(self.info_frame, text="SĐT: ---", font=("Arial", 15))
        self.lbl_sdt_kh.pack(anchor="w", padx=30, pady=(0, 10))
        self.lbl_diem_kh = ctk.CTkLabel(self.info_frame, text="Điểm hiện có: 0", font=("Arial", 16, "bold"), text_color=COLOR_BLUE)
        self.lbl_diem_kh.pack(anchor="w", padx=30, pady=(0, 15))
        
        qua_frame = ctk.CTkFrame(self.info_frame, fg_color="transparent")
        qua_frame.pack(fill="x", padx=30, pady=(0, 15))
        
        ctk.CTkLabel(qua_frame, text="Quà:", font=("Arial", 13)).pack(side="left")
        self.cb_qua_rieng = ctk.CTkComboBox(qua_frame, width=280, font=("Arial", 14), state="disabled", command=self.check_points_tab2)
        self.cb_qua_rieng.pack(side="left", padx=(5, 15))
        
        ctk.CTkLabel(qua_frame, text="SL:", font=("Arial", 13)).pack(side="left")
        self.ent_sl_doi = ctk.CTkEntry(qua_frame, width=60, font=("Arial", 14), justify="center")
        self.ent_sl_doi.insert(0, "1")
        self.ent_sl_doi.pack(side="left", padx=(5, 0))
        self.ent_sl_doi.bind("<KeyRelease>", self.check_points_tab2)
        
        self.btn_xac_nhan_doi = ctk.CTkButton(self.info_frame, text="XÁC NHẬN ĐỔI", height=45, font=("Arial", 14, "bold"), fg_color="#fd7e14", hover_color="#e86e04", state="disabled", command=self.process_redeem)
        self.btn_xac_nhan_doi.pack(fill="x", padx=30)
        
        self.current_kh_id = None
        self.diem_ht = 0
        self.gifts_dict = {}

    def handle_search_kh(self, *args):
        val = self.search_kh_var.get().strip()
        if not val: return self.suggestion_box_kh.place_forget()
        conn = sqlite3.connect("khachhang_v2.db")
        rows = conn.cursor().execute("SELECT ma_kh, ho_ten, sdt, diem, thang_cap_nhat FROM KhachHang WHERE ho_ten LIKE ? OR sdt LIKE ? LIMIT 5", (f"%{val}%", f"%{val}%")).fetchall()
        conn.close()
        self.update_idletasks()
        x_pos = self.ent_search_kh.winfo_rootx() - self.winfo_rootx()
        y_pos = self.ent_search_kh.winfo_rooty() - self.winfo_rooty() + self.ent_search_kh.winfo_height() + 2
        self.suggestion_box_kh.place(x=x_pos, y=y_pos)
        self.suggestion_box_kh.lift()
        for w in self.suggestion_box_kh.winfo_children(): w.destroy()
        if rows:
            for row in rows: ctk.CTkButton(self.suggestion_box_kh, text=f"{row[1]} - {row[2]}", font=("Arial", 13), fg_color="transparent", text_color="black", hover_color="#f0f7ff", anchor="w", command=lambda r=row: self.select_kh_suggestion(r)).pack(fill="x", padx=5, pady=2)
        else: ctk.CTkLabel(self.suggestion_box_kh, text="Không tìm thấy khách hàng", font=("Arial", 12), text_color="#dc3545").pack(pady=10)

    def select_kh_suggestion(self, row):
        self.search_kh_var.set("")
        self.hide_popups()
        self.current_kh_id = row[0]
        self.lbl_ten_kh.configure(text=f"Họ tên: {row[1]}")
        self.lbl_sdt_kh.configure(text=f"SĐT: {row[2]}")
        self.diem_ht = row[3]
        if row[4] != datetime.now().strftime("%m/%Y"): self.diem_ht = 0
        self.lbl_diem_kh.configure(text=f"Điểm hiện có: {self.diem_ht:,.0f} điểm", text_color=COLOR_BLUE)
        
        if self.gifts_dict:
            self.cb_qua_rieng.configure(state="normal")
            self.check_points_tab2()
        else: messagebox.showwarning("Kho rỗng", "Hiện tại kho quà tặng đã hết!")

    def hide_popups(self):
        if self.suggestion_box_kh.winfo_ismapped(): self.suggestion_box_kh.place_forget()

    def check_points_tab2(self, *args):
        choice = self.cb_qua_rieng.get()
        if not self.current_kh_id or choice not in self.gifts_dict: return
        q = self.gifts_dict[choice]
        
        val = self.ent_sl_doi.get()
        if not val.isdigit() and val != "":
            val = ''.join(filter(str.isdigit, val))
            self.ent_sl_doi.delete(0, 'end')
            self.ent_sl_doi.insert(0, val)
        
        try: sl_doi = int(val)
        except: sl_doi = 0

        if sl_doi <= 0:
            self.lbl_diem_kh.configure(text=f"Điểm hiện có: {self.diem_ht:,.0f} (SL không hợp lệ!)", text_color="#dc3545")
            self.btn_xac_nhan_doi.configure(state="disabled")
            return
            
        if sl_doi > q["so_luong_kho"]:
            self.lbl_diem_kh.configure(text=f"Điểm hiện có: {self.diem_ht:,.0f} (Kho chỉ còn {q['so_luong_kho']})", text_color="#dc3545")
            self.btn_xac_nhan_doi.configure(state="disabled")
            return
            
        total_diem = q["diem"] * sl_doi
        if self.diem_ht < total_diem:
            self.lbl_diem_kh.configure(text=f"Điểm hiện có: {self.diem_ht:,.0f} (Thiếu điểm!)", text_color="#dc3545")
            self.btn_xac_nhan_doi.configure(state="disabled")
        else:
            self.lbl_diem_kh.configure(text=f"Điểm hiện có: {self.diem_ht:,.0f} điểm", text_color=COLOR_BLUE)
            self.btn_xac_nhan_doi.configure(state="normal")

    def process_redeem(self):
        chuoi_qua = self.cb_qua_rieng.get()
        q = self.gifts_dict[chuoi_qua]
        try: sl_doi = int(self.ent_sl_doi.get())
        except: return
        total_diem = q["diem"] * sl_doi
        
        if messagebox.askyesno("Đổi Quà", f"Trừ {total_diem:,.0f} điểm để đổi {sl_doi} x {q['ten']}?"):
            now = datetime.now()
            conn = sqlite3.connect("khachhang_v2.db")
            conn.cursor().execute("UPDATE KhachHang SET diem = diem - ?, thang_cap_nhat=? WHERE ma_kh=?", (total_diem, now.strftime("%m/%Y"), self.current_kh_id))
            conn.cursor().execute("INSERT INTO LichSu (ma_kh, thoi_gian, loai, noi_dung, thay_doi_diem, diem_sau, nguoi_thuc_hien) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (self.current_kh_id, now.strftime("%d/%m/%Y %H:%M"), "Đổi quà", f"Đổi: {sl_doi} x {q['ten']}", -total_diem, self.diem_ht - total_diem, "NV01"))
            conn.cursor().execute("UPDATE QuaTang SET so_luong = so_luong - ? WHERE id=?", (sl_doi, q["id"]))
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Thành công", f"Đã đổi thành công {sl_doi} x {q['ten']}!")
            self.current_kh_id = None
            self.lbl_ten_kh.configure(text="Họ tên: ---")
            self.lbl_sdt_kh.configure(text="SĐT: ---")
            self.lbl_diem_kh.configure(text="Điểm hiện có: 0", text_color=COLOR_BLUE)
            self.cb_qua_rieng.configure(state="disabled")
            self.ent_sl_doi.delete(0, 'end')
            self.ent_sl_doi.insert(0, "1")
            self.btn_xac_nhan_doi.configure(state="disabled")
            self.load_data()
            if hasattr(self.controller.frames["ThuNgan"], 'load_data'): self.controller.frames["ThuNgan"].load_data()

    def load_data(self):
        self.clear_form()
        for row in self.tree.get_children(): self.tree.delete(row)
        conn = sqlite3.connect("khachhang_v2.db")
        
        # ĐÃ SỬA: Xóa bỏ mọi liên quan đến 'loai', 'dieu_kien', 'phan_tram' của Voucher cũ
        rows = conn.cursor().execute("SELECT id, ten_qua, diem_doi, so_luong FROM QuaTang ORDER BY id DESC").fetchall()
        self.gifts_dict = {}
        ds_qua = []
        for row in rows:
            self.tree.insert("", "end", values=(row[0], row[1], f"{row[2]:,.0f}", row[3]))
            if row[3] > 0: 
                chuoi = f"{row[1]} ({row[2]} điểm) - Còn {row[3]}"
                ds_qua.append(chuoi)
                self.gifts_dict[chuoi] = {"id": row[0], "ten": row[1], "diem": row[2], "so_luong_kho": row[3]}
                    
        if ds_qua:
            self.cb_qua_rieng.configure(values=ds_qua)
            self.cb_qua_rieng.set(ds_qua[0])
            if self.current_kh_id: self.check_points_tab2()
        else:
            self.cb_qua_rieng.configure(values=["-- Hết quà --"])
            self.cb_qua_rieng.set("-- Hết quà --")
        conn.close()

    def clear_form(self):
        self.ent_ten.delete(0, 'end')
        self.ent_diem.delete(0, 'end')
        self.ent_sl.delete(0, 'end')
        self.selected_id = None
        self.btn_add.configure(state="normal")
        self.btn_edit.configure(state="disabled")
        if hasattr(self, 'btn_del'): self.btn_del.configure(state="disabled")

    def on_select_kho(self, event):
        sel = self.tree.focus()
        if not sel: return
        item = self.tree.item(sel, 'values')
        self.clear_form()  
        self.selected_id = item[0]  
        self.ent_ten.insert(0, item[1])
        self.ent_diem.insert(0, item[2].replace(",", ""))
        self.ent_sl.insert(0, item[3])
            
        self.btn_add.configure(state="disabled")
        self.btn_edit.configure(state="normal")
        if hasattr(self, 'btn_del'): self.btn_del.configure(state="normal")

    # --- ĐÃ KIỂM TRA ĐẦU VÀO NGHIÊM NGẶT ---
    def validate_inputs(self):
        ten = self.ent_ten.get().strip()
        sl_str = self.ent_sl.get().strip()
        diem_str = self.ent_diem.get().strip()

        if not ten: return messagebox.showerror("Lỗi", "Vui lòng nhập tên món quà!")

        if not diem_str.isdigit():
            return messagebox.showerror("Lỗi", "Số điểm đổi phải là SỐ NGUYÊN (không chứa chữ, không thập phân, không số âm)!")
        diem = int(diem_str)

        if not sl_str.isdigit():
            return messagebox.showerror("Lỗi", "Số lượng phải là SỐ NGUYÊN (không chứa chữ, không thập phân, không số âm)!")
        sl = int(sl_str)

        return ten, diem, sl

    def add_gift(self):
        vals = self.validate_inputs()
        if not vals: return
        conn = sqlite3.connect("khachhang_v2.db")
        if conn.cursor().execute("SELECT COUNT(*) FROM QuaTang WHERE LOWER(ten_qua) = LOWER(?)", (vals[0],)).fetchone()[0] > 0:
            return messagebox.showerror("Lỗi", "Tên món quà này đã tồn tại! Vui lòng không đặt trùng.")
        # ĐÃ SỬA: Bỏ cột loai, phan_tram, dieu_kien
        conn.cursor().execute("INSERT INTO QuaTang (ten_qua, diem_doi, so_luong) VALUES (?, ?, ?)", vals)
        conn.commit()
        conn.close()
        self.load_data()
        if hasattr(self.controller.frames["ThuNgan"], 'load_data'): self.controller.frames["ThuNgan"].load_data() 

    def edit_gift(self):
        if not self.selected_id: return
        vals = self.validate_inputs()
        if not vals: return
        conn = sqlite3.connect("khachhang_v2.db")
        if conn.cursor().execute("SELECT COUNT(*) FROM QuaTang WHERE LOWER(ten_qua) = LOWER(?) AND id != ?", (vals[0], self.selected_id)).fetchone()[0] > 0:
            return messagebox.showerror("Lỗi", "Tên này đã bị trùng với một món khác!")
        conn.cursor().execute("UPDATE QuaTang SET ten_qua=?, diem_doi=?, so_luong=? WHERE id=?", (*vals, self.selected_id))
        conn.commit()
        conn.close()
        self.load_data()
        if hasattr(self.controller.frames["ThuNgan"], 'load_data'): self.controller.frames["ThuNgan"].load_data() 
        
    def delete_gift(self):
        if not self.selected_id: return
        if messagebox.askyesno("Xác nhận", "Xóa vĩnh viễn món này?"):
            conn = sqlite3.connect("khachhang_v2.db")
            conn.cursor().execute("DELETE FROM QuaTang WHERE id=?", (self.selected_id,))
            conn.commit()
            conn.close()
            self.load_data()
            if hasattr(self.controller.frames["ThuNgan"], 'load_data'): self.controller.frames["ThuNgan"].load_data()