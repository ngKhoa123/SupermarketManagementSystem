document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("login-form");
    const errorEl = document.getElementById("error");

    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        const formData = new FormData(form);
        const data = new URLSearchParams();
        for (const pair of formData) {
            data.append(pair[0], pair[1]);
        }

        try {
            const response = await fetch("/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                body: data,
                redirect: "follow",
            });

            if (response.redirected) {
                // Nếu server trả về redirect (như đến /dashboard)
                window.location.href = response.url;
            } else {
                const result = await response.json();
                if (result.access_token) {
                    // Nếu vẫn muốn xử lý token, bạn có thể lưu vào cookie thủ công:
                    localStorage.setItem("access_token", result.access_token);
                    window.location.href = "/dashboard";
                } else {
                    errorEl.textContent = "Sai tài khoản hoặc mật khẩu.";
                }
            }
        } catch (error) {
            console.error("Login error:", error);
            errorEl.textContent = "Lỗi khi đăng nhập. Vui lòng thử lại.";
        }
    });
});
