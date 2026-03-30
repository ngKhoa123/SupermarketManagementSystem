const API_URL = "http://localhost:8000/employees/";

// Lấy danh sách nhân viên
async function loadEmployees() {
    const token = localStorage.getItem("access_token");
    if (!token) {
        alert("Bạn chưa đăng nhập hoặc phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.");
        window.location.href = "/templates/login.html"; // hoặc đường dẫn trang login của bạn
        return;
    }

    const filterName = document.getElementById("filterName")?.value || "";
    const sortBy = document.getElementById("sortBy")?.value || "hoten";

    try {
        const response = await fetch(`${API_URL}?filter_name=${filterName}&sort_by=${sortBy}`, {
            headers: { "Authorization": `Bearer ${token}` }
        });

        if (response.status === 401) {
            alert("Phiên đăng nhập không hợp lệ. Vui lòng đăng nhập lại.");
            localStorage.removeItem("access_token");
            window.location.href = "/templates/login.html";
            return;
        }

        const employees = await response.json();
        const tbody = document.getElementById("employeeList");
        tbody.innerHTML = "";

        employees.forEach(emp => {
            const row = document.createElement("tr");
            row.innerHTML = `
                <td>${emp.CCCD}</td>
                <td>${emp.con_nguoi.Họ_tên}</td>
                <td>
                    <button onclick="viewEmployee('${emp.CCCD}')">Xem</button>
                    <button onclick="deleteEmployee('${emp.CCCD}')">Xóa</button>
                </td>
            `;
            tbody.appendChild(row);
        });
    } catch (error) {
        alert("Lỗi khi tải danh sách nhân viên");
    }
}


// Xem chi tiết nhân viên
async function viewEmployee(cccd) {
    localStorage.setItem("edit_cccd", cccd);
    window.location.href = "/templates/employee_detail.html";
}

// Tải chi tiết nhân viên
async function loadEmployeeDetails() {
    const cccd = localStorage.getItem("edit_cccd");
    const token = localStorage.getItem("access_token");
    try {
        const response = await fetch(`${API_URL}${cccd}`, {
            headers: { "Authorization": `Bearer ${token}` }
        });
        const emp = await response.json();
        const detailsDiv = document.getElementById("employeeDetails");
        detailsDiv.innerHTML = `
            <p><strong>CCCD:</strong> ${emp.CCCD}</p>
            <p><strong>Họ Tên:</strong> ${emp.con_nguoi.Họ_tên}</p>
            <p><strong>Email:</strong> ${emp.Email || "N/A"}</p>
            <p><strong>Ngày Bắt Đầu:</strong> ${emp.Ngày_bắt_đầu || "N/A"}</p>
            <p><strong>Số Điện Thoại:</strong> ${emp.sdt.map(s => s.sđt).join(", ") || "N/A"}</p>
            ${emp.ban_thoi_gian_info ? `
                <p><strong>Loại Nhân Viên:</strong> Bán Thời Gian</p>
                <p><strong>Lương Giờ:</strong> ${emp.ban_thoi_gian_info.Lương_giờ || "N/A"}</p>
                <p><strong>Hợp Đồng Thời Vụ:</strong> ${emp.ban_thoi_gian_info.Hợp_đồng_thời_vụ || "N/A"}</p>
            ` : emp.toan_thoi_gian_info ? `
                <p><strong>Loại Nhân Viên:</strong> Toàn Thời Gian</p>
                <p><strong>Lương Cơ Bản:</strong> ${emp.toan_thoi_gian_info.Lương_cơ_bản || "N/A"}</p>
                <p><strong>Trợ Cấp:</strong> ${emp.toan_thoi_gian_info.Trợ_cấp || "N/A"}</p>
                <p><strong>Bảo Hiểm:</strong> ${emp.toan_thoi_gian_info.Bảo_hiểm || "N/A"}</p>
            ` : ""}
        `;
    } catch (error) {
        alert("Lỗi khi tải chi tiết nhân viên");
    }
}

// Xóa nhân viên
async function deleteEmployee(cccd) {
    const token = localStorage.getItem("access_token");
    try {
        const response = await fetch(`${API_URL}${cccd}`, {
            method: "DELETE",
            headers: { "Authorization": `Bearer ${token}` }
        });
        if (response.ok) {
            alert("Xóa nhân viên thành công!");
            window.location.href = "/templates/employees.html";
        } else {
            const result = await response.json();
            alert(result.detail || "Lỗi khi xóa nhân viên");
        }
    } catch (error) {
        alert("Lỗi khi xóa nhân viên");
    }
}

// Sửa nhân viên
function editEmployee() {
    window.location.href = "/templates/employee_form.html?edit=true";
}

// Thêm hoặc sửa nhân viên
document.getElementById("employeeForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const token = localStorage.getItem("access_token");
    const isEdit = new URLSearchParams(window.location.search).get("edit") === "true";
    const cccd = document.getElementById("cccd").value;
    const data = {
        CCCD: cccd,
        con_nguoi: { Họ_tên: document.getElementById("hoten").value },
        sdt_list: document.getElementById("sdt").value ? [{ sđt: document.getElementById("sdt").value }] : [],
        Email: document.getElementById("email").value || null,
        Ngày_bắt_đầu: document.getElementById("ngayBatDau").value || null,
        ban_thoi_gian: document.getElementById("loaiNhanVien").value === "part_time" ? {
            Lương_giờ: parseFloat(document.getElementById("luongGio").value) || null,
            Hợp_đồng_thời_vụ: document.getElementById("hopDongThoiVu").value || null
        } : null,
        toan_thoi_gian: document.getElementById("loaiNhanVien").value === "full_time" ? {
            Lương_cơ_bản: parseFloat(document.getElementById("luongCoBan").value) || null,
            Trợ_cấp: parseFloat(document.getElementById("troCap").value) || null,
            Bảo_hiểm: document.getElementById("baoHiem").value || null
        } : null
    };

    try {
        const method = isEdit ? "PUT" : "POST";
        const url = isEdit ? `${API_URL}${cccd}` : API_URL;
        const response = await fetch(url, {
            method: method,
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
            body: JSON.stringify(isEdit ? { ...data, con_nguoi_update: data.con_nguoi, sdt_add: data.sdt_list } : data)
        });
        if (response.ok) {
            alert(isEdit ? "Cập nhật nhân viên thành công!" : "Thêm nhân viên thành công!");
            window.location.href = "/templates/employees.html";
        } else {
            const result = await response.json();
            alert(result.detail || "Lỗi khi lưu nhân viên");
        }
    } catch (error) {
        alert("Lỗi khi lưu nhân viên");
    }
});

// Tải dữ liệu khi sửa
if (new URLSearchParams(window.location.search).get("edit") === "true") {
    document.getElementById("formTitle").textContent = "Sửa Nhân Viên";
    const token = localStorage.getItem("access_token");
    const cccd = localStorage.getItem("edit_cccd");
    fetch(`${API_URL}${cccd}`, {
        headers: { "Authorization": `Bearer ${token}` }
    })
    .then(response => response.json())
    .then(emp => {
        document.getElementById("cccd").value = emp.CCCD;
        document.getElementById("cccd").disabled = true;
        document.getElementById("hoten").value = emp.con_nguoi.Họ_tên;
        document.getElementById("sdt").value = emp.sdt[0]?.sđt || "";
        document.getElementById("email").value = emp.Email || "";
        document.getElementById("ngayBatDau").value = emp.Ngày_bắt_đầu || "";
        if (emp.ban_thoi_gian_info) {
            document.getElementById("loaiNhanVien").value = "part_time";
            document.getElementById("partTimeFields").style.display = "block";
            document.getElementById("luongGio").value = emp.ban_thoi_gian_info.Lương_giờ || "";
            document.getElementById("hopDongThoiVu").value = emp.ban_thoi_gian_info.Hợp_đồng_thời_vụ || "";
        } else if (emp.toan_thoi_gian_info) {
            document.getElementById("loaiNhanVien").value = "full_time";
            document.getElementById("fullTimeFields").style.display = "block";
            document.getElementById("luongCoBan").value = emp.toan_thoi_gian_info.Lương_cơ_bản || "";
            document.getElementById("troCap").value = emp.toan_thoi_gian_info.Trợ_cấp || "";
            document.getElementById("baoHiem").value = emp.toan_thoi_gian_info.Bảo_hiểm || "";
        }
    })
    .catch(() => alert("Lỗi khi tải thông tin nhân viên"));
}

// Tải dữ liệu khi vào trang
if (window.location.pathname.includes("employees.html")) {
    loadEmployees();
} else if (window.location.pathname.includes("employee_detail.html")) {
    loadEmployeeDetails();
}

