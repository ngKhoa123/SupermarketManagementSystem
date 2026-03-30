import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load biến môi trường từ file .env (nếu có)
load_dotenv()

# Lấy URL kết nối từ biến môi trường hoặc đặt giá trị mặc định
# Đảm bảo bạn đã cài đặt mysql-connector-python: pip install mysql-connector-python
# Cấu trúc: mysql+mysqlconnector://user:password@host:port/database_name
SQLALCHEMY_DATABASE_URL = os.getenv(
    "DATABASE_URL", "mysql+mysqlconnector://root:123456@localhost:3306/Assignment"
)
# Thay thế 'root', '', 'localhost', '3306', 'Assignment' bằng thông tin thực tế nếu không dùng .env

try:
    # pool_recycle: Tái sử dụng connection sau 3600 giây để tránh lỗi connection timeout của MySQL
    engine = create_engine(SQLALCHEMY_DATABASE_URL, pool_recycle=3600)
    # Kiểm tra kết nối ban đầu
    with engine.connect() as connection:
        print("Database connection successful!")
except Exception as e:
    print(f"Error connecting to database: {e}")
    # Có thể thoát chương trình hoặc xử lý lỗi phù hợp
    exit()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    Dependency function to get a database session.
    Ensures the session is closed after the request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
