import sqlite3
import customtkinter as ctk

COLOR_BLUE = "#0056b3"
COLOR_BG = "#f4f6f9"
COLOR_TEXT = "#333333"

def init_db():
    conn = sqlite3.connect("khachhang_v2.db")
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS KhachHang (ma_kh TEXT PRIMARY KEY, ho_ten TEXT, sdt TEXT, diem INTEGER)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS LichSu (id INTEGER PRIMARY KEY AUTOINCREMENT, ma_kh TEXT, thoi_gian TEXT, loai TEXT, noi_dung TEXT, thay_doi_diem INTEGER, diem_sau INTEGER, nguoi_thuc_hien TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS Thuoc (id INTEGER PRIMARY KEY AUTOINCREMENT, ten_thuoc TEXT UNIQUE, gia INTEGER, la_qua_tang BOOLEAN)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS DonHang (id INTEGER PRIMARY KEY AUTOINCREMENT, ma_kh TEXT, thoi_gian TEXT, tong_tien INTEGER, diem_cong INTEGER)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS ChiTietDonHang (id INTEGER PRIMARY KEY AUTOINCREMENT, don_hang_id INTEGER, ten_thuoc TEXT, so_luong INTEGER, don_gia INTEGER, thanh_tien INTEGER)''')

    # Tự động nạp 50 loại thuốc + 4 quà tặng
    cursor.execute("SELECT COUNT(*) FROM Thuoc")
    if cursor.fetchone()[0] == 0:
        thuoc_mau = [
            ("Paracetamol 500mg", 15000, False), ("Decolgen", 12000, False), ("Vitamin C 1000mg", 45000, False), 
            ("Dầu gió xanh", 25000, False), ("Thuốc ho Bảo Thanh", 35000, False), ("Nước muối sinh lý", 5000, False),
            ("Panadol Extra", 20000, False), ("Tiffy", 10000, False), ("Hapacol 250", 15000, False), 
            ("Efferalgan 500mg", 30000, False), ("Alaxan", 18000, False), ("Oresol", 4000, False),
            ("Smecta", 35000, False), ("Berberin", 15000, False), ("Motilium", 45000, False), 
            ("Omeprazole", 25000, False), ("Phosphalugel", 60000, False), ("Gaviscon", 75000, False),
            ("Strepsils", 30000, False), ("Prospan", 70000, False), ("Bisolvon", 40000, False), 
            ("Acetylcysteine", 35000, False), ("Loratadine", 15000, False), ("Cetirizine", 12000, False),
            ("Telfast", 50000, False), ("Fexofenadine", 45000, False), ("Salonpas", 15000, False), 
            ("Voltaren", 65000, False), ("Deep Heat", 45000, False), ("Betadine", 30000, False),
            ("Cồn 70 độ", 10000, False), ("Băng gấu Urgo", 12000, False), ("Bông y tế", 15000, False), 
            ("Nước súc miệng Listerine", 65000, False), ("Vitamin B1", 10000, False), ("Vitamin B6", 10000, False),
            ("Vitamin B12", 12000, False), ("Magne B6", 45000, False), ("Canxi Corbiere", 95000, False), 
            ("Vitamin D3", 80000, False), ("Sắt Ferrovit", 60000, False), ("Kẽm Zinc", 50000, False),
            ("Vitamin E", 45000, False), ("Dầu cá Omega 3", 120000, False), ("Hoạt huyết dưỡng não", 45000, False), 
            ("Ginkgo Biloba", 150000, False), ("Boganic", 55000, False), ("Men tiêu hóa Enterogermina", 85000, False),
            ("Men vi sinh Bioflora", 75000, False), ("Băng thun y tế", 25000, False),
            # Quà tặng
            ("5 bịch khẩu trang", 0, True), ("1 C sủi mini", 0, True),
            ("1 vỉ kẹo ngậm đau họng", 0, True), ("2 hũ nước yến", 0, True)
        ]
        cursor.executemany("INSERT INTO Thuoc (ten_thuoc, gia, la_qua_tang) VALUES (?, ?, ?)", thuoc_mau)
    conn.commit()
    conn.close()