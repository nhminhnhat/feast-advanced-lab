# Checkpoint 01: Kiến Trúc UI Hiện Đại Cho Hệ Thống MLOps

## 1. Vấn đề của cách làm cũ (Monolithic UI Script)
Thông thường, người mới bắt đầu làm Streamlit hay viết toàn bộ giao diện vào một file duy nhất `UI_app.py` dài 400 - 600 dòng:
- **Spaghetti Code**: Trộn lẫn giữa gọi mạng (`requests.get`), xử lý dữ liệu (`pandas`), vẽ đồ thị (`plotly`), và dựng layout (`st.columns`).
- **Khó bảo trì**: Khi muốn sửa một logic tính toán hoặc đổi endpoint API, toàn bộ giao diện có nguy cơ bị gãy.
- **Không có tính module hóa**: Không thể tái sử dụng một component (như Gauge chart) ở trang khác.

## 2. Kiến trúc Hiện đại (Layered Modular UI)
Một ứng dụng UI chuyên nghiệp trong doanh nghiệp tuân theo cấu trúc phân tầng rõ ràng:

```
ui/
├── app.py                 # 🚀 Entrypoint chính (Router / Điều phối các view)
├── config.py              # ⚙️ Cấu hình (API URL, Theme, Hằng số, Timeout)
├── api_client.py          # 🌐 Tầng giao tiếp mạng (HTTP Client, Cache, Exception handling)
├── components/            # 🧩 Các UI widget dùng chung
│   ├── __init__.py
│   ├── gauge.py           # Đồng hồ đo xác suất Churn (Plotly Gauge)
│   ├── metrics_card.py    # Thẻ hiển thị chỉ số khách hàng nổi bật
│   └── sidebar.py         # Thanh sidebar kiểm tra Health & System Info
├── views/                 # 🖥️ Các Tab nghiệp vụ độc lập (Feature Views)
│   ├── __init__.py
│   ├── tab_lookup.py      # View 1: Tra cứu Feast Online Store theo ID
│   ├── tab_simulation.py  # View 2: Giả lập What-If trên RAM
│   └── tab_health.py      # View 3: Data Contract & Model Metadata
└── notes/                 # 📚 Kho tài liệu tư duy & Checkpoint học tập
    ├── 01_kien_truc_ui_hien_dai.md
    ├── 02_mach_tu_duy_thieu_gi_can_gi.md
    └── 03_lo_trinh_checkpoint_thuc_thi.md
```

## 3. Nguyên lý Thiết kế Cốt lõi
1. **Dumb UI - Smart Backend**: UI chỉ chịu trách nhiệm **Hiển thị (Presentation)** và **Thu thập Input (User Interaction)**. Mọi logic phái sinh, dự đoán, tiền xử lý đều do Backend FastAPI và Feast đảm nhiệm.
2. **Single Source of Truth**: URL của API backend, các cấu hình timeout, màu sắc trạng thái chỉ được định nghĩa một lần duy nhất tại `ui/config.py`.
3. **Decoupled API Client**: UI không bao giờ gọi trực tiếp `requests.post(...)` trong file giao diện. Tất cả cuộc gọi mạng được đóng gói vào class `APIClient` trong `ui/api_client.py`.
