import streamlit as st
import pandas as pd
from ui.api_client import APIClient
from ui.config import SAMPLE_CUSTOMERS
from ui.components.gauge import render_churn_gauge

def render_tab_lookup():
    st.subheader("Lookup and Predcit Churn for avaible Customers")
    st.caption("Thẻ này cho phép tra cứu và dự đoán churn cho các khách hàng hiện có trong Feast Online Store")

    col_input, col_action = st.columns([3,1])
    
    # Hiển thị danh sách
    with col_input:
        options = [c["label"] for c in SAMPLE_CUSTOMERS]+["Self input"]
        selected_label = st.selectbox("Select Customer ID", options=options, index=0)

        if "Self input" in selected_label:
            customer_id = st.text_input("Enter Customer ID", value="7590-VHVEG").strip()
        else:
            # Lấy ID tương ứng với danh sách config
            customer_id = next((c["id"] for c in SAMPLE_CUSTOMERS if c["label"]==selected_label), None)
        st.caption(f"Selected ID: {customer_id}")
    
    # Nút run tra cứu
    with col_action:
        st.write("")
        button_run = st.button("RUN prediction", type="primary", use_container_width=True)

    if button_run: 
        with st.spinner(f"Getting data and predicting for '{customer_id}'..."):
            status_feat, feat_result = APIClient.get_customer_features(customer_id)
            status_pred, pred_result = APIClient.predict_churn(customer_id)

            if status_feat == 404 or status_pred == 404:
                st.error(f"Customer '{customer_id}' not found in Feature Store.")
                st.caption(feat_result.get("detail", "") + pred_result.get("detail", ""))
                return 

            elif status_pred == 502:
                st.error("Model Service unavailable")
                st.caption(pred_result.get("detail",""))
                return
                
            elif status_feat == 200 and status_pred == 200:
                features = feat_result.get("features", {})
                prob = pred_result.get("churn_probability",0.0)
                risk = pred_result.get("risk_level","low")                
                will_churn = pred_result.get("churn_prediction", False)

                # Hiển thị 4 thông tin đại diện
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Tenure: ", f"{int(features.get('tenure',0))} months")
                m2.metric("Monthly Charges", f"${features.get('MonthlyCharges', 0):.2f}")
                m3.metric("Total Charges", f"${features.get('TotalCharges', 0):.2f}")
                m4.metric("Total services used", f"{int(features.get('total_services', 0))}")                

                # Chia làm 2 cột: Trái vẽ đồng hồ, gợi ý, Phải đưa bảng đủ các đặc trưng
                st.divider()
                col_gauge, col_details = st.columns([1,2])

                with col_gauge:
                    st.markdown('### Churn Risk Prediction')
                    st.plotly_chart(render_churn_gauge(prob, risk), use_container_width=True)

                    if will_churn:
                        st.warning("Alert: Customer is likely to churn.")
                        st.info("Suggested actions: Offer special discount or Contact Customer for retention.")
                    else:
                        st.success("Good! Customer is likely to stay.")
                        st.info("Suggested action: Offer upgrade to higher value plan.")

                with col_details:
                    st.markdown('### Feature Details')
                    df_view = pd.DataFrame(list(features.items()), columns=["Feature","Value"])
                    st.dataframe(df_view, use_container_width=True, height=280)


            else:
                st.error("Unknown Error")
                
                
        
    