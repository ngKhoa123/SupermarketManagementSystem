from sqlalchemy.orm import Session
from sqlalchemy import text, exc as sqlalchemy_exc
from fastapi import HTTPException, status
from datetime import date
from typing import List, Optional, Dict, Any
import schemas # Import schemas

# --- Helper Function to execute SQL Functions ---
def execute_sql_function(db: Session, function_name: str, params: dict):
    """Hàm trợ giúp để gọi một SQL function và lấy kết quả."""
    param_string = ", ".join([f":{k}" for k in params.keys()])
    sql_query = text(f"SELECT {function_name}({param_string})")
    try:
        result = db.execute(
            sql_query, params
        ).scalar()
        return result
    except sqlalchemy_exc.ProgrammingError as e:
        print(f"ProgrammingError executing SQL function {function_name}: {e}")
        if "does not exist" in str(e).lower() or "isn't registered" in str(e).lower():
            raise HTTPException(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                detail=f"SQL function '{function_name}' không tồn tại.",
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi cú pháp hoặc tham số khi gọi function '{function_name}'. Chi tiết: {e}",
        )
    except Exception as e:
        print(f"Unexpected error executing SQL function {function_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi không xác định khi gọi function '{function_name}': {e}",
        )


# --- Helper Function to execute SQL Procedures using DBAPI cursor ---
# (Đây là hàm execute_sql_procedure bạn cung cấp, với một số chỉnh sửa nhỏ)
def execute_sql_procedure(db: Session, procedure_name: str, params: dict) -> List[Dict[str, Any]]:
    """
    Hàm trợ giúp để gọi một SQL procedure và lấy kết quả (nếu có),
    đảm bảo tiêu thụ tất cả các result set bằng DBAPI cursor.
    """
    # Chuyển đổi giá trị None thành chuỗi 'None' hoặc giá trị hợp lệ nếu cần cho procedure
    # Tuy nhiên, mysql-connector thường xử lý None Python thành NULL SQL
    param_values = tuple(params.values())
    placeholders = ', '.join(['%s'] * len(params)) # Placeholder cho mysql-connector
    sql_query = f"CALL {procedure_name}({placeholders})"

    # Sử dụng context manager để đảm bảo connection được đóng
    # và lấy raw connection (DBAPI)
    raw_connection = None
    dbapi_cursor = None
    results = []

    try:
        # Lấy connection engine gốc từ session
        engine_connection = db.get_bind()
        # Mở một connection DBAPI gốc
        raw_connection = engine_connection.raw_connection()
        dbapi_cursor = raw_connection.cursor(dictionary=True) # dictionary=True để lấy kết quả dạng dict

        # Gọi procedure bằng cursor DBAPI
        dbapi_cursor.callproc(procedure_name, list(params.values())) # Dùng list() cho tuple params

        # Lấy kết quả từ result set đầu tiên (nếu có)
        # stored_results() trả về một iterator các result set
        for result_set in dbapi_cursor.stored_results():
            results = result_set.fetchall() # Lấy tất cả dòng từ result set hiện tại
            # Chỉ xử lý result set đầu tiên theo logic thông thường của các procedure này
            break # Thoát sau khi xử lý result set đầu tiên

        # Không cần gọi nextset thủ công vì stored_results() đã xử lý việc đó

        # Commit nếu procedure đã thực hiện thay đổi và thành công
        # Lưu ý: Việc commit/rollback nên được quản lý bởi `get_db` dependency
        # Tránh commit/rollback thủ công ở đây trừ khi rất cần thiết.
        # raw_connection.commit() # Chỉ commit nếu thực sự cần

        return results # Trả về list các dictionary

    except sqlalchemy_exc.DatabaseError as e:
        print(f"DatabaseError executing SQL procedure {procedure_name}: {e}")
        # Không cần rollback ở đây vì get_db sẽ xử lý
        orig_error = getattr(e, 'orig', None)
        if orig_error and hasattr(orig_error, 'errno'):
            if orig_error.errno == 1644: # MySQL SIGNAL error code
                error_message = str(getattr(orig_error, 'msg', f"Lỗi từ procedure {procedure_name}."))
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error_message)
            elif orig_error.errno == 1305: # Procedure does not exist
                 raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=f"SQL procedure '{procedure_name}' không tồn tại.")
            elif "commands out of sync" in str(orig_error).lower():
                 print(f"Commands out of sync error for {procedure_name} with DBAPI handling.")
                 raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Lỗi đồng bộ hóa lệnh khi gọi procedure '{procedure_name}'.")
        # Check thêm lỗi "Procedure xxx does not exist" bằng string matching nếu errno không hoạt động
        elif "procedure" in str(e).lower() and "does not exist" in str(e).lower():
             raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=f"SQL procedure '{procedure_name}' không tồn tại.")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi database khi gọi procedure '{procedure_name}'. Chi tiết: {e}",
        ) from e
    except Exception as e:
        print(f"Unexpected error executing SQL procedure {procedure_name}: {e}")
        # Không cần rollback ở đây
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi không xác định khi gọi procedure '{procedure_name}': {e}",
        ) from e
    finally:
        # Đóng cursor và connection DBAPI gốc
        if dbapi_cursor:
            try:
                dbapi_cursor.close()
            except Exception as cur_close_err:
                print(f"Error closing DBAPI cursor for {procedure_name}: {cur_close_err}")
        if raw_connection:
            try:
                raw_connection.close()
            except Exception as conn_close_err:
                print(f"Error closing raw DBAPI connection for {procedure_name}: {conn_close_err}")


# --- Functions calling Functions (Giữ nguyên) ---

def get_total_revenue_by_time(db: Session, start_date: date, end_date: date) -> float:
    revenue = execute_sql_function(
        db,
        "TinhTongDoanhThuTheoThoiGian",
        {"startDate": start_date, "endDate": end_date},
    )
    if revenue is None:
        print(
            f"Warning: TinhTongDoanhThuTheoThoiGian returned NULL for {start_date} to {end_date}."
        )
        # Logic kiểm tra ngày đã có trong function SQL, không cần lặp lại ở đây trừ khi muốn custom message
        # if start_date > end_date:
        #     raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Ngày bắt đầu không thể sau ngày kết thúc.")
        return 0.0 # Trả về 0 nếu function SQL trả về NULL
    return float(revenue)

def get_product_stats_by_type_and_warehouse(
    db: Session, loai_hang: str, ma_kho: str
) -> str:
    result_string = execute_sql_function(
        db, "ThongKeSoLuongHangTheoLoaiVaKho", {"loaiHang": loai_hang, "maKho": ma_kho}
    )
    if result_string is None:
        print(
            f"Warning: ThongKeSoLuongHangTheoLoaiVaKho returned NULL for {loai_hang}, {ma_kho}."
        )
        # Giả sử NULL có nghĩa là có lỗi hoặc không tìm thấy
        # Hàm SQL nên trả về chuỗi lỗi cụ thể nếu có thể
        return "Lỗi không xác định hoặc không tìm thấy dữ liệu khi thực thi hàm thống kê."
    return str(result_string)

# --- Functions calling Procedures (Sử dụng helper execute_sql_procedure) ---

def execute_supplier_cost_report(
    db: Session, start_date: date, end_date: date, min_cost: float
) -> List[schemas.ThongKeNhapOutputRow]:
    """Gọi procedure ThongKeNhapHangTheoNhaCungCap."""
    effective_min_cost = max(min_cost or 0.0, 0.0) # Đảm bảo không âm
    raw_results = execute_sql_procedure(
        db,
        "ThongKeNhapHangTheoNhaCungCap",
        {
            "p_startDate": start_date,
            "p_endDate": end_date,
            "p_minCost": effective_min_cost # Khớp tên tham số procedure
        }
    )
    try:
        # Chuyển đổi list các dict sang list các Pydantic model
        return [schemas.ThongKeNhapOutputRow(**row) for row in raw_results]
    except Exception as pydantic_err:
        print(f"Error converting procedure result to Pydantic model (ThongKeNhapHangTheoNhaCungCap): {pydantic_err}")
        raise HTTPException(status_code=500, detail="Lỗi xử lý dữ liệu trả về từ báo cáo chi phí NCC.") from pydantic_err

def execute_best_selling_products_report(
    db: Session,
    start_date: date,
    end_date: date,
    loai_hang: Optional[str],
    min_qty: int,
) -> List[schemas.BestSellingProductsOutputRow]:
    """Gọi procedure ThongKeMatHangBanChay."""
    effective_min_qty = max(min_qty or 0, 0) # Đảm bảo không âm
    raw_results = execute_sql_procedure(
        db,
        "ThongKeMatHangBanChay",
        {
            "p_startDate": start_date,
            "p_endDate": end_date,
            "p_loaiHang": loai_hang, # Truyền None nếu loai_hang là None
            "p_minQty": effective_min_qty
        }
    )
    try:
        # Chuyển đổi list các dict sang list các Pydantic model
        return [schemas.BestSellingProductsOutputRow(**row) for row in raw_results]
    except Exception as pydantic_err:
        print(f"Error converting procedure result to Pydantic model (ThongKeMatHangBanChay): {pydantic_err}")
        raise HTTPException(status_code=500, detail="Lỗi xử lý dữ liệu trả về từ báo cáo bán chạy.") from pydantic_err