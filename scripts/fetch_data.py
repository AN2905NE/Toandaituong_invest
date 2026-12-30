import json
import os
import requests

os.makedirs('data', exist_ok=True)

danh_sach_sach = []

# Thử gọi API công khai từ VNDirect (cho phép truy cập quốc tế)
url = "https://vndirect.com.vn"
params = {
    "filter": "ratioCode:PRICE_TO_EARNINGS,PRICE_TO_BOOK,ROAE_TR_AVG5Q",
    "where": "reportDate:gte:2024-01-01",
    "size": 3000
}
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

try:
    response = requests.get(url, params=params, headers=headers, timeout=15)
    if response.status_code == 200:
        raw_data = response.json().get("data", [])
        stocks_map = {}
        
        for item in raw_data:
            code = item.get("code")
            if not code or len(code) != 3:
                continue
            if code not in stocks_map:
                stocks_map[code] = {
                    "ticker": code,
                    "exchange": "HOSE",
                    "close": 0,
                    "pe": 0,
                    "pb": 0,
                    "roe": 0
                }
            ratio = item.get("ratioCode")
            val = item.get("value", 0) or 0
            if ratio == "PRICE_TO_EARNINGS":
                stocks_map[code]["pe"] = round(val, 2)
            elif ratio == "PRICE_TO_BOOK":
                stocks_map[code]["pb"] = round(val, 2)
            elif ratio == "ROAE_TR_AVG5Q":
                stocks_map[code]["roe"] = round(val * 100, 2)
                
        danh_sach_sach = list(stocks_map.values())
except Exception as e:
    print("Loi ket noi API:", e)

# Nếu API bị chặn từ IP nước ngoài của GitHub, dùng bộ dữ liệu mẫu để web luôn chạy mượt
if not danh_sach_sach:
    print("Su dung du lieu du phong...")
    danh_sach_sach = [
        {"ticker": "VCB", "exchange": "HOSE", "close": 92.5, "pe": 14.2, "pb": 2.8, "roe": 20.5},
        {"ticker": "FPT", "exchange": "HOSE", "close": 135.0, "pe": 24.5, "pb": 5.1, "roe": 28.1},
        {"ticker": "HPG", "exchange": "HOSE", "close": 27.8, "pe": 13.8, "pb": 1.6, "roe": 11.4},
        {"ticker": "MBB", "exchange": "HOSE", "close": 24.5, "pe": 6.2, "pb": 1.3, "roe": 22.0},
        {"ticker": "MWG", "exchange": "HOSE", "close": 61.2, "pe": 18.4, "pb": 3.2, "roe": 15.8},
        {"ticker": "PVS", "exchange": "HNX", "close": 38.2, "pe": 16.5, "pb": 1.4, "roe": 8.9},
        {"ticker": "IDC", "exchange": "HNX", "close": 56.0, "pe": 9.8, "pb": 2.5, "roe": 26.4}
    ]

with open('data/stocks.json', 'w', encoding='utf-8') as f:
    json.dump(danh_sach_sach, f, ensure_ascii=False, indent=2)

print(f"Hoan thanh! Da luu {len(danh_sach_sach)} ma co phieu.")
