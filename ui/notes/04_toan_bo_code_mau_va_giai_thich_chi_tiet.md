# Checkpoint 04: Toàn Bộ Mã Nguồn UI Tham Chiếu & Giải Thích Chi Tiết

Tài liệu này lưu trữ toàn bộ code hoàn chỉnh của các module UI còn lại theo cấu trúc phân tầng chuẩn. Bạn có thể xem lại bất kỳ lúc nào để học và đối chiếu.

---

## 1. `ui/components/gauge.py` (Đồng Hồ Đo Rủi Ro Plotly)
*Nguyên lý: Dumb UI & Pure Function (Hàm thuần túy, không có tác dụng phụ, chỉ nhận tham số và vẽ)*

```python
import plotly.graph_objects as go
from ui.config import RISK_COLORS

def render_churn_gauge(probability: float, risk_level: str) -> go.Figure:
    """
    Vẽ đồng hồ đo xác suất Churn trực quan với 3 dải màu cảnh báo.
    - Dải Xanh: 0% - 40% (An toàn)
    - Dải Vàng/Cam: 40% - 70% (Cần theo dõi)
    - Dải Đỏ: 70% - 100% (Nguy cơ rời bỏ cao)
    """
    # Lấy mã màu từ config tập trung (Nguyên lý Single Source of Truth)
    gauge_color = RISK_COLORS.get(risk_level, "#3498db")

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=probability * 100,
        number={'suffix': "%", 'font': {'size': 36}},
        title={'text': f"Rủi ro: <b>{risk_level.upper()}</b>", 'font': {'size': 20, 'color': gauge_color}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "gray"},
            'bar': {'color': gauge_color},
            'steps': [
                {'range': [0, 40], 'color': "rgba(46, 204, 113, 0.2)"},
                {'range': [40, 70], 'color': "rgba(243, 156, 18, 0.2)"},
                {'range': [70, 100], 'color': "rgba(231, 76, 60, 0.2)"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 70
            }
        }
    ))
    fig.update_layout(height=260, margin=dict(l=20, r=20, t=30, b=20))
    return fig
```

---

## 2. `ui/components/sidebar.py` (Thanh Giám Sát Trạng Thái)
*Nguyên lý: Graceful Degradation (Nếu API tắt, hiển thị hướng dẫn thay vì crash)*

```python
import streamlit as st
from ui.api_client import APIClient
from ui.config import API_BASE_URL

def render_sidebar():
    """Hiển thị sidebar giám sát trạng thái kết nối Backend & Thông tin mô hình"""
    with st.sidebar:
        st.header("⚙️ Trạng thái Hệ thống")
        st.caption(f"Backend URL: `{API_BASE_URL}`")

        # Gọi APIClient đã có Caching 30s
        is_healthy, health_data = APIClient.check_health()

        if is_healthy:
            st.success("🟢 API Server: Online", icon="✅")
            st.markdown(f"- **Mô hình**: `{health_data.get('model_type', 'N/A')}`")
            st.markdown(f"- **Feature Service**: `{health_data.get('feature_service', 'N/A')}`")
            st.markdown(f"- **Số đặc trưng**: `{health_data.get('feature_count', 0)}`")
        else:
            st.error("🔴 API Server: Offline", icon="❌")
            st.info("💡 Mở terminal chạy: `uv run python api/app.py` để bật API Backend.")

        st.divider()
        st.markdown("### 📚 Hướng dẫn sử dụng")
        st.markdown("""
        - **Tab 1**: Tra cứu khách hàng có sẵn trong Feast Store.
        - **Tab 2**: Giả lập tình huống khách hàng mới (chạy trên RAM).
        - **Tab 3**: Kiểm tra Data Contract & Metadata mô hình.
        """)
```

---

## 3. `ui/views/tab_lookup.py` (Tab 1: Tra Cứu Feast)
*Nguyên lý: Tách biệt hiển thị kết quả và khuyến nghị hành động (Prescriptive Analytics)*

```python
import streamlit as st
import pandas as pd
from ui.api_client import APIClient
from ui.config import SAMPLE_CUSTOMERS
from ui.components.gauge import render_churn_gauge

def render_tab_lookup():
    st.subheader("🔍 Tra cứu và Đánh giá rủi ro khách hàng")
    st.caption("Dữ liệu được trích xuất thời gian thực (Low-latency) từ **Feast SQLite Online Store**.")

    col_input, col_action = st.columns([3, 1])
    
    with col_input:
        options = [c["label"] for c in SAMPLE_CUSTOMERS]
        selected_label = st.selectbox("Chọn khách hàng mẫu hoặc tự nhập:", options)
        
        if "Tự nhập" in selected_label:
            customer_id = st.text_input("Nhập mã Khách hàng (customerID):", value="7590-VHVEG").strip()
        else:
            # Lấy id tương ứng từ config
            customer_id = next(c["id"] for c in SAMPLE_CUSTOMERS if c["label"] == selected_label)

    with col_action:
        st.write("")
        st.write("")
        btn_run = st.button("🚀 Tra cứu & Dự đoán", type="primary", use_container_width=True)

    if btn_run:
        with st.spinner(f"Đang truy vấn Feast Online Store cho ID: {customer_id}..."):
            # 1. Lấy feature từ Feast
            status_feat, feat_res = APIClient.get_customer_features(customer_id)
            # 2. Lấy dự đoán từ Model
            status_pred, pred_res = APIClient.predict_churn(customer_id)

            if status_feat == 404 or status_pred == 404:
                st.error(f"❌ Không tìm thấy thông tin khách hàng `{customer_id}` trong Feast Online Store!")
            elif status_feat == 200 and status_pred == 200:
                features = feat_res.get("features", {})
                prob = pred_res.get("churn_probability", 0.0)
                risk = pred_res.get("risk_level", "low")
                will_churn = pred_res.get("churn_prediction", False)

                # Hiển thị 4 thẻ metrics nổi bật
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Thời gian gắn bó", f"{int(features.get('tenure', 0))} tháng")
                m2.metric("Cước hàng tháng", f"${features.get('MonthlyCharges', 0):.2f}")
                m3.metric("Tổng cước đã trả", f"${features.get('TotalCharges', 0):.2f}")
                m4.metric("Dịch vụ sử dụng", f"{int(features.get('total_services', 0))} dịch vụ")

                st.divider()

                col_gauge, col_details = st.columns([1, 1])
                with col_gauge:
                    st.markdown("#### 🎯 Kết quả Dự báo Churn")
                    st.plotly_chart(render_churn_gauge(prob, risk), use_container_width=True)

                    if will_churn:
                        st.error(f"⚠️ **CẢNH BÁO NGUY HIỂM**: Khách hàng có xu hướng **RỜI BỎ DỊCH VỤ** (Xác suất `{prob*100:.1f}%`).")
                        st.info("💡 **Gợi ý hành động CSKH**: Tặng voucher giảm 15% cước tháng tiếp theo, gọi điện chăm sóc đặc biệt.")
                    else:
                        st.success(f"🎉 Khách hàng **TRUNG THÀNH** (Xác suất rời bỏ thấp `{prob*100:.1f}%`).")
                        st.info("💡 **Gợi ý hành động CSKH**: Giới thiệu nâng cấp gói dịch vụ băng thông cao hoặc truyền hình số.")

                with col_details:
                    st.markdown("#### 📋 10 Đặc trưng từ Feast Online Store")
                    df_view = pd.DataFrame(list(features.items()), columns=["Tên đặc trưng", "Giá trị"])
                    st.dataframe(df_view, use_container_width=True, height=280)
            else:
                st.error("❌ Không thể kết nối tới server FastAPI. Vui lòng kiểm tra terminal backend.")
```

---

## 4. `ui/views/tab_simulation.py` (Tab 2: Giả Lập What-If trên RAM)
*Nguyên lý: Zero Side-Effect (Không làm ô nhiễm database Feast)*

```python
import streamlit as st
from ui.api_client import APIClient
from ui.components.gauge import render_churn_gauge

def render_tab_simulation():
    st.subheader("🧪 Giả lập Kịch bản Chăm sóc Khách hàng (What-If Analysis)")
    st.caption("Dự đoán chạy hoàn toàn trên RAM (In-Memory Inference) - **Không ghi rác vào Feature Store**.")

    col_form, col_result = st.columns([1, 1], gap="large")

    with col_form:
        st.markdown("#### ⚙️ Điều chỉnh thông số khách hàng")
        
        c1, c2 = st.columns(2)
        with c1:
            gender = st.selectbox("Giới tính:", [("Nam", 1), ("Nữ", 0)], format_func=lambda x: x[0])[1]
            senior = st.selectbox("Người cao tuổi:", [("Không", 0), ("Có", 1)], format_func=lambda x: x[0])[1]
            partner = st.selectbox("Có bạn đời/vợ/chồng:", [("Không", 0), ("Có", 1)], format_func=lambda x: x[0])[1]
            dependents = st.selectbox("Có người phụ thuộc:", [("Không", 0), ("Có", 1)], format_func=lambda x: x[0])[1]
        
        with c2:
            total_services = st.slider("Số lượng dịch vụ viễn thông:", min_value=1, max_value=8, value=3)
            tenure = st.slider("Số tháng đã gắn bó (tenure):", min_value=0, max_value=72, value=12)
            monthly_charges = st.slider("Cước hàng tháng ($):", min_value=18.0, max_value=120.0, value=65.0, step=0.5)
            # Tự động gợi ý tổng cước dựa trên số tháng
            total_charges = round(monthly_charges * max(tenure, 1), 2)
            total_charges_input = st.number_input("Tổng tiền cước đã chi trả ($):", value=float(total_charges))

        btn_simulate = st.button("⚡ Phân tích Kịch bản", type="primary", use_container_width=True)

    with col_result:
        st.markdown("#### 📊 Kết quả Mô phỏng Tức thời")
        if btn_simulate:
            payload = {
                "gender": gender,
                "SeniorCitizen": senior,
                "Partner": partner,
                "Dependents": dependents,
                "total_services": total_services,
                "tenure": tenure,
                "MonthlyCharges": monthly_charges,
                "TotalCharges": total_charges_input
            }

            with st.spinner("Đang tính toán trên RAM..."):
                status_code, res = APIClient.predict_custom(payload)

                if status_code == 200:
                    prob = res["churn_probability"]
                    risk = res["risk_level"]
                    will_churn = res["churn_prediction"]

                    st.plotly_chart(render_churn_gauge(prob, risk), use_container_width=True)

                    if will_churn:
                        st.warning(f"⚠️ Kịch bản này dẫn đến **RỦI RO CAO** (Xác suất rời bỏ: `{prob*100:.1f}%`).")
                        st.caption("Khuyến nghị: Thử kéo giảm cước hàng tháng hoặc tăng thời gian cam kết để xem xác suất giảm xuống.")
                    else:
                        st.success(f"✅ Kịch bản này **AN TOÀN** (Xác suất rời bỏ: `{prob*100:.1f}%`).")
                else:
                    st.error(f"Lỗi phân tích: {res.get('detail', 'Lỗi không xác định')}")
        else:
            st.info("👈 Hãy điều chỉnh các thanh trượt bên trái và bấm **Phân tích Kịch bản** để xem dự báo.")
```

---

## 5. `ui/views/tab_health.py` (Tab 3: System Health & Metadata)
*Nguyên lý: Transparancy & Data Contract Audit*

```python
import streamlit as st
from ui.api_client import APIClient

def render_tab_health():
    st.subheader("⚙️ Thông số Kỹ thuật & Data Contract")
    st.caption("Giám sát cấu hình mô hình đang phục vụ và Feature Service của Feast.")

    is_healthy, data = APIClient.check_health()
    if not is_healthy:
        st.error("❌ Không thể kết nối tới Backend để đọc thông số kỹ thuật!")
        return

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### 🧠 Thông tin Mô hình Serving")
        st.json({
            "Trạng thái": data.get("status"),
            "Loại mô hình": data.get("model_type"),
            "Feature Service": data.get("feature_service"),
            "Tổng số đặc trưng yêu cầu": data.get("feature_count")
        })

    with c2:
        st.markdown("#### 🛡️ Nguyên lý Bảo vệ Hệ thống (Safety Guardrails)")
        st.markdown("""
        - **Chống Train-Serve Skew**: Cột dữ liệu được ép thứ tự chính xác 100% theo `feature_names` đóng băng.
        - **Stateless Simulation**: Giả lập What-If không lưu vào Online Store.
        - **Offline/Online Parity**: DVC quản lý huấn luyện, Feast quản lý serving.
        """)
```

---

## 6. `ui/app.py` (File Nhạc Trưởng - Main Entrypoint)
*Nguyên lý: Router & Orchestrator cực kỳ gọn gàng (dưới 40 dòng)*

```python
import streamlit as st
from ui.config import APP_TITLE, PAGE_ICON
from ui.components.sidebar import render_sidebar
from ui.views.tab_lookup import render_tab_lookup
from ui.views.tab_simulation import render_tab_simulation
from ui.views.tab_health import render_tab_health

# 1. Cấu hình giao diện Streamlit
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Vẽ thanh Sidebar giám sát hệ thống
render_sidebar()

# 3. Tiêu đề ứng dụng
st.title(f"{PAGE_ICON} {APP_TITLE}")
st.markdown("Hệ thống dự báo khách hàng rời mạng tích hợp **Feast Feature Store** & **FastAPI Serving**.")

# 4. Tạo 3 Tab nghiệp vụ
tab1, tab2, tab3 = st.tabs([
    "🔍 Tra cứu Khách hàng (Feast)", 
    "🧪 Giả lập What-If (RAM)", 
    "📊 Thông số Mô hình & Metadata"
])

with tab1:
    render_tab_lookup()

with tab2:
    render_tab_simulation()

with tab3:
    render_tab_health()
```
