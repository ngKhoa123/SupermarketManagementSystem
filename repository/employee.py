from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import func, or_, and_
from fastapi import HTTPException, status
from models import NhanVien, ConNguoi, Sdt, BanThoiGian, ToanThoiGian
from schemas import NhanVienCreate, NhanVienUpdate, SdtCreate
from typing import List, Optional

def check_cccd_exists(db: Session, cccd: str) -> bool:
    return db.query(ConNguoi).filter(ConNguoi.CCCD == cccd).first() is not None

def check_sdt_exists(db: Session, sdt: str, exclude_cccd: Optional[str] = None) -> bool:
    query = db.query(Sdt).filter(Sdt.sđt == sdt)
    if exclude_cccd:
        query = query.filter(Sdt.CCCD != exclude_cccd)
    return query.first() is not None

def check_related_cccd_exist(
    db: Session, cccd: Optional[str], model: type, field_name: str
):
    if cccd and not db.query(model).filter(model.CCCD == cccd).first():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{field_name} với CCCD {cccd} không tồn tại.",
        )

def get_person_name(db: Session, cccd: Optional[str]) -> Optional[str]:
    if not cccd:
        return None
    person = db.query(ConNguoi.Họ_tên).filter(ConNguoi.CCCD == cccd).scalar()
    return person if person else None

def create_employee(db: Session, employee: NhanVienCreate):
    if check_cccd_exists(db, employee.con_nguoi.CCCD):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Nhân viên với CCCD {employee.con_nguoi.CCCD} đã tồn tại."
        )

    db_con_nguoi = ConNguoi(
        CCCD=employee.con_nguoi.CCCD,
        Họ_tên=employee.con_nguoi.Họ_tên,
        Giới_tính=employee.con_nguoi.Giới_tính,
        Ngày_sinh=employee.con_nguoi.Ngày_sinh
    )
    db.add(db_con_nguoi)
    db.commit()

    db_nhan_vien = NhanVien(
        CCCD=employee.con_nguoi.CCCD,
        Ngày_bắt_đầu=employee.Ngày_bắt_đầu,
        Email=employee.Email,
        CCCD_người_giám_sát=employee.CCCD_người_giám_sát
    )
    db.add(db_nhan_vien)
    db.commit()

    for sdt in employee.sdt_list:
        if check_sdt_exists(db, sdt.sđt):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Số điện thoại {sdt.sđt} đã được sử dụng bởi người khác."
            )

    for sdt in employee.sdt_list:
        db_sdt = Sdt(CCCD=employee.con_nguoi.CCCD, sđt=sdt.sđt)
        db.add(db_sdt)

    if employee.ban_thoi_gian:
        db_ban_thoi_gian = BanThoiGian(
            CCCD=employee.con_nguoi.CCCD,
            Lương_giờ=employee.ban_thoi_gian.Lương_giờ,
            Hợp_đồng_thời_vụ=employee.ban_thoi_gian.Hợp_đồng_thời_vụ
        )
        db.add(db_ban_thoi_gian)
    elif employee.toan_thoi_gian:
        db_toan_thoi_gian = ToanThoiGian(
            CCCD=employee.con_nguoi.CCCD,
            Lương_cơ_bản=employee.toan_thoi_gian.Lương_cơ_bản,
            Trợ_cấp=employee.toan_thoi_gian.Trợ_cấp,
            Bảo_hiểm=employee.toan_thoi_gian.Bảo_hiểm
        )
        db.add(db_toan_thoi_gian)

    db.commit()
    # Làm mới db_nhan_vien để đảm bảo thông tin ban_thoi_gian_info hoặc toan_thoi_gian_info được tải
    db.refresh(db_nhan_vien, attribute_names=["ban_thoi_gian_info", "toan_thoi_gian_info"])
    return db_nhan_vien

def get_employee_by_cccd(db: Session, cccd: str):
    employee = (
        db.query(NhanVien)
        .options(
            joinedload(NhanVien.con_nguoi).selectinload(ConNguoi.sdt),
            joinedload(NhanVien.ban_thoi_gian_info),
            joinedload(NhanVien.toan_thoi_gian_info)
        )
        .filter(NhanVien.CCCD == cccd)
        .first()
    )

    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy nhân viên với CCCD {cccd}",
        )

    employee.ten_nguoi_giam_sat = get_person_name(db, employee.CCCD_người_giám_sát)

    return employee

def get_all_employees(db: Session, skip: int = 0, limit: int = 100, sort_by: str = None, sort_dir: str = "asc", filter_name: str = None, filter_type: str = None):
    query = (
        db.query(NhanVien)
        .join(ConNguoi, NhanVien.CCCD == ConNguoi.CCCD)
        .options(
            joinedload(NhanVien.con_nguoi),
            joinedload(NhanVien.ban_thoi_gian_info),
            joinedload(NhanVien.toan_thoi_gian_info)
        )
    )
    
    if filter_name:
        query = query.filter(ConNguoi.Họ_tên.ilike(f"%{filter_name}%"))
    
    if filter_type:
        if filter_type in ["part_time", "ban_thoi_gian"]:
            query = query.join(BanThoiGian, NhanVien.CCCD == BanThoiGian.CCCD, isouter=True)
            query = query.filter(BanThoiGian.CCCD.isnot(None))
        elif filter_type in ["full_time", "toan_thoi_gian"]:
            query = query.join(ToanThoiGian, NhanVien.CCCD == ToanThoiGian.CCCD, isouter=True)
            query = query.filter(ToanThoiGian.CCCD.isnot(None))
    
    if sort_by:
        if sort_by in ["cccd", "name", "hoten"]:
            if sort_by in ["name", "hoten"]:
                query = query.order_by(getattr(ConNguoi.Họ_tên, sort_dir)())
            else:
                query = query.order_by(getattr(NhanVien.CCCD, sort_dir)())
        elif sort_by in ["start_date", "ngaybatdau"]:
            query = query.order_by(getattr(NhanVien.Ngày_bắt_đầu, sort_dir)())
    
    total_count = query.count()
    employees = query.offset(skip).limit(limit).all()
    
    for employee in employees:
        employee.ten_nguoi_giam_sat = get_person_name(db, employee.CCCD_người_giám_sát)
    
    return employees, total_count

def update_employee(db: Session, cccd: str, request: NhanVienUpdate):
    # Truy vấn nhân viên với các mối quan hệ con_nguoi.sdt
    db_employee = db.query(NhanVien).options(
        joinedload(NhanVien.con_nguoi).selectinload(ConNguoi.sdt),  # Sửa để truy vấn con_nguoi.sdt
        joinedload(NhanVien.ban_thoi_gian_info),
        joinedload(NhanVien.toan_thoi_gian_info)
    ).filter(NhanVien.CCCD == cccd).first()

    if not db_employee:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Không tìm thấy nhân viên với CCCD {cccd}")

    db_con_nguoi = db.query(ConNguoi).filter(ConNguoi.CCCD == cccd).first()
    if not db_con_nguoi:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Dữ liệu không nhất quán cho CCCD {cccd}")

    try:
        update_data_nv = request.model_dump(
            exclude={'con_nguoi_update', 'sdt_add', 'sdt_remove', 'ban_thoi_gian_update', 'toan_thoi_gian_update'},
            exclude_unset=True
        )
    except AttributeError:
        update_data_nv = request.dict(
            exclude={'con_nguoi_update', 'sdt_add', 'sdt_remove', 'ban_thoi_gian_update', 'toan_thoi_gian_update'},
            exclude_unset=True
        )

    if update_data_nv.get("CCCD_người_giám_sát"):
        check_related_cccd_exist(db, update_data_nv["CCCD_người_giám_sát"], NhanVien, "Người giám sát")

    for key, value in update_data_nv.items():
        setattr(db_employee, key, value)

    if request.con_nguoi_update:
        try:
            update_data_cn = request.con_nguoi_update.model_dump(exclude_unset=True)
        except AttributeError:
            update_data_cn = request.con_nguoi_update.dict(exclude_unset=True)

        for key, value in update_data_cn.items():
            setattr(db_con_nguoi, key, value)

    if request.sdt_remove:
        db.query(Sdt).filter(Sdt.CCCD == cccd, Sdt.sđt.in_(request.sdt_remove)).delete(synchronize_session=False)

    if request.sdt_add:
        # Truy cập số điện thoại từ db_employee.con_nguoi.sdt
        current_sdts = {s.sđt for s in db_employee.con_nguoi.sdt} if db_employee.con_nguoi.sdt else set()
        new_sdts_to_check = [s.sđt for s in request.sdt_add]
        existing_in_others = db.query(Sdt.sđt).filter(Sdt.CCCD != cccd, Sdt.sđt.in_(new_sdts_to_check)).all()
        if existing_in_others:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Số điện thoại {existing_in_others[0][0]} đã được người khác sử dụng.")

        for sdt_req in request.sdt_add:
            if sdt_req.sđt not in current_sdts:
                try:
                    db_sdt_new = Sdt(CCCD=cccd, **sdt_req.model_dump())
                except AttributeError:
                    db_sdt_new = Sdt(CCCD=cccd, **sdt_req.dict())
                db.add(db_sdt_new)

    if request.ban_thoi_gian_update:
        if db_employee.ban_thoi_gian_info:
            try:
                update_data_btg = request.ban_thoi_gian_update.model_dump(exclude_unset=True)
            except AttributeError:
                update_data_btg = request.ban_thoi_gian_update.dict(exclude_unset=True)

            for key, value in update_data_btg.items():
                setattr(db_employee.ban_thoi_gian_info, key, value)
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Nhân viên không phải Bán thời gian.")

    if request.toan_thoi_gian_update:
        if db_employee.toan_thoi_gian_info:
            try:
                update_data_ttg = request.toan_thoi_gian_update.model_dump(exclude_unset=True)
            except AttributeError:
                update_data_ttg = request.toan_thoi_gian_update.dict(exclude_unset=True)

            for key, value in update_data_ttg.items():
                setattr(db_employee.toan_thoi_gian_info, key, value)
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Nhân viên không phải Toàn thời gian.")

    try:
        db.commit()
        updated_nv = get_employee_by_cccd(db, cccd)
        return updated_nv
    except Exception as e:
        db.rollback()
        print(f"Error updating employee {cccd}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi khi cập nhật nhân viên.",
        )

def delete_employee(db: Session, cccd: str):
    # Truy vấn nhân viên và con người tương ứng
    db_con_nguoi = db.query(ConNguoi).filter(ConNguoi.CCCD == cccd).first()
    if not db_con_nguoi:
        db_employee_only = db.query(NhanVien.CCCD).filter(NhanVien.CCCD == cccd).first()
        if not db_employee_only:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Không tìm thấy nhân viên hoặc người với CCCD {cccd}")
        else:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Dữ liệu không nhất quán: Tìm thấy Nhân viên nhưng không tìm thấy Con người với CCCD {cccd}")

    try:
        # Import các model liên quan
        from models import QuanLyBoi, HoaDon, Sdt, BanThoiGian, ToanThoiGian

        # 1. Đặt CCCD_nhân_viên trong Hóa_đơn thành NULL
        # (Cột CCCD_nhân_viên trong Hóa_đơn cho phép NULL và có ondelete="SET NULL")
        db.query(HoaDon).filter(HoaDon.CCCD_nhân_viên == cccd).update(
            {HoaDon.CCCD_nhân_viên: None},
            synchronize_session=False
        )

        # 2. Xóa các bản ghi trong Quản_lý_bởi liên quan đến nhân viên
        # (vì CCCD là khóa chính, không thể đặt thành NULL)
        db.query(QuanLyBoi).filter(QuanLyBoi.CCCD == cccd).delete(synchronize_session=False)

        # 3. Xóa các bản ghi liên quan khác
        # Xóa số điện thoại (Sdt)
        db.query(Sdt).filter(Sdt.CCCD == cccd).delete(synchronize_session=False)

        # Xóa thông tin Bán thời gian hoặc Toàn thời gian (nếu có)
        db.query(BanThoiGian).filter(BanThoiGian.CCCD == cccd).delete(synchronize_session=False)
        db.query(ToanThoiGian).filter(ToanThoiGian.CCCD == cccd).delete(synchronize_session=False)

        # 4. Xóa nhân viên và con người
        db.delete(db_con_nguoi)
        db.commit()
        return {"status": "success", "message": f"Đã xóa nhân viên với CCCD {cccd}"}

    except Exception as e:
        db.rollback()
        print(f"Error deleting employee {cccd}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi khi xóa nhân viên: {str(e)}",
        )