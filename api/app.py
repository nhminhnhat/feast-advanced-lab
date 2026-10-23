# from pathlib import Path
# import json
# import joblib
# import pandas as pd
# from typing import Dict, Any # Tại sao cần cái này
# from fastapi import FastAPI, HTTPExeception # Tại sao cần cái này
# from pydantic import BaseModel, Field
# from feast import FeatureStore

# app=FastAPI(
#   title="Telco Churn Real-Time Prediction API",
#   description="Predicting customer churn using Feast and FastAPI"
#   version="1.0.0"
# )

# MODEL_PATH = Path("model/churn_model.pkl")
# MODEL_INFO_PATH = Path("model/nodel_info.json")
# FEAST_REPO_PATH = Path("feature_repo")

# try:
#   pipeline = joblib.load(MODEL_PATH)
#   with open(MODEL_INFO_PATH, "r", encoding="utf-8") as f:
#     metadata = json.load(f)

#   store = FeatureStore(repo_path=str(FEAST_REPO_PATH))

#1. Khung server FastAPI
from fastapi import FastAPI
app = FastAPI(
  title="Telco Churn Prediction API",
  version="1.0.0"
)



#2. Nạp dữ liệu, model vào RAM (chuẩn bị)
from pathlib import Path
import json
import joblib
from feast import FeatureStore

MODEL_PATH = Path("model/churn_model.pkl")
MODEL_INFO_PATH = Path("model/model_info.json")
FEAST_REPO_PATH = Path("feature_repo")

#2.1 Nạp model
pipeline = joblib.load(MODEL_PATH)
#2.2 Đọc lấy metadata
with open(MODEL_INFO_PATH,"r", encoding="utf-8") as f:
  metadata=json.load(f)

feature_service_name = metadata["feature_service"] # -> churn_feature_service_v1
feature_names = metadata["feature_names"] #-> ["gender", ..."total_charges"]
#2.3 Đọc lấy store để truy vấn
store = FeatureStore(repo_path=str(FEAST_REPO_PATH))

#3. Định nghĩa Giao tiếp input/output
from pydantic import BaseModel, Field
class PredictionRequest(BaseModel):
  customer_id: str= Field(..., examples=['1234']) # bỏ trong list vì examples cho phép xử lý trên nhiều id

class PredictionResponse(BaseModel):
  customer_id: str
  churn_prediction: bool
  churn_probability: float
  risk_level: str

def evaluate_risk(prob: float, high: float = 0.7, medium: float =0.4) -> str:
  """Đánh giá mức độ rủi ro dựa trên cấu hình, Có thể để hàm này qua ultis"""
  if prob >= high:
    return "high"
  if prob >= medium:
    return "medium"
  return "low"

@app.get("/", tags=["General"])
async def root():
  return {
    "mesage": "Telco Churn Serving API is running",
    "docs_url":"/docs"
  }

@app.get("/health", tags=["General"])  
def health_check():
  return {
    "status": "ok",
    "feature_service": feature_service_name,
    "feature_count": len(feature_names),
    "model_type": metadata.get("model_type", "unknown")
  }

#4. Xử lý predict
from fastapi import HTTPException
import pandas as pd
@app.post("/predict",response_model=PredictionResponse) # lấy class Pred_Response để chọn đúng thông tin trả về
async def predict_churn(request: PredictionRequest):
  #4.1 lấy customer_id kiểm tra trong kho feast
  feature_vector = store.get_online_features(
    features=store.get_feature_service(feature_service_name), # lấy những cột nào trông feature store, lấy theo churn_feature_service_v1
    entity_rows=[{
      "customerID": request.customer_id # lấy hàng nào
    }]
  ).to_dict() # trước đó là dataframe của feast, giờ chuyển sang dict cho dễ xử lý
  # { ví dụ
#     "customerID": ["7590-VHVEG"],
#     "gender": [1],
#     "SeniorCitizen": [0],
#     "tenure": [1],
#     "MonthlyCharges": [29.85],
#     "TotalCharges": [29.85],
#     "total_services": [1],
#     "customer_tenure_ratio": [0.014],
#     "monthly_charges_avg": [29.85]
# }


  #4.1 Kiểm tra khách hàng này có nằm trong kho feast không
  if all(feature_vector[col][0] is None for col in feature_names): # [0] vì mọi phần tử đề trả về dạng list để phù hợp với batch lookup
    raise HTTPException(
      status_code=404, # không tìm thấy dữ liệu
      detail=f"Không tìm thấy thông tin khách hàng với ID: {request.customer_id}"
    )

 #4.2 Dự đoán và đóng gói
  # Chuyển dict thành Df và ép đúng theo feature_names
  features_df = pd.DataFrame(feature_vector)[feature_names]
  # Nạp df vào pipeline lấy kết quả
  pred = int(pipeline.predict(features_df)[0])
  prob =  float(pipeline.predict_proba(features_df)[0][1])

  # Đánh giá mức độ rủi ro (risk)
  risk = evaluate_risk(prob)
 
  # Trả kết quả
  return PredictionResponse( # mẫu reponse phải theo
    customer_id=request.customer_id,
    churn_prediction=bool(pred),
    churn_probability=round(prob,4),
    risk_level=risk
  )



if __name__ == "__main__":
  import sys
  sys.path.insert(0, str(Path(__file__).resolve().parent.parent)) # thêm folder cha vào path để tìm libary feast
  import uvicorn
  uvicorn.run("api.app:app", # folder api lấy app  kết nối với (:)  biến chứa ứng dụng fastapi ở đầu file,
  # Nếu truyền thẳng app không thể dùng reload true để tự khởi động lại dựa trên folder, nó sẽ reload dựa trên file hiện tại
              host="0.0.0.0", # cho phép truy cập từ mọi nơi (cần cho Docker, WSL kết nối với Wins)
              port=8000 # cổng truy cập, có thể thay đổi nếu port 8000 đang được dùng bởi ứng dụng khác 
  )