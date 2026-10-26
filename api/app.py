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
feature_stats = metadata.get("feature_stats", {})
max_tenure = float(feature_stats.get("max_tenure", 72.0))
min_monthly = float(feature_stats.get("min_monthly_charges", 0.0))
max_monthly = float(feature_stats.get("max_monthly_charges", 118.75))



#2.3 Đọc lấy store để truy vấn
store = FeatureStore(repo_path=str(FEAST_REPO_PATH))

#3. Định nghĩa Giao tiếp input/output
# Định nghĩa các class và các hàm độc lập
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




# Starting endpoints
@app.get("/", tags=["General"])
async def root():
  return {
    "mesage": "Telco Churn Serving API is running",
    "docs_url":"/docs"
  }

# get health để xem nhanh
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

# POST gửi yêu cầu dự đoán
@app.post("/predict",response_model=PredictionResponse, tags=["Prediction"]) # lấy class Pred_Response để chọn đúng thông tin trả về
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


# lấy feature khác predict, mở rộng thêm
@app.get("/features/{customer_id}", tags=["Features"])
async def get_customer_features(customer_id: str):
  """Lấy vector đặc trưng của Khách hàng từ Online store"""
  try:
    feature_vector = store.get_online_features(
      features=store.get_feature_service(feature_service_name),
      entity_rows=[{"customerID": customer_id}]
    ).to_dict()

    if all(feature_vector[col][0] is None for col in feature_names):
      raise HTTPException(
        status_code=404,
        detail=f"Không tìm thấy dữ liệu khách hàng với ID: {customer_id}"
      )
    # Trả kết quả đơn 
    cleaned_features ={
      "customer_id": customer_id,
      "features": {col: feature_vector[col][0] for col in feature_names}
    }

    return cleaned_features

  except HTTPException:
    raise
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Lỗi truy vấn Feast: {str(e)}")








# Thử nghiệm khách hàng mới
class CustomCustomerRequest(BaseModel):
  gender: int = Field(0, description="Giới tính (1: Nam, 0: Nữ)")
  SeniorCitizen: int = Field(0, description="Người cao tuổi (1: Có, 0: Không)")
  Partner: int = Field(0, description="Có bạn đời/vợ/chồng (1: Có, 0: Không)")
  Dependents: int = Field(0, description="Có người phụ thuộc (1: Có, 0: Không)")
  total_services: int = Field(3, ge=1, le=10, description="Số lượng dịch vụ viễn thông đang dùng")
  tenure: int = Field(34, ge=0, le=100, description="Số tháng đã gắn bó")
  MonthlyCharges: float = Field(56.95, ge=0.0, description="Cước hàng tháng ($)")
  TotalCharges: float = Field(1889.5, ge=0.0, description="Tổng số tiền đã chi trả ($)")
  
  model_config = {
    "json_schema_extra":{
      "example": 
        {
          "gender": 0,
          "SeniorCitizen": 0,
          "Partner": 0,
          "Dependents": 0,
          "total_services": 3,
          "tenure": 34,
          "MonthlyCharges": 56.95,
          "TotalCharges": 1889.5
        }
    }
  }

# Dự đoán khách hàng mới
@app.post("/predict/custom", response_model=PredictionResponse, tags=["Prediction", "Custom"])
async def predict_custom_customer(request: CustomCustomerRequest):
  """
  Dự đoán cho khách hàng chưa có trong kho dữ liệu. USER INPUT FEATURES, Không lưu vào store
  """

  try: 
    # Lấy toàn bộ dữ liệu raw người dùng gửi lên thành dict động
    raw_dict = request.model_dump()
    # Xử lý các feature engineering
    safe_tenure = max(request.tenure,1)
    raw_dict["customer_tenure_ratio"] = round(request.tenure / max_tenure, 4)
    raw_dict["monthly_charges_avg"] = round(request.TotalCharges / safe_tenure, 4)


    input_df = pd.DataFrame([raw_dict])

    missing_cols = [col for col in feature_names if col not in input_df.columns]
    if missing_cols:
      raise HTTPException(
        status_code=422,
        detail=f"Thiếu các đặc trưng: {missing_cols}"
      )
    features_df = input_df[feature_names]

    # Dự đoán kết quả churn
    pred = int(pipeline.predict(features_df)[0])
    prob = float(pipeline.predict_proba(features_df)[0][1])
    risk = evaluate_risk(prob)

  
    return PredictionResponse(
      customer_id="CUSTOM_SIMULATION",
      churn_prediction=bool(pred),
      churn_probability =round(prob, 4),
      risk_level=risk
    )

  except HTTPException:
    raise
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Lỗi server:{str(e)}")



if __name__ == "__main__":
  import sys
  sys.path.insert(0, str(Path(__file__).resolve().parent.parent)) # thêm folder cha vào path để tìm libary feast
  import uvicorn
  uvicorn.run("api.app:app", # folder api lấy app  kết nối với (:)  biến chứa ứng dụng fastapi ở đầu file,
  # Nếu truyền thẳng app không thể dùng reload true để tự khởi động lại dựa trên folder, nó sẽ reload dựa trên file hiện tại
              host="0.0.0.0", # cho phép truy cập từ mọi nơi (cần cho Docker, WSL kết nối với Wins)
              port=8000 # cổng truy cập, có thể thay đổi nếu port 8000 đang được dùng bởi ứng dụng khác 
  )