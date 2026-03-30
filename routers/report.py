from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from database import get_db
import schemas
import repository.report as report_repo # Giữ nguyên tên repo
from datetime import date

router = APIRouter(prefix="/reports", tags=["Báo cáo & Thống kê"])

# --- Endpoint gọi Function (Giữ nguyên) ---
@router.post(
    "/revenue-by-time",
    response_model=Dict[str, Any],
    summary="Tính tổng doanh thu theo khoảng thời gian",
)
def get_revenue_report(request: schemas.DoanhThuInput, db: Session = Depends(get_db)):
    try:
        total_revenue = report_repo.get_total_revenue_by_time(
            db, request.startDate, request.endDate
        )
        return {
            "start_date": request.startDate,
            "end_date": request.endDate,
            "total_revenue": total_revenue,
            "formatted_revenue": f"{total_revenue:,.0f} VNĐ".replace(",", "."),
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Unexpected error in /revenue-by-time: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi hệ thống khi xử lý báo cáo doanh thu.",
        )

@router.post(
    "/stock-stats",
    response_model=Dict[str, str],
    summary="Thống kê số lượng hàng theo loại và kho",
)
def get_stock_stats_report(
    request: schemas.ThongKeKhoInput, db: Session = Depends(get_db)
):
    try:
        stats_string = report_repo.get_product_stats_by_type_and_warehouse(
            db, request.loaiHang, request.maKho
        )
        # Xử lý validation trả về từ function SQL
        if stats_string.startswith("Lỗi:") or stats_string.startswith("Không tìm thấy") or "không tồn tại" in stats_string.lower() :
             if "không tìm thấy" in stats_string.lower() or "không tồn tại" in stats_string.lower():
                  raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=stats_string)
             else:
                  raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=stats_string)
        return {"report": stats_string}
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Unexpected error in /stock-stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi hệ thống khi xử lý báo cáo tồn kho.",
        )

# --- Endpoint gọi Procedure ---

@router.post(
    "/supplier-costs",
    response_model=List[schemas.ThongKeNhapOutputRow], # Sử dụng Pydantic model
    summary="Thống kê chi phí nhập hàng từ nhà cung cấp",
)
def get_supplier_cost_report(
    request: schemas.ThongKeNhapInput, db: Session = Depends(get_db)
):
    """
    Gọi procedure `ThongKeNhapHangTheoNhaCungCap` để thống kê chi phí NCC.
    - **startDate**: Ngày bắt đầu (YYYY-MM-DD).
    - **endDate**: Ngày kết thúc (YYYY-MM-DD).
    - **minCost**: Chi phí nhập tối thiểu của NCC để hiển thị (mặc định 0).
    """
    try:
        # Gọi hàm repository mới sử dụng execute_sql_procedure
        results = report_repo.execute_supplier_cost_report(
            db, request.startDate, request.endDate, request.minCost
        )
        return results
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Unexpected error in /supplier-costs: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi hệ thống khi xử lý báo cáo chi phí nhà cung cấp.",
        )

@router.post(
    "/best-selling-products",
    response_model=List[schemas.BestSellingProductsOutputRow], # Sử dụng Pydantic model
    summary="Thống kê mặt hàng bán chạy",
)
def get_best_selling_products_report(
    request: schemas.BestSellingProductsInput, db: Session = Depends(get_db)
):
    """
    Gọi procedure `ThongKeMatHangBanChay` để lấy danh sách mặt hàng bán chạy.
    - **startDate**: Ngày bắt đầu (YYYY-MM-DD).
    - **endDate**: Ngày kết thúc (YYYY-MM-DD).
    - **loaiHang**: Loại hàng cần lọc (tùy chọn, bỏ trống để lấy tất cả).
    - **minQty**: Số lượng bán tối thiểu để hiển thị (tùy chọn, mặc định 0).
    """
    try:
        # Gọi hàm repository mới sử dụng execute_sql_procedure
        effective_min_qty = request.minQty if request.minQty is not None else 0 # Xử lý None
        results = report_repo.execute_best_selling_products_report(
            db, request.startDate, request.endDate, request.loaiHang, effective_min_qty
        )
        return results
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Unexpected error in /best-selling-products: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi hệ thống khi xử lý báo cáo mặt hàng bán chạy.",
        )