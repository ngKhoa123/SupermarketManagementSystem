const API_URL = "/products/";
let currentPage = 1;
const limit = 10;

// Load danh sách sản phẩm
async function loadProducts() {
    const response = await fetch(`${API_URL}?skip=${(currentPage - 1) * limit}&limit=${limit}`);
    const products = await response.json();
    renderProducts(products);
    updatePagination(products.length);
}

// Render sản phẩm ra bảng
function renderProducts(products) {
    const tbody = document.getElementById("product-list");
    tbody.innerHTML = "";

    products.forEach(p => {
        const row = document.createElement("tr");
        row.innerHTML = `
            <td>${p.Mã_hàng}</td>
            <td>${p.Tên}</td>
            <td>${p.Giá?.toLocaleString() || ""}</td>
            <td>${p.Cách_bán || "N/A"}</td>
            <td>${p.Hàng_tồn_kho ?? 0}</td>
            <td>${p.Loại || "N/A"}</td>
            <td class="text-center">
                <div class="flex justify-center gap-3">
                    <button class="text-blue-500" onclick="openEditModal('${p.Mã_hàng}', '${p.Tên}', '${p.Loại}', '${p.Cách_bán}', ${p.Giá}, ${p.Hàng_tồn_kho ?? 0})">✏️</button>
                    <button class="text-red-500" onclick="deleteProduct('${p.Mã_hàng}')">🗑️</button>
                </div>
            </td>
        `;
        tbody.appendChild(row);
    });
}

// Tìm kiếm sản phẩm
async function searchProducts() {
    const keyword = document.getElementById("search").value;
    const response = await fetch(`${API_URL}?filter_name=${keyword}&skip=0&limit=${limit}`);
    const products = await response.json();
    renderProducts(products);
}

// Mở Modal chỉnh sửa
function openEditModal(maHang, ten, loai, cachBan, gia, tonKho) {
    const modal = document.getElementById("editModal");
    modal.style.display = "flex";

    document.getElementById("editMaHang").value = maHang;
    document.getElementById("editTen").value = ten;
    document.getElementById("editLoai").value = loai;
    document.getElementById("editCachBan").value = cachBan;
    document.getElementById("editGia").value = gia;
    document.getElementById("editTonKho").value = tonKho;
}

// Đóng Modal
function closeEditModal() {
    const modal = document.getElementById("editModal");
    modal.style.display = "none";
}

// Gửi yêu cầu cập nhật sản phẩm
async function submitEdit() {
    const maHang = document.getElementById("editMaHang").value;
    const ten = document.getElementById("editTen").value;
    const loai = document.getElementById("editLoai").value;
    const cachBan = document.getElementById("editCachBan").value;
    const gia = document.getElementById("editGia").value;
    const tonKho = document.getElementById("editTonKho").value;

    const response = await fetch(`${API_URL}${maHang}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            Tên: ten,
            Loại: loai,
            Cách_bán: cachBan,
            Giá: parseFloat(gia),
            Hàng_tồn_kho: parseInt(tonKho)
        })
    });

    if (response.ok) {
        alert("Cập nhật thành công!");
        closeEditModal();
        loadProducts();
    } else {
        alert("Lỗi cập nhật!");
    }
}

// Xóa sản phẩm
async function deleteProduct(maHang) {
    if (!confirm("Bạn có chắc chắn muốn xóa sản phẩm này?")) return;
    try {
        const response = await fetch(`${API_URL}${maHang}`, {
            method: "DELETE",
            headers: { "Content-Type": "application/json" }
        });

        if (response.ok) {
            alert("Xóa sản phẩm thành công!");
            loadProducts();
        } else {
            const errorData = await response.json();
            alert(`Lỗi: ${errorData.detail || 'Không thể xóa sản phẩm'}`);
        }
    } catch (error) {
        alert("Lỗi khi xóa sản phẩm");
        console.error("Error deleting product:", error);
    }
}

// Phân trang
function prevPage() {
    if (currentPage > 1) {
        currentPage--;
        loadProducts();
    }
}

function nextPage() {
    currentPage++;
    loadProducts();
}

function updatePagination(count) {
    document.getElementById("page-num").textContent = currentPage;
}

window.onload = loadProducts;
