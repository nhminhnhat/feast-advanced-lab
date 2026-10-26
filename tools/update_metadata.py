"""
UPDATE METADATA for CUSTOM CUSTOMER ENDPOINT
without retrain the model to get metadata
"""


import json
from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/processed/telco_churn_processed.parquet")
MODEL_INFO_PATH = Path("model/model_info.json")

def update_feature_stat():
  if not DATA_PATH.exists():
    print(f"{DATA_PATH} not found")
    return
  if not MODEL_INFO_PATH.exists():
    print(f"{MODEL_INFO_PATH} not found")
    return

  print(f"Loading data from {DATA_PATH}...")
  df = pd.read_parquet(DATA_PATH)
  
  print(f"Loading metadata from {MODEL_INFO_PATH}...")
  with open(MODEL_INFO_PATH, "r", encoding="utf-8") as f:
    metadata = json.load(f)


# Tinhs toán các thông số thống kê bổ sung
  stats = {
      "max_tenure": int(df["tenure"].max()),
      "min_monthly_charges": float(df["MonthlyCharges"].min()),
      "max_monthly_charges": float(df["MonthlyCharges"].max()),
      "max_total_services": int(df["total_services"].max()),
      "mean_churn_rate": round(float(df["Churn"].mean()), 4)
  }

# Dọn dẹp key cũ
  metadata.pop("max_turnure", None)
  metadata.pop("feature_stats", None)

  metadata["feature_stats"] = stats

  print("Updated feature_stats:")
  for k, v in stats.items():
    print(f"- {k}: {v}")

  # Lưu file model_info.json mới
  with open(MODEL_INFO_PATH, "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=2)

  print(f"Saved updated metadata to {MODEL_INFO_PATH}")



if __name__ == "__main__":
  update_feature_stat()