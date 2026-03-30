import logging
from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from auth import get_current_user


templates = Jinja2Templates(directory="templates")

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
import schemas
import repository.product as product_repo

router = APIRouter(prefix="/products", tags=["Sản phẩm"])


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=schemas.ShowHangHoa,
    summary="Tạo sản phẩm mới (Đăng sản phẩm)",
)
def create_new_product(request: schemas.HangHoaCreate, db: Session = Depends(get_db)):
    """
    Thêm một sản phẩm mới vào danh mục.

    - **Mã_hàng**: Phải là duy nhất.
    - **Tên**: Bắt buộc.
    - **Giá**: Phải lớn hơn 0 (nếu cung cấp).
    - **Hàng_tồn_kho**: Số lượng tồn kho (mặc định 0 nếu không cung cấp).
    """
    new_product = product_repo.create_product(db, request)
    return new_product


@router.get("/add", response_class=HTMLResponse)
async def add_product_page(request: Request, user: str = Depends(get_current_user)):
    return templates.TemplateResponse("product_add.html", {"request": request})


@router.get(
    "/{ma_hang}", response_model=schemas.ShowHangHoa, summary="Xem chi tiết sản phẩm"
)
def get_product_details(ma_hang: str, db: Session = Depends(get_db)):
    """
    Lấy thông tin chi tiết của một sản phẩm dựa trên Mã hàng.
    """
    product = product_repo.get_product_by_ma_hang(db, ma_hang)
    return product


@router.put(
    "/{ma_hang}",
    response_model=schemas.ShowHangHoa,
    summary="Cập nhật thông tin sản phẩm",
)
def update_existing_product(
    ma_hang: str, request: schemas.HangHoaUpdate, db: Session = Depends(get_db)
):
    """
    Cập nhật thông tin cho sản phẩm có Mã hàng tương ứng.

    - Chỉ cần cung cấp các trường cần cập nhật.
    - **Mã_hàng** không thể thay đổi.
    """
    updated_product = product_repo.update_product(db, ma_hang, request)
    return updated_product


@router.delete(
    "/{ma_hang}",
    status_code=status.HTTP_200_OK,
    response_model=schemas.StatusResponse,
    summary="Xóa sản phẩm",
)
def delete_product_by_ma_hang(ma_hang: str, db: Session = Depends(get_db)):
    """
    Xóa sản phẩm dựa trên Mã hàng.
    - Sẽ báo lỗi nếu sản phẩm đang được sử dụng trong các giao dịch hoặc lô hàng.
    """
    result = product_repo.delete_product(db, ma_hang)
    return result


@router.get(
    "/", response_model=List[schemas.ShowHangHoa], summary="Lấy danh sách sản phẩm"
)
def get_all_products_list(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=200),
    sort_by: Optional[str] = Query(
        None,
        description="Sắp xếp theo: ma_hang, name (ten), price (gia), type (loai), inventory (tonkho). Mặc định: ma_hang",
        enum=["ma_hang", "name", "ten", "price", "gia", "type", "loai", "inventory", "tonkho"],
    ),
    sort_dir: Optional[str] = Query("asc", enum=["asc", "desc"]),
    filter_name: Optional[str] = Query(
        None, description="Lọc theo tên sản phẩm (chứa)"
    ),
    filter_type: Optional[str] = Query(
        None, description="Lọc theo loại sản phẩm (chứa)"
    ),
    min_price: Optional[float] = Query(
        None, ge=0, description="Lọc giá sản phẩm tối thiểu"
    ),
    max_price: Optional[float] = Query(
        None, ge=0, description="Lọc giá sản phẩm tối đa"
    ),
    min_inventory: Optional[int] = Query(  # Thêm filter Hàng_tồn_kho
        None, ge=0, description="Lọc số lượng tồn kho tối thiểu"
    ),
    max_inventory: Optional[int] = Query(
        None, ge=0, description="Lọc số lượng tồn kho tối đa"
    ),
    db: Session = Depends(get_db),
):
    """
    Lấy danh sách tất cả sản phẩm với các tùy chọn lọc, sắp xếp và phân trang.
    - Có thể lọc theo tên, loại, khoảng giá, khoảng tồn kho.
    - Có thể sắp xếp theo Mã hàng, Tên, Giá, Loại, Tồn kho.
    """
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Giá tối thiểu không được lớn hơn giá tối đa.",
        )
    if min_inventory is not None and max_inventory is not None and min_inventory > max_inventory:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số lượng tồn kho tối thiểu không được lớn hơn số lượng tồn kho tối đa.",
        )

    products, total_count = product_repo.get_all_products(
        db,
        skip=skip,
        limit=limit,
        sort_by=sort_by,
        sort_dir=sort_dir,
        filter_name=filter_name,
        filter_type=filter_type,
        min_price=min_price,
        max_price=max_price,
        min_inventory=min_inventory,
        max_inventory=max_inventory,
    )
    return products


