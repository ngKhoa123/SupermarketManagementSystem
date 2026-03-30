# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import date

# Giả sử bạn có một file dependency để lấy database session
from database import get_db  # Bạn cần có hàm get_db để inject database session

# Import repository
from repository.customer import CustomerRepository

router = APIRouter(
    prefix="/api/customer",
    tags=["customer"]
)

# Dependency để lấy CustomerRepository
def get_customer_repo(db: Session = Depends(get_db)):
    return CustomerRepository(db)

@router.get("/cards", response_model=List[Dict[str, Any]])
async def get_all_customer_cards(customer_repo: CustomerRepository = Depends(get_customer_repo)):
    """
    Lấy danh sách tất cả thẻ khách hàng với thông tin cơ bản.
    Được sử dụng trong phần "Danh Sách Thẻ Khách Hàng" trên customer.html.
    """
    try:
        cards = customer_repo.get_all_customer_cards()
        return cards
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Đã xảy ra lỗi khi lấy danh sách thẻ khách hàng: {str(e)}"
        )

@router.get("/card/{ma_kh}", response_model=Dict[str, Any])
async def get_customer_card(ma_kh: str, customer_repo: CustomerRepository = Depends(get_customer_repo)):
    """
    Lấy thông tin chi tiết của một thẻ khách hàng dựa trên mã thẻ (ma_kh).
    Được sử dụng trong phần "Thông Tin Thẻ Khách Hàng" trên customer.html.
    """
    card = customer_repo.get_customer_card(ma_kh)
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy thẻ khách hàng với mã này"
        )

    # Lấy thông tin khách hàng liên quan
    customer = card.khach_hang
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy thông tin khách hàng liên quan đến thẻ này"
        )

    # Tính lại tổng chi tiêu
    total_spending = customer_repo.get_total_spending(ma_kh)

    # Chuẩn bị dữ liệu trả về
    response = {
        "ma_kh": card.Mã_KH,
        "ngay_cap": card.Ngày_cấp,
        "sdt": card.Số_điện_thoại,
        "khach_hang": {
            "ho_ten": customer.con_nguoi.Họ_tên if customer.con_nguoi else "Không xác định",
            "cccd": customer.CCCD,
            "tong_chi_tieu": total_spending
        }
    }
    return response

@router.get("/history/{ma_kh}", response_model=Dict[str, Any])
async def get_purchase_history(ma_kh: str, customer_repo: CustomerRepository = Depends(get_customer_repo)):
    """
    Lấy lịch sử mua hàng (offline và online) của một thẻ khách hàng.
    Được sử dụng trong phần "Lịch Sử Mua Hàng" trên customer.html.
    """
    history = customer_repo.get_purchase_history(ma_kh)
    if not history:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy lịch sử mua hàng cho thẻ khách hàng này"
        )
    return history