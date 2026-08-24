import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3
import re 
from datetime import datetime
from config import COLOR_BLUE, COLOR_TEXT

class QuanLyKhachHang(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(20, 10))
        ctk.CTkLabel(header, text="QUẢN LÝ KHÁCH HÀNG", font=("Arial", 20, "bold"), text_color=COLOR_TEXT).pack(side="left")
        ctk.CTkButton(header, text="← Quay lại", width=90, height=35, font=("Arial", 13), fg_color="gray70", text_color="black", hover_color="gray80",
                      command=lambda: controller.show_frame("TrangChu")).pack(side="right")

        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=30, pady=10)

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", self.handle_search_typing)
        self.search_entry = ctk.CTkEntry(toolbar, textvariable=self.search_var, placeholder_text="Tìm tên hoặc số điện thoại...",
                                         width=350, height=40, font=("Arial", 13), border_color="#ccc")
        self.search_entry.pack(side="left")

        ctk.CTkButton(toolbar, text="+ Thêm khách hàng", font=("Arial", 13, "bold"), fg_color=COLOR_BLUE, text_color="white", height=40,
                      command=self.show_add_panel).pack(side="right")

        self.suggestion_box = ctk.CTkFrame(self.winfo_toplevel(), width=350, fg_color="white", corner_radius=8, border_width=1, border_color="#0056b3")

        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=30, pady=(10, 5))

        self.table_wrapper = ctk.CTkFrame(self.content_frame, fg_color="white", corner_radius=15)
        self.table_wrapper.pack(side="left", fill="both", expand=True)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="white", foreground="black", fieldbackground="white", rowheight=40, font=("Arial", 13), borderwidth=0)
        style.map('Treeview', background=[('selected', COLOR_BLUE)], foreground=[('selected', 'white')])
        style.configure("Treeview.Heading", background="#f0f7ff", foreground="#0056b3", font=("Arial", 13, "bold"), borderwidth=0, relief="flat")

        self.tree = ttk.Treeview(self.table_wrapper, columns=("MaKH", "HoTen", "SDT", "Diem"), show="headings")
        self.tree.heading("MaKH", text="Mã khách hàng")
        self.tree.heading("HoTen", text="Họ tên")
        self.tree.heading("SDT", text="Số điện thoại")
        self.tree.heading("Diem", text="Điểm hiện tại")

        self.tree.column("MaKH", width=120, anchor="center")
        self.tree.column("HoTen", width=250)
        self.tree.column("SDT", width=150, anchor="center")
        self.tree.column("Diem", width=120, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=15, pady=15)

        self.side_panel = ctk.CTkFrame(self.content_frame, width=350, fg_color="white", corner_radius=15)
        self.side_panel.pack_propagate(False)

        self.lbl_tong_so = ctk.CTkLabel(self, text="Tổng số: 0 khách hàng", font=("Arial", 13), text_color="#666")
        self.lbl_tong_so.pack(side="left", padx=30, pady=10)

        self.tree.bind("<Double-1>", self.on_double_click)
        self.tree.bind("<Button-3>", self.show_context_menu)
        self.tree.bind("<Button-1>", lambda e: self.hide_popups())

        self.custom_menu = ctk.CTkFrame(self.winfo_toplevel(), width=180, height=45, fg_color="white", corner_radius=10, border_width=1, border_color="#dce1e6")
        self.custom_menu.pack_propagate(False)
        ctk.CTkButton(self.custom_menu, text="✎ Cập nhật (Sửa/Xóa)", font=("Arial", 13), fg_color="transparent", 
                      text_color="#333", hover_color="#f0f7ff", anchor="w", 
                      command=lambda: [self.hide_popups(), self.show_edit_delete_panel()]).pack(fill="x", padx=5, pady=5)

    def mask_phone(self, phone): return f"{phone[:4]}***{phone[-3:]}" if len(phone) >= 10 else phone

    def hide_popups(self):
        if self.custom_menu.winfo_ismapped(): self.custom_menu.place_forget()
        if self.suggestion_box.winfo_ismapped(): self.suggestion_box.place_forget()

    def handle_search_typing(self, *args):
        val = self.search_var.get().strip()
        self.load_data(val)
        if not val:
            self.suggestion_box.place_forget()
            return
            
        conn = sqlite3.connect("khachhang_v2.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM KhachHang WHERE ho_ten LIKE ? OR sdt LIKE ?", (f"%{val}%", f"%{val}%"))
        rows = cursor.fetchall()
        conn.close()
        self.update_idletasks()
        
        x_pos = self.search_entry.winfo_rootx() - self.winfo_toplevel().winfo_rootx()
        y_pos = self.search_entry.winfo_rooty() - self.winfo_toplevel().winfo_rooty() + self.search_entry.winfo_height() + 2
        
        self.suggestion_box.place(x=x_pos, y=y_pos)
        self.suggestion_box.lift()
        
        for w in self.suggestion_box.winfo_children(): w.destroy()
        if rows:
            for row in rows[:4]:
                btn = ctk.CTkButton(self.suggestion_box, text=f"{row[1]} - {self.mask_phone(row[2])}", font=("Arial", 13), fg_color="transparent", text_color="black", hover_color="#f0f7ff", anchor="w", command=lambda r=row: self.select_suggestion(r))
                btn.pack(fill="x", padx=5, pady=2)
        else:
            ctk.CTkLabel(self.suggestion_box, text="Chưa có thông tin khách này.", font=("Arial", 12), text_color="#dc3545").pack(pady=(10, 5))
            ctk.CTkButton(self.suggestion_box, text="+ Thêm mới?", font=("Arial", 12, "bold"), fg_color=COLOR_BLUE, command=self.add_from_suggestion).pack(fill="x", padx=10, pady=(0, 10))

    def select_suggestion(self, row):
        self.search_var.set(row[2])
        self.hide_popups()

    def add_from_suggestion(self):
        val = self.search_var.get().strip()
        self.hide_popups()
        self.show_add_panel(prefill_value=val)

    def load_data(self, search_term=""):
        self.close_side_panel()
        for row in self.tree.get_children(): self.tree.delete(row)
        conn = sqlite3.connect("khachhang_v2.db")
        cursor = conn.cursor()
        if search_term: cursor.execute("SELECT * FROM KhachHang WHERE ho_ten LIKE ? OR sdt LIKE ?", (f"%{search_term}%", f"%{search_term}%"))
        else: cursor.execute("SELECT * FROM KhachHang ORDER BY ma_kh DESC")
        rows = cursor.fetchall()
        conn.close()
        for row in rows:
            self.tree.insert("", "end", values=(row[0], row[1], self.mask_phone(row[2]), f"{row[3]:,.0f}", row[2]))
        self.lbl_tong_so.configure(text=f"Tổng số: {len(rows)} khách hàng")

    def on_double_click(self, event):
        selected = self.tree.focus()
        if selected:
            v = self.tree.item(selected, 'values')
            self.controller.show_frame("LichSuChiTiet", v[0], v[1])

    def show_context_menu(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            x = event.x_root - self.winfo_toplevel().winfo_rootx()
            y = event.y_root - self.winfo_toplevel().winfo_rooty()
            self.custom_menu.place(x=x, y=y)
            self.custom_menu.lift()

    def open_side_panel(self, title_text):
        self.side_panel.pack(side="right", fill="y", padx=(20, 0))
        for w in self.side_panel.winfo_children(): w.destroy()
        header_f = ctk.CTkFrame(self.side_panel, fg_color="transparent")
        header_f.pack(fill="x", padx=20, pady=(20, 10))
        ctk.CTkLabel(header_f, text=title_text, font=("Arial", 16, "bold"), text_color=COLOR_BLUE).pack(side="left")
        ctk.CTkButton(header_f, text="✕", width=30, height=30, font=("Arial", 14), fg_color="transparent", text_color="gray", hover_color="#f0f0f0", command=self.close_side_panel).pack(side="right")

    def close_side_panel(self): self.side_panel.pack_forget()

    # --- ĐÃ KIỂM TRA ĐẦU VÀO NGHIÊM NGẶT ---
    def validate_info(self, ten, sdt):
        if not ten or not sdt: 
            return False, "Vui lòng nhập đủ thông tin!"
            
        invalid_chars = set("!@#$%^&*()_+={}[]:;\"'<>,.?/\\|`~-")
        if any(c in invalid_chars for c in ten) or any(c.isdigit() for c in ten):
            return False, "Họ tên KHÔNG ĐƯỢC chứa SỐ và KÝ TỰ ĐẶC BIỆT!"
            
        if not sdt.isdigit():
            return False, "SĐT chỉ được chứa các ký tự SỐ (0-9)!"
            
        if not sdt.startswith("0"):
            return False, "SĐT bắt buộc phải bắt đầu bằng chữ số '0'!"
            
        if not (10 <= len(sdt) <= 11):
            return False, "SĐT phải có từ 10 - 11 chữ số!"
            
        return True, ""

    def show_notification(self, title, message, is_error=False, confirm_callback=None):
        if hasattr(self, "overlay") and self.overlay.winfo_exists(): self.overlay.destroy()
        self.overlay = ctk.CTkFrame(self.side_panel, fg_color="transparent")
        self.overlay.place(relwidth=1, relheight=1)
        self.overlay.bind("<Button-1>", lambda e: "break")
        notif = ctk.CTkFrame(self.overlay, fg_color="white", corner_radius=12, border_width=1, border_color="#dce1e6")
        notif.place(relx=0.5, rely=0.4, anchor="center", relwidth=0.85)
        header = ctk.CTkFrame(notif, fg_color="transparent", height=30)
        header.pack(fill="x", padx=15, pady=(15, 0))
        header.pack_propagate(False)
        color = "#dc3545" if is_error else COLOR_BLUE
        icon = "❌" if is_error else "❓"
        ctk.CTkLabel(header, text=f"{icon}  {title}", font=("Arial", 15, "bold"), text_color=color).pack(side="left")
        ctk.CTkButton(header, text="✕", width=25, height=25, fg_color="transparent", text_color="gray", hover_color="#f0f0f0", command=self.overlay.destroy).pack(side="right")
        ctk.CTkLabel(notif, text=message, font=("Arial", 13), text_color="#333", wraplength=230, justify="center").pack(pady=(15, 20), padx=15)
        footer = ctk.CTkFrame(notif, fg_color="transparent")
        footer.pack(fill="x", padx=15, pady=(0, 15))
        if is_error:
            ctk.CTkButton(footer, text="Đã hiểu", height=35, fg_color=COLOR_BLUE, command=self.overlay.destroy).pack(fill="x")
        else:
            ctk.CTkButton(footer, text="Không", width=80, height=35, fg_color="#f0f0f0", text_color="black", hover_color="#e0e0e0", command=self.overlay.destroy).pack(side="right", padx=(10, 0))
            def on_yes():
                self.overlay.destroy()
                if confirm_callback: confirm_callback()
            ctk.CTkButton(footer, text="Có", width=80, height=35, fg_color=COLOR_BLUE, command=on_yes).pack(side="right")

    def show_add_panel(self, prefill_value=""):
        self.open_side_panel("THÊM KHÁCH HÀNG")
        ctk.CTkLabel(self.side_panel, text="Họ tên khách hàng *", font=("Arial", 13)).pack(anchor="w", padx=20, pady=(20, 0))
        ent_ten = ctk.CTkEntry(self.side_panel, width=310, height=35, font=("Arial", 13), placeholder_text="Ví dụ: Nguyễn Văn A")
        ent_ten.pack(padx=20, pady=(0, 15))
        ctk.CTkLabel(self.side_panel, text="Số điện thoại *", font=("Arial", 13)).pack(anchor="w", padx=20)
        ent_sdt = ctk.CTkEntry(self.side_panel, width=310, height=35, font=("Arial", 13), placeholder_text="Ví dụ: 0987654321")
        ent_sdt.pack(padx=20, pady=(0, 30))
        if prefill_value:
            if prefill_value.isdigit(): ent_sdt.insert(0, prefill_value)
            else: ent_ten.insert(0, prefill_value)
            
        def process_save():
            ten, sdt = ent_ten.get().strip(), ent_sdt.get().strip()
            
            conn = sqlite3.connect("khachhang_v2.db")
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM KhachHang WHERE sdt=?", (sdt,))
            if cursor.fetchone()[0] > 0:
                conn.close()
                return self.show_notification("Lỗi Trùng Lặp", "Số điện thoại này đã được đăng ký cho một khách hàng khác!", is_error=True)

            cursor.execute("SELECT COUNT(*) FROM KhachHang")
            ma_kh = f"KH{(cursor.fetchone()[0] + 1):03d}"
            now = datetime.now()
            cursor.execute("INSERT INTO KhachHang (ma_kh, ho_ten, sdt, diem, thang_cap_nhat, chi_tieu_tich_luy) VALUES (?, ?, ?, ?, ?, ?)", 
                           (ma_kh, ten, sdt, 0, now.strftime("%m/%Y"), 0))
            cursor.execute("INSERT INTO LichSu (ma_kh, thoi_gian, loai, noi_dung, thay_doi_diem, diem_sau, nguoi_thuc_hien) VALUES (?, ?, ?, ?, ?, ?, ?)",
                           (ma_kh, now.strftime("%d/%m/%Y %H:%M"), "Tạo khách hàng", "Tạo mới khách hàng", 0, 0, "NV01"))
            conn.commit()
            conn.close()
            messagebox.showinfo("Thành công", "Đã lưu khách hàng mới!")
            self.search_var.set("")
            self.load_data()
            self.close_side_panel()

        def request_save():
            is_valid, msg = self.validate_info(ent_ten.get().strip(), ent_sdt.get().strip())
            if not is_valid: return self.show_notification("Lỗi Dữ Liệu", msg, is_error=True)
            self.show_notification("Xác nhận", "Lưu khách hàng này?", confirm_callback=process_save)
        
        ctk.CTkButton(self.side_panel, text="LƯU THÔNG TIN", height=40, font=("Arial", 14, "bold"), fg_color=COLOR_BLUE, command=request_save).pack(padx=20, fill="x")

    def show_edit_delete_panel(self):
        selected = self.tree.focus()
        if not selected: return
        v = self.tree.item(selected, 'values')
        ma_kh, ten_ht, sdt_ht_that = v[0], v[1], v[4]
        
        self.open_side_panel("CẬP NHẬT THÔNG TIN")
        tabview = ctk.CTkTabview(self.side_panel, fg_color="#f4f6f9", segmented_button_selected_color=COLOR_BLUE)
        tabview.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        tab_sua = tabview.add("Sửa")
        tab_xoa = tabview.add("Xóa")
        
        ctk.CTkLabel(tab_sua, text=f"Đang sửa: {ma_kh}", font=("Arial", 12, "bold"), text_color="gray").pack(pady=10)
        ent_ten = ctk.CTkEntry(tab_sua, width=280, height=35)
        ent_ten.insert(0, ten_ht)
        ent_ten.pack(padx=10, pady=(0, 10))
        ent_sdt = ctk.CTkEntry(tab_sua, width=280, height=35)
        ent_sdt.insert(0, sdt_ht_that)
        ent_sdt.pack(padx=10, pady=(0, 20))
        
        def process_edit():
            ten, sdt = ent_ten.get().strip(), ent_sdt.get().strip()
            is_valid, msg = self.validate_info(ten, sdt)
            if not is_valid: return messagebox.showerror("Lỗi Dữ Liệu", msg)
            
            conn = sqlite3.connect("khachhang_v2.db")
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM KhachHang WHERE sdt=? AND ma_kh!=?", (sdt, ma_kh))
            if cursor.fetchone()[0] > 0:
                conn.close()
                return messagebox.showerror("Lỗi Trùng Lặp", "Số điện thoại này đã được sử dụng cho một khách hàng khác!")

            cursor.execute("UPDATE KhachHang SET ho_ten=?, sdt=? WHERE ma_kh=?", (ten, sdt, ma_kh))
            conn.commit()
            conn.close()
            self.search_var.set("")
            self.load_data()
            self.close_side_panel()
            messagebox.showinfo("Thành công", "Đã cập nhật thông tin khách hàng!")
            
        def process_delete():
            if messagebox.askyesno("Cảnh báo", f"Bạn có chắc chắn muốn xóa vĩnh viễn khách hàng {ma_kh} không? Mọi dữ liệu liên quan sẽ bị mất."):
                conn = sqlite3.connect("khachhang_v2.db")
                cursor = conn.cursor()
                
                cursor.execute("DELETE FROM LichSu WHERE ma_kh=?", (ma_kh,))
                cursor.execute("DELETE FROM KhachHang WHERE ma_kh=?", (ma_kh,))
                
                conn.commit()
                conn.close()
                self.search_var.set("")
                self.load_data()
                self.close_side_panel()
                messagebox.showinfo("Thành công", "Đã xóa khách hàng thành công!")
                
        ctk.CTkButton(tab_sua, text="Lưu thay đổi", height=35, fg_color=COLOR_BLUE, command=process_edit).pack(pady=10)
        ctk.CTkButton(tab_xoa, text="XÓA KHÁCH HÀNG", height=35, fg_color="#dc3545", command=process_delete).pack(pady=40)