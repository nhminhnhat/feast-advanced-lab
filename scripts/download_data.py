from pathlib import Path
import urllib.request

def download_raw_data():
  raw_dir = Path("data/raw")
  raw_dir.mkdir(parents=True, exist_ok=True)

  csv_path = raw_dir / "Telco-Customer-Churn.csv"
  
  url = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"

  if not csv_path.exists():
    print(f"Downloading raw data form {url}...")
    urllib.request.urlretrieve(url, csv_path)
    print(f"Download complete. save at {csv_path}")
  else:
    print(f"Raw data already exists, skip download: {csv_path}")
  
  return csv_path

if __name__ == "__main__":
  download_raw_data()