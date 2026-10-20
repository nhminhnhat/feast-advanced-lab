from datetime import timedelta
from feast import FeatureService, FeatureView, Field, FileSource
from feast.types import Float32, Int64
from entities import customer_entity

# Nguồn dữ liệu offline file parquet ở data/processed
customer_source = FileSource(
  name="customer_source",
  path="../data/processed/telco_churn_processed.parquet",
  timestamp_field="event_timestamp",
  created_timestamp_column="created_timestamp"
)

# Featureview 1: Hồ sơ khách hàng TTL 365d
customer_profile_fv = FeatureView(
  name = "customer_profile",
  entities=[customer_entity],
  ttl=timedelta(days=365),
  schema=[
    Field(name='gender',dtype=Int64),
    Field(name='SeniorCitizen',dtype=Int64),
    Field(name='Partner',dtype=Int64),
    Field(name='Dependents',dtype=Int64),
    Field(name='total_services',dtype=Int64),
    
  ],
  online=True,
  source=customer_source,
  tags={"team":"user_managerment"}
)

# Feature view 2: Cước phí TTL 90d
customer_billing_fv = FeatureView(
  name="customer_billing",
  entities=[customer_entity],
  ttl=timedelta(days=90),
  schema=[
    Field(name="tenure",dtype=Int64),
    Field(name="MonthlyCharges",dtype=Float32),
    Field(name="TotalCharges",dtype=Float32),
    Field(name="customer_tenure_ratio",dtype=Float32),
    Field(name="monthly_charges_avg",dtype=Float32),
  ],
  online=True,
  source=customer_source,
  tags={"team":"user_finance"}
)

# Feature Service: Kết hợp các feature từ các Feature View khác nhau để tạo thành một tập hợp features cho inference
# Feast Engine sẽ tự động join các Feature View có cùng entity_key vào 1 dataframe duy nhất

churn_feature_service_v1 = FeatureService(
  name="churn_feature_service_v1",
  features=[
    customer_profile_fv,
    customer_billing_fv,
  ],
  description="Gói features kết hợp giữa Profile và Billinbg cho Churn prediction"
)

# Feature Service: Chỉ dùng các Features từ Billing cho Churn (tốc độ query nhanh)
churn_feature_service_v2 = FeatureService(
  name="churn_feature_service_v2",
  features=[
    customer_billing_fv,
  ],
  description="Gói features rút gọn chỉ dùng Billing cho Inference tốc độ cao"
)