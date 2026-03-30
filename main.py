from fastapi import FastAPI, Request, Depends, HTTPException, status, Form, Query
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordRequestForm
import mysql.connector
from routers.employee import router as employee_router
from routers.product import router as product_router
from routers.online_order import router as online_order_router
from routers.report import router as report_router
from auth import authenticate_user, create_access_token, get_current_user
from fastapi.middleware.cors import CORSMiddleware
from database import get_db
from routers.employee import get_all_employees_list
from sqlalchemy.orm import Session
from typing import Optional
import repository.employee as employee_repo
from repository import product as product_repo 
from routers import customer

app = FastAPI(
    title="Assignment API",
    description="API quản lý cho hệ thống cửa hàng (Nhân viên, Sản phẩm, Đơn hàng, Báo cáo)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Jinja2 templates
templates = Jinja2Templates(directory="templates")

# Include routers
app.include_router(employee_router, dependencies=[Depends(get_current_user)])
app.include_router(product_router, dependencies=[Depends(get_current_user)])
app.include_router(online_order_router, dependencies=[Depends(get_current_user)])
app.include_router(report_router, dependencies=[Depends(get_current_user)])
app.include_router(customer.router)

# Hiển thị trang login (GET)
@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

# Xử lý login form (POST)
@app.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.username})
    response = RedirectResponse(url="/dashboard", status_code=302)
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        max_age=1800
    )
    return response

@app.post("/logout")
async def logout(response: HTMLResponse):
    response.delete_cookie("access_token")
    return {"message": "Đã đăng xuất"}

# Route index (chuyển hướng về login)
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return RedirectResponse(url="/login")

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/employees")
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
    print(f"Received params: filter_name={filter_name}, sort_by={sort_by}, sort_dir={sort_dir}, filter_type={filter_type}, skip={skip}, limit={limit}")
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

@app.get("/reports", response_class=HTMLResponse)
async def report_page(request: Request, user: str = Depends(get_current_user)):
    return templates.TemplateResponse("reports.html", {"request": request})

@app.get("/employee_form", response_class=HTMLResponse)
async def employee_form_page(request: Request, user: str = Depends(get_current_user)):
    return templates.TemplateResponse("employee_form.html", {"request": request})

@app.get("/reports/revenue", response_class=HTMLResponse)
async def get_revenue_form(request: Request):
    return templates.TemplateResponse("revenue.html", {"request": request})

# Hiển thị trang sản phẩm (HTML)
@app.get("/products", response_class=HTMLResponse)
async def list_products_html(request: Request, user: str = Depends(get_current_user)):
    return templates.TemplateResponse("products.html", {"request": request})

@app.get("/products/add", response_class=HTMLResponse)
async def add_product_page(request: Request, user: str = Depends(get_current_user)):
    return templates.TemplateResponse("product_add.html", {"request": request})


@app.get("/manage", response_class=HTMLResponse)
async def list_products_html(request: Request, user: str = Depends(get_current_user)):
    return templates.TemplateResponse("customer.html", {"request": request})


@app.get("/employee_edit", response_class=HTMLResponse)
async def edit_employee_form(request: Request):
    return templates.TemplateResponse("employee_edit.html", {"request": request})