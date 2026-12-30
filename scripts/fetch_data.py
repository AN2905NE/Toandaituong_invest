import json
import os
import requests

os.makedirs('data', exist_ok=True)

# Gọi trực tiếp API bộ lọc công khai của TCBS để lấy dữ liệu toàn thị trường
url = "https://tcbs.com.vn"
params = {
    "exchangeName": "HOSE,HNX,UPCOM",
    "page": 0,
    "size": 2000
}
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

response = requests.get(url, params=params, headers=headers)
raw_data = response.json().get("data", [])

# Lọc và chuẩn hóa các cột khớp với giao diện index.html của bạn
danh_sach_sach = []
for item in raw_data:
    danh_sach_sach.append({
        "ticker": item.get("ticker", ""),
        "exchange": item.get("exchange", ""),
        "close": item.get("price", 0),
        "pe": item.get("pe", 0) or 0,
        "pb": item.get("pb", 0) or 0,
        "roe": (item.get("roe", 0) or 0) * 100
    })

with open('data/stocks.json', 'w', encoding='utf-8') as f:
    json.dump(danh_sach_sach, f, ensure_ascii=False)

print(f"Da lay thanh cong {len(danh_sach_sach)} ma co phieu!")
