-- Drop and create database
DROP DATABASE IF EXISTS Assignment;
CREATE DATABASE Assignment;
USE Assignment;

-- Xóa các bảng cũ nếu tồn tại
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS Con_nguoi, Sdt, Giam_doc, Khach_hang, Nhan_vien, Ban_thoi_gian, Toan_thoi_gian, Doi_tac, Hop_dong, Nha_cung_cap, Dia_chi_nha_cung_cap, Hang_hoa, Lo_hang, Kho, Quan_ly_boi, The_KH, Dia_chi, Hoa_don, Hoa_don_qua_mang, Hang_cua_don, Thuoc, Luu_tru, Chua_thong_tin, users;
SET FOREIGN_KEY_CHECKS = 1;

-- Tạo bảng users để lưu thông tin người dùng đăng nhập
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255),
    hashed_password VARCHAR(128) NOT NULL,
    role VARCHAR(30) DEFAULT 'sManager'
);

-- Chèn dữ liệu mẫu cho bảng users
INSERT IGNORE INTO users (username,password, hashed_password)
VALUES ('sManager','manager123' ,'$2b$12$xs8EDPA3HuQavZSsIZn8Zep6rO6jjTydsg7zOz16Bxu6QAovYiu5C');
DROP USER IF EXISTS 'sManager'@'localhost';
-- Tạo user sManager để ứng dụng kết nối database
CREATE USER 'sManager'@'localhost' IDENTIFIED BY 'sManager@2025!';

-- Gán toàn bộ quyền truy cập cho user sManager trên database Assignment
GRANT ALL PRIVILEGES ON Assignment.* TO 'sManager'@'localhost';

-- Áp dụng các quyền
FLUSH PRIVILEGES;
CREATE TABLE Con_người (
    CCCD CHAR(12) PRIMARY KEY,
    Giới_tính ENUM('F', 'M'),
    Ngày_sinh DATE,
    Họ_tên VARCHAR(999) NOT NULL
);

CREATE TABLE Sđt (
    CCCD CHAR(12),
    sđt CHAR(10) UNIQUE,
    PRIMARY KEY (CCCD, sđt),
    FOREIGN KEY (CCCD) REFERENCES Con_người(CCCD) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE Giám_đốc (
    CCCD CHAR(12) PRIMARY KEY,
    Ngày_bổ_nhiệm DATE,
    FOREIGN KEY (CCCD) REFERENCES Con_người(CCCD) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE Khách_hàng (
    CCCD CHAR(12) PRIMARY KEY,
    FOREIGN KEY (CCCD) REFERENCES Con_người(CCCD) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE Nhân_viên (
    CCCD CHAR(12) PRIMARY KEY,
    Ngày_bắt_đầu DATE,
    Email CHAR(99),
    CCCD_giám_đốc CHAR(12),
    CCCD_người_giám_sát CHAR(12),
    FOREIGN KEY (CCCD) REFERENCES Con_người(CCCD) ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (CCCD_giám_đốc) REFERENCES Giám_đốc(CCCD) ON UPDATE CASCADE ON DELETE SET NULL
    -- Foreign key for CCCD_người_giám_sát will be added later after Toàn_thời_gian table is created
);

CREATE TABLE Bán_thời_gian (
    CCCD CHAR(12) PRIMARY KEY,
    Lương_giờ FLOAT,
    Hợp_đồng_thời_vụ VARCHAR(99),
    FOREIGN KEY (CCCD) REFERENCES Nhân_viên(CCCD) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE Toàn_thời_gian (
    CCCD CHAR(12) PRIMARY KEY,
    Lương_cơ_bản FLOAT,
    Trợ_cấp FLOAT,
    Bảo_hiểm VARCHAR(10),
    FOREIGN KEY (CCCD) REFERENCES Nhân_viên(CCCD) ON UPDATE CASCADE ON DELETE CASCADE
);

-- Add the foreign key constraint that depends on Toàn_thời_gian table
ALTER TABLE Nhân_viên
ADD FOREIGN KEY (CCCD_người_giám_sát) REFERENCES Toàn_thời_gian(CCCD) ON UPDATE CASCADE ON DELETE SET NULL;

CREATE TABLE Đối_tác (
    Tên VARCHAR(99) PRIMARY KEY,
    Mặt_hàng VARCHAR(99)
);

CREATE TABLE Hợp_đồng (
    Mã_hợp_đồng VARCHAR(99) PRIMARY KEY,
    Giá_trị FLOAT,
    Điều_khoản TEXT,
    Ngày_bắt_đầu DATE,
    Ngày_kết_thúc DATE,
    Tên_thương_hiệu VARCHAR(99),
    CCCD_giám_đốc_ký CHAR(12),
    FOREIGN KEY (CCCD_giám_đốc_ký) REFERENCES Giám_đốc(CCCD) ON UPDATE CASCADE ON DELETE SET NULL,
    FOREIGN KEY (Tên_thương_hiệu) REFERENCES Đối_tác(Tên) ON UPDATE CASCADE ON DELETE NO ACTION
);

CREATE TABLE Nhà_cung_cấp (
    Mã_nhà_cung_cấp VARCHAR(99) PRIMARY KEY,
    Email VARCHAR(99),
    Tên VARCHAR(99)
);

CREATE TABLE Địa_chỉ_nhà_cung_cấp (
    Mã_nhà_cung_cấp VARCHAR(99),
    Số VARCHAR(99),
    Tên_đường VARCHAR(99),
    Phường VARCHAR(99),
    Quận VARCHAR(99),
    Thành_phố VARCHAR(99),
    PRIMARY KEY (Mã_nhà_cung_cấp, Số, Tên_đường, Phường, Quận, Thành_phố),
    FOREIGN KEY (Mã_nhà_cung_cấp) REFERENCES Nhà_cung_cấp(Mã_nhà_cung_cấp) ON UPDATE CASCADE ON DELETE NO ACTION
);

CREATE TABLE Hàng_hóa (
    Mã_hàng VARCHAR(99) PRIMARY KEY,
    Loại VARCHAR(99),
    Tên VARCHAR(99),
    Hàng_tồn_kho INT,
    Cách_bán VARCHAR(99),
    Giá FLOAT
);

CREATE TABLE Lô_hàng (
    Mã_nhà_cung_cấp VARCHAR(99),
    Số_thứ_tự INT,
    Ngày_cung_cấp DATE,
    Hạn_dùng DATE,
    Giá_trị FLOAT, -- Consider changing this to Chi_phi_lo_hang if needed for profit calc
    Nước_sản_xuất VARCHAR(99),
    Mã_hàng VARCHAR(99),
    PRIMARY KEY (Mã_nhà_cung_cấp, Số_thứ_tự),
    FOREIGN KEY (Mã_hàng) REFERENCES Hàng_hóa(Mã_hàng) ON UPDATE CASCADE ON DELETE NO ACTION,
    FOREIGN KEY (Mã_nhà_cung_cấp) REFERENCES Nhà_cung_cấp(Mã_nhà_cung_cấp) ON UPDATE CASCADE ON DELETE NO ACTION
);

CREATE TABLE Kho (
    Mã_kho VARCHAR(99) PRIMARY KEY,
    Sức_chứa VARCHAR(999),
    Vị_trí VARCHAR(999)
);

CREATE TABLE Quản_lý_bởi (
    CCCD CHAR(12),
    Mã_kho VARCHAR(99),
    PRIMARY KEY (CCCD, Mã_kho),
    FOREIGN KEY (CCCD) REFERENCES Nhân_viên(CCCD) ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (Mã_kho) REFERENCES Kho(Mã_kho) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE Thẻ_KH (
    Mã_KH VARCHAR(99) PRIMARY KEY,
    CCCD CHAR(12),
    Số_điện_thoại CHAR(10),
    Ngày_cấp DATE,
    Tổng_tiền_đã_chi FLOAT DEFAULT 0,
    FOREIGN KEY (CCCD) REFERENCES Khách_hàng(CCCD) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE Địa_chỉ (
    Tọa_độ VARCHAR(256) PRIMARY KEY,
    Phường VARCHAR(99),
    Quận VARCHAR(99),
    Số VARCHAR(99),
    Đường VARCHAR(99),
    Người_nhận VARCHAR(99),
    Mô_tả TEXT
);

-- Sửa đổi bảng Hóa_đơn để thêm cột Ngày_lap_HD
CREATE TABLE Hóa_đơn (
    Mã_HĐ VARCHAR(99) PRIMARY KEY,
    CCCD_nhân_viên CHAR(12),
    CCCD_khách CHAR(12),
    Tên_khách VARCHAR(99),
    Giá FLOAT DEFAULT 0, 
    Ưu_đãi INT DEFAULT 0,
    Ngay_lap_HD DATETIME DEFAULT CURRENT_TIMESTAMP, -- Cột mới được thêm
    FOREIGN KEY (CCCD_nhân_viên) REFERENCES Nhân_viên(CCCD) ON UPDATE CASCADE ON DELETE SET NULL,
    FOREIGN KEY (CCCD_khách) REFERENCES Khách_hàng(CCCD) ON UPDATE CASCADE ON DELETE SET NULL
);



CREATE TABLE Hóa_đơn_qua_mạng (
    Mã_đơn VARCHAR(99) PRIMARY KEY,
    Hình_thức_thanh_toán ENUM('Chuyển khoản trước', 'Chuyển khoản sau', 'Tiền mặt'),
    Ghi_chú TEXT,
    CCCD_khách CHAR(12),
    Giá FLOAT DEFAULT 0, 
    Ưu_đãi INT DEFAULT 0,
    Ngay_dat_hang DATETIME DEFAULT CURRENT_TIMESTAMP, 
    FOREIGN KEY (CCCD_khách) REFERENCES Khách_hàng(CCCD) ON UPDATE CASCADE ON DELETE SET NULL 
);


CREATE TABLE Thuộc (
    Tọa_độ VARCHAR(256),
    Mã_hàng VARCHAR(99),
    Mã_đơn VARCHAR(99),
    Khoảng_cách FLOAT,
    Số_lượng INT,
    PRIMARY KEY (Tọa_độ, Mã_hàng, Mã_đơn),
    FOREIGN KEY (Mã_đơn) REFERENCES Hóa_đơn_qua_mạng(Mã_đơn) ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (Mã_hàng) REFERENCES Hàng_hóa(Mã_hàng) ON UPDATE CASCADE ON DELETE NO ACTION,
    FOREIGN KEY (Tọa_độ) REFERENCES Địa_chỉ(Tọa_độ) ON UPDATE CASCADE ON DELETE RESTRICT
);


CREATE TABLE Lưu_trữ (
    Ngày_lưu_trữ DATE,
    Số_lượng INT,
    Mã_kho VARCHAR(99),
    Mã_nhà_cung_cấp VARCHAR(99),
    Số_lô INT,
    PRIMARY KEY (Mã_kho, Mã_nhà_cung_cấp, Số_lô),
    FOREIGN KEY (Mã_nhà_cung_cấp, Số_lô) REFERENCES Lô_hàng(Mã_nhà_cung_cấp, Số_thứ_tự) ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (Mã_kho) REFERENCES Kho(Mã_kho) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE Chứa_thông_tin (
    Mã_hóa_đơn VARCHAR(99),
    Mã_hàng VARCHAR(99),
    Số_lượng INT,
    PRIMARY KEY (Mã_hóa_đơn, Mã_hàng),
    FOREIGN KEY (Mã_hóa_đơn) REFERENCES Hóa_đơn(Mã_HĐ) ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (Mã_hàng) REFERENCES Hàng_hóa(Mã_hàng) ON UPDATE CASCADE ON DELETE NO ACTION
);

-- TRIGGER
DELIMITER $$
CREATE TRIGGER after_insert_luu_tru_update_hang_hoa
AFTER INSERT ON Lưu_trữ
FOR EACH ROW
BEGIN
    DECLARE item_code VARCHAR(99);
    
    -- Lấy Mã_hàng từ bảng Lô_hàng
    SELECT Mã_hàng INTO item_code
    FROM Lô_hàng
    WHERE Mã_nhà_cung_cấp = NEW.Mã_nhà_cung_cấp 
      AND Số_thứ_tự = NEW.Số_lô
    LIMIT 1;

    -- Kiểm tra nếu Mã_hàng không null
    IF item_code IS NOT NULL THEN
        -- Cập nhật số lượng tồn kho trong bảng Hàng_hóa
        UPDATE Hàng_hóa
        SET Hàng_tồn_kho = COALESCE(Hàng_tồn_kho, 0) + NEW.Số_lượng
        WHERE Mã_hàng = item_code;
    ELSE
        -- Nếu không tìm thấy Mã_hàng, ném lỗi
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Không tìm thấy mặt hàng tương ứng với lô hàng này.';
    END IF;
END$$

DELIMITER ;




DELIMITER $$

CREATE TRIGGER after_insert_chua_thong_tin_update_hang_hoa
AFTER INSERT ON Chứa_thông_tin
FOR EACH ROW
BEGIN
    DECLARE available_stock INT;
    SELECT Hàng_tồn_kho INTO available_stock
    FROM Hàng_hóa
    WHERE Mã_hàng = NEW.Mã_hàng;
    IF available_stock < NEW.Số_lượng THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Số lượng hàng tồn kho không đủ để thực hiện đơn hàng.';
    ELSE
        UPDATE Hàng_hóa
        SET Hàng_tồn_kho = Hàng_tồn_kho - NEW.Số_lượng
        WHERE Mã_hàng = NEW.Mã_hàng;
    END IF;
END$$

DELIMITER ;



DELIMITER $$

CREATE TRIGGER after_insert_thuoc_update_hang_hoa
AFTER INSERT ON Thuộc
FOR EACH ROW
BEGIN
    DECLARE current_stock INT;
    SELECT Hàng_tồn_kho INTO current_stock
    FROM Hàng_hóa
    WHERE Mã_hàng = NEW.Mã_hàng;
    IF current_stock >= NEW.Số_lượng THEN
        UPDATE Hàng_hóa
        SET Hàng_tồn_kho = Hàng_tồn_kho - NEW.Số_lượng
        WHERE Mã_hàng = NEW.Mã_hàng;
    ELSE
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Không đủ hàng trong kho để thực hiện đơn hàng qua mạng';
    END IF;
END$$

DELIMITER ;


DELIMITER $$

DROP PROCEDURE IF EXISTS cap_nhat_hoa_don$$
CREATE PROCEDURE cap_nhat_hoa_don(IN ma_hd VARCHAR(99))
BEGIN
    DECLARE total_price FLOAT DEFAULT 0;
    DECLARE discount FLOAT DEFAULT 0;
    DECLARE customer_cccd CHAR(12);
    DECLARE total_spent FLOAT DEFAULT 0;
    DECLARE new_price FLOAT DEFAULT 0;
    DECLARE has_card INT DEFAULT 0;

    -- Lấy khách
    SELECT CCCD_khách INTO customer_cccd
    FROM Hóa_đơn
    WHERE Mã_HĐ = ma_hd;

    -- Tổng giá hàng
    SELECT SUM(hh.Giá * ct.Số_lượng) INTO total_price
    FROM Chứa_thông_tin ct
    JOIN Hàng_hóa hh ON ct.Mã_hàng = hh.Mã_hàng
    WHERE ct.Mã_hóa_đơn = ma_hd;

    -- Kiểm tra có thẻ hay không
    SELECT COUNT(*) INTO has_card
    FROM Thẻ_KH
    WHERE CCCD = customer_cccd;

    IF has_card > 0 THEN
        -- Nếu có thẻ thì xét tổng chi
        SELECT COALESCE(Tổng_tiền_đã_chi, 0) INTO total_spent
        FROM Thẻ_KH
        WHERE CCCD = customer_cccd;

        -- Tính ưu đãi
        IF total_spent >= 1000000 THEN
            SET discount = FLOOR(total_spent / 1000000);
            IF discount > 10 THEN
                SET discount = 10;
            END IF;
        END IF;
    ELSE
        -- Không có thẻ => không được ưu đãi
        SET discount = 0;
    END IF;

    -- Giá mới
    SET new_price = ROUND(total_price * (1 - discount / 100) / 1000) * 1000;

    -- Update hóa đơn
    UPDATE Hóa_đơn
    SET Giá = new_price,
        Ưu_đãi = discount
    WHERE Mã_HĐ = ma_hd;
END$$

DELIMITER ;


USE Assignment; -- rất quan trọng, để chắc chắn đang làm đúng database

DELIMITER $$

DROP PROCEDURE IF EXISTS cap_nhat_don_mang$$
CREATE PROCEDURE cap_nhat_don_mang(IN ma_don VARCHAR(99))
BEGIN
    DECLARE total_price FLOAT DEFAULT 0;
    DECLARE discount FLOAT DEFAULT 0;
    DECLARE customer_cccd CHAR(12);
    DECLARE total_spent FLOAT DEFAULT 0;
    DECLARE shipping_cost FLOAT DEFAULT 0;
    DECLARE max_distance FLOAT DEFAULT 0;
    DECLARE new_price FLOAT DEFAULT 0;
    DECLARE has_card INT DEFAULT 0;

    -- Lấy CCCD khách
    SELECT CCCD_khách INTO customer_cccd
    FROM Hóa_đơn_qua_mạng
    WHERE Mã_đơn = ma_don;

    -- Tổng giá hàng
    SELECT SUM(hh.Giá * t.Số_lượng) INTO total_price
    FROM Thuộc t
    JOIN Hàng_hóa hh ON t.Mã_hàng = hh.Mã_hàng
    WHERE t.Mã_đơn = ma_don;

    -- Kiểm tra khách có thẻ không
    SELECT COUNT(*) INTO has_card
    FROM Thẻ_KH
    WHERE CCCD = customer_cccd;

    IF has_card > 0 THEN
        SELECT COALESCE(Tổng_tiền_đã_chi, 0) INTO total_spent
        FROM Thẻ_KH
        WHERE CCCD = customer_cccd;

        IF total_spent >= 1000000 THEN
            SET discount = FLOOR(total_spent / 1000000);
            IF discount > 10 THEN
                SET discount = 10;
            END IF;
        END IF;
    ELSE
        SET discount = 0;
    END IF;

    -- Phí ship nếu khoảng cách >= 3 km
    SELECT MAX(Khoảng_cách) INTO max_distance
    FROM Thuộc
    WHERE Mã_đơn = ma_don;

    IF max_distance >= 3 THEN
        SET shipping_cost = 5000 * max_distance;
    ELSE
        SET shipping_cost = 0;
    END IF;

    -- Giá cuối cùng
    SET new_price = ROUND(total_price * (1 - discount / 100) / 1000) * 1000 + shipping_cost;

    -- Cập nhật đơn
    UPDATE Hóa_đơn_qua_mạng
    SET Giá = new_price,
        Ưu_đãi = discount
    WHERE Mã_đơn = ma_don;
END$$

DELIMITER ;


DELIMITER $$

DROP TRIGGER IF EXISTS after_update_hoa_don$$
CREATE TRIGGER after_update_hoa_don
AFTER UPDATE ON Hóa_đơn
FOR EACH ROW
BEGIN
    DECLARE diff FLOAT;

    -- Chỉ khi giá thay đổi thì mới update tổng tiền đã chi
    IF NEW.Giá IS NOT NULL AND OLD.Giá IS NOT NULL THEN
        SET diff = NEW.Giá - OLD.Giá;

        -- Nếu giá thay đổi thì cộng/trừ vào tổng tiền đã chi
        IF diff != 0 THEN
            UPDATE Thẻ_KH
            SET Tổng_tiền_đã_chi = COALESCE(Tổng_tiền_đã_chi, 0) + diff
            WHERE CCCD = NEW.CCCD_khách;
        END IF;
    END IF;

END$$
DELIMITER ;

DELIMITER $$

DROP TRIGGER IF EXISTS after_update_hoa_don_qua_mang$$
CREATE TRIGGER after_update_hoa_don_qua_mang
AFTER UPDATE ON Hóa_đơn_qua_mạng
FOR EACH ROW
BEGIN
    DECLARE diff FLOAT;

    -- Chỉ khi giá thay đổi thì mới update tổng tiền đã chi
    IF NEW.Giá IS NOT NULL AND OLD.Giá IS NOT NULL THEN
        SET diff = NEW.Giá - OLD.Giá;

        -- Nếu giá thay đổi thì cộng/trừ vào tổng tiền đã chi
        IF diff != 0 THEN
            UPDATE Thẻ_KH
            SET Tổng_tiền_đã_chi = COALESCE(Tổng_tiền_đã_chi, 0) + diff
            WHERE CCCD = NEW.CCCD_khách;
        END IF;
    END IF;

END$$
DELIMITER ;


DELIMITER //
CREATE TRIGGER enforce_employee_type
BEFORE INSERT ON Bán_thời_gian
FOR EACH ROW
BEGIN
    DECLARE full_time_count INT;
    SELECT COUNT(*) INTO full_time_count
    FROM Toàn_thời_gian
    WHERE CCCD = NEW.CCCD;
    
    IF full_time_count > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Nhân viên này đã là nhân viên toàn thời gian, không thể thêm vào bán thời gian.';
    END IF;
END//

CREATE TRIGGER enforce_employee_type_fulltime
BEFORE INSERT ON Toàn_thời_gian
FOR EACH ROW
BEGIN
    DECLARE part_time_count INT;
    SELECT COUNT(*) INTO part_time_count
    FROM Bán_thời_gian
    WHERE CCCD = NEW.CCCD;
    
    IF part_time_count > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Nhân viên này đã là nhân viên bán thời gian, không thể thêm vào toàn thời gian.';
    END IF;
END//

DELIMITER ;

DELIMITER //
CREATE TRIGGER limit_supervisor_count
BEFORE UPDATE ON Nhân_viên
FOR EACH ROW
BEGIN
    DECLARE supervisee_count INT;
    
    IF NEW.CCCD_người_giám_sát IS NOT NULL THEN
        SELECT COUNT(*) INTO supervisee_count
        FROM Nhân_viên
        WHERE CCCD_người_giám_sát = NEW.CCCD_người_giám_sát
        AND CCCD != NEW.CCCD; 
        IF supervisee_count >= 6 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Người giám sát này đã giám sát tối đa 6 nhân viên.';
        END IF;
    END IF;
END//

CREATE TRIGGER limit_supervisor_count_insert
BEFORE INSERT ON Nhân_viên
FOR EACH ROW
BEGIN
    DECLARE supervisee_count INT;
    
    IF NEW.CCCD_người_giám_sát IS NOT NULL THEN
        SELECT COUNT(*) INTO supervisee_count
        FROM Nhân_viên
        WHERE CCCD_người_giám_sát = NEW.CCCD_người_giám_sát;
        IF supervisee_count >= 6 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Người giám sát này đã giám sát tối đa 6 nhân viên.';
        END IF;
    END IF;
END//
DELIMITER ;

DELIMITER $$
CREATE TRIGGER after_update_them_nhan_vien
AFTER UPDATE ON Nhân_viên
FOR EACH ROW
BEGIN
    DECLARE supervisee_count INT;

    -- Kiểm tra số lượng nhân viên mà người giám sát đang giám sát
    IF NEW.CCCD_người_giám_sát IS NOT NULL THEN
        SELECT COUNT(*) INTO supervisee_count
        FROM Nhân_viên
        WHERE CCCD_người_giám_sát = NEW.CCCD_người_giám_sát
        AND CCCD != NEW.CCCD; 
        IF supervisee_count > 6 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Người giám sát này đã giám sát quá 6 nhân viên, không thể thêm nhân viên vào';
        END IF;
    END IF;
END;
DELIMITER ;

DELIMITER $$
CREATE TRIGGER before_insert_hoa_don_qua_mang_check_member
BEFORE INSERT ON Hóa_đơn_qua_mạng
FOR EACH ROW
BEGIN
    -- Kiểm tra xem khách hàng có thẻ thành viên không
    IF NOT EXISTS (
        SELECT 1 FROM Thẻ_KH WHERE CCCD = NEW.CCCD_khách
    ) THEN
        -- Ngăn chèn hóa đơn qua mạng
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Khách hàng chưa có thẻ thành viên - không thể đặt đơn hàng qua mạng.';
    END IF;
END$$
DELIMITER ;

DELIMITER $$
CREATE TRIGGER after_update_them_nhan_vien
AFTER UPDATE ON Nhân_viên
FOR EACH ROW
BEGIN
    DECLARE supervisee_count INT;

    -- Kiểm tra số lượng nhân viên mà người giám sát đang giám sát
    IF NEW.CCCD_người_giám_sát IS NOT NULL THEN
        SELECT COUNT(*) INTO supervisee_count
        FROM Nhân_viên
        WHERE CCCD_người_giám_sát = NEW.CCCD_người_giám_sát
        AND CCCD != NEW.CCCD; 
        IF supervisee_count > 6 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Người giám sát này đã giám sát quá 6 nhân viên, không thể thêm nhân viên vào';
        END IF;
    END IF;
END$$

DELIMITER ;


-- Insert sample data
SET FOREIGN_KEY_CHECKS = 0; -- Disable foreign key checks temporarily

-- Insert data into Con_người
INSERT INTO Con_người (CCCD, Giới_tính, Ngày_sinh, Họ_tên) VALUES
('123456789001', 'M', '1990-05-15', 'Nguyễn Văn An'),
('123456789002', 'F', '1995-03-22', 'Trần Thị Bình'),
('123456789003', 'M', '1985-07-10', 'Lê Minh Châu'),
('123456789004', 'F', '1992-11-30', 'Phạm Thị Dung'),
('123456789005', 'M', '1988-09-05', 'Hoàng Văn Em'),
('123456789006', 'F', '1993-04-12', 'Vũ Thị Hoa'),
('123456789007', 'M', '1987-08-25', 'Đỗ Quang Huy'),
('123456789008', 'F', '1996-02-18', 'Ngô Thị Lan'),
('123456789009', 'M', '1991-10-05', 'Bùi Văn Minh'),
('123456789010', 'F', '1989-06-30', 'Lý Thị Ngọc'),
('123456789011', 'M', '1994-01-20', 'Trương Văn Khang'),
('123456789012', 'F', '1997-09-15', 'Hà Thị Mai'),
('123456789013', 'M', '1986-12-03', 'Phan Văn Nam'),
('123456789014', 'F', '1990-07-07', 'Đặng Thị Oanh'),
('123456789015', 'M', '1998-05-25', 'Võ Văn Phong'),
('123456789016', 'F', '1991-03-10', 'Nguyễn Thị Quyên'),
('123456789017', 'M', '1989-11-11', 'Trần Văn Sơn'),
('123456789018', 'F', '1994-06-18', 'Lê Thị Thảo'),
('123456789019', 'M', '1992-02-28', 'Phạm Văn Tùng'),
('123456789020', 'F', '1996-08-30', 'Hoàng Thị Vân');


INSERT INTO Sđt (CCCD, sđt) VALUES
('123456789001', '0901234567'), ('123456789002', '0912345678'), ('123456789003', '0923456789'),
('123456789004', '0934567890'), ('123456789005', '0945678901'), ('123456789006', '0956789012'),
('123456789007', '0967890123'), ('123456789008', '0978901234'), ('123456789009', '0989012345'),
('123456789010', '0990123456'), ('123456789011', '0902234567'), ('123456789012', '0913345678'),
('123456789013', '0924456789'), ('123456789014', '0935567890'), ('123456789015', '0946678901'),
('123456789016', '0957789012'), ('123456789017', '0968890123'), ('123456789018', '0979901234');


INSERT INTO Giám_đốc (CCCD, Ngày_bổ_nhiệm) VALUES ('123456789001', '2020-01-15');


INSERT INTO Khách_hàng (CCCD) VALUES
('123456789002'), ('123456789003'),('123456789004'), ('123456789005'), ('123456789006'), ('123456789008'),
('123456789010'), ('123456789012'), ('123456789014'), ('123456789016'), ('123456789018'),
('123456789020');


INSERT INTO Nhân_viên (CCCD, Ngày_bắt_đầu, Email, CCCD_giám_đốc, CCCD_người_giám_sát) VALUES
('123456789002', '2021-03-01', 'binh.tran@example.com', '123456789001', '123456789003'),
('123456789003', '2020-07-15', 'chau.le@example.com', '123456789001', NULL),
('123456789004', '2022-05-10', 'dung.pham@example.com', '123456789001', '123456789003'),
('123456789005', '2020-11-15', 'em.hoang@example.com', '123456789001', NULL),
('123456789006', '2021-09-20', 'hoa.vu@example.com', '123456789001', '123456789003'),
('123456789007', '2022-03-10', 'huy.do@example.com', '123456789001', NULL),
('123456789008', '2022-01-05', 'lan.ngo@example.com', '123456789001', '123456789005'),
('123456789009', '2023-06-01', 'minh.bui@example.com', '123456789001', '123456789005'),
('123456789010', '2023-02-15', 'ngoc.ly@example.com', '123456789001', NULL),
('123456789011', '2021-12-01', 'khang.truong@example.com', '123456789001', '123456789007'),
('123456789013', '2022-08-20', 'nam.phan@example.com', '123456789001', '123456789007'),
('123456789015', '2023-01-10', 'phong.vo@example.com', '123456789001', '123456789010'),
('123456789017', '2020-09-05', 'son.tran@example.com', '123456789001', '123456789010'),
('123456789019', '2022-11-15', 'tung.pham@example.com', '123456789001', '123456789010');


INSERT INTO Bán_thời_gian (CCCD, Lương_giờ, Hợp_đồng_thời_vụ) VALUES
('123456789002', 50000, 'HD2023-001'), ('123456789004', 55000, 'HD2023-002'),
('123456789006', 52000, 'HD2023-003'), ('123456789008', 53000, 'HD2023-004'),
('123456789009', 51000, 'HD2023-005'), ('123456789011', 54000, 'HD2023-006'),
('123456789013', 50000, 'HD2023-007'), ('123456789015', 56000, 'HD2023-008');


INSERT INTO Toàn_thời_gian (CCCD, Lương_cơ_bản, Trợ_cấp, Bảo_hiểm) VALUES
('123456789003', 16000000, 2000000, 'BH123458'), ('123456789005', 15000000, 2000000, 'BH123456'),
('123456789007', 18000000, 3000000, 'BH123459'), ('123456789010', 17000000, 2500000, 'BH123457'),
('123456789017', 16500000, 2200000, 'BH123460'), ('123456789019', 17500000, 2700000, 'BH123461');


INSERT INTO Đối_tác (Tên, Mặt_hàng) VALUES
('Highlands Coffee', 'Đồ uống'), ('KFC', 'Đồ ăn nhanh'), ('CGV Cinemas', 'Dịch vụ giải trí'),
('Guardian', 'Dược phẩm và chăm sóc cá nhân'), ('Adidas', 'Thời trang thể thao'),
('Samsung Experience Store', 'Điện tử'), ('Baskin Robbins', 'Kem'), ('Pizza Hut', 'Pizza'),
('Lock&Lock', 'Đồ gia dụng'), ('Pandora', 'Trang sức');


INSERT INTO Hợp_đồng (Mã_hợp_đồng, Giá_trị, Điều_khoản, Ngày_bắt_đầu, Ngày_kết_thúc, Tên_thương_hiệu, CCCD_giám_đốc_ký) VALUES
('HD001', 50000000, 'Thuê mặt bằng 50m2', '2023-01-15', '2024-01-15', 'Highlands Coffee', '123456789001'),
('HD002', 80000000, 'Thuê mặt bằng 70m2', '2023-03-01', '2025-03-01', 'KFC', '123456789001'),
('HD003', 120000000, 'Thuê mặt bằng 100m2', '2023-05-10', '2026-05-10', 'CGV Cinemas', '123456789001'),
('HD004', 60000000, 'Thuê mặt bằng 60m2', '2023-07-01', '2024-07-01', 'Guardian', '123456789001'),
('HD005', 90000000, 'Thuê mặt bằng 80m2', '2023-09-20', '2025-09-20', 'Adidas', '123456789001'),
('HD006', 70000000, 'Thuê mặt bằng 45m2', '2023-11-01', '2024-11-01', 'Samsung Experience Store', '123456789001'),
('HD007', 40000000, 'Thuê mặt bằng 30m2', '2024-01-01', '2025-01-01', 'Baskin Robbins', '123456789001'),
('HD008', 100000000, 'Thuê mặt bằng 90m2', '2024-02-15', '2026-02-15', 'Pizza Hut', '123456789001'),
('HD009', 55000000, 'Thuê mặt bằng 55m2', '2024-04-01', '2025-04-01', 'Lock&Lock', '123456789001'),
('HD010', 75000000, 'Thuê mặt bằng 65m2', '2024-06-01', '2026-06-01', 'Pandora', '123456789001');


INSERT INTO Nhà_cung_cấp (Mã_nhà_cung_cấp, Email, Tên) VALUES
('NCC001', 'ncc1@example.com', 'Nhà cung cấp 1'), ('NCC002', 'ncc2@example.com', 'Nhà cung cấp 2'),
('NCC003', 'ncc3@example.com', 'Nhà cung cấp 3'), ('NCC004', 'ncc4@example.com', 'Nhà cung cấp 4'),
('NCC005', 'ncc5@example.com', 'Nhà cung cấp 5'), ('NCC006', 'ncc6@example.com', 'Nhà cung cấp 6'),
('NCC007', 'ncc7@example.com', 'Nhà cung cấp 7'), ('NCC008', 'ncc8@example.com', 'Nhà cung cấp 8'),
('NCC009', 'ncc9@example.com', 'Nhà cung cấp 9');


INSERT INTO Địa_chỉ_nhà_cung_cấp (Mã_nhà_cung_cấp, Số, Tên_đường, Phường, Quận, Thành_phố) VALUES
('NCC001', '123', 'Nguyễn Trãi', 'Phường 5', 'Quận 5', 'Hồ Chí Minh'),
('NCC001', '456', 'Lê Lợi', 'Phường 1', 'Quận 1', 'Hồ Chí Minh'),
('NCC002', '789', 'Trần Hưng Đạo', 'Phường 2', 'Quận 5', 'Hồ Chí Minh'),
('NCC002', '101', 'Nguyễn Huệ', 'Phường Bến Nghé', 'Quận 1', 'Hồ Chí Minh'),
('NCC003', '202', 'Phạm Ngũ Lão', 'Phường 7', 'Quận 3', 'Hồ Chí Minh'),
('NCC004', '303', 'Cách Mạng Tháng Tám', 'Phường 12', 'Quận 10', 'Hồ Chí Minh'),
('NCC005', '404', 'Nguyễn Thị Minh Khai', 'Phường 5', 'Quận 3', 'Hồ Chí Minh'),
('NCC006', '505', 'Phan Văn Trị', 'Phường 1', 'Gò Vấp', 'Hồ Chí Minh'),
('NCC007', '606', 'Lý Thường Kiệt', 'Phường 14', 'Quận 10', 'Hồ Chí Minh'),
('NCC008', '707', 'Hoàng Văn Thụ', 'Phường 4', 'Tân Bình', 'Hồ Chí Minh'),
('NCC009', '808', 'Nguyễn Văn Cừ', 'Phường 5', 'Bình Thạnh', 'Hồ Chí Minh');

-- Insert data into Hàng_hóa
INSERT INTO Hàng_hóa (Mã_hàng, Loại, Tên, Cách_bán, Giá) VALUES
('MH001', 'Điện tử', 'Tivi', 'Bán lẻ theo sản phẩm', 10000000), ('MH002', 'Thực phẩm', 'Gạo', 'Theo kg', 20000),
('MH003', 'May mặc', 'Áo sơ mi', 'Bán lẻ theo sản phẩm', 300000), ('MH004', 'Đồ gia dụng', 'Nồi chiên không dầu', 'Bán lẻ theo sản phẩm', 1500000),
('MH005', 'Nội thất', 'Bàn làm việc', 'Bán lẻ theo sản phẩm', 5000000), ('MH006', 'Hóa mỹ phẩm', 'Sữa rửa mặt', 'Bán lẻ theo sản phẩm', 150000),
('MH007', 'Văn phòng phẩm', 'Bút bi', 'Bán lẻ theo sản phẩm', 5000), ('MH008', 'Thiết bị y tế', 'Máy đo huyết áp', 'Bán lẻ theo sản phẩm', 800000),
('MH009', 'Thực phẩm', 'Nước mắm', 'Theo chai', 50000), ('MH010', 'Điện tử', 'Máy giặt', 'Bán lẻ theo sản phẩm', 12000000),
('MH011', 'Thực phẩm đông lạnh', 'Cá viên', 'Theo kg', 100000), ('MH012', 'Đồ uống', 'Nước ngọt', 'Theo lon', 12000),
('MH013', 'Phụ kiện điện tử', 'Tai nghe', 'Bán lẻ theo sản phẩm', 200000), ('MH014', 'Sản phẩm chăm sóc cá nhân', 'Kem đánh răng', 'Bán lẻ theo sản phẩm', 30000),
('MH015', 'Thực phẩm', 'Mì gói', 'Bán lẻ theo sản phẩm', 8000), ('MH016', 'Đồ gia dụng', 'Bình đun siêu tốc', 'Bán lẻ theo sản phẩm', 500000),
('MH017', 'Nội thất', 'Ghế văn phòng', 'Bán lẻ theo sản phẩm', 2000000), ('MH018', 'Hóa mỹ phẩm', 'Dầu gội', 'Theo chai', 120000),
('MH019', 'Văn phòng phẩm', 'Sổ tay', 'Bán lẻ theo sản phẩm', 25000), ('MH020', 'Thiết bị y tế', 'Nhiệt kế', 'Bán lẻ theo sản phẩm', 150000);

-- Insert data into Lô_hàng
INSERT INTO Lô_hàng (Mã_nhà_cung_cấp, Số_thứ_tự, Ngày_cung_cấp, Hạn_dùng, Giá_trị, Nước_sản_xuất, Mã_hàng) VALUES
('NCC001', 1, '2024-10-01', '2025-10-01', 50000000, 'Việt Nam', 'MH001'), 
('NCC002', 1, '2024-09-15', '2025-12-15', 20000000, 'Thái Lan', 'MH002'),
('NCC003', 1, '2024-08-20', '2025-08-20', 30000000, 'Trung Quốc', 'MH003'), 
('NCC004', 1, '2024-11-01', '2025-11-01', 40000000, 'Việt Nam', 'MH004'),
('NCC005', 1, '2024-07-10', '2025-07-10', 60000000, 'Hàn Quốc', 'MH005'), 
('NCC006', 1, '2024-12-01', '2025-12-01', 25000000, 'Nhật Bản', 'MH006'),
('NCC007', 1, '2024-10-15', '2026-01-15', 15000000, 'Việt Nam', 'MH007'),
('NCC008', 1, '2024-11-10', '2025-11-10', 70000000, 'Đức', 'MH008'),
('NCC009', 1, '2024-09-01', '2026-03-01', 35000000, 'Việt Nam', 'MH009'), 
('NCC001', 2, '2024-12-01', '2026-12-01', 80000000, 'Nhật Bản', 'MH010'),
('NCC002', 2, '2024-10-01', '2026-01-01', 25000000, 'Việt Nam', 'MH011'), 
('NCC003', 2, '2024-11-15', '2026-02-15', 20000000, 'Mỹ', 'MH012'),
('NCC004', 2, '2024-08-10', '2026-08-10', 30000000, 'Trung Quốc', 'MH013'), 
('NCC005', 2, '2024-09-20', '2026-09-20', 40000000, 'Hàn Quốc', 'MH014'),
('NCC006', 2, '2024-10-05', '2026-01-05', 18000000, 'Việt Nam', 'MH015');
INSERT INTO Lô_hàng (Mã_nhà_cung_cấp, Số_thứ_tự, Ngày_cung_cấp, Hạn_dùng, Giá_trị, Nước_sản_xuất, Mã_hàng) VALUES
('NCC001', 3, '2024-10-01', '2026-10-01', 5000000, 'Việt Nam', 'MH014'),
('NCC002', 3, '2024-09-15', '2026-09-15', 4000000, 'Việt Nam', 'MH015'),
('NCC003', 3, '2024-08-21', '2026-08-21', 3000000, 'Trung Quốc', 'MH016'),
('NCC004', 3, '2024-11-01', '2026-11-01', 6000000, 'Hàn Quốc', 'MH017'),
('NCC005', 3, '2024-07-10', '2026-07-10', 7000000, 'Nhật Bản', 'MH018'),
('NCC006', 3, '2024-12-02', '2026-12-02', 2500000, 'Việt Nam', 'MH019'),
('NCC007', 2, '2024-10-16', '2026-10-16', 5000000, 'Hàn Quốc', 'MH020');
-- Insert data into Lưu_trữ
INSERT INTO Lưu_trữ (Ngày_lưu_trữ, Số_lượng, Mã_kho, Mã_nhà_cung_cấp, Số_lô) VALUES
('2024-10-02', 100, 'K001', 'NCC001', 1), 
('2024-09-16', 500, 'K002', 'NCC002', 1),
('2024-08-21', 200, 'K003', 'NCC003', 1), 
('2024-11-02', 150, 'K004', 'NCC004', 1),
('2024-07-11', 300, 'K005', 'NCC005', 1), 
('2024-12-02', 50, 'K006', 'NCC006', 1),
('2024-10-16', 400, 'K007', 'NCC007', 1), 
('2024-11-11', 100, 'K008', 'NCC008', 1),
('2024-09-02', 200, 'K009', 'NCC009', 1), 
('2024-12-02', 80, 'K001', 'NCC001', 2),
('2024-10-02', 250, 'K002', 'NCC002', 2), 
('2024-11-16', 300, 'K003', 'NCC003', 2),
('2024-08-11', 200, 'K004', 'NCC004', 2), 
('2024-09-21', 150, 'K005', 'NCC005', 2),
('2024-10-06', 100, 'K006', 'NCC006', 2);
INSERT INTO Lưu_trữ (Ngày_lưu_trữ, Số_lượng, Mã_kho, Mã_nhà_cung_cấp, Số_lô) VALUES
('2024-10-02', 100, 'K001', 'NCC001', 3),
('2024-09-16', 50, 'K002', 'NCC002', 3),
('2024-11-02', 120, 'K004', 'NCC003', 3),
('2024-07-11', 200, 'K005', 'NCC004', 3),
('2024-07-11', 200, 'K005', 'NCC005', 3),
('2024-12-02', 150, 'K006', 'NCC006', 3),
('2024-10-16', 400, 'K007', 'NCC007', 2);


-- Insert data into Kho
INSERT INTO Kho (Mã_kho, Sức_chứa, Vị_trí) VALUES
('K001', '1000 m3', 'Quận 7, HCM'), ('K002', '500 m3', 'Quận 1, HCM'), ('K003', '800 m3', 'Quận 3, HCM'),
('K004', '1200 m3', 'Bình Tân, HCM'), ('K005', '600 m3', 'Gò Vấp, HCM'), ('K006', '900 m3', 'Quận 10, HCM'),
('K007', '1500 m3', 'Tân Bình, HCM'), ('K008', '700 m3', 'Bình Thạnh, HCM'), ('K009', '1100 m3', 'Quận 5, HCM');

-- Insert data into Quản_lý_bởi
INSERT INTO Quản_lý_bởi (CCCD, Mã_kho) VALUES
('123456789002', 'K001'), ('123456789003', 'K002'), ('123456789005', 'K003'),
('123456789006', 'K004'), ('123456789008', 'K005'), ('123456789010', 'K006'),
('123456789013', 'K007'), ('123456789015', 'K008'), ('123456789017', 'K009');

-- Insert data into Thẻ_KH
INSERT INTO Thẻ_KH (Mã_KH, CCCD, Số_điện_thoại, Ngày_cấp, Tổng_tiền_đã_chi) VALUES
('KH001', '123456789002', '0912345678', '2024-01-10', 0), ('KH002', '123456789004', '0934567890', '2024-02-15', 0),
('KH003', '123456789005', '0945678901', '2024-03-20', 0), ('KH004', '123456789006', '0956789012', '2024-04-25', 0),
('KH005', '123456789008', '0978901234', '2024-05-30', 0), ('KH006', '123456789010', '0990123456', '2024-06-05', 0),
('KH007', '123456789012', '0913345678', '2024-07-10', 0), ('KH008', '123456789014', '0935567890', '2024-08-15', 0),
('KH009', '123456789016', '0957789012', '2024-09-20', 0), ('KH010', '123456789018', '0979901234', '2024-10-25', 0),
('KH011', '123456789020', '0991123456', '2024-11-30', 0); -- Assuming a phone number for the last one

-- Insert data into Địa_chỉ
INSERT INTO Địa_chỉ (Tọa_độ, Phường, Quận, Số, Đường, Người_nhận, Mô_tả) VALUES
('10.7769,106.7009', 'Bến Nghé', 'Quận 1', '123', 'Lê Lợi', 'Trần Thị Bình', 'Gần công viên'),
('10.7800,106.6900', 'Tân Định', 'Quận 3', '456', 'Hai Bà Trưng', 'Phạm Thị Dung', 'Cổng màu xanh'),
('10.7900,106.6800', 'Phường 7', 'Quận 5', '789', 'Trần Hưng Đạo', 'Hoàng Văn Em', 'Gần chợ'),
('10.7700,106.7100', 'Phường 10', 'Quận 10', '101', 'Lý Thường Kiệt', 'Vũ Thị Hoa', 'Tòa nhà cao tầng'),
('10.7600,106.7200', 'Phường 4', 'Tân Bình', '202', 'Hoàng Văn Thụ', 'Ngô Thị Lan', 'Gần sân bay'),
('10.7500,106.7300', 'Phường 5', 'Bình Thạnh', '303', 'Nguyễn Văn Cừ', 'Lý Thị Ngọc', 'Nhà mặt tiền'),
('10.7400,106.7400', 'Phường 2', 'Quận 7', '404', 'Nguyễn Thị Minh Khai', 'Hà Thị Mai', 'Gần siêu thị'),
('10.7300,106.7500', 'Phường 1', 'Gò Vấp', '505', 'Phan Văn Trị', 'Đặng Thị Oanh', 'Gần trường học'),
('10.7200,106.7600', 'Phường 14', 'Quận 10', '606', 'Cách Mạng Tháng Tám', 'Nguyễn Thị Quyên', 'Gần bệnh viện'),
('10.7100,106.7700', 'Phường 5', 'Quận 5', '707', 'An Dương Vương', 'Lê Thị Thảo', 'Gần cầu'),
('10.7000,106.7800', 'Phường 3', 'Bình Thạnh', '808', 'Đinh Bộ Lĩnh', 'Hoàng Thị Vân', 'Gần bến xe'),
('10.6900,106.7900', 'Phường 9', 'Quận 3', '909', 'Nam Kỳ Khởi Nghĩa', 'Trần Thị Bình', 'Gần trung tâm'),
('10.6800,106.8000', 'Phường 6', 'Tân Bình', '1010', 'Trường Chinh', 'Phạm Thị Dung', 'Gần chợ'),
('10.6700,106.8100', 'Phường 2', 'Quận 1', '1111', 'Nguyễn Huệ', 'Hà Thị Mai', 'Gần nhà hát'),
('10.6600,106.8200', 'Phường 4', 'Quận 7', '1212', 'Huỳnh Tấn Phát', 'Ngô Thị Lan', 'Gần sông');

-- Insert data into Hóa_đơn (với cột Ngay_lap_HD)
-- Insert data into Hóa_đơn (có Ngay_lap_HD)
INSERT INTO Hóa_đơn (Mã_HĐ, CCCD_nhân_viên, CCCD_khách, Tên_khách, Ngay_lap_HD) VALUES
('HD001', '123456789002', '123456789004', 'Phạm Thị Dung', '2025-02-05'),
('HD002', '123456789005', '123456789002', 'Trần Thị Bình', '2025-02-07'),
('HD003', '123456789006', '123456789005', 'Hoàng Văn Em', '2025-02-10'),
('HD004', '123456789008', '123456789006', 'Vũ Thị Hoa', '2025-02-12'),
('HD005', '123456789010', '123456789008', 'Ngô Thị Lan', '2025-02-15'),
('HD006', '123456789003', '123456789010', 'Lý Thị Ngọc', '2025-02-18'),
('HD007', '123456789007', '123456789012', 'Hà Thị Mai', '2025-02-21'),
('HD008', '123456789009', '123456789014', 'Đặng Thị Oanh', '2025-02-24'),
('HD009', '123456789013', '123456789016', 'Nguyễn Thị Quyên', '2025-03-01'),
('HD010', '123456789015', '123456789018', 'Lê Thị Thảo', '2025-03-03'),
('HD011', '123456789017', '123456789020', 'Hoàng Thị Vân', '2025-03-06'),
('HD012', '123456789019', '123456789002', 'Trần Thị Bình', '2025-03-09'),
('HD013', '123456789002', '123456789004', 'Phạm Thị Dung', '2025-03-12'),
('HD014', '123456789005', '123456789006', 'Vũ Thị Hoa', '2025-03-15'),
('HD015', '123456789006', '123456789008', 'Ngô Thị Lan', '2025-03-18'),
('HD016', '123456789008', '123456789010', 'Lý Thị Ngọc', '2025-03-21'),
('HD017', '123456789010', '123456789012', 'Hà Thị Mai', '2025-03-24');

-- Insert data into Hóa_đơn_qua_mạng (có Ngay_dat_hang)
INSERT INTO Hóa_đơn_qua_mạng (Mã_đơn, Hình_thức_thanh_toán, Ghi_chú, CCCD_khách, Ngay_dat_hang) VALUES
('DON001', 'Chuyển khoản trước', 'Giao hàng trong 24h', '123456789002', '2025-03-01'),
('DON002', 'Tiền mặt', 'Liên hệ trước khi giao', '123456789004', '2025-03-02'),
('DON003', 'Chuyển khoản sau', 'Giao hàng buổi sáng', '123456789005', '2025-03-04'),
('DON004', 'Tiền mặt', 'Giao hàng nhanh', '123456789006', '2025-03-06'),
('DON005', 'Chuyển khoản trước', 'Giao hàng trong 48h', '123456789008', '2025-03-08'),
('DON006', 'Tiền mặt', 'Giao hàng buổi chiều', '123456789010', '2025-03-10'),
('DON007', 'Chuyển khoản sau', 'Giao hàng trước 10h', '123456789012', '2025-03-12'),
('DON008', 'Chuyển khoản trước', 'Giao hàng trong 24h', '123456789014', '2025-03-14'),
('DON009', 'Tiền mặt', 'Liên hệ trước khi giao', '123456789016', '2025-03-16'),
('DON010', 'Chuyển khoản sau', 'Giao hàng buổi sáng', '123456789018', '2025-03-18'),
('DON011', 'Tiền mặt', 'Giao hàng nhanh', '123456789020', '2025-03-20'),
('DON012', 'Chuyển khoản trước', 'Giao hàng trong 48h', '123456789002', '2025-03-22'),
('DON013', 'Tiền mặt', 'Giao hàng buổi chiều', '123456789004', '2025-03-24'),
('DON014', 'Chuyển khoản sau', 'Giao hàng trước 10h', '123456789006', '2025-03-26');


-- Insert data into Chứa_thông_tin
INSERT INTO Chứa_thông_tin (Mã_hóa_đơn, Mã_hàng, Số_lượng) VALUES
('HD001', 'MH001', 1), ('HD002', 'MH003', 2), ('HD003', 'MH002', 150), ('HD004', 'MH005', 1),
('HD005', 'MH004', 1), ('HD006', 'MH006', 10), ('HD007', 'MH007', 200), ('HD008', 'MH008', 1),
('HD009', 'MH009', 20), ('HD010', 'MH010', 1), ('HD011', 'MH011', 5), ('HD012', 'MH012', 24),
('HD013', 'MH013', 3), ('HD014', 'MH014', 5), ('HD015', 'MH015', 15), ('HD016', 'MH016', 1),
('HD017', 'MH017', 1);

-- Insert data into Thuộc
INSERT INTO Thuộc (Tọa_độ, Mã_hàng, Mã_đơn, Khoảng_cách, Số_lượng) VALUES
('10.7769,106.7009', 'MH001', 'DON001', 5.0, 1), ('10.7769,106.7009', 'MH015', 'DON001', 5.0, 10),
('10.7800,106.6900', 'MH002', 'DON002', 3.0, 10), ('10.7800,106.6900', 'MH016', 'DON002', 3.0, 1),
('10.7900,106.6800', 'MH003', 'DON003', 4.5, 5), ('10.7900,106.6800', 'MH017', 'DON003', 4.5, 1),
('10.7700,106.7100', 'MH004', 'DON004', 6.0, 2), ('10.7600,106.7200', 'MH005', 'DON005', 7.0, 1),
('10.7500,106.7300', 'MH006', 'DON006', 2.5, 3), ('10.7400,106.7400', 'MH007', 'DON007', 3.5, 100),
('10.7300,106.7500', 'MH008', 'DON008', 4.0, 1), ('10.7200,106.7600', 'MH009', 'DON009', 5.5, 5),
('10.7100,106.7700', 'MH010', 'DON010', 6.5, 1), ('10.7000,106.7800', 'MH011', 'DON011', 3.0, 3),
('10.6900,106.7900', 'MH012', 'DON012', 2.0, 12), ('10.6800,106.8000', 'MH013', 'DON013', 4.5, 2),
('10.6700,106.8100', 'MH014', 'DON014', 5.0, 4);

select * from thẻ_KH where CCCD='123456789002';

CALL cap_nhat_hoa_don('HD001');
CALL cap_nhat_hoa_don('HD002');
CALL cap_nhat_hoa_don('HD003');
CALL cap_nhat_hoa_don('HD004');
CALL cap_nhat_hoa_don('HD005');
CALL cap_nhat_hoa_don('HD006');
CALL cap_nhat_hoa_don('HD007');
CALL cap_nhat_hoa_don('HD008');
CALL cap_nhat_hoa_don('HD009');
CALL cap_nhat_don_mang('DON001');
CALL cap_nhat_don_mang('DON002');
CALL cap_nhat_hoa_don('HD010');
CALL cap_nhat_don_mang('DON003');
CALL cap_nhat_hoa_don('HD011');
CALL cap_nhat_don_mang('DON004');
CALL cap_nhat_don_mang('DON005');
CALL cap_nhat_hoa_don('HD012');
CALL cap_nhat_don_mang('DON006');
CALL cap_nhat_hoa_don('HD013');
CALL cap_nhat_don_mang('DON007');
CALL cap_nhat_don_mang('DON008');
CALL cap_nhat_hoa_don('HD014');
CALL cap_nhat_don_mang('DON009');
CALL cap_nhat_don_mang('DON010');
CALL cap_nhat_hoa_don('HD015');
CALL cap_nhat_don_mang('DON011');
CALL cap_nhat_hoa_don('HD016');
CALL cap_nhat_don_mang('DON012');
CALL cap_nhat_hoa_don('HD017');
CALL cap_nhat_don_mang('DON013');
CALL cap_nhat_don_mang('DON014');

select * from thẻ_KH where CCCD='123456789002';


SET FOREIGN_KEY_CHECKS = 1;


DROP PROCEDURE IF EXISTS ThongKeMatHangBanChay;
DELIMITER $$
CREATE PROCEDURE ThongKeMatHangBanChay
(
    IN  p_startDate DATE,         -- Ngày bắt đầu
    IN  p_endDate   DATE,         -- Ngày kết thúc
    IN  p_loaiHang  VARCHAR(99),  -- Loại hàng (NULL = tất cả)
    IN  p_minQty    INT           -- Ngưỡng SL tối thiểu (NULL hoặc <0 = 0)
)
BEGIN
    
    DECLARE v_msg VARCHAR(255);

    /* ---------- VALIDATION ---------- */
    IF p_startDate IS NULL OR p_endDate IS NULL THEN
        SIGNAL SQLSTATE '45000'
               SET MESSAGE_TEXT = 'Ngày bắt đầu / kết thúc không được NULL';
    END IF;

    IF p_startDate > p_endDate THEN
        SIGNAL SQLSTATE '45000'
               SET MESSAGE_TEXT = 'Ngày bắt đầu phải ≤ ngày kết thúc';
    END IF;

    IF p_minQty IS NULL OR p_minQty < 0 THEN
        SET p_minQty := 0;
    END IF;

    IF p_loaiHang IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM Hàng_hóa WHERE Loại = p_loaiHang) THEN
        SET v_msg := CONCAT('Không tìm thấy loại hàng: ', p_loaiHang);
        SIGNAL SQLSTATE '45000'
               SET MESSAGE_TEXT = v_msg;
    END IF;

    /* ---------- TRUY VẤN CHÍNH ---------- */
    SELECT  hh.Mã_hàng,
            hh.Tên,
            hh.Loại,
            SUM(sls.TotalQty)              AS Tong_so_luong,
            SUM((sls.TotalQty * hh.Giá) * (1 - COALESCE(sls.Ưu_đãi, 0) / 100)) AS Doanh_thu
    FROM (
            /* Bán tại quầy */
            SELECT ct.Mã_hàng, 
                   SUM(ct.Số_lượng) AS TotalQty, 
                   hd.Ưu_đãi  -- Lấy tỷ lệ ưu đãi cho từng hóa đơn
            FROM   Hóa_đơn hd
            JOIN   Chứa_thông_tin ct ON ct.Mã_hóa_đơn = hd.Mã_HĐ
            WHERE  DATE(hd.Ngay_lap_HD) BETWEEN p_startDate AND p_endDate
            GROUP BY ct.Mã_hàng, hd.Mã_HĐ, hd.Ưu_đãi  -- Nhóm theo mã hàng và hóa đơn để lấy tỷ lệ ưu đãi cho từng hóa đơn

            UNION ALL

            /* Bán online */
            SELECT t.Mã_hàng, 
                   SUM(t.Số_lượng) AS TotalQty, 
                   hdqm.Ưu_đãi  -- Lấy tỷ lệ ưu đãi cho từng hóa đơn online
            FROM   Hóa_đơn_qua_mạng hdqm
            JOIN   Thuộc t ON t.Mã_đơn = hdqm.Mã_đơn
            WHERE  DATE(hdqm.Ngay_dat_hang) BETWEEN p_startDate AND p_endDate
            GROUP BY t.Mã_hàng, hdqm.Mã_đơn, hdqm.Ưu_đãi  -- Nhóm theo mã hàng và hóa đơn để lấy tỷ lệ ưu đãi cho từng hóa đơn
         ) AS sls
    JOIN   Hàng_hóa hh ON hh.Mã_hàng = sls.Mã_hàng
    WHERE  (p_loaiHang IS NULL OR hh.Loại = p_loaiHang)
    GROUP BY hh.Mã_hàng, hh.Tên, hh.Loại
    HAVING SUM(sls.TotalQty) >= p_minQty
    ORDER BY Doanh_thu DESC,
             Tong_so_luong DESC,
             hh.Tên ASC;
END$$
DELIMITER ;



CALL ThongKeMatHangBanChay('2025-02-21', '2025-04-02', NULL, NULL);





/* Xoá thủ tục cũ nếu tồn tại */
DROP PROCEDURE IF EXISTS ThongKeNhapHangTheoNhaCungCap;
DELIMITER $$
DELIMITER $$

CREATE PROCEDURE ThongKeNhapHangTheoNhaCungCap
(
    IN  p_startDate DATE,   -- Ngày bắt đầu
    IN  p_endDate   DATE,   -- Ngày kết thúc
    IN  p_minCost   FLOAT   -- Ngưỡng chi phí tối thiểu (NULL / <0 = 0)
)
BEGIN
    /* ---------- VALIDATION ---------- */
    IF p_startDate IS NULL OR p_endDate IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Ngày bắt đầu / kết thúc không được NULL';
    END IF;

    IF p_startDate > p_endDate THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Ngày bắt đầu phải ≤ ngày kết thúc';
    END IF;

    IF p_minCost IS NULL OR p_minCost < 0 THEN
        SET p_minCost := 0;
    END IF;

    /* ---------- TRUY VẤN CHÍNH ---------- */
    SELECT  ncc.`Mã_nhà_cung_cấp`                        AS Ma_NCC,
            ncc.`Tên`                                    AS Ten_NCC,
            COUNT(*)                                     AS So_lo_da_nhap,
            SUM(lh.`Giá_trị`)                            AS Tong_chi_phi
    FROM          `Lô_hàng`       lh
    JOIN          `Nhà_cung_cấp`  ncc 
                ON ncc.`Mã_nhà_cung_cấp` = lh.`Mã_nhà_cung_cấp`
    WHERE DATE(lh.`Ngày_cung_cấp`) BETWEEN p_startDate AND p_endDate
    GROUP BY ncc.`Mã_nhà_cung_cấp`, ncc.`Tên`
    HAVING SUM(lh.`Giá_trị`) >= p_minCost
    ORDER BY Tong_chi_phi DESC,
             So_lo_da_nhap DESC,
             Ten_NCC ASC;

END$$

DELIMITER ;
call ThongKeNhapHangTheoNhaCungCap('2023-11-15', '2023-12-01',null)


drop function TinhSoLuongHoaDonTheoLoaiHang
DELIMITER $$

CREATE FUNCTION TinhSoLuongHoaDonTheoLoaiHang(
    loaiHang VARCHAR(99),
    startDate DATE,
    endDate DATE
)
RETURNS VARCHAR(255)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE soLuongHoaDon INT DEFAULT 0;
    DECLARE result VARCHAR(255) DEFAULT '';

    -- Kiểm tra tham số đầu vào
    IF loaiHang IS NULL OR loaiHang = '' THEN
        RETURN 'Lỗi: Loại hàng không được để trống.';
    END IF;
    
    IF startDate IS NULL OR endDate IS NULL THEN
        RETURN 'Lỗi: Ngày bắt đầu và ngày kết thúc không được để trống.';
    END IF;
    
    IF startDate > endDate THEN
        RETURN 'Lỗi: Ngày bắt đầu không thể sau ngày kết thúc.';
    END IF;

    -- Tính số lượng hóa đơn đã mua loại hàng trong khoảng thời gian (bao gồm cả mua trực tiếp và qua mạng)
    SELECT COUNT(DISTINCT order_id)  -- Đếm số hóa đơn duy nhất
    INTO soLuongHoaDon
    FROM (
            -- Bán tại quầy
            SELECT hd.Mã_HĐ AS order_id
            FROM   Hóa_đơn hd
            JOIN   Chứa_thông_tin ct ON hd.Mã_HĐ = ct.Mã_hóa_đơn
            JOIN   Hàng_hóa hh ON ct.Mã_hàng = hh.Mã_hàng
            WHERE  hh.Loại = loaiHang
            AND    DATE(hd.Ngay_lap_HD) BETWEEN startDate AND endDate
            
            UNION ALL

            -- Bán qua mạng
            SELECT hdqm.Mã_đơn AS order_id  -- Mã đơn trong Hóa_đơn_qua_mạng
            FROM   Hóa_đơn_qua_mạng hdqm
            JOIN   Thuộc t ON t.Mã_đơn = hdqm.Mã_đơn
            JOIN   Hàng_hóa hh ON t.Mã_hàng = hh.Mã_hàng
            WHERE  hh.Loại = loaiHang
            AND    DATE(hdqm.Ngay_dat_hang) BETWEEN startDate AND endDate
    ) AS allOrders;

    -- Trả về kết quả
    IF soLuongHoaDon > 0 THEN
        RETURN CONCAT('Số lượng hóa đơn đã mua loại hàng "', loaiHang, '" từ ', DATE_FORMAT(startDate, '%Y-%m-%d'), ' đến ', DATE_FORMAT(endDate, '%Y-%m-%d'), ' là: ', soLuongHoaDon, ' hóa đơn.');
    ELSE
        RETURN CONCAT('Không có hóa đơn nào mua loại hàng "', loaiHang, '" trong khoảng thời gian từ ', DATE_FORMAT(startDate, '%Y-%m-%d'), ' đến ', DATE_FORMAT(endDate, '%Y-%m-%d'), '.');
    END IF;
END$$


DELIMITER ;
select TinhSoLuongHoaDonTheoLoaiHang('Điện tử','2023-03-15','2023-03-16');
 
DELIMITER $$
CREATE FUNCTION TinhTongDoanhThuTheoThoiGian(startDate DATE, endDate DATE)
RETURNS FLOAT
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE doanhThuTaiCuaHang FLOAT DEFAULT 0;
    DECLARE doanhThuQuaMang FLOAT DEFAULT 0;
    DECLARE tongDoanhThu FLOAT DEFAULT 0;
    IF startDate IS NULL OR endDate IS NULL THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Ngày bắt đầu hoặc ngày kết thúc không hợp lệ (NULL).';
    END IF;
    IF startDate > endDate THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Ngày bắt đầu không thể sau ngày kết thúc.';
    END IF;
    SELECT SUM(HD.Giá) INTO doanhThuTaiCuaHang
    FROM Hóa_đơn HD
    WHERE DATE(HD.Ngay_lap_HD) BETWEEN startDate AND endDate; 
    SELECT SUM(HDQM.Giá) INTO doanhThuQuaMang
    FROM Hóa_đơn_qua_mạng HDQM
    WHERE DATE(HDQM.Ngay_dat_hang) BETWEEN startDate AND endDate;
    SET tongDoanhThu = COALESCE(doanhThuTaiCuaHang, 0) + COALESCE(doanhThuQuaMang, 0);

    RETURN tongDoanhThu;
END$$
DELIMITER ;

SELECT TinhTongDoanhThuTheoThoiGian('2025-01-01', '2025-03-01') AS Profit; 

-- use assginment;

-- INSERT INTO Hóa_đơn_qua_mạng (Mã_đơn, Hình_thức_thanh_toán, Ghi_chú, CCCD_khách) VALUES
-- ('DON015', 'Chuyển khoản sau', 'Giao hàng trước 10h', '123456789002');

