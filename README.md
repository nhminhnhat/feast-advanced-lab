# Feast Advanced Lab - End-to-End MLOps Pipeline

Hệ thống dự đoán khách hàng rời bỏ mạng (Telco Churn Prediction) sử dụng:
- **Feast Feature Store**: Quản lý feature tập trung (Offline Parquet + Online SQLite/Redis).
- **DVC (Data Version Control)**: Quản lý phiên bản dữ liệu và tự động hóa ML Pipeline (`dvc.yaml`).
- **Scikit-Learn Pipeline**: Đóng gói tiền xử lý (`SimpleImputer`) và mô hình (`RandomForestClassifier`).
- **FastAPI**: Phục vụ suy luận thời gian thực (Real-time Serving API).
