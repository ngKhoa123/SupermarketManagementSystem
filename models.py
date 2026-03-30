# -*- coding: utf-8 -*-
from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Text,
    PrimaryKeyConstraint,
    UniqueConstraint,
    ForeignKeyConstraint,
)
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

# --- Bảng users ---
class User(Base):
    __tablename__ = "users"
    __table_args__ = {"extend_existing": True}
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255))
    hashed_password = Column(String(128), nullable=False)
    role = Column(String(30), default="sManager")

# --- Bảng Con_người ---
class ConNguoi(Base):
    __tablename__ = "Con_người"
    __table_args__ = {"extend_existing": True}
    CCCD = Column(String(12), primary_key=True, index=True)
    Giới_tính = Column(String(1))  # F hoặc M
    Ngày_sinh = Column(Date)
    Họ_tên = Column(String(999), nullable=False)
    sdt = relationship("Sdt", back_populates="con_nguoi", cascade="all, delete-orphan")
    khach_hang = relationship("KhachHang", back_populates="con_nguoi", uselist=False, cascade="all, delete-orphan")
    nhan_vien = relationship("NhanVien", back_populates="con_nguoi", uselist=False, cascade="all, delete-orphan")
    giam_doc = relationship("GiamDoc", back_populates="con_nguoi", uselist=False, cascade="all, delete-orphan")

# --- Bảng Sdt ---
class Sdt(Base):
    __tablename__ = "Sđt"
    __table_args__ = (
        PrimaryKeyConstraint("CCCD", "sđt", name="pk_sdt"),
        UniqueConstraint("sđt", name="uq_sdt_sdt"),
        {"extend_existing": True}
    )
    CCCD = Column(String(12), ForeignKey("Con_người.CCCD", onupdate="CASCADE", ondelete="CASCADE"))
    sđt = Column(String(10))
    con_nguoi = relationship("ConNguoi", back_populates="sdt")

# --- Bảng Giám_đốc ---
class GiamDoc(Base):
    __tablename__ = "Giám_đốc"
    __table_args__ = {"extend_existing": True}
    CCCD = Column(String(12), ForeignKey("Con_người.CCCD", onupdate="CASCADE", ondelete="CASCADE"), primary_key=True)
    Ngày_bổ_nhiệm = Column(Date)
    con_nguoi = relationship("ConNguoi", back_populates="giam_doc")
    nhan_vien_quan_ly = relationship("NhanVien", foreign_keys="NhanVien.CCCD_giám_đốc", back_populates="giam_doc_quan_ly")
    hop_dong_ky = relationship("HopDong", back_populates="giam_doc_ky")

# --- Bảng Khách_hàng ---
class KhachHang(Base):
    __tablename__ = "Khách_hàng"
    __table_args__ = {"extend_existing": True}
    CCCD = Column(String(12), ForeignKey("Con_người.CCCD", onupdate="CASCADE", ondelete="CASCADE"), primary_key=True)
    # Tổng_chi_tiêu = Column(Float, default=0.0)
    con_nguoi = relationship("ConNguoi", back_populates="khach_hang")
    the_kh = relationship("TheKH", back_populates="khach_hang", cascade="all, delete-orphan")
    hoa_don = relationship("HoaDon", foreign_keys="HoaDon.CCCD_khách", back_populates="khach_hang_lap")
    hoa_don_qua_mang = relationship("HoaDonQuaMang", back_populates="khach_hang", cascade="all, delete-orphan")

# --- Bảng Nhân_viên ---
class NhanVien(Base):
    __tablename__ = "Nhân_viên"
    __table_args__ = {"extend_existing": True}
    CCCD = Column(String(12), ForeignKey("Con_người.CCCD", onupdate="CASCADE", ondelete="CASCADE"), primary_key=True)
    Ngày_bắt_đầu = Column(Date)
    Email = Column(String(99))
    CCCD_giám_đốc = Column(String(12), ForeignKey("Giám_đốc.CCCD", name="fk_nv_gd", onupdate="CASCADE", ondelete="SET NULL"))
    CCCD_người_giám_sát = Column(String(12), ForeignKey("Toàn_thời_gian.CCCD", name="fk_nv_ngs", onupdate="CASCADE", ondelete="SET NULL"))
    con_nguoi = relationship("ConNguoi", back_populates="nhan_vien")
    giam_doc_quan_ly = relationship("GiamDoc", foreign_keys=[CCCD_giám_đốc], back_populates="nhan_vien_quan_ly")
    nguoi_giam_sat = relationship("ToanThoiGian", foreign_keys=[CCCD_người_giám_sát], back_populates="nhan_vien_duoc_giam_sat")
    ban_thoi_gian_info = relationship("BanThoiGian", foreign_keys="BanThoiGian.CCCD", back_populates="nhan_vien_info", uselist=False, cascade="all, delete-orphan")
    toan_thoi_gian_info = relationship("ToanThoiGian", foreign_keys="ToanThoiGian.CCCD", back_populates="nhan_vien_info", uselist=False, cascade="all, delete-orphan")
    hoa_don_lap = relationship("HoaDon", foreign_keys="HoaDon.CCCD_nhân_viên", back_populates="nhan_vien_lap")
    kho_quan_ly = relationship("QuanLyBoi", back_populates="nhan_vien")

# --- Bảng Bán_thời_gian ---
class BanThoiGian(Base):
    __tablename__ = "Bán_thời_gian"
    __table_args__ = {"extend_existing": True}
    CCCD = Column(String(12), ForeignKey("Nhân_viên.CCCD", onupdate="CASCADE", ondelete="CASCADE"), primary_key=True)
    Lương_giờ = Column(Float)
    Hợp_đồng_thời_vụ = Column(String(99))
    nhan_vien_info = relationship("NhanVien", foreign_keys=[CCCD], back_populates="ban_thoi_gian_info")

# --- Bảng Toàn_thời_gian ---
class ToanThoiGian(Base):
    __tablename__ = "Toàn_thời_gian"
    __table_args__ = {"extend_existing": True}
    CCCD = Column(String(12), ForeignKey("Nhân_viên.CCCD", onupdate="CASCADE", ondelete="CASCADE"), primary_key=True)
    Lương_cơ_bản = Column(Float)
    Trợ_cấp = Column(Float)
    Bảo_hiểm = Column(String(10))
    nhan_vien_info = relationship("NhanVien", foreign_keys=[CCCD], back_populates="toan_thoi_gian_info")
    nhan_vien_duoc_giam_sat = relationship("NhanVien", foreign_keys="NhanVien.CCCD_người_giám_sát", back_populates="nguoi_giam_sat")

# --- Bảng Đối_tác ---
class DoiTac(Base):
    __tablename__ = "Đối_tác"
    __table_args__ = {"extend_existing": True}
    Tên = Column(String(99), primary_key=True)
    Mặt_hàng = Column(String(99))
    hop_dong = relationship("HopDong", back_populates="doi_tac", cascade="all, delete-orphan")

# --- Bảng Hợp_đồng ---
class HopDong(Base):
    __tablename__ = "Hợp_đồng"
    __table_args__ = {"extend_existing": True}
    Mã_hợp_đồng = Column(String(99), primary_key=True)
    Giá_trị = Column(Float)
    Điều_khoản = Column(Text)
    Ngày_bắt_đầu = Column(Date)
    Ngày_kết_thúc = Column(Date)
    Tên_thương_hiệu = Column(String(99), ForeignKey("Đối_tác.Tên", onupdate="CASCADE", ondelete="CASCADE"))
    CCCD_giám_đốc_ký = Column(String(12), ForeignKey("Giám_đốc.CCCD", onupdate="CASCADE", ondelete="SET NULL"))
    doi_tac = relationship("DoiTac", back_populates="hop_dong")
    giam_doc_ky = relationship("GiamDoc", foreign_keys=[CCCD_giám_đốc_ký], back_populates="hop_dong_ky")

# --- Bảng Nhà_cung_cấp ---
class NhaCungCap(Base):
    __tablename__ = "Nhà_cung_cấp"
    __table_args__ = {"extend_existing": True}
    Mã_nhà_cung_cấp = Column(String(99), primary_key=True)
    Email = Column(String(99))
    Tên = Column(String(99))
    dia_chi = relationship("DiaChiNhaCungCap", back_populates="nha_cung_cap", cascade="all, delete-orphan")
    lo_hang = relationship("LoHang", back_populates="nha_cung_cap")

# --- Bảng Địa_chỉ_nhà_cung_cấp ---
class DiaChiNhaCungCap(Base):
    __tablename__ = "Địa_chỉ_nhà_cung_cấp"
    __table_args__ = (
        PrimaryKeyConstraint("Mã_nhà_cung_cấp", "Số", "Tên_đường", "Phường", "Quận", "Thành_phố", name="pk_diachi_ncc"),
        {"extend_existing": True}
    )
    Mã_nhà_cung_cấp = Column(String(99), ForeignKey("Nhà_cung_cấp.Mã_nhà_cung_cấp", onupdate="CASCADE", ondelete="CASCADE"))
    Số = Column(String(99))
    Tên_đường = Column(String(99))
    Phường = Column(String(99))
    Quận = Column(String(99))
    Thành_phố = Column(String(99))
    nha_cung_cap = relationship("NhaCungCap", back_populates="dia_chi")

# --- Bảng Hàng_hóa ---
class HangHoa(Base):
    __tablename__ = "Hàng_hóa"
    __table_args__ = {"extend_existing": True}
    Mã_hàng = Column(String(99), primary_key=True, index=True)
    Loại = Column(String(99))
    Tên = Column(String(99))
    Hàng_tồn_kho = Column(Integer)
    Cách_bán = Column(String(99))
    Giá = Column(Float)
    lo_hang = relationship("LoHang", back_populates="hang_hoa", cascade="all, delete-orphan")
    chua_thong_tin_hd = relationship("ChuaThongTin", back_populates="hang_hoa")
    thuoc_don = relationship("Thuoc", back_populates="hang_hoa")

# --- Bảng Lô_hàng ---
class LoHang(Base):
    __tablename__ = "Lô_hàng"
    __table_args__ = (
        PrimaryKeyConstraint("Mã_nhà_cung_cấp", "Số_thứ_tự", name="pk_lo_hang"),
        {"extend_existing": True}
    )
    Mã_nhà_cung_cấp = Column(String(99), ForeignKey("Nhà_cung_cấp.Mã_nhà_cung_cấp", onupdate="CASCADE", ondelete="CASCADE"))
    Số_thứ_tự = Column(Integer)
    Ngày_cung_cấp = Column(Date)
    Hạn_dùng = Column(Date, nullable=True)
    Giá_trị = Column(Float)
    Nước_sản_xuất = Column(String(99))
    Mã_hàng = Column(String(99), ForeignKey("Hàng_hóa.Mã_hàng", onupdate="CASCADE", ondelete="CASCADE"))
    hang_hoa = relationship("HangHoa", back_populates="lo_hang")
    nha_cung_cap = relationship("NhaCungCap", back_populates="lo_hang")
    luu_tru = relationship("LuuTru", back_populates="lo_hang", cascade="all, delete-orphan")

# --- Bảng Kho ---
class Kho(Base):
    __tablename__ = "Kho"
    __table_args__ = {"extend_existing": True}
    Mã_kho = Column(String(99), primary_key=True)
    Sức_chứa = Column(String(999))
    Vị_trí = Column(String(999))
    nhan_vien_quan_ly = relationship("QuanLyBoi", back_populates="kho")
    hang_hoa_luu_tru = relationship("LuuTru", back_populates="kho")

# --- Bảng Quản_lý_bởi ---
class QuanLyBoi(Base):
    __tablename__ = "Quản_lý_bởi"
    __table_args__ = (
        PrimaryKeyConstraint("CCCD", "Mã_kho", name="pk_quan_ly_boi"),
        {"extend_existing": True}
    )
    CCCD = Column(String(12), ForeignKey("Nhân_viên.CCCD", onupdate="CASCADE", ondelete="CASCADE"))
    Mã_kho = Column(String(99), ForeignKey("Kho.Mã_kho", onupdate="CASCADE", ondelete="CASCADE"))
    nhan_vien = relationship("NhanVien", back_populates="kho_quan_ly")
    kho = relationship("Kho", back_populates="nhan_vien_quan_ly")

# --- Bảng Thẻ_KH ---
class TheKH(Base):
    __tablename__ = "Thẻ_KH"
    __table_args__ = {"extend_existing": True}
    Mã_KH = Column(String(99), primary_key=True)
    CCCD = Column(String(12), ForeignKey("Khách_hàng.CCCD", onupdate="CASCADE", ondelete="CASCADE"))
    Số_điện_thoại = Column(String(10))
    Ngày_cấp = Column(Date)
    Tổng_tiền_đã_chi = Column(Float, default=0.0)
    khach_hang = relationship("KhachHang", back_populates="the_kh")

# --- Bảng Địa_chỉ ---
class DiaChi(Base):
    __tablename__ = "Địa_chỉ"
    __table_args__ = {"extend_existing": True}
    Tọa_độ = Column(String(256), primary_key=True)
    Phường = Column(String(99))
    Quận = Column(String(99))
    Số = Column(String(99))
    Đường = Column(String(99))
    Người_nhận = Column(String(99))
    Mô_tả = Column(Text, nullable=True)
    don_hang_giao_toi = relationship("Thuoc", back_populates="dia_chi")

# --- Bảng Hóa_đơn ---
class HoaDon(Base):
    __tablename__ = "Hóa_đơn"
    __table_args__ = {"extend_existing": True}
    Mã_HĐ = Column(String(99), primary_key=True, index=True)
    CCCD_nhân_viên = Column(String(12), ForeignKey("Nhân_viên.CCCD", onupdate="CASCADE", ondelete="SET NULL"))
    CCCD_khách = Column(String(12), ForeignKey("Khách_hàng.CCCD", name="fk_hd_kh", onupdate="CASCADE", ondelete="SET NULL"))
    Tên_khách = Column(String(99))
    Giá = Column(Float, default=0.0)
    Ưu_đãi = Column(Integer, default=0)  # Thêm cột Ưu_đãi
    Ngay_lap_HD = Column(DateTime, default=datetime.utcnow)
    nhan_vien_lap = relationship("NhanVien", foreign_keys=[CCCD_nhân_viên], back_populates="hoa_don_lap")
    khach_hang_lap = relationship("KhachHang", foreign_keys=[CCCD_khách], back_populates="hoa_don")
    chi_tiet_hoa_don = relationship("ChuaThongTin", back_populates="hoa_don", cascade="all, delete-orphan")

# --- Bảng Hóa_đơn_qua_mạng ---
class HoaDonQuaMang(Base):
    __tablename__ = "Hóa_đơn_qua_mạng"
    __table_args__ = {"extend_existing": True}
    Mã_đơn = Column(String(99), primary_key=True, index=True)
    Hình_thức_thanh_toán = Column(String(50))  # Đã sửa thành String
    Ghi_chú = Column(Text, nullable=True)
    CCCD_khách = Column(String(12), ForeignKey("Khách_hàng.CCCD", name="fk_hdqm_kh", onupdate="CASCADE", ondelete="CASCADE"))
    Giá = Column(Float, default=0.0)
    Ưu_đãi = Column(Integer, default=0)  # Thêm cột Ưu_đãi
    Ngay_dat_hang = Column(DateTime, default=datetime.utcnow)
    khach_hang = relationship("KhachHang", back_populates="hoa_don_qua_mang")
    dia_chi_giao = relationship("Thuoc", back_populates="hoa_don_qua_mang")

# --- Bảng Thuộc ---
class Thuoc(Base):
    __tablename__ = "Thuộc"
    __table_args__ = (
        PrimaryKeyConstraint("Tọa_độ", "Mã_hàng", "Mã_đơn", name="pk_thuoc"),
        {"extend_existing": True}
    )
    Tọa_độ = Column(String(256), ForeignKey("Địa_chỉ.Tọa_độ", onupdate="CASCADE", ondelete="CASCADE"))
    Mã_hàng = Column(String(99), ForeignKey("Hàng_hóa.Mã_hàng", onupdate="CASCADE", ondelete="CASCADE"))
    Mã_đơn = Column(String(99), ForeignKey("Hóa_đơn_qua_mạng.Mã_đơn", onupdate="CASCADE", ondelete="CASCADE"))
    Khoảng_cách = Column(Float, nullable=True)
    Số_lượng = Column(Integer)
    dia_chi = relationship("DiaChi", back_populates="don_hang_giao_toi")
    hoa_don_qua_mang = relationship("HoaDonQuaMang", back_populates="dia_chi_giao")
    hang_hoa = relationship("HangHoa", back_populates="thuoc_don")

# --- Bảng Chứa_thông_tin ---
class ChuaThongTin(Base):
    __tablename__ = "Chứa_thông_tin"
    __table_args__ = (
        PrimaryKeyConstraint("Mã_hóa_đơn", "Mã_hàng", name="pk_chua_thong_tin"),
        {"extend_existing": True}
    )
    Mã_hóa_đơn = Column(String(99), ForeignKey("Hóa_đơn.Mã_HĐ", onupdate="CASCADE", ondelete="CASCADE"))
    Mã_hàng = Column(String(99), ForeignKey("Hàng_hóa.Mã_hàng", onupdate="CASCADE", ondelete="CASCADE"))
    Số_lượng = Column(Integer)
    hoa_don = relationship("HoaDon", back_populates="chi_tiet_hoa_don")
    hang_hoa = relationship("HangHoa", back_populates="chua_thong_tin_hd")

# --- Bảng Lưu_trữ ---
class LuuTru(Base):
    __tablename__ = "Lưu_trữ"
    __table_args__ = (
        PrimaryKeyConstraint("Mã_kho", "Mã_nhà_cung_cấp", "Số_lô", name="pk_luu_tru"),
        ForeignKeyConstraint(
            ["Mã_nhà_cung_cấp", "Số_lô"],
            ["Lô_hàng.Mã_nhà_cung_cấp", "Lô_hàng.Số_thứ_tự"],
            onupdate="CASCADE",
            ondelete="CASCADE",
            name="fk_luutru_lohang"
        ),
        {"extend_existing": True}
    )
    Ngày_lưu_trữ = Column(Date)
    Số_lượng = Column(Integer)
    Mã_kho = Column(String(99), ForeignKey("Kho.Mã_kho", onupdate="CASCADE", ondelete="CASCADE"))
    Mã_nhà_cung_cấp = Column(String(99))
    Số_lô = Column(Integer)
    kho = relationship("Kho", back_populates="hang_hoa_luu_tru")
    lo_hang = relationship("LoHang", back_populates="luu_tru", foreign_keys=[Mã_nhà_cung_cấp, Số_lô])