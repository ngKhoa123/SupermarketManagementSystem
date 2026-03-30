from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from fastapi.templating import Jinja2Templates
from database import get_db
import schemas
import repository.employee as employee_repo
from auth import get_current_user
from models import User,NhanVien, ConNguoi, Sdt, BanThoiGian, ToanThoiGian
from fastapi.security import HTTPBearer
from fastapi.responses import HTMLResponse

router = APIRouter(
    prefix="/employees",
    tags=["Nhân viên"],
    responses={405: {"description": "Method not allowed"}}
)
templates = Jinja2Templates(directory="templates")
security = HTTPBearer()

@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=schemas.ShowNhanVien,
    summary="Tạo nhân viên mới"
)
async def create_new_employee(
    request: schemas.NhanVienCreate, 
    db: Session = Depends(get_db),
    token: str = Depends(security)
):
    """
    Endpoint tạo nhân viên mới
    """
    try:
        new_employee = employee_repo.create_employee(db, request)
        return new_employee
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi server: {str(e)}"
        )

@router.put(
    "/{cccd}",
    response_model=schemas.ShowNhanVien,
    summary="Cập nhật thông tin nhân viên"
)
async def update_existing_employee(
    cccd: str, 
    request: schemas.NhanVienUpdate, 
    db: Session = Depends(get_db),
    token: str = Depends(security)
):
    """
    Endpoint cập nhật nhân viên
    """
    try:
        if not cccd.isdigit() or len(cccd) != 12:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="CCCD không hợp lệ, phải là 12 chữ số."
            )
        updated_employee = employee_repo.update_employee(db, cccd, request)
        return updated_employee
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi server: {str(e)}"
        )

@router.delete(
    "/{cccd}",
    status_code=status.HTTP_200_OK,
    response_model=schemas.StatusResponse,
    summary="Xóa nhân viên",
    dependencies=[Depends(security)]
)
def delete_employee_by_cccd(
    cccd: str, 
    db: Session = Depends(get_db),
    token: str = Depends(security)
):
    if not cccd.isdigit() or len(cccd) != 12:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CCCD không hợp lệ, phải là 12 chữ số.",
        )
    result = employee_repo.delete_employee(db, cccd)
    return result

@router.get(
    "/", 
    response_model=List[schemas.ShowNhanVien], 
    summary="Lấy danh sách nhân viên (API)"
)
def get_all_employees_list(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=200),
    sort_by: Optional[str] = Query(None, enum=["cccd", "name", "hoten", "start_date", "ngaybatdau"]),
    sort_dir: Optional[str] = Query("asc", enum=["asc", "desc"]),
    filter_name: Optional[str] = Query(None),
    filter_type: Optional[str] = Query(None, enum=["part_time", "ban_thoi_gian", "full_time", "toan_thoi_gian"]),
    db: Session = Depends(get_db),
):
    employees, total_count = employee_repo.get_all_employees(
        db,
        skip=skip,
        limit=limit,
        sort_by=sort_by,
        sort_dir=sort_dir,
        filter_name=filter_name,
        filter_type=filter_type,
    )
    return employees

@router.get(
    "/list",
    response_class=HTMLResponse,
    summary="Hiển thị danh sách nhân viên (HTML)"
)
async def get_employees_page(
    request: Request,
    filter_name: Optional[str] = Query(None),
    sort_by: Optional[str] = Query(None),
    sort_dir: Optional[str] = Query("asc"),
    filter_type: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    employees, total_count = employee_repo.get_all_employees(
        db=db,
        skip=skip,
        limit=limit,
        sort_by=sort_by,
        sort_dir=sort_dir,
        filter_name=filter_name,
        filter_type=filter_type
    )
    return templates.TemplateResponse(
        "employees.html",
        {
            "request": request,
            "employees": employees,
            "total_count": total_count
        }
    )

@router.post(
    "/list",
    response_class=HTMLResponse,
    summary="Xử lý thêm nhân viên mới từ form (HTML)"
)
async def create_employee_from_form(
    request: Request,  # Thêm Request để truyền vào template
    employee_data: schemas.NhanVienCreate,  # Dữ liệu nhân viên từ body
    db: Session = Depends(get_db),
    token: str = Depends(security)
):
    try:
        new_employee = employee_repo.create_employee(db, employee_data)
        employees, total_count = employee_repo.get_all_employees(db)
        return templates.TemplateResponse(
            "employees.html",
            {
                "request": request,  # Truyền đúng Request vào template
                "employees": employees,
                "total_count": total_count,
                "message": "Thêm nhân viên thành công!"
            }
        )
    except HTTPException as e:
        return templates.TemplateResponse(
            "employee_form.html",
            {
                "request": request,  # Truyền đúng Request vào template
                "error": e.detail
            }
        )
    

@router.get(
    "/check-cccd/{cccd}",
    response_model=dict,
    summary="Kiểm tra CCCD có tồn tại không"
)
async def check_cccd(
    cccd: str,
    db: Session = Depends(get_db),
    token: str = Depends(security)
):
    if not cccd.isdigit() or len(cccd) != 12:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CCCD không hợp lệ, phải là 12 chữ số."
        )
    exists = employee_repo.check_cccd_exists(db, cccd)
    return {"exists": exists}

@router.get(
    "/check-sdt/{sdt}",
    response_model=dict,
    summary="Kiểm tra SĐT có tồn tại không"
)
async def check_sdt(
    sdt: str,
    db: Session = Depends(get_db),
    token: str = Depends(security)
):
    if not sdt.isdigit() or len(sdt) != 10 or not sdt.startswith("0"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số điện thoại không hợp lệ, phải là 10 chữ số và bắt đầu bằng 0."
        )
    exists = employee_repo.check_sdt_exists(db, sdt)
    return {"exists": exists}


@router.get(
    "/{cccd}",
    response_model=schemas.ShowNhanVien,
    summary="Lấy thông tin nhân viên theo CCCD"
)
async def get_employee(
    cccd: str,
    db: Session = Depends(get_db),
    token: str = Depends(security)
):
    try:
        if not cccd.isdigit() or len(cccd) != 12:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="CCCD không hợp lệ, phải là 12 chữ số."
            )
        employee = employee_repo.get_employee_by_cccd(db, cccd)
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Không tìm thấy nhân viên với CCCD này."
            )
        # Kiểm tra dữ liệu trước khi trả về
        if not hasattr(employee.con_nguoi, 'sdt'):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Dữ liệu không đầy đủ: không tìm thấy thông tin số điện thoại."
            )
        return employee
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi server: {str(e)}"
        )
        


@router.put(
    "/{cccd}",
    response_model=schemas.ShowNhanVien,
    summary="Cập nhật thông tin nhân viên"
)
async def update_employee(
    cccd: str,
    employee_update: schemas.NhanVienUpdate,
    db: Session = Depends(get_db),
    token: str = Depends(security)
):
    try:
        # Kiểm tra CCCD hợp lệ
        if not cccd.isdigit() or len(cccd) != 12:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="CCCD không hợp lệ, phải là 12 chữ số."
            )

        # Lấy nhân viên hiện tại
        employee = employee_repo.get_employee_by_cccd(db, cccd)
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Không tìm thấy nhân viên với CCCD này."
            )

        # Cập nhật thông tin con_nguoi
        if employee_update.con_nguoi_update:
            con_nguoi_data = employee_update.con_nguoi_update.dict(exclude_unset=True)
            for key, value in con_nguoi_data.items():
                setattr(employee.con_nguoi, key, value)

        # Xử lý số điện thoại (sdt_remove và sdt_add)
        if employee_update.sdt_remove:
            # Xóa số điện thoại cũ
            for sdt in employee_update.sdt_remove:
                db.query(Sdt).filter(
                    Sdt.CCCD == employee.CCCD,
                    Sdt.sđt == sdt
                ).delete()

        if employee_update.sdt_add:
            # Thêm số điện thoại mới
            for sdt in employee_update.sdt_add:
                new_sdt = Sdt(
                    CCCD=employee.CCCD,
                    sđt=sdt.sđt
                )
                db.add(new_sdt)

        # Cập nhật các trường khác của NhanVien
        employee_data = employee_update.dict(exclude={"con_nguoi_update", "sdt_add", "sdt_remove", "ban_thoi_gian_update", "toan_thoi_gian_update"}, exclude_unset=True)
        for key, value in employee_data.items():
            setattr(employee, key, value)

        # Cập nhật thông tin Bán Thời Gian hoặc Toàn Thời Gian
        if employee_update.ban_thoi_gian_update and employee.ban_thoi_gian_info:
            ban_thoi_gian_data = employee_update.ban_thoi_gian_update.dict(exclude_unset=True)
            for key, value in ban_thoi_gian_data.items():
                setattr(employee.ban_thoi_gian_info, key, value)

        if employee_update.toan_thoi_gian_update and employee.toan_thoi_gian_info:
            toan_thoi_gian_data = employee_update.toan_thoi_gian_update.dict(exclude_unset=True)
            for key, value in toan_thoi_gian_data.items():
                setattr(employee.toan_thoi_gian_info, key, value)

        # Lưu thay đổi
        db.commit()
        db.refresh(employee)
        return employee

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi server: {str(e)}"
        )

@router.get("/employee_edit", response_class=HTMLResponse)
async def edit_employee_form(request: Request):
    return templates.TemplateResponse("employee_edit.html", {"request": request})