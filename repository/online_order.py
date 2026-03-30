from sqlalchemy.orm import Session, joinedload, selectinload
from fastapi import HTTPException, status
# Đảm bảo import các Model cần thiết
from models import HoaDonQuaMang, HangHoa, Thuoc, KhachHang, ConNguoi  # Thay HangCuaDon bằng Thuoc
from schemas import (
    ShowHoaDonQuaMang,
    HoaDonQuaMangCreate,
)
from typing import List, Optional
from datetime import date, timedelta

def calculate_order_total(db: Session, items: List[dict]) -> tuple[float, dict]:
    """Tính tổng giá trị đơn hàng dựa trên danh sách sản phẩm và số lượng."""
    total_price = 0.0
    item_details = {}
    for item_data in items:
        ma_hang = item_data.get("Mã_hàng")
        so_luong = item_data.get("Số_lượng")

        if not ma_hang or so_luong is None or so_luong <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Thông tin mặt hàng không hợp lệ: {item_data}",
            )

        product_price = db.query(HangHoa.Giá).filter(HangHoa.Mã_hàng == ma_hang).scalar()
        if product_price is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Không tìm thấy sản phẩm với mã '{ma_hang}'",
            )

        total_price += product_price * so_luong
        item_details[ma_hang] = {"price": product_price}

    return total_price, item_details


def get_online_order_by_ma_don(db: Session, ma_don: str) -> HoaDonQuaMang:
    """Lấy thông tin chi tiết một đơn hàng online."""
    order = (
        db.query(HoaDonQuaMang)
        .options(
            joinedload(HoaDonQuaMang.khach_hang).joinedload(KhachHang.con_nguoi),
            selectinload(HoaDonQuaMang.dia_chi_giao).joinedload(Thuoc.hang_hoa)  # Thay chi_tiet_don_hang bằng dia_chi_giao, HangCuaDon bằng Thuoc
        )
        .filter(HoaDonQuaMang.Mã_đơn == ma_don)
        .first()
    )

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy đơn hàng online với mã '{ma_don}'",
        )

    # Cập nhật lại giá nếu cần (để đảm bảo dữ liệu hiển thị đúng)
    # Tuy nhiên, trigger cap_nhat_don_mang trong dbase.sql đã tự động cập nhật Giá,
    # nên có thể bỏ qua bước này trừ khi bạn muốn kiểm tra lại
    if order.dia_chi_giao:  # Chỉ tính nếu có chi tiết
        try:
            calculated_total, _ = calculate_order_total(
                db,
                [{"Mã_hàng": item.Mã_hàng, "Số_lượng": item.Số_lượng} for item in order.dia_chi_giao],
            )
            order.Giá = calculated_total
            db.commit()  # Lưu lại nếu cần
        except HTTPException as calc_exc:
            print(f"Warning: Could not recalculate total for order {ma_don}: {calc_exc.detail}")

    return order


def get_all_online_orders(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    sort_by: Optional[str] = None,
    sort_dir: Optional[str] = "asc",
    filter_customer_cccd: Optional[str] = None,
    filter_payment_method: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> tuple[List[HoaDonQuaMang], int]:
    """Lấy danh sách đơn hàng online với filter, sort, pagination."""
    query = db.query(HoaDonQuaMang).options(
        joinedload(HoaDonQuaMang.khach_hang).joinedload(KhachHang.con_nguoi),
    )

    # --- Filtering ---
    if filter_customer_cccd:
        query = query.filter(HoaDonQuaMang.CCCD_khách == filter_customer_cccd)

    if filter_payment_method:
        query = query.filter(HoaDonQuaMang.Hình_thức_thanh_toán == filter_payment_method)

    if start_date:
        query = query.filter(HoaDonQuaMang.Ngay_dat_hang >= start_date)
    if end_date:
        query = query.filter(HoaDonQuaMang.Ngay_dat_hang < end_date + timedelta(days=1))

    # --- Sorting ---
    sort_column = HoaDonQuaMang.Ngay_dat_hang
    if sort_by:
        sort_by_lower = sort_by.lower()
        if sort_by_lower in ["date", "ngaydat"]:
            sort_column = HoaDonQuaMang.Ngay_dat_hang
        elif sort_by_lower in ["total", "gia"]:
            sort_column = HoaDonQuaMang.Giá
        elif sort_by_lower in ["customer", "khachhang"]:
            if not filter_customer_cccd:
                query = query.join(HoaDonQuaMang.khach_hang).join(KhachHang.con_nguoi)
            sort_column = ConNguoi.Họ_tên

    if sort_dir.lower() == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    # --- Pagination ---
    total_count = query.count()
    orders = query.offset(skip).limit(limit).all()

    return orders, total_count