from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date

from database import get_db
import schemas
import repository.online_order as order_repo
from schemas import HinhThucThanhToanSchemaEnum

import logging
logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/online-orders", tags=["Đơn hàng Online"]
)

@router.get("/{ma_don}",
            response_model=schemas.ShowHoaDonQuaMang,
            summary="Xem chi tiết đơn hàng online")
def get_online_order_details(ma_don: str, db: Session = Depends(get_db)):
    """
    Lấy thông tin chi tiết của một đơn hàng online dựa trên Mã đơn.
    Bao gồm thông tin khách hàng và chi tiết các sản phẩm trong đơn.
    """
    logger.info(f"Router: Requesting details for order {ma_don}")
    order_db = order_repo.get_online_order_by_ma_don(db, ma_don)

    if not order_db:
        raise HTTPException(status_code=404, detail="Order not found (Router check)")

    # Xử lý thông tin khách hàng
    khach_hang_info = None
    if order_db.khach_hang and order_db.khach_hang.con_nguoi:
        try:
            khach_hang_info = schemas.ConNguoiInDB(
                CCCD=order_db.khach_hang.con_nguoi.CCCD,
                Họ_tên=order_db.khach_hang.con_nguoi.Họ_tên,
                Giới_tính=order_db.khach_hang.con_nguoi.Giới_tính,
                Ngày_sinh=order_db.khach_hang.con_nguoi.Ngay_sinh
            )
            logger.debug(f"Router: Successfully created ConNguoiInDB schema for CCCD {khach_hang_info.CCCD} with Họ_tên: {khach_hang_info.Họ_tên}")
        except Exception as e:
            logger.error(f"Router: Error creating ConNguoiInDB schema for order {ma_don}: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail="Lỗi xử lý thông tin khách hàng.")
    else:
        logger.warning(f"Router: Missing KhachHang or ConNguoi relation for order {ma_don}")

    # Xử lý chi tiết đơn hàng
    chi_tiet_don_hang_info = []
    if order_db.dia_chi_giao:  # Thay chi_tiet_don_hang bằng dia_chi_giao
        for item_db in order_db.dia_chi_giao:
            hang_hoa_info = None
            if item_db.hang_hoa:
                try:
                    hang_hoa_info = schemas.ShowHangHoa(
                        Mã_hàng=item_db.hang_hoa.Mã_hàng,
                        Loại=item_db.hang_hoa.Loại,
                        Tên=item_db.hang_hoa.Tên,
                        Hàng_tồn_kho=item_db.hang_hoa.Hàng_tồn_kho,  # Thêm Hàng_tồn_kho
                        Cách_bán=item_db.hang_hoa.Cách_bán,
                        Giá=item_db.hang_hoa.Giá
                    )
                except Exception as e:
                    logger.error(f"Router: Error creating ShowHangHoa schema for item {item_db.Mã_hàng} in order {ma_don}: {e}", exc_info=True)
                    continue

            try:
                chi_tiet_don_hang_info.append(
                    schemas.ThuocInDB(  # Thay HangCuaDonInDB bằng ThuocInDB
                        Tọa_độ=item_db.Tọa_độ,  # Thêm Tọa_độ
                        Mã_hàng=item_db.Mã_hàng,
                        Mã_đơn=item_db.Mã_đơn,
                        Số_lượng=item_db.Số_lượng,
                        Khoảng_cách=item_db.Khoảng_cách,  # Thêm Khoảng_cách
                        hang_hoa=hang_hoa_info
                    )
                )
            except Exception as e:
                logger.error(f"Router: Error creating ThuocInDB schema for item {item_db.Mã_hàng} in order {ma_don}: {e}", exc_info=True)
                continue

    # Tạo dictionary kết quả cuối cùng
    response_data = {
        "Mã_đơn": order_db.Mã_đơn,
        "Hình_thức_thanh_toán": order_db.Hình_thức_thanh_toán,
        "Ghi_chú": order_db.Ghi_chú,
        "CCCD_khách": order_db.CCCD_khách,
        "Giá": order_db.Giá,
        "Ưu_đãi": order_db.Ưu_đãi,  # Thêm Ưu_đãi
        "Ngay_dat_hang": order_db.Ngay_dat_hang,
        "khach_hang": khach_hang_info.model_dump() if khach_hang_info else None,
        "chi_tiet_don_hang": [item.model_dump() for item in chi_tiet_don_hang_info]
    }

    logger.info(f"Router: Returning manually constructed response for order {ma_don}")
    return response_data


@router.get("/", response_model=List[schemas.ShowHoaDonQuaMang], summary="Lấy danh sách đơn hàng online")
def get_all_online_orders_list(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=200),
    sort_by: Optional[str] = Query(None, description="Sắp xếp theo: date (ngaydat), total (gia), customer (khachhang). Mặc định: date.", enum=["date", "ngaydat", "total", "gia", "customer", "khachhang"]),
    sort_dir: Optional[str] = Query('desc', enum=["asc", "desc"]),
    filter_customer_cccd: Optional[str] = Query(None, min_length=12, max_length=12, regex="^[0-9]{12}$", description="Lọc theo CCCD khách hàng"),
    filter_payment_method: Optional[HinhThucThanhToanSchemaEnum] = Query(None, description="Lọc theo hình thức thanh toán"),
    start_date: Optional[date] = Query(None, description="Lọc từ ngày đặt hàng (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Lọc đến ngày đặt hàng (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Ngày bắt đầu không được sau ngày kết thúc.")

    payment_value = filter_payment_method.value if filter_payment_method else None

    orders, total_count = order_repo.get_all_online_orders(
        db,
        skip=skip,
        limit=limit,
        sort_by=sort_by,
        sort_dir=sort_dir,
        filter_customer_cccd=filter_customer_cccd,
        filter_payment_method=payment_value,
        start_date=start_date,
        end_date=end_date,
    )
    return orders