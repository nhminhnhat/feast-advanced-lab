import pandas as pd
import numpy as np
from pathlib import Path
import json
import joblib
from feast import FeatureStore
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

import yaml

def load_params(path:str = "../params.yaml"):
  with open(path, 'r', encoding="utf-8") as f:
    params = yaml.safe_load(f)
  return params

def fetch_historical_data(service_name: str = "churn_feature_service_v1"):
  """
  Lấy dữ liệu huấn luyện từ Offline Store qua Feature Service
  Point-in-Time Join: 
  """
  # khởi tạo kết nối tới feast feature store
  store = FeatureStore(repo_path="feature_repo")

  # đọc file parquet để lấy danh sách observation
  raw_df = pd.read_parquet("data/processed/telco_churn_processed.parquet")
  
  entity_df = raw_df[['customerID', 'event_timestamp']].copy()
  
  # lấy feature thông qua feature service v1
  training_df = store.get_historical_features(
    entity_df = entity_df,
    features = store.get_feature_service(service_name)
  ).to_df()
  
  target_df = raw_df[["customerID", "event_timestamp", "Churn"]]
  final_df = training_df.merge(target_df, on=["customerID", "event_timestamp"], how="left")

  return final_df

# Dữ liệu nào cũng có hạn sử dụng, thêm cột event_timestamp để quan lý thời hạn
# Không hard-code phần core như train 

def prepare_features_and_target(df: pd.DataFrame):
  """Lọc bỏ metadata và tách X và y"""
  ignore_cols = ["customerID", "event_timestamp", "created_timestamp", "Churn"]
  feature_cols = [col for col in df.columns if col not in ignore_cols]

  X = df[feature_cols]
  y = df["Churn"]
  return X, y
  
def build_preprocessor() -> Pipeline:
  """Xử lý missing values, chuẩn hóa"""
  preprocessor = Pipeline([
    ('imputer', SimpleImputer(strategy='median')),
    # ('scaler', StandardScaler()),
  ])
  return preprocessor


def build_classifier(model_type: str= "random_forest", **hyperparams):
  """Khởi tạo model với hyperparams"""
  if model_type == "random_forest":
    params = {
      "n_estimators": 150,
      "max_depth": 10,
      "min_samples_leaf": 5,
      "class_weight": "balanced",
      "random_state": 42
    }
    params.update(hyperparams)
    return RandomForestClassifier(**params)
  elif model_type == "logistic_regression":
    params = {
      'class_weight': 'balanced', 
      'random_state': 42
    }
    params.update(hyperparams)
    return LogisticRegression(**params)
  else:
    raise ValueError("Model type not supported")

def create_model_pipeline(model_type: str = "random_forest", **hyperparams):
  """Tạo pipeline hoàn chỉnh"""
  preprocessor = build_preprocessor()
  classifier = build_classifier(model_type, **hyperparams)

  pipeline = Pipeline([
    ('preprocessor', preprocessor),
    ('classifier', classifier)
  ])
  return pipeline


def train_and_evaluate(params_path: str = "params.yaml"):
  prams = load_params(params_path)
  random_state = prams['base']['random_state']
  service_name = prams['feast']['feature_service']
  train_ratio = prams['data']['train_ratio']
  model_type = prams['train']['model_type']
  hyperparams = prams['train']['hyperparams']


  df = fetch_historical_data(service_name)

  X, y = prepare_features_and_target(df)
  feature_names = list(X.columns)

  print(f"Total training data: {len(df)} rows: {feature_names}\n")
  
  # Split data
  X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=1-train_ratio, stratify=y, random_state=random_state
  )

  pipeline = create_model_pipeline(model_type, **hyperparams)
  print(f"Training model {model_type} ...")
  pipeline.fit(X_train, y_train)

  y_pred = pipeline.predict(X_test)
  acc = accuracy_score(y_test, y_pred)
  print(f"Model Accuracy: {acc:.4f}")
  print(classification_report(y_test, y_pred))
  
  model_dir = Path("model")
  model_dir.mkdir(exist_ok=True)

  joblib.dump(pipeline, model_dir/"churn_model.pkl")

  metadata ={
    "feature_service": service_name,
    "feature_names": feature_names,

    "model_type": model_type,
    "train_acc" : float(acc),
    
    # Thêm thông tin tổng quát của data để xử lý impute hoặc eng feat hoặc validate input
    "feature_stats":{
      "max_tenure": int(df["tenure"].max()),
      "min_monthly_charges": float(df["MonthlyCharges"].min()),
      "max_monthly_charges": float(df["MonthlyCharges"].max()),
      "max_total_services" : int(df["total_services"].max()),
      "mean_churn_rate" : round(float(df["Churn"].mean()),4)
    }

  }  
  with open(model_dir/"model_info.json", 'w', encoding="utf-8") as f:
    json.dump(metadata, f, indent=2)

  print(f"Saved model to {model_dir}/churn_model.pkl")
  print(f"Saved metadata to {model_dir}/model_info.json")

  return str(model_dir)


if __name__ == "__main__":
  train_and_evaluate()
  
  