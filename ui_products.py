import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3
from config import COLOR_BLUE, COLOR_TEXT

class DanhSachSanPham(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(20, 10))
        ctk.CTkLabel(header, text="DANH SÁCH SẢN PHẨM", font=("Arial", 20, "bold"), text_color=COLOR_TEXT).pack(side="left")
        ctk.CTkButton(header, text="← Quay lại", width=90, height=35, font=("Arial", 13), fg_color="gray70", text_color="black", hover_color="gray80",
                      command=lambda: controller.show_frame("TrangChu")).pack(side="right")

        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        self.content_frame.grid_columnconfigure(0, weight=7)
        self.content_frame.grid_columnconfigure(1, weight=3)
        self.content_frame.grid_rowconfigure(0, weight=1)

        self.table_wrapper = ctk.CTkFrame(self.content_frame, fg_color="white", corner_radius=15)
        self.table_wrapper.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        style = ttk.Style()
        style.configure("Treeview.Heading", background="#f0f7ff", foreground="#0056b3", font=("Arial", 13, "bold"))
        style.configure("Treeview", rowheight=35, font=("Arial", 13))

        self.tree = ttk.Treeview(self.table_wrapper, columns=("ID", "Ten", "Gia", "CongTy", "PhanLoai", "ThanhPhan", "SL"), show="headings", displaycolumns=("Ten", "Gia", "CongTy", "PhanLoai", "SL"))
        self.tree.heading("Ten", text="Tên Sản Phẩm")
        self.tree.heading("Gia", text="Giá Bán")
        self.tree.heading("CongTy", text="Công Ty SX")
        self.tree.heading("PhanLoai", text="Phân Loại")
        self.tree.heading("SL", text="Số Lượng")

        self.tree.column("Ten", width=200)
        self.tree.column("Gia", width=80, anchor="center")
        self.tree.column("CongTy", width=120, anchor="center")
        self.tree.column("PhanLoai", width=100, anchor="center")
        self.tree.column("SL", width=80, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=15, pady=15)
        
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.form_frame = ctk.CTkFrame(self.content_frame, fg_color="white", corner_radius=15)
        self.form_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ctk.CTkLabel(self.form_frame, text="THÔNG TIN SẢN PHẨM", font=("Arial", 15, "bold"), text_color=COLOR_BLUE).pack(pady=(15, 10))

        self.ent_ten = self.create_input_field("Tên sản phẩm *", "Ví dụ: Panadol Extra")
        self.ent_gia = self.create_input_field("Giá bán (VNĐ) *", "Ví dụ: 50000")
        self.ent_congty = self.create_input_field("Công ty sản xuất", "Ví dụ: Dược Hậu Giang")
        
        ctk.CTkLabel(self.form_frame, text="Phân loại", font=("Arial", 13)).pack(anchor="w", padx=30, pady=(5, 2))
        self.cb_phanloai = ctk.CTkComboBox(self.form_frame, values=["Không kê đơn", "Kê đơn"], height=35, font=("Arial", 13))
        self.cb_phanloai.pack(fill="x", padx=30)
        
        self.ent_thanhphan = self.create_input_field("Thành phần chính", "Ví dụ: Paracetamol 500mg...")
        self.ent_sl = self.create_input_field("Số lượng kho *", "Ví dụ: 100")

        btn_f = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        btn_f.pack(fill="x", pady=15)
        
        self.btn_add = ctk.CTkButton(btn_f, text="Thêm Mới", height=40, font=("Arial", 13, "bold"), fg_color="#28a745", hover_color="#218838", command=self.add_product)
        self.btn_add.pack(fill="x", padx=30, pady=(0, 10))
        self.btn_edit = ctk.CTkButton(btn_f, text="Cập Nhật", height=40, font=("Arial", 13, "bold"), fg_color=COLOR_BLUE, state="disabled", command=self.edit_product)
        self.btn_edit.pack(fill="x", padx=30, pady=(0, 10))
        self.btn_del = ctk.CTkButton(btn_f, text="Xóa", height=40, font=("Arial", 13, "bold"), fg_color="#dc3545", hover_color="#c82333", state="disabled", command=self.delete_product)
        self.btn_del.pack(fill="x", padx=30, pady=(0, 10))
        self.btn_refresh = ctk.CTkButton(btn_f, text="Làm mới", height=40, font=("Arial", 13, "bold"), fg_color="#6c757d", hover_color="#5a6268", command=self.clear_form)
        self.btn_refresh.pack(fill="x", padx=30, pady=(0, 10))
        
        self.selected_id = None

    def create_input_field(self, label_text, placeholder):
        ctk.CTkLabel(self.form_frame, text=label_text, font=("Arial", 13)).pack(anchor="w", padx=30, pady=(5, 2))
        ent = ctk.CTkEntry(self.form_frame, height=35, font=("Arial", 13), placeholder_text=placeholder)
        ent.pack(fill="x", padx=30)
        return ent

    def load_data(self):
        self.clear_form()
        for row in self.tree.get_children(): self.tree.delete(row)
        
        conn = sqlite3.connect("khachhang_v2.db")
        cursor = conn.cursor()
        cursor.execute("SELECT id, ten_thuoc, gia, cong_ty, phan_loai, thanh_phan, so_luong FROM Thuoc WHERE la_qua_tang = 0 ORDER BY id DESC")
        for row in cursor.fetchall():
            self.tree.insert("", "end", values=(row[0], row[1], f"{row[2]:,.0f}", row[3], row[4], row[5], row[6]))
            
        conn.close()

    def clear_form(self):
        self.ent_ten.delete(0, 'end')
        self.ent_gia.delete(0, 'end')
        self.ent_congty.delete(0, 'end')
        self.ent_thanhphan.delete(0, 'end')
        self.ent_sl.delete(0, 'end')
        self.cb_phanloai.set("Không kê đơn")
        self.selected_id = None
        self.btn_add.configure(state="normal")
        self.btn_edit.configure(state="disabled")
        self.btn_del.configure(state="disabled")

    def on_select(self, event):
        sel = self.tree.focus()
        if not sel: return
        item = self.tree.item(sel, 'values')
        self.clear_form()
        self.selected_id = item[0] 
        self.ent_ten.insert(0, item[1])
        self.ent_gia.insert(0, item[2].replace(",", ""))
        self.ent_congty.insert(0, item[3] if item[3] else "")
        self.cb_phanloai.set(item[4] if item[4] else "Không kê đơn")
        conn = sqlite3.connect("khachhang_v2.db")
        res = conn.cursor().execute("SELECT thanh_phan, so_luong FROM Thuoc WHERE id=?", (self.selected_id,)).fetchone()
        conn.close()
        self.ent_thanhphan.insert(0, res[0] if res[0] else "")
        self.ent_sl.insert(0, str(res[1]) if res[1] else "0")
        
        self.btn_add.configure(state="disabled")
        self.btn_edit.configure(state="normal")
        self.btn_del.configure(state="normal")

    # --- ĐÃ KIỂM TRA ĐẦU VÀO NGHIÊM NGẶT ---
    def validate_inputs(self):
        ten = self.ent_ten.get().strip()
        gia_str = self.ent_gia.get().strip()
        sl_str = self.ent_sl.get().strip()

        if not ten: return messagebox.showerror("Lỗi", "Vui lòng nhập tên sản phẩm!")

        if not gia_str.isdigit():
            return messagebox.showerror("Lỗi", "Giá bán phải là SỐ NGUYÊN (không chứa chữ, không thập phân, không số âm)!")
        gia = int(gia_str)
        if gia <= 0:
            return messagebox.showerror("Lỗi", "Giá bán phải LỚN HƠN 0!")

        if not sl_str.isdigit():
            return messagebox.showerror("Lỗi", "Số lượng phải là SỐ NGUYÊN (không chứa chữ, không thập phân, không số âm)!")
        sl = int(sl_str)

        return ten, gia, self.ent_congty.get().strip(), self.cb_phanloai.get(), self.ent_thanhphan.get().strip(), sl

    def add_product(self):
        vals = self.validate_inputs()
        if not vals: return
        try:
            conn = sqlite3.connect("khachhang_v2.db")
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM Thuoc WHERE LOWER(ten_thuoc)=LOWER(?) AND LOWER(cong_ty)=LOWER(?) AND la_qua_tang=0", (vals[0], vals[2]))
            if cur.fetchone()[0] > 0:
                conn.close()
                return messagebox.showerror("Lỗi", "Sản phẩm này (cùng Tên và Công ty) đã có trong hệ thống!")
                
            cur.execute("INSERT INTO Thuoc (ten_thuoc, gia, la_qua_tang, cong_ty, phan_loai, thanh_phan, so_luong) VALUES (?, ?, 0, ?, ?, ?, ?)", vals)
            conn.commit()
            conn.close()
            self.load_data()
            messagebox.showinfo("Thành công", "Đã thêm sản phẩm!")
        except Exception as e: messagebox.showerror("Lỗi CSDL", f"Không thể lưu vào CSDL: {str(e)}")

    def edit_product(self):
        if not self.selected_id: return
        vals = self.validate_inputs()
        if not vals: return
        try:
            conn = sqlite3.connect("khachhang_v2.db")
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM Thuoc WHERE LOWER(ten_thuoc)=LOWER(?) AND LOWER(cong_ty)=LOWER(?) AND id!=? AND la_qua_tang=0", (vals[0], vals[2], self.selected_id))
            if cur.fetchone()[0] > 0:
                conn.close()
                return messagebox.showerror("Lỗi", "Tên và công ty này trùng với một sản phẩm khác!")
                
            cur.execute("UPDATE Thuoc SET ten_thuoc=?, gia=?, cong_ty=?, phan_loai=?, thanh_phan=?, so_luong=? WHERE id=?", (*vals, self.selected_id))
            conn.commit()
            conn.close()
            self.load_data()
            messagebox.showinfo("Thành công", "Đã cập nhật sản phẩm!")
        except Exception as e: messagebox.showerror("Lỗi CSDL", f"Lỗi: {str(e)}")

    def delete_product(self):
        if not self.selected_id: return
        if messagebox.askyesno("Xác nhận", "Xóa sản phẩm này?"):
            conn = sqlite3.connect("khachhang_v2.db")
            conn.cursor().execute("DELETE FROM Thuoc WHERE id=?", (self.selected_id,))
            conn.commit()
            conn.close()
            self.load_data()