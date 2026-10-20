from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np
import pandas as pd


class TelcoDataTranformer:
  def __init__(self, raw_path: str = "data/raw/Telco-Customer-Churn.csv"):
    self.raw_path = raw_path
    self.df = None
  
  def load_and_clean(self):
    self.df = pd.read_csv(self.raw_path)
    print(f"loading data from {self.raw_path}")

    self.df["TotalCharges"] = pd.to_numeric(self.df["TotalCharges"], errors='coerce')
    self.df["TotalCharges"] = self.df["TotalCharges"].fillna(0)

    self.df = self.df.dropna(subset=['customerID'])

    return self
    
  def engineered_features(self):
    # Tỷ lệ thâm niên so với khách hàng lâu nhất
    max_tenure = self.df['tenure'].max()
    self.df['customer_tenure_ratio'] = (self.df['tenure'] / max_tenure).round(3)

    # Tính phí hàng tháng trung bình (tránh chia cho 0)
    self.df['monthly_charges_avg'] = np.where(
      self.df['tenure'] >0,
      (self.df['TotalCharges']/self.df['tenure']).round(2),
      self.df['MonthlyCharges']
    )

    # Đếm tổng số dịch vụ
    services = ['PhoneService', 'MultipleLines', 'OnlineSecurity', 'OnlineBackup', 
                'DeviceProtection', 'TechSupport', 'StreamingTV', 'StreamingMovies']
    # Khác No và khác No internet service
    self.df['total_services'] = self.df[services].apply(
      lambda row: (row != 'No') & (row != 'No internet service') & (row != 'No phone service'), axis=1
    ).sum(axis=1)

    return self


  def encode_feature(self):
    mapping = {'Yes': 1, 'No': 0, 'Female': 1, 'Male': 0}
    binary_cols = ['gender', 'Partner', 'Dependents', 'Churn']
    for col in binary_cols:
      if col in self.df.columns:
        self.df[col] = self.df[col].map(mapping).fillna(0).astype(int)
    return self

  def add_timestamp(self):
    """
    BẮT BUỘC CHO FEAST:
    Dữ liệu gốc là ảnh tĩnh. Ta thêm mốc thời gian sự kiện (event_timestamp)
    trải dài trong 1 năm qua để Feast có thể Point-in-time join!
    """    
    now = datetime.now(timezone.utc)
    start_date = now - timedelta(days=365) 

    # Sinh mốc thời gian ngẫu nhiên trong 365 ngày qua cho từng khách hàng
    random_days = np.random.randint(0, 365, size=len(self.df))
    self.df['event_timestamp'] = [start_date + timedelta(days=int(d)) for d in random_days]  
    self.df['created_timestamp'] = self.df['event_timestamp']
    
    return self
    

  def save_processed(self, output_path: str="data/processed/telco_churn_processed.parquet"):
    Path("data/processed").mkdir(parents=True, exist_ok=True)

    # Chọn các cột cần dùng
    selected_columns = [
      'customerID','event_timestamp','created_timestamp',
      # Customer Profile (ít thay đổi)
      'gender', 'SeniorCitizen', 'Partner', 'Dependents', 'total_services',
      # Customer Bill (thay đổi thường xuyên)
      'tenure','MonthlyCharges','TotalCharges', 'customer_tenure_ratio','monthly_charges_avg',
      # Target Feature
      'Churn', 
    ]
    self.df = self.df[selected_columns]
    self.df.to_parquet(output_path, index=False)
    print(f"Processed data saved to {output_path} shape: {self.df.shape}")
    
    return output_path


if __name__ == "__main__":
  tranformer = TelcoDataTranformer()
  ( tranformer.load_and_clean()
              .engineered_features()
              .encode_feature()
              .add_timestamp()
              .save_processed() 
  )  
  
    
    