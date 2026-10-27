# Checkpoint 03: Lộ Trình Triển Khai Module Hóa Từng Bước

Để xây dựng hệ thống UI theo đúng cấu trúc hiện đại, lộ trình thực thi được chia thành 5 module tuần tự:

```mermaid
flowchart LR
    CP1["1. config.py<br/>(Cấu hình tập trung)"] --> CP2["2. api_client.py<br/>(Lớp kết nối mạng)"]
    CP2 --> CP3["3. components/<br/>(Widget dùng chung)"]
    CP3 --> CP4["4. views/<br/>(3 Tab nghiệp vụ)"]
    CP4 --> CP5["5. app.py<br/>(Main Orchestrator)"]
```

---

## 🎯 Chi tiết từng Module cần xây dựng

### Module 1: `ui/config.py` (Cấu hình)
- Quản lý URL của FastAPI Backend (đọc từ biến môi trường `API_URL` với fallback `http://localhost:8000`).
- Định nghĩa bảng màu trạng thái (`low`: Xanh lá, `medium`: Cam, `high`: Đỏ).
- Danh sách khách hàng mẫu để test nhanh.

### Module 2: `ui/api_client.py` (Tầng giao tiếp API)
- Tạo class `APIClient` bọc toàn bộ HTTP calls:
  - `check_health()`: Kiểm tra server online/offline.
  - `get_features(customer_id)`: Lấy 10 đặc trưng Feast.
  - `predict(customer_id)`: Dự đoán cho khách hàng có sẵn.
  - `predict_custom(payload)`: Dự đoán kịch bản What-If trên RAM.

### Module 3: `ui/components/` (Các Component dùng chung)
- `gauge.py`: Vẽ biểu đồ đồng hồ Plotly Gauge hiển thị % rủi ro kèm vạch phân ngưỡng.
- `sidebar.py`: Hiển thị trạng thái kết nối backend, thông tin mô hình, hướng dẫn nhanh.

### Module 4: `ui/views/` (Từng Tab độc lập)
- `tab_lookup.py`: Giao diện tra cứu ID Feast $\rightarrow$ hiển thị metrics $\rightarrow$ vẽ biểu đồ $\rightarrow$ đề xuất hành động.
- `tab_simulation.py`: Giao diện chia 2 cột: Cột trái gồm các thanh trượt Sliders $\rightarrow$ Cột phải hiển thị kết quả phân tích What-If tức thời.
- `tab_health.py`: Giao diện hiển thị Data Contract, Feature Names, và các ngưỡng thống kê đã đóng băng (`feature_stats`).

### Module 5: `ui/app.py` (File chạy chính)
- Khởi tạo Streamlit page config.
- Gọi `render_sidebar()`.
- Tạo `st.tabs` và nạp 3 view tương ứng vào từng tab.
