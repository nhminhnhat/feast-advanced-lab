# Checkpoint 05: Tổng Kết Tiến Độ, Kiến Trúc UI & Mạch Làm Việc Tiếp Theo

Tài liệu này lưu trữ toàn bộ trạng thái hiện tại, định hướng kiến trúc và quy ước làm việc để tiếp tục phát triển dự án mà không bị loãng context.

---

## 1. Vai Trò Của Module UI Trong Toàn Bộ Hệ Thống MLOps
Trong hệ thống Telco Churn MLOps, giao diện không đơn thuần là một trang demo mà là **Trung tâm Điều hành Nghiệp vụ (Business Operations Hub)**:
- **Tầng Dữ liệu**: DVC quản lý phiên bản dữ liệu và mô hình; Feast quản lý trích xuất đặc trưng (Feature Store).
- **Tầng Serving**: FastAPI cung cấp các API chuẩn RESTful (`/health`, `/predict`, `/predict/custom`, `/features/{id}`).
- **Tầng Giao diện (Module `ui/`)**: Cung cấp giao diện tương tác cho 3 nhóm đối tượng:
  1. *Nhân viên CSKH (Tab 1)*: Tra cứu ID khách hàng thời gian thực từ Feast Online Store, nhận cảnh báo rủi ro rời mạng (Gauge Chart) và khuyến nghị chính sách ưu đãi.
  2. *Chuyên viên Marketing/Product (Tab 2)*: Kéo thả các thanh trượt What-If để mô phỏng kịch bản (ví dụ: giảm cước $10 thì rủi ro giảm bao nhiêu %) chạy 100% trên RAM, không làm ô nhiễm database.
  3. *Kỹ sư MLOps (Tab 3 & Sidebar)*: Giám sát API Health, Data Contract và thông số đóng băng của mô hình.

---

## 2. Bốn Nguyên Lý Kiến Trúc Thực Chiến Đang Áp Dụng
1. **Dumb UI - Smart Backend**: UI tuyệt đối không tự tính toán công thức phái sinh hay nạp model. Mọi logic phái sinh do Backend xử lý.
2. **The Facade Gatekeeper (`ui/api_client.py`)**: Toàn bộ cuộc gọi mạng bọc qua class `APIClient`, có `try...except` chống crash và `@st.cache_data(ttl=30)` chống spam server khi Streamlit re-run.
3. **Single Source of Truth (`ui/config.py`)**: URLs, mã màu Hex, danh sách mẫu tập trung tại một nơi, đọc qua `os.getenv` để tự động tương thích giữa chạy Local và chạy Docker.
4. **Phân mảnh tải Cục bộ (`@st.fragment`)**: Tách nhỏ giao diện các Tab để khi người dùng kéo slider thì chỉ có Tab đó chạy lại, Sidebar và Header đứng yên như một ứng dụng React.

---

## 3. Trạng Thái Mã Nguồn Hiện Tại (Current State)
- `ui/config.py`: Đã hoàn thiện (cấu hình `API_BASE_URL`, `RISK_COLORS`, `SAMPLE_CUSTOMERS`, `APP_TITLE`).
- `ui/api_client.py`: Đang viết dở ở dòng 9 (`def check_health()`).
- `ui/components/`: Đã có `__init__.py`, chưa viết `gauge.py` và `sidebar.py`.
- `ui/views/`: Đã có `__init__.py`, chưa viết 3 tab nghiệp vụ.
- `ui/app.py`: Chưa tạo.

---

## 4. Lộ Trình Triển Khai Từng Bước Kế Tiếp
- **Bước 1**: Hoàn thiện nốt phần thân của `ui/api_client.py` (từng hàm, giải thích kỹ `Tuple`, `try-except`).
- **Bước 2**: Viết `ui/components/gauge.py` (vẽ biểu đồ Plotly Gauge 3 dải màu).
- **Bước 3**: Viết `ui/components/sidebar.py` (gọi `APIClient.check_health()` hiển thị đèn xanh/đỏ).
- **Bước 4**: Viết `ui/views/tab_lookup.py` (Tra cứu Feast + 4 thẻ metrics + Gauge + gợi ý CSKH).
- **Bước 5**: Viết `ui/views/tab_simulation.py` (Áp dụng `@st.fragment` + What-If sliders).
- **Bước 6**: Viết `ui/views/tab_health.py` (Hiển thị Data Contract).
- **Bước 7**: Viết `ui/app.py` (Lắp ráp tất cả và chạy thử nghiệm bằng `uv run streamlit run ui/app.py`).
- **Bước 8**: Đóng gói Docker Compose (`docker-compose.yaml`) chạy đồng thời cả API và UI.
