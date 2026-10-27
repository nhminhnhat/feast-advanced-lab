# Checkpoint 02: Mạch Tư Duy "Thiếu Gì - Cần Gì" Trong Thiết Kế UI MLOps

Để xây dựng một giao diện không chỉ "chạy được" mà còn đạt chuẩn Production, ta cần phân mảnh tư duy theo 4 câu hỏi trọng tâm:

---

## 1. Mạch Tư Duy 1: Người dùng cuối (User Persona) là ai và họ cần gì?
Trong một bài toán Churn dự đoán khách hàng rời bỏ mạng viễn thông, có 3 nhóm người dùng:

| Nhóm người dùng | Mục tiêu nghiệp vụ | UI cần cung cấp tính năng gì? |
| :--- | :--- | :--- |
| **Nhân viên CSKH (Operations)** | Cần biết nhanh khách hàng gọi lên tổng đài có sắp rời mạng không để chào gói cước ưu đãi. | - Tra cứu theo ID (Tab 1)<br/>- Đèn cảnh báo Đỏ / Vàng / Xanh rõ ràng.<br/>- Đề xuất hành động tức thì (Actionable Advice). |
| **Chuyên viên Marketing / Product** | Muốn thử nghiệm chính sách: "Nếu giảm cước $10/tháng và khuyến mãi thêm 1 dịch vụ, tỷ lệ rời bỏ giảm bao nhiêu %?". | - Giả lập What-If với thanh trượt Slider (Tab 2)<br/>- Chạy thử nghiệm tức thì trên RAM, không làm sai lệch số liệu trong kho Feast. |
| **Kỹ sư MLOps / DevOps** | Cần kiểm tra model nào đang phục vụ, feature freshness ra sao, API có sống không. | - Đèn trạng thái API Health trên Sidebar.<br/>- Bảng Data Contract & Metadata mô hình (Tab 3). |

---

## 2. Mạch Tư Duy 2: Phân tích Khoảng trống (Gap Analysis) - "Thiếu Gì - Cần Gì?"

### ❌ Thiếu sót 1: UI bị sập khi Backend Offline
- **Vấn đề**: Nếu FastAPI chưa bật mà người dùng mở Streamlit, giao diện sẽ văng ra một vệt lỗi đỏ dài dòng (`requests.exceptions.ConnectionError`).
- **Giải pháp**: Xây dựng **Sidebar Health Checker** chủ động `ping` backend trước. Nếu offline, hiển thị thẻ thông báo hướng dẫn bật server (`uv run python api/app.py`), khóa tạm thời các nút bấm để bảo vệ ứng dụng.

### ❌ Thiếu sót 2: Gọi mạng lặp đi lặp lại làm chậm giao diện
- **Vấn đề**: Mỗi lần người dùng đổi tab hoặc bấm nút, Streamlit chạy lại toàn bộ script từ đầu. Nếu cứ gọi lại `/health` hay metadata liên tục, UI sẽ có độ trễ giật lag.
- **Giải pháp**: Tận dụng cơ chế **Caching** của Streamlit (`@st.cache_data(ttl=60)`) cho các thông tin tĩnh/bán tĩnh.

### ❌ Thiếu sót 3: Thiếu tính liên kết hành động (Missing Actionability)
- **Vấn đề**: Dự đoán ra "Rủi ro: 75%" rồi dừng lại thì nhân viên CSKH không biết phải làm gì tiếp theo.
- **Giải pháp**: Thêm **Khối Khuyến nghị Nghiệp vụ (Prescriptive Analytics)**:
  - Rủi ro Cao ($> 70\%$): Đề xuất tặng voucher giảm giá cước 15%, gọi điện chăm sóc đặc biệt.
  - Rủi ro Trung bình ($40\% - 70\%$): Gửi email khảo sát chất lượng dịch vụ.
  - Rủi ro Thấp ($< 40\%$): Giới thiệu các gói dịch vụ gia tăng (Cross-sell).

### ❌ Thiếu sót 4: Nhập liệu sai hoặc không tìm thấy dữ liệu (Edge Cases)
- **Vấn đề**: Người dùng gõ một ID không có trong Feast Online Store hoặc để trống trường nhập.
- **Giải pháp**: Bẫy lỗi 404 thân thiện, đồng thời cung cấp sẵn danh sách **ID Mẫu** (Quick-select) để người dùng chỉ cần click là test được ngay.
