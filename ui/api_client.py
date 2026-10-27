import requests
import streamlit as st
from typing import Dict, Any, Tuple
from ui.config import API_BASE_URL, DEFAULT_TIMEOUT


# Tạo một class stateless tránh cấp bộ nhớ và giúp xử lý lỗi tập trung trong hàm try...except tránh để UI lỗi và lộ thông tin
class APIClient:
    @staticmethod
    @st.cache_data(ttl=30, show_spinner=False)
    def check_health() -> Tuple[bool, Dict[str, Any]]: # Đảm bảo output đúng Dict và dùng Bool để báo hiệu, avoid return 
        try:
            response = requests.get(f"{API_BASE_URL}/health", timeout = DEFAULT_TIMEOUT)
            if response.status_code == 200:
                return True, response.json()
            
            return False, {}
        except requests.exceptions.RequestException:
            return False, {}

    @staticmethod
    @st.cache_data(ttl=60, show_spinner=False)
    def get_customer_features(customer_id:str) -> Tuple[int, Dict[str,Any]]:
        try:
            response = requests.get(
                f"{API_BASE_URL}/features/{customer_id}",
                timeout=DEFAULT_TIMEOUT
            )
            try:
                data = response.json()
            except Exception:
                data = {"detail": response.text}
            return response.status_code, data
    
        except requests.exceptions.RequestException as e:
            return 500, {"detail":f"Failed connecting to backend: {str(e)}"}
        
    @staticmethod
    @st.cache_data(ttl=60, show_spinner=False)
    def predict_churn(customer_id:str) -> Tuple[int, Dict[str,Any]]:
        # Gọi API lấy kết quả predict từ backend, 
        try: 
            response = requests.post( # dùng post thay vì get vì inference
                f"{API_BASE_URL}/predict",
                json={"customer_id": customer_id}, # Thêm dòng này vì là post
                timeout=DEFAULT_TIMEOUT
            )
            try:
                data= response.json()
            except Exception:
                data= {"detail": response.text}
        # Đọc status code và trả về cho frontend
            return response.status_code, data

        # Mất mạng hoặc lỗi sever thì trả về 500 và thông báo
        except requests.exceptions.RequestException as e:
            return 500, {"detail": f"Failed connecting to backend: {str(e)}"}


    @staticmethod
    def predict_custom_customer(payload: Dict[str,Any]) -> Tuple[int, Dict[str,Any]]:
        """Dự đoán với dữ liệu khách hàng mới (Không có trong DB)
        Args:  payload: Dict chứa key ['customer_id', 'features']
        """
        try: 
            response = requests.post(
                f"{API_BASE_URL}/predict/custom",
                json=payload,
                timeout=DEFAULT_TIMEOUT,
            )
            try:
                data= response.json()
            except Exception:
                data= {"detail": response.text}
        # Đọc status code và trả về cho frontend
            return response.status_code, data

        # Mất mạng hoặc lỗi sever thì trả về 500 và thông báo
        except requests.exceptions.RequestException as e:
            return 500, {"detail": f"Failed connecting to backend: {str(e)}"}
