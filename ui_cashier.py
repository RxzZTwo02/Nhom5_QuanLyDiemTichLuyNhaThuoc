import customtkinter as ctk
from tkinter import ttk, messagebox
import tkinter.filedialog as fd
import sqlite3
import re
from datetime import datetime, timedelta
import os
from config import COLOR_BLUE, COLOR_TEXT

EXCLUDED_BRANDS = ["ECO", "Châu Hưng", "IMC", "Hồng Bàng", "Thái Minh miền Nam", "Nam Dược"]

class ThuNgan(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        self.cart = [] 
        self.current_kh_id = None
        self.diem_ht = 0
        self.chi_tieu_tich_luy = 0
        self.rate = 0.01 
        self.item_total_labels = {}
        
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(20, 10))
        ctk.CTkLabel(header, text="THU NGÂN THANH TOÁN", font=("Arial", 20, "bold"), text_color=COLOR_TEXT).pack(side="left")
        
        tab = ctk.CTkFrame(self, fg_color="white", corner_radius=15)
        tab.pack(fill="both", expand=True, padx=30, pady=(10, 20))
        tab.grid_columnconfigure(0, weight=7) 
        tab.grid_columnconfigure(1, weight=3) 
        tab.grid_rowconfigure(0, weight=1)    
        
        # ==================== KHUNG TRÁI: GIỎ HÀNG ====================
        frame_trai = ctk.CTkFrame(tab, fg_color="transparent")
        frame_trai.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        ctk.CTkLabel(frame_trai, text="Thông tin Đơn hàng", font=("Arial", 15, "bold")).pack(anchor="w", pady=(0, 10))
        
        form_nhap = ctk.CTkFrame(frame_trai, fg_color="#f8f9fa", corner_radius=10)
        form_nhap.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(form_nhap, text="Tìm SP:", font=("Arial", 13)).pack(side="left", padx=10, pady=10)
        self.search_sp_var = ctk.StringVar()
        self.search_sp_var.trace_add("write", self.handle_search_sp)
        self.ent_search_sp = ctk.CTkEntry(form_nhap, textvariable=self.search_sp_var, placeholder_text="Nhập tên thuốc/sản phẩm...", width=300, height=35, font=("Arial", 13))
        self.ent_search_sp.pack(side="left", padx=10, pady=10)
        ctk.CTkButton(form_nhap, text="+ Thêm vào giỏ", height=35, font=("Arial", 13, "bold"), fg_color="#198754", command=self.add_to_cart_default).pack(side="left", padx=10, pady=10)
        
        self.suggestion_box_sp = ctk.CTkFrame(self.winfo_toplevel(), width=300, fg_color="white", corner_radius=8, border_width=1, border_color="#0056b3")
        
        cart_header = ctk.CTkFrame(frame_trai, fg_color="#f0f7ff", height=40, corner_radius=5)
        cart_header.pack(fill="x", pady=(0, 5))
        cart_header.pack_propagate(False)
        cart_header.grid_columnconfigure((0,5), minsize=50)   
        cart_header.grid_columnconfigure(1, weight=1)     
        cart_header.grid_columnconfigure((2,3,4), minsize=110)  
        ctk.CTkLabel(cart_header, text="STT", font=("Arial", 13, "bold"), text_color="#0056b3").grid(row=0, column=0, pady=10)
        ctk.CTkLabel(cart_header, text="Sản phẩm", font=("Arial", 13, "bold"), text_color="#0056b3", anchor="w").grid(row=0, column=1, sticky="w", pady=10)
        ctk.CTkLabel(cart_header, text="Số lượng", font=("Arial", 13, "bold"), text_color="#0056b3").grid(row=0, column=2, pady=10)
        ctk.CTkLabel(cart_header, text="Đơn giá", font=("Arial", 13, "bold"), text_color="#0056b3", anchor="e").grid(row=0, column=3, sticky="e", pady=10)
        ctk.CTkLabel(cart_header, text="Thành tiền", font=("Arial", 13, "bold"), text_color="#0056b3", anchor="e").grid(row=0, column=4, sticky="e", pady=10)
        
        self.cart_container = ctk.CTkScrollableFrame(frame_trai, fg_color="white", corner_radius=5, border_width=1, border_color="#dce1e6")
        self.cart_container.pack(fill="both", expand=True)

        # ==================== KHUNG PHẢI: THANH TOÁN ====================
        frame_phai = ctk.CTkFrame(tab, fg_color="#f8f9fa", corner_radius=15, border_width=1, border_color="#dce1e6")
        frame_phai.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        ctk.CTkLabel(frame_phai, text="Khách hàng", font=("Arial", 15, "bold")).pack(anchor="w", padx=20, pady=(15, 5))
        
        self.search_kh_var = ctk.StringVar()
        self.search_kh_var.trace_add("write", self.handle_search_kh)
        self.ent_search_kh = ctk.CTkEntry(frame_phai, textvariable=self.search_kh_var, placeholder_text="Nhập SĐT hoặc Tên Khách...", width=280, height=35)
        self.ent_search_kh.pack(padx=20, pady=(0, 5))
        
        self.suggestion_box_kh = ctk.CTkFrame(self.winfo_toplevel(), width=280, fg_color="white", corner_radius=8, border_width=1, border_color="#0056b3")
        
        self.lbl_diem_hientai = ctk.CTkLabel(frame_phai, text="Hạng --- | Điểm: 0 SP-Xu", font=("Arial", 14, "bold"), text_color="#fd7e14")
        self.lbl_diem_hientai.pack(pady=(5, 10))
        ctk.CTkFrame(frame_phai, height=1, fg_color="#dce1e6").pack(fill="x", padx=20, pady=0)
        
        # --- ĐÃ XÓA KHU VỰC VOUCHER VÀ SỬ DỤNG SP-XU ---

        # --- TỔNG TIỀN ---
        ctk.CTkFrame(frame_phai, height=1, fg_color="#dce1e6").pack(fill="x", padx=20, pady=(10, 5))
        
        self.lbl_tongtien = ctk.CTkLabel(frame_phai, text="Tổng: 0 VNĐ", font=("Arial", 22, "bold"), text_color="#198754")
        self.lbl_tongtien.pack(pady=(5, 5))
        self.lbl_diemcong = ctk.CTkLabel(frame_phai, text="+ Sẽ tích: 0 SP-Xu", font=("Arial", 14), text_color="#0056b3")
        self.lbl_diemcong.pack(pady=5)
        
        btn_frame = ctk.CTkFrame(frame_phai, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(5, 10))
        ctk.CTkButton(btn_frame, text="THANH TOÁN", font=("Arial", 15, "bold"), height=50, fg_color=COLOR_BLUE, command=self.checkout).pack(fill="x", expand=True)
        
        # --- ĐỔI QUÀ ĐÍNH KÈM ĐƠN ---
        ctk.CTkFrame(frame_phai, height=1, fg_color="#dce1e6").pack(fill="x", padx=20, pady=5)
        self.lbl_doiqua_title = ctk.CTkLabel(frame_phai, text="Đổi Quà Đính Kèm", font=("Arial", 15, "bold"), text_color="#a1a1a1")
        self.lbl_doiqua_title.pack(anchor="w", padx=20, pady=(0, 5))
        
        qua_f = ctk.CTkFrame(frame_phai, fg_color="transparent")
        qua_f.pack(fill="x", padx=20, pady=(0, 10))
        self.cb_qua = ctk.CTkComboBox(qua_f, width=190, font=("Arial", 13), state="disabled", fg_color="#e9ecef", button_color="#e9ecef", command=self.check_redeem_condition)
        self.cb_qua.pack(side="left")
        ctk.CTkLabel(qua_f, text="SL:", font=("Arial", 13)).pack(side="left", padx=(10, 5))
        self.ent_sl_quakem = ctk.CTkEntry(qua_f, width=45, font=("Arial", 13), justify="center")
        self.ent_sl_quakem.insert(0, "1")
        self.ent_sl_quakem.pack(side="left")
        self.ent_sl_quakem.bind("<KeyRelease>", self.check_redeem_condition)
        
        self.btn_doiqua = ctk.CTkButton(frame_phai, text="Xác nhận trừ SP-Xu để đổi", state="disabled", fg_color="#cccccc", text_color="#888888", command=self.redeem_gift)
        self.btn_doiqua.pack(fill="x", padx=20)
        
        self.bind("<Button-1>", lambda e: self.hide_popups())
        self.cart_container.bind("<Button-1>", lambda e: self.hide_popups())

    def handle_search_kh(self, *args):
        val = self.search_kh_var.get().strip()
        if not val or val.startswith("KH") or val.startswith("TEST"): 
            return self.suggestion_box_kh.place_forget()
        conn = sqlite3.connect("khachhang_v2.db")
        rows = conn.cursor().execute("SELECT ma_kh, ho_ten, sdt FROM KhachHang WHERE ho_ten LIKE ? OR sdt LIKE ? LIMIT 5", (f"%{val}%", f"%{val}%")).fetchall()
        conn.close()
        
        if rows:
            self.update_idletasks()
            x_pos = self.ent_search_kh.winfo_rootx() - self.winfo_toplevel().winfo_rootx()
            y_pos = self.ent_search_kh.winfo_rooty() - self.winfo_toplevel().winfo_rooty() + self.ent_search_kh.winfo_height() + 2
            
            self.suggestion_box_kh.place(x=x_pos, y=y_pos)
            self.suggestion_box_kh.lift()
            
            for w in self.suggestion_box_kh.winfo_children(): w.destroy()
            for r in rows: ctk.CTkButton(self.suggestion_box_kh, text=f"{r[1]} ({r[2]})", fg_color="transparent", text_color="black", hover_color="#f0f7ff", anchor="w", command=lambda x=r: self.select_kh_suggestion(x)).pack(fill="x", padx=5, pady=2)
        else: self.suggestion_box_kh.place_forget()

    def select_kh_suggestion(self, row):
        self.current_kh_id = row[0]
        self.search_kh_var.set(f"{row[0]} - {row[1]}")
        self.hide_popups()
        self.load_customer_data()

    def load_customer_data(self):
        if not self.current_kh_id: return
        now = datetime.now()
        current_month = now.strftime("%m/%Y")
        conn = sqlite3.connect("khachhang_v2.db")
        cur = conn.cursor()
        
        res = cur.execute("SELECT diem, thang_cap_nhat, chi_tieu_tich_luy FROM KhachHang WHERE ma_kh=?", (self.current_kh_id,)).fetchone()
        conn.close()
        
        self.diem_ht, tcn, self.chi_tieu_tich_luy = res[0], res[1], res[2]
        if tcn != current_month: self.diem_ht = 0
            
        if self.chi_tieu_tich_luy < 4000000: hang, self.rate = "Vàng", 0.01
        elif self.chi_tieu_tich_luy < 8000000: hang, self.rate = "Kim Cương", 0.011
        else: hang, self.rate = "Bạch Kim", 0.015
            
        self.lbl_diem_hientai.configure(text=f"Hạng {hang} | Điểm: {self.diem_ht:,.0f} SP-Xu")
        self.update_cart_totals()
        self.check_redeem_condition()

    def handle_search_sp(self, *args):
        val = self.search_sp_var.get().strip()
        if not val: return self.suggestion_box_sp.place_forget()
        conn = sqlite3.connect("khachhang_v2.db")
        rows = conn.cursor().execute("SELECT ten_thuoc FROM Thuoc WHERE la_qua_tang = 0 AND ten_thuoc LIKE ? LIMIT 6", (f"%{val}%",)).fetchall()
        conn.close()
        if rows:
            self.update_idletasks() 
            x_pos = self.ent_search_sp.winfo_rootx() - self.winfo_toplevel().winfo_rootx()
            y_pos = self.ent_search_sp.winfo_rooty() - self.winfo_toplevel().winfo_rooty() + self.ent_search_sp.winfo_height() + 2
            
            self.suggestion_box_sp.place(x=x_pos, y=y_pos)
            self.suggestion_box_sp.lift()
            
            for w in self.suggestion_box_sp.winfo_children(): w.destroy()
            for r in rows: ctk.CTkButton(self.suggestion_box_sp, text=r[0], fg_color="transparent", text_color="black", hover_color="#f0f7ff", anchor="w", command=lambda x=r[0]: (self.search_sp_var.set(x), self.hide_popups())).pack(fill="x", padx=5, pady=2)
        else: self.suggestion_box_sp.place_forget()

    def hide_popups(self):
        if self.suggestion_box_sp.winfo_ismapped(): self.suggestion_box_sp.place_forget()
        if self.suggestion_box_kh.winfo_ismapped(): self.suggestion_box_kh.place_forget()

    def load_data(self):
        # ĐÃ SỬA: Lọc sạch Voucher khỏi câu lệnh SQL
        conn = sqlite3.connect("khachhang_v2.db")
        qua_rows = conn.cursor().execute("SELECT id, ten_qua, diem_doi, so_luong FROM QuaTang WHERE so_luong > 0").fetchall()
        conn.close()
        self.gifts_dict = {}
        ds_qua_ui = ["-- Bỏ trống --"]
        for q in qua_rows:
            chuoi = f"{q[1]} ({q[2]} điểm) - Còn: {q[3]}"
            ds_qua_ui.append(chuoi)
            self.gifts_dict[chuoi] = {"id": q[0], "ten": q[1], "diem": q[2], "so_luong_kho": q[3]}
            
        current_qua = self.cb_qua.get()
        self.cb_qua.configure(values=ds_qua_ui, command=self.check_redeem_condition)
        if current_qua in ds_qua_ui: self.cb_qua.set(current_qua)
        elif ds_qua_ui: self.cb_qua.set(ds_qua_ui[0])
        self.check_redeem_condition()

    def add_to_cart_default(self):
        ten = self.search_sp_var.get().strip()
        if not ten: return
        conn = sqlite3.connect("khachhang_v2.db")
        res = conn.cursor().execute("SELECT gia, cong_ty, so_luong FROM Thuoc WHERE la_qua_tang = 0 AND ten_thuoc=?", (ten,)).fetchone()
        conn.close()
        if not res: return messagebox.showerror("Lỗi", "Sản phẩm không tồn tại!")
        if res[2] <= 0: return messagebox.showwarning("Hết hàng", "Sản phẩm này đã hết hàng trong kho!")
        
        for idx, item in enumerate(self.cart):
            if item["ten"] == ten: return self.change_item_qty(idx, 1)
            
        self.cart.append({"ten": ten, "sl": 1, "gia": res[0], "tien": res[0], "cong_ty": res[1], "max_sl": res[2]})
        self.render_cart()
        self.search_sp_var.set("")
        self.hide_popups()

    def change_item_qty(self, idx, delta):
        new_sl = self.cart[idx]["sl"] + delta
        if new_sl > self.cart[idx]["max_sl"]:
            messagebox.showwarning("Cảnh báo", f"Trong kho chỉ còn {self.cart[idx]['max_sl']} sản phẩm này.")
            new_sl = self.cart[idx]["max_sl"]
            
        self.cart[idx]["sl"] = new_sl
        if self.cart[idx]["sl"] <= 0: self.cart.pop(idx)
        else: self.cart[idx]["tien"] = self.cart[idx]["sl"] * self.cart[idx]["gia"]
        self.render_cart()

    def on_qty_type(self, event, idx, entry_widget):
        val = entry_widget.get()
        if not val.isdigit() and val != "":
            val = ''.join(filter(str.isdigit, val))
            entry_widget.delete(0, 'end')
            entry_widget.insert(0, val)
            
        if val != "":
            new_sl = int(val)
            if new_sl > self.cart[idx]["max_sl"]:
                messagebox.showwarning("Cảnh báo", f"Trong kho chỉ còn {self.cart[idx]['max_sl']} sản phẩm.")
                new_sl = self.cart[idx]["max_sl"]
                entry_widget.delete(0, 'end')
                entry_widget.insert(0, str(new_sl))
                
            self.cart[idx]["sl"] = new_sl
            self.cart[idx]["tien"] = new_sl * self.cart[idx]["gia"]
        else:
            self.cart[idx]["sl"] = 0
            self.cart[idx]["tien"] = 0
            
        if idx in self.item_total_labels:
            self.item_total_labels[idx].configure(text=f"{self.cart[idx]['tien']:,.0f}")
        self.update_cart_totals()

    def check_qty_zero(self, idx):
        try:
            if self.cart[idx]["sl"] <= 0:
                self.cart.pop(idx)
                self.render_cart()
        except: pass

    def render_cart(self):
        for w in self.cart_container.winfo_children(): w.destroy()
        self.item_total_labels = {}
        for i, item in enumerate(self.cart):
            f = ctk.CTkFrame(self.cart_container, fg_color="transparent")
            f.pack(fill="x", pady=2)
            f.grid_columnconfigure((0,5), minsize=50)   
            f.grid_columnconfigure(1, weight=1)     
            f.grid_columnconfigure((2,3,4), minsize=110)  
            ctk.CTkLabel(f, text=str(i + 1), font=("Arial", 13)).grid(row=0, column=0)
            ctk.CTkLabel(f, text=item["ten"], font=("Arial", 13, "bold"), anchor="w").grid(row=0, column=1, sticky="w")
            qf = ctk.CTkFrame(f, fg_color="transparent")
            qf.grid(row=0, column=2)
            ctk.CTkButton(qf, text="-", width=28, height=28, fg_color="#e9ecef", text_color="black", command=lambda idx=i: self.change_item_qty(idx, -1)).pack(side="left", padx=2)
            ent = ctk.CTkEntry(qf, width=45, height=28, justify="center")
            ent.insert(0, str(item["sl"]))
            ent.pack(side="left", padx=2)
            ent.bind("<KeyRelease>", lambda e, idx=i, w=ent: self.on_qty_type(e, idx, w))
            ent.bind("<FocusOut>", lambda e, idx=i: self.check_qty_zero(idx))
            ctk.CTkButton(qf, text="+", width=28, height=28, fg_color=COLOR_BLUE, command=lambda idx=i: self.change_item_qty(idx, 1)).pack(side="left", padx=2)
            ctk.CTkLabel(f, text=f"{item['gia']:,.0f}", font=("Arial", 13), anchor="e").grid(row=0, column=3, sticky="e")
            lbl_tien = ctk.CTkLabel(f, text=f"{item['tien']:,.0f}", font=("Arial", 13, "bold"), text_color="#198754", anchor="e")
            lbl_tien.grid(row=0, column=4, sticky="e")
            self.item_total_labels[i] = lbl_tien
            ctk.CTkButton(f, text="✕", width=35, height=32, fg_color="#dc3545", command=lambda idx=i: (self.cart.pop(idx), self.render_cart())).grid(row=0, column=5)
        self.update_cart_totals()

    def update_cart_totals(self, *args):
        tong_goc = sum(item["tien"] for item in self.cart)
        tong_thanh_toan = tong_goc
        self.lbl_tongtien.configure(text=f"Tổng tiền: {tong_thanh_toan:,.0f} VNĐ", text_color="#198754")
        
        tong_tich_diem = sum(item["tien"] for item in self.cart if not any(b.lower() in (item["cong_ty"] or "").lower() for b in EXCLUDED_BRANDS))
        diem_du_kien = int(tong_tich_diem * self.rate / 1000)
        
        if self.diem_ht + diem_du_kien > 1000:
            diem_thuc = max(0, 1000 - self.diem_ht)
            self.lbl_diemcong.configure(text=f"+ Tích lũy: {diem_thuc} SP-Xu (Đạt trần 1000)", text_color="#fd7e14")
        else:
            self.lbl_diemcong.configure(text=f"+ Tích lũy: {diem_du_kien} SP-Xu", text_color="#0056b3")
            
        self.check_redeem_condition()

    def check_redeem_condition(self, *args):
        has_cart = len(self.cart) > 0
        has_kh = self.current_kh_id is not None
        
        val = self.ent_sl_quakem.get()
        if not val.isdigit() and val != "":
            val = ''.join(filter(str.isdigit, val))
            self.ent_sl_quakem.delete(0, 'end')
            self.ent_sl_quakem.insert(0, val)
            
        if has_cart and has_kh:
            chuoi_qua = self.cb_qua.get()
            if chuoi_qua != "-- Bỏ trống --" and chuoi_qua in self.gifts_dict:
                q = self.gifts_dict[chuoi_qua]
                try: sl_doi = int(val)
                except: sl_doi = 0
                
                if sl_doi <= 0:
                    self.lbl_doiqua_title.configure(text="Đổi Quà Đính Kèm (SL không hợp lệ!)", text_color="#dc3545")
                    self.btn_doiqua.configure(state="disabled", fg_color="#cccccc", text_color="#888888")
                elif sl_doi > q["so_luong_kho"]:
                    self.lbl_doiqua_title.configure(text=f"Đổi Quà Đính Kèm (Kho chỉ còn {q['so_luong_kho']})", text_color="#dc3545")
                    self.btn_doiqua.configure(state="disabled", fg_color="#cccccc", text_color="#888888")
                elif self.diem_ht < q["diem"] * sl_doi:
                    self.lbl_doiqua_title.configure(text="Đổi Quà Đính Kèm (Không đủ điểm!)", text_color="#dc3545")
                    self.btn_doiqua.configure(state="disabled", fg_color="#cccccc", text_color="#888888")
                else:
                    self.lbl_doiqua_title.configure(text="Đổi Quà Đính Kèm", text_color="#fd7e14")
                    self.btn_doiqua.configure(state="normal", fg_color="#fd7e14", text_color="white")
            else:
                self.lbl_doiqua_title.configure(text="Đổi Quà Đính Kèm", text_color="#fd7e14")
                self.btn_doiqua.configure(state="disabled", fg_color="#cccccc", text_color="#888888")
            self.cb_qua.configure(state="normal", fg_color="white", button_color="gray")
        else:
            self.lbl_doiqua_title.configure(text="Đổi Quà Đính Kèm", text_color="#a1a1a1")
            self.cb_qua.configure(state="disabled", fg_color="#e9ecef", button_color="#e9ecef")
            self.btn_doiqua.configure(state="disabled", fg_color="#cccccc", text_color="#888888")

    def clear_transaction(self):
        self.cart = []
        self.current_kh_id = None
        self.search_kh_var.set("")
        self.lbl_diem_hientai.configure(text="Hạng --- | Điểm: 0 SP-Xu")
        self.render_cart()

    # ==================== THANH TOÁN ====================
    def checkout(self):
        if not self.cart: return messagebox.showerror("Lỗi", "Giỏ hàng trống!")
        if not self.current_kh_id: return messagebox.showerror("Lỗi", "Vui lòng chọn khách hàng!")
        
        self.cart = [item for item in self.cart if item["sl"] > 0]
        if not self.cart:
            self.render_cart()
            return messagebox.showerror("Lỗi", "Số lượng sản phẩm không hợp lệ!")

        tong_thanh_toan = sum(item["tien"] for item in self.cart)
        
        msg_xac_nhan = f"Xác nhận thanh toán đơn {tong_thanh_toan:,.0f}đ?"
        
        if messagebox.askyesno("Thanh toán", msg_xac_nhan):
            conn = sqlite3.connect("khachhang_v2.db")
            cur = conn.cursor()
            now = datetime.now()
            now_str = now.strftime("%d/%m/%Y %H:%M")
            current_month = now.strftime("%m/%Y")
            
            tong_tich_diem = sum(item["tien"] for item in self.cart if not any(b.lower() in (item["cong_ty"] or "").lower() for b in EXCLUDED_BRANDS))
            diem_du_kien = int(tong_tich_diem * self.rate / 1000)
            diem_cong = min(diem_du_kien, max(0, 1000 - self.diem_ht))
                
            cur.execute("INSERT INTO DonHang (ma_kh, thoi_gian, tong_tien, diem_cong) VALUES (?, ?, ?, ?)", (self.current_kh_id, now_str, tong_thanh_toan, diem_cong))
            dh_id = cur.lastrowid
            
            for item in self.cart:
                cur.execute("INSERT INTO ChiTietDonHang (don_hang_id, ten_thuoc, so_luong, don_gia, thanh_tien) VALUES (?, ?, ?, ?, ?)", (dh_id, item["ten"], item["sl"], item["gia"], item["tien"]))
                cur.execute("UPDATE Thuoc SET so_luong = so_luong - ? WHERE ten_thuoc = ?", (item["sl"], item["ten"]))
            
            diem_moi = self.diem_ht + diem_cong
            chi_tieu_moi = self.chi_tieu_tich_luy + tong_thanh_toan
            cur.execute("UPDATE KhachHang SET diem=?, thang_cap_nhat=?, chi_tieu_tich_luy=? WHERE ma_kh=?", (diem_moi, current_month, chi_tieu_moi, self.current_kh_id))
            
            nd_ls = f"Mua đơn {dh_id} ({tong_thanh_toan:,.0f}đ)"
            cur.execute("INSERT INTO LichSu (ma_kh, thoi_gian, loai, noi_dung, thay_doi_diem, diem_sau, nguoi_thuc_hien) VALUES (?, ?, ?, ?, ?, ?, ?)", (self.current_kh_id, now_str, "Mua hàng", nd_ls, diem_cong, diem_moi, "NV01"))
            
            msg_success = f"Đã thanh toán thành công!\nTích lũy: {diem_cong} SP-Xu."
            conn.commit()
            conn.close()
            messagebox.showinfo("Thành công", msg_success)
            
            if hasattr(self.controller.frames["DanhSachSanPham"], 'load_data'): self.controller.frames["DanhSachSanPham"].load_data()
            if hasattr(self.controller.frames["QuanLyQuaTang"], 'load_data'): self.controller.frames["QuanLyQuaTang"].load_data()
            
            if messagebox.askyesno("Xuất hóa đơn", "Bạn có muốn xuất hóa đơn PDF cho khách hàng này không?"):
                self.export_pdf()
                
            self.clear_transaction()

    # ==================== ĐỔI QUÀ ĐÍNH KÈM ====================
    def redeem_gift(self):
        chuoi_qua = self.cb_qua.get()
        q = self.gifts_dict[chuoi_qua]
        try: sl_doi = int(self.ent_sl_quakem.get())
        except: return
        total_diem = q["diem"] * sl_doi
        
        msg_confirm = f"Trừ {total_diem:,.0f} SP-Xu để đổi {sl_doi} x {q['ten']}?"
        
        if messagebox.askyesno("Đổi Quà", msg_confirm):
            now = datetime.now()
            conn = sqlite3.connect("khachhang_v2.db")
            conn.cursor().execute("UPDATE KhachHang SET diem = diem - ? WHERE ma_kh=?", (total_diem, self.current_kh_id))
            conn.cursor().execute("UPDATE QuaTang SET so_luong = so_luong - ? WHERE id=?", (sl_doi, q["id"]))
            conn.cursor().execute("INSERT INTO LichSu (ma_kh, thoi_gian, loai, noi_dung, thay_doi_diem, diem_sau, nguoi_thuc_hien) VALUES (?, ?, ?, ?, ?, ?, ?)", (self.current_kh_id, now.strftime("%d/%m/%Y %H:%M"), "Đổi quà (Kèm đơn)", f"Đổi: {sl_doi} x {q['ten']}", -total_diem, self.diem_ht - total_diem, "NV01"))
            conn.commit()
            conn.close()
            messagebox.showinfo("Thành công", f"Đã đổi thành công {sl_doi} x {q['ten']} đính kèm theo đơn!")
            self.load_customer_data() 
            self.controller.frames["QuanLyQuaTang"].load_data()
            self.ent_sl_quakem.delete(0, 'end')
            self.ent_sl_quakem.insert(0, "1")

    # ==================== XUẤT PDF ====================
    def convert_vietnamese(self, s):
        s1, s0 = u'ÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝYĂĐĨŨƠƯàáâãèéêìíòóôõùúýyăđĩũơưẠẢẤẦẨẪẬẮẰẲẴẶẸẺẼỀỀỂẾỆỈỊỌỎỐỒỔỖỘỚỜỞỠỢỤỦỨỪỬỮỰỲỴÝỶỸ', u'AAAAEEEIIOOOOUUYADIUOOUaaaaeeeiioooouuyadiuoouAAAAAAEEEEEEIIOOOOOOOOOOUUUUUUYYYYY'
        return ''.join(s0[s1.index(c)] if c in s1 else c for c in s)

    def export_pdf(self):
        try: from fpdf import FPDF
        except: return messagebox.showerror("Lỗi", "Cài thư viện fpdf2 để xuất file (Mở cmd gõ: pip install fpdf2)")
        file_path = fd.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")], title="Lưu Hóa Đơn PDF")
        if not file_path: return
        try:
            pdf = FPDF()
            pdf.add_page()
            use_unicode = os.path.exists("C:/Windows/Fonts/arial.ttf")
            if use_unicode:
                pdf.add_font("Arial", "", "C:/Windows/Fonts/arial.ttf")
                pdf.add_font("Arial", "B", "C:/Windows/Fonts/arialbd.ttf")
                pdf.set_font("Arial", "B", 18)
            else: pdf.set_font("Helvetica", "B", 18)
            
            def get_text(text): return text if use_unicode else self.convert_vietnamese(text)
            
            pdf.cell(0, 10, get_text("HOA DON THANH TOAN"), align="C", new_x="LMARGIN", new_y="NEXT")
            if use_unicode: pdf.set_font("Arial", "", 12)
            else: pdf.set_font("Helvetica", "", 12)
            
            ten_khach = self.search_kh_var.get() if self.search_kh_var.get() else "Khach vang lai"
            if " - " in ten_khach:
                ten_khach = ten_khach.split(" - ")[0] 
                
            pdf.cell(0, 8, get_text(f"Ngay in: {datetime.now().strftime('%d/%m/%Y %H:%M')}"), new_x="LMARGIN", new_y="NEXT")
            pdf.cell(0, 8, get_text(f"Khach hang: {ten_khach}"), new_x="LMARGIN", new_y="NEXT")
            pdf.cell(0, 10, "", new_x="LMARGIN", new_y="NEXT") 
            
            if use_unicode: pdf.set_font("Arial", "B", 12)
            else: pdf.set_font("Helvetica", "B", 12)
            pdf.cell(15, 10, get_text("STT"), border=1, align="C")
            pdf.cell(80, 10, get_text("Ten San Pham"), border=1)
            pdf.cell(20, 10, get_text("SL"), border=1, align="C")
            pdf.cell(35, 10, get_text("Don Gia"), border=1, align="R")
            pdf.cell(40, 10, get_text("Thanh Tien"), border=1, align="R", new_x="LMARGIN", new_y="NEXT")
            
            if use_unicode: pdf.set_font("Arial", "", 12)
            else: pdf.set_font("Helvetica", "", 12)
            tong_goc = sum(item["tien"] for item in self.cart)
            for i, item in enumerate(self.cart, 1):
                pdf.cell(15, 10, str(i), border=1, align="C")
                pdf.cell(80, 10, get_text(item["ten"]), border=1)
                pdf.cell(20, 10, str(item["sl"]), border=1, align="C")
                pdf.cell(35, 10, f"{item['gia']:,.0f}", border=1, align="R")
                pdf.cell(40, 10, f"{item['tien']:,.0f}", border=1, align="R", new_x="LMARGIN", new_y="NEXT")
            pdf.cell(0, 5, "", new_x="LMARGIN", new_y="NEXT")
            
            if use_unicode: pdf.set_font("Arial", "B", 14)
            else: pdf.set_font("Helvetica", "B", 14)
            pdf.cell(150, 10, get_text("TONG CONG:"), align="R")
            pdf.cell(40, 10, f"{tong_goc:,.0f} VND", align="R", new_x="LMARGIN", new_y="NEXT")
            pdf.output(file_path)
            messagebox.showinfo("Thành công", f"Đã xuất hóa đơn PDF thành công tại:\n{file_path}")
        except Exception as e: messagebox.showerror("Lỗi", f"Không thể xuất file PDF:\n{str(e)}")