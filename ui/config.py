import os

API_BASE_URL = os.getenv("API_URL", "http://localhost:8000")

DEFAULT_TIMEOUT = 5

RISK_THRESHOLDS = {
    "medium": 40,
    "high": 70
}

RISK_COLORS ={
    "low": "#2ecc71",    # green
    "medium": "#f39c12", # orange
    "high": "#e74c3c"    # red
}

SAMPLE_CUSTOMERS =[
    {"label": "7590-VHVEG (Mẫu: Rủi ro trung bình)", "id": "7590-VHVEG"},
    {"label": "9237-HQITU (Mẫu: Nguy cơ rời mạng cao)", "id": "9237-HQITU"},
    {"label": "5575-GNVDE (Mẫu: Khách hàng an toàn)", "id": "5575-GNVDE"}
]



APP_TITLE = "Telco Customer Churn Intelligence System"

PAGE_ICON = "🛜"
