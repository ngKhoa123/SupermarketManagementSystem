async function calculateRevenue() {
    const token = localStorage.getItem("access_token");
    const startDate = document.getElementById("startDate").value;
    const endDate = document.getElementById("endDate").value;
    const resultDiv = document.getElementById("revenueResult");

    try {
        const response = await fetch("http://localhost:8000/reports/revenue", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}` // 👈 Gửi token qua header
            },
            body: JSON.stringify({ startDate, endDate })
        });

        const result = await response.json();
        if (response.ok) {
            resultDiv.innerHTML = `Tổng doanh thu: ${result.revenue.toLocaleString()} VNĐ`;
        } else {
            resultDiv.innerHTML = result.detail || "Lỗi khi tính doanh thu";
        }
    } catch (error) {
        resultDiv.innerHTML = "Lỗi kết nối server";
    }
}
