# -*- coding: utf-8 -*-
from sqlalchemy.orm import Session
from sqlalchemy import func
from models import KhachHang, TheKH, HoaDon, HoaDonQuaMang, ChuaThongTin, Thuoc, HangHoa
from typing import List, Optional
from datetime import date, datetime

class CustomerRepository:
    def __init__(self, db: Session):
        self.db = db

    # --- Thẻ khách hàng ---
    def get_customer_card(self, ma_kh: str) -> Optional[TheKH]:
        return self.db.query(TheKH).filter(TheKH.Mã_KH == ma_kh).first()

    def get_customer_by_card(self, ma_kh: str) -> Optional[KhachHang]:
        card = self.get_customer_card(ma_kh)
        if card:
            return card.khach_hang
        return None

    def create_customer_card(self, ma_kh: str, cccd: str, sdt: str) -> TheKH:
        new_card = TheKH(
            Mã_KH=ma_kh,
            CCCD=cccd,
            Số_điện_thoại=sdt,
            Ngày_cấp=date.today(),
            Tổng_tiền_đã_chi=0.0
        )
        self.db.add(new_card)
        self.db.commit()
        self.db.refresh(new_card)
        return new_card

    def update_customer_card(self, ma_kh: str, sdt: str = None) -> Optional[TheKH]:
        card = self.get_customer_card(ma_kh)
        if card:
            if sdt:
                card.Số_điện_thoại = sdt
            self.db.commit()
            self.db.refresh(card)
        return card

    # --- Lịch sử mua hàng ---
    def get_purchase_history(self, ma_kh: str) -> dict:
        """Lấy toàn bộ lịch sử mua hàng (cả online và offline) của khách"""
        card = self.get_customer_card(ma_kh)
        if not card or not card.khach_hang:
            return {"offline": [], "online": []}

        cccd = card.CCCD
        
        # Lấy hóa đơn offline
        offline_invoices = self.db.query(HoaDon).filter(
            HoaDon.CCCD_khách == cccd
        ).order_by(HoaDon.Ngay_lap_HD.desc()).all()

        offline_history = []
        for invoice in offline_invoices:
            items = []
            for detail in invoice.chi_tiet_hoa_don:
                items.append({
                    "ma_hang": detail.Mã_hàng,
                    "ten_hang": detail.hang_hoa.Tên if detail.hang_hoa else "Unknown",
                    "so_luong": detail.Số_lượng,
                    "gia": detail.hang_hoa.Giá if detail.hang_hoa else 0,
                    "thanh_tien": detail.Số_lượng * (detail.hang_hoa.Giá if detail.hang_hoa else 0)
                })
            
            offline_history.append({
                "ma_hd": invoice.Mã_HĐ,
                "ngay_lap": invoice.Ngay_lap_HD,
                "tong_tien": invoice.Giá,
                "uu_dai": invoice.Ưu_đãi,
                "items": items,
                "loai": "offline"
            })

        # Lấy hóa đơn online
        online_invoices = self.db.query(HoaDonQuaMang).filter(
            HoaDonQuaMang.CCCD_khách == cccd
        ).order_by(HoaDonQuaMang.Ngay_dat_hang.desc()).all()

        online_history = []
        for invoice in online_invoices:
            items = []
            for detail in invoice.dia_chi_giao:
                items.append({
                    "ma_hang": detail.Mã_hàng,
                    "ten_hang": detail.hang_hoa.Tên if detail.hang_hoa else "Unknown",
                    "so_luong": detail.Số_lượng,
                    "gia": detail.hang_hoa.Giá if detail.hang_hoa else 0,
                    "thanh_tien": detail.Số_lượng * (detail.hang_hoa.Giá if detail.hang_hoa else 0)
                })
            
            online_history.append({
                "ma_don": invoice.Mã_đơn,
                "ngay_dat": invoice.Ngay_dat_hang,
                "tong_tien": invoice.Giá,
                "uu_dai": invoice.Ưu_đãi,
                "hinh_thuc_tt": invoice.Hình_thức_thanh_toán,
                "ghi_chu": invoice.Ghi_chú,
                "items": items,
                "loai": "online"
            })

        return {
            "customer_info": {
                "ma_kh": card.Mã_KH,
                "ho_ten": card.khach_hang.con_nguoi.Họ_tên if card.khach_hang.con_nguoi else "Unknown",
                "sdt": card.Số_điện_thoại,
                "tong_chi_tieu": card.Tổng_tiền_đã_chi
            },
            "offline": offline_history,
            "online": online_history
        }

    def get_total_spending(self, ma_kh: str) -> float:
        """Tính tổng chi tiêu của khách hàng"""
        card = self.get_customer_card(ma_kh)
        if not card or not card.khach_hang:
            return 0.0
        
        # Cập nhật tổng chi tiêu từ cả 2 nguồn
        cccd = card.CCCD
        
        total_offline = self.db.query(
            func.sum(HoaDon.Giá)
        ).filter(
            HoaDon.CCCD_khách == cccd
        ).scalar() or 0.0
        
        total_online = self.db.query(
            func.sum(HoaDonQuaMang.Giá)
        ).filter(
            HoaDonQuaMang.CCCD_khách == cccd
        ).scalar() or 0.0
        
        total = total_offline + total_online
        
        # Cập nhật vào thẻ
        card.Tổng_tiền_đã_chi = total
        self.db.commit()
        
        return total

    def get_all_customer_cards(self) -> List[dict]:
        """Lấy danh sách tất cả thẻ khách hàng với thông tin cơ bản"""
        cards = self.db.query(TheKH).order_by(TheKH.Ngày_cấp.desc()).all()
        
        result = []
        for card in cards:
            # Tính lại tổng chi tiêu để đảm bảo dữ liệu mới nhất
            total_spending = self.get_total_spending(card.Mã_KH)
            
            customer = card.khach_hang
            result.append({
                "ma_kh": card.Mã_KH,
                "ngay_cap": card.Ngày_cấp,
                "sdt": card.Số_điện_thoại,
                "tong_chi_tieu": total_spending,
                "ho_ten": customer.con_nguoi.Họ_tên if customer and customer.con_nguoi else "Không xác định",
                "cccd": card.CCCD
            })
        
        return result