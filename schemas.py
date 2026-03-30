# -*- coding: utf-8 -*-
from pydantic import BaseModel, Field, validator, EmailStr
from typing import List, Optional
from datetime import date, datetime
import re
import enum

# ===== Định nghĩa Enum =====
class HinhThucThanhToanSchemaEnum(str, enum.Enum):
    CHUYEN_KHOAN_TRUOC = "Chuyển khoản trước"
    CHUYEN_KHOAN_SAU = "Chuyển khoản sau"
    TIEN_MAT = "Tiền mặt"

# --- Schemas for ConNguoi ---
class ConNguoiBase(BaseModel):
    CCCD: str = Field(..., min_length=12, max_length=12, description="Căn cước công dân (12 số)")
    Họ_tên: str = Field(..., min_length=1, max_length=999)
    Giới_tính: Optional[str] = Field(None, pattern="^(M|F)$")
    Ngày_sinh: Optional[date] = None

    @validator("CCCD")
    def cccd_must_be_numeric(cls, v):
        if not v.isdigit():
            raise ValueError("CCCD phải là chuỗi 12 chữ số")
        return v

class ConNguoiCreate(ConNguoiBase):
    pass

class ConNguoiUpdate(BaseModel):
    Họ_tên: Optional[str] = Field(None, min_length=1, max_length=999)
    Giới_tính: Optional[str] = Field(None, pattern="^(M|F)$")
    Ngày_sinh: Optional[date] = None

class ConNguoiInDB(ConNguoiBase):
    class Config:
        from_attributes = True

# --- Schemas for Sdt ---
class SdtBase(BaseModel):
    sđt: str = Field(..., min_length=10, max_length=10, description="Số điện thoại (10 số)")
    
    @validator("sđt")
    def sdt_must_be_numeric_and_start_with_0(cls, v):
        if not v.isdigit():
            raise ValueError("Số điện thoại phải là chuỗi 10 chữ số")
        if not v.startswith("0"):
            raise ValueError("Số điện thoại phải bắt đầu bằng số 0")
        return v

class SdtCreate(SdtBase):
    pass

class SdtInDB(SdtBase):
    CCCD: str
    class Config:
        from_attributes = True

# --- Schemas for NhanVien ---
class NhanVienBase(BaseModel):
    Ngày_bắt_đầu: Optional[date] = None
    Email: Optional[EmailStr] = None
    CCCD_giám_đốc: Optional[str] = Field(None, min_length=12, max_length=12)
    CCCD_người_giám_sát: Optional[str] = Field(None, min_length=12, max_length=12)

class BanThoiGianCreate(BaseModel):
    Lương_giờ: Optional[float] = Field(None, gt=0)
    Hợp_đồng_thời_vụ: Optional[str] = None

class ToanThoiGianCreate(BaseModel):
    Lương_cơ_bản: Optional[float] = Field(None, gt=0)
    Trợ_cấp: Optional[float] = Field(None, ge=0)
    Bảo_hiểm: Optional[str] = Field(None, max_length=10)

class NhanVienCreate(NhanVienBase):
    con_nguoi: ConNguoiCreate
    sdt_list: List[SdtCreate] = []
    ban_thoi_gian: Optional[BanThoiGianCreate] = None
    toan_thoi_gian: Optional[ToanThoiGianCreate] = None

    @validator("CCCD_giám_đốc", "CCCD_người_giám_sát", pre=True, always=True)
    def check_cccd_format(cls, v):
        if v is not None:
            if not v.isdigit() or len(v) != 12:
                raise ValueError("CCCD giám đốc/người giám sát phải là chuỗi 12 chữ số")
        return v

    @validator("toan_thoi_gian", always=True)
    def check_employee_type(cls, v, values):
        if v and values.get("ban_thoi_gian"):
            raise ValueError("Chỉ chọn một loại nhân viên: Bán thời gian hoặc Toàn thời gian")
        return v

class BanThoiGianUpdate(BanThoiGianCreate):
    pass

class ToanThoiGianUpdate(ToanThoiGianCreate):
    pass

class NhanVienUpdate(NhanVienBase):
    con_nguoi_update: Optional[ConNguoiUpdate] = None
    sdt_add: List[SdtCreate] = []
    sdt_remove: List[str] = []
    ban_thoi_gian_update: Optional[BanThoiGianUpdate] = None
    toan_thoi_gian_update: Optional[ToanThoiGianUpdate] = None

class ShowBanThoiGian(BaseModel):
    Lương_giờ: Optional[float] = None
    Hợp_đồng_thời_vụ: Optional[str] = None
    class Config:
        from_attributes = True

class ShowToanThoiGian(BaseModel):
    Lương_cơ_bản: Optional[float] = None
    Trợ_cấp: Optional[float] = None
    Bảo_hiểm: Optional[str] = None
    class Config:
        from_attributes = True

class ShowNhanVien(NhanVienBase):
    CCCD: str
    con_nguoi: ConNguoiInDB
    sdt: List[SdtInDB] = []
    ban_thoi_gian_info: Optional[ShowBanThoiGian] = None
    toan_thoi_gian_info: Optional[ShowToanThoiGian] = None
    ten_nguoi_giam_sat: Optional[str] = None
    ten_giam_doc: Optional[str] = None
    class Config:
        from_attributes = True

# --- Schemas for HangHoa ---
class HangHoaBase(BaseModel):
    Loại: Optional[str] = Field(None, max_length=99)
    Tên: str = Field(..., max_length=99)
    Hàng_tồn_kho: Optional[int] = Field(None, ge=0)  # Thêm cột Hàng_tồn_kho
    Cách_bán: Optional[str] = Field(None, max_length=99)
    Giá: Optional[float] = Field(None, gt=0)

class HangHoaCreate(HangHoaBase):
    Mã_hàng: str = Field(..., max_length=99, description="Mã hàng hóa unique")

class HangHoaUpdate(BaseModel):
    Loại: Optional[str] = Field(None, max_length=99)
    Tên: Optional[str] = Field(None, max_length=99)
    Hàng_tồn_kho: Optional[int] = Field(None, ge=0)  # Thêm cột Hàng_tồn_kho
    Cách_bán: Optional[str] = Field(None, max_length=99)
    Giá: Optional[float] = Field(None, gt=0)

class ShowHangHoa(HangHoaBase):
    Mã_hàng: str
    class Config:
        from_attributes = True

# --- Schemas for HoaDon ---
class ChuaThongTinBase(BaseModel):
    Mã_hàng: str = Field(..., max_length=99)
    Số_lượng: int = Field(..., gt=0)

class ChuaThongTinInDB(ChuaThongTinBase):
    hang_hoa: Optional[ShowHangHoa] = None
    class Config:
        from_attributes = True

class HoaDonBase(BaseModel):
    CCCD_nhân_viên: str = Field(..., min_length=12, max_length=12)
    CCCD_khách: Optional[str] = Field(None, min_length=12, max_length=12)
    Tên_khách: str = Field(..., max_length=99)
    Giá: float = Field(0.0, ge=0)
    Ưu_đãi: int = Field(0, ge=0)  # Thêm cột Ưu_đãi
    Ngay_lap_HD: Optional[datetime] = None

class HoaDonCreate(HoaDonBase):
    chi_tiet_hoa_don: List[ChuaThongTinBase] = Field(..., min_items=1)

class ShowHoaDon(HoaDonBase):
    Mã_HĐ: str
    nhan_vien_lap: Optional[ShowNhanVien] = None
    khach_hang_lap: Optional[ConNguoiInDB] = None
    chi_tiet_hoa_don: List[ChuaThongTinInDB] = []
    class Config:
        from_attributes = True

# --- Schemas for Thuoc (thay thế HangCuaDon) ---
class ThuocBase(BaseModel):
    Tọa_độ: str = Field(..., max_length=256)  # Giữ Tọa_độ là chuỗi, không liên kết với DiaChi
    Mã_hàng: str = Field(..., max_length=99)
    Số_lượng: int = Field(..., gt=0)
    Khoảng_cách: Optional[float] = Field(None, ge=0)

class ThuocCreate(ThuocBase):
    pass

class ThuocInDB(ThuocBase):
    Mã_đơn: str
    hang_hoa: Optional[ShowHangHoa] = None
    class Config:
        from_attributes = True

# --- Schemas for HoaDonQuaMang ---
class HoaDonQuaMangBase(BaseModel):
    Hình_thức_thanh_toán: HinhThucThanhToanSchemaEnum
    Ghi_chú: Optional[str] = None
    CCCD_khách: str = Field(..., min_length=12, max_length=12)
    Giá: float = Field(0.0, ge=0)
    Ưu_đãi: int = Field(0, ge=0)  # Thêm cột Ưu_đãi
    Ngay_dat_hang: Optional[datetime] = None

class HoaDonQuaMangCreate(HoaDonQuaMangBase):
    chi_tiet_don_hang: List[ThuocCreate] = Field(..., min_items=1)  # Sử dụng Thuoc thay vì HangCuaDon

class ShowHoaDonQuaMang(HoaDonQuaMangBase):
    Mã_đơn: str
    khach_hang: Optional[ConNguoiInDB] = None
    chi_tiet_don_hang: List[ThuocInDB] = []
    class Config:
        from_attributes = True

# --- Schemas for Reports ---
class DoanhThuInput(BaseModel):
    startDate: date
    endDate: date

    @validator("endDate")
    def end_date_cannot_be_before_start_date(cls, v, values):
        if "startDate" in values and v < values["startDate"]:
            raise ValueError("Ngày kết thúc không được trước ngày bắt đầu")
        return v

class ThongKeKhoInput(BaseModel):  # Có thể xem xét xóa nếu không sử dụng
    loaiHang: str = Field(..., min_length=1)
    maKho: str = Field(..., min_length=1)

class ThongKeNhapInput(DoanhThuInput):
    minCost: Optional[float] = Field(0.0, ge=0, description="Ngưỡng chi phí tối thiểu để hiển thị (mặc định 0)")

class ThongKeNhapOutputRow(BaseModel):
    Ma_NCC: str
    Ten_NCC: Optional[str] = None
    So_lo_da_nhap: int
    Tong_chi_phi: float
    class Config:
        from_attributes = True

class BestSellingProductsInput(DoanhThuInput):
    loaiHang: Optional[str] = Field(None, min_length=1, description="Lọc theo loại hàng (bỏ qua nếu NULL)")
    minQty: Optional[int] = Field(0, ge=0, description="Ngưỡng số lượng bán tối thiểu để hiển thị (mặc định 0)")

class BestSellingProductsOutputRow(BaseModel):
    Mã_hàng: str
    Tên: Optional[str] = None
    Loại: Optional[str] = None
    Tong_so_luong: int
    Doanh_thu: float
    class Config:
        from_attributes = True

# --- Generic Response Schema ---
class StatusResponse(BaseModel):
    status: str
    message: Optional[str] = None