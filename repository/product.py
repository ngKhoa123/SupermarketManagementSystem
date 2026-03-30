from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_, and_
from fastapi import HTTPException, status
from models import HangHoa, Thuoc, ChuaThongTin, LoHang  # Thêm Thuoc và các model liên quan
from schemas import HangHoaCreate, HangHoaUpdate, ShowHangHoa
from typing import List, Optional


def check_ma_hang_exists(db: Session, ma_hang: str) -> bool:
    """Kiểm tra Mã hàng đã tồn tại chưa."""
    return db.query(HangHoa).filter(HangHoa.Mã_hàng == ma_hang).first() is not None


def create_product(db: Session, request: HangHoaCreate):
    """Tạo một mặt hàng mới (Đăng sản phẩm)."""
    if check_ma_hang_exists(db, request.Mã_hàng):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Mã hàng '{request.Mã_hàng}' đã tồn tại.",
        )

    # Đảm bảo Hàng_tồn_kho có giá trị mặc định nếu không được cung cấp
    db_product = HangHoa(**request.dict())
    if db_product.Hàng_tồn_kho is None:
        db_product.Hàng_tồn_kho = 0  # Giá trị mặc định

    try:
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product
    except Exception as e:
        db.rollback()
        print(f"Error creating product: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Không thể tạo sản phẩm. Lỗi: {e}",
        )


def get_product_by_ma_hang(db: Session, ma_hang: str):
    """Lấy thông tin chi tiết một mặt hàng."""
    product = db.query(HangHoa).filter(HangHoa.Mã_hàng == ma_hang).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy sản phẩm với mã '{ma_hang}'",
        )
    return product


def get_all_products(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    sort_by: Optional[str] = None,
    sort_dir: Optional[str] = "asc",
    filter_name: Optional[str] = None,
    filter_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_inventory: Optional[int] = None,  # Thêm filter cho Hàng_tồn_kho
    max_inventory: Optional[int] = None,
):
    """Lấy danh sách sản phẩm với filter, sort, pagination."""
    query = db.query(HangHoa)

    # --- Filtering ---
    if filter_name:
        query = query.filter(HangHoa.Tên.ilike(f"%{filter_name}%"))
    if filter_type:
        query = query.filter(HangHoa.Loại.ilike(f"%{filter_type}%"))
    if min_price is not None:
        query = query.filter(HangHoa.Giá >= min_price)
    if max_price is not None:
        query = query.filter(HangHoa.Giá <= max_price)
    if min_inventory is not None:  # Thêm filter Hàng_tồn_kho
        query = query.filter(HangHoa.Hàng_tồn_kho >= min_inventory)
    if max_inventory is not None:
        query = query.filter(HangHoa.Hàng_tồn_kho <= max_inventory)

    # --- Sorting ---
    sort_column = HangHoa.Mã_hàng  # Default sort
    if sort_by:
        sort_by_lower = sort_by.lower()
        if sort_by_lower == "name" or sort_by_lower == "ten":
            sort_column = HangHoa.Tên
        elif sort_by_lower == "price" or sort_by_lower == "gia":
            sort_column = HangHoa.Giá
        elif sort_by_lower == "type" or sort_by_lower == "loai":
            sort_column = HangHoa.Loại
        elif sort_by_lower == "inventory" or sort_by_lower == "tonkho":  # Thêm sort cho Hàng_tồn_kho
            sort_column = HangHoa.Hàng_tồn_kho

    if sort_dir.lower() == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    # --- Pagination ---
    total_count = query.count()
    products = query.offset(skip).limit(limit).all()

    return products, total_count

def update_product(db: Session, ma_hang: str, request: HangHoaUpdate):
    """Cập nhật thông tin mặt hàng."""
    db_product = db.query(HangHoa).filter(HangHoa.Mã_hàng == ma_hang).first()
    if not db_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy sản phẩm với Mã hàng '{ma_hang}'",
        )

    update_data = request.dict(exclude_unset=True)  # Chỉ cập nhật các trường được gửi lên
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Không có trường nào được gửi để cập nhật.",
        )

    for field, value in update_data.items():
        setattr(db_product, field, value)

    try:
        db.commit()
        db.refresh(db_product)
        return db_product
    except Exception as e:
        db.rollback()
        print(f"Error updating product {ma_hang}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Không thể cập nhật sản phẩm. Lỗi nội bộ server.",
        )

def delete_product(db: Session, ma_hang: str):
    """Xóa một mặt hàng và tất cả các tham chiếu liên quan"""
    # Kiểm tra sản phẩm có tồn tại không
    db_product = db.query(HangHoa).filter(HangHoa.Mã_hàng == ma_hang).first()
    if not db_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy sản phẩm với mã '{ma_hang}'"
        )

    try:
        # Xóa tất cả các tham chiếu trước
        db.query(ChuaThongTin).filter(ChuaThongTin.Mã_hàng == ma_hang).delete()
        db.query(Thuoc).filter(Thuoc.Mã_hàng == ma_hang).delete()
        db.query(LoHang).filter(LoHang.Mã_hàng == ma_hang).delete()

        # Sau đó xóa sản phẩm chính
        db.delete(db_product)
        db.commit()

        return {
            "status": "success",
            "message": f"Đã xóa sản phẩm '{ma_hang}' và tất cả tham chiếu liên quan"
        }

    except Exception as e:
        db.rollback()
        print(f"Lỗi khi xóa sản phẩm {ma_hang}: {str(e)}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi hệ thống khi xóa sản phẩm: {str(e)}"
        )