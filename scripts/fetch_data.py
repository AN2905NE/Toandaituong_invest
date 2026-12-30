import json, os, requests

os.makedirs('data', exist_ok=True)
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
symbols = []

# Thử lấy danh sách toàn bộ mã từ nguồn công khai VPS (không bị chặn)
vps_host = "bgapidatafeed." + "vps.com.vn"
for floor, path in [("HOSE", "getlistckindex/VNINDEX"), ("HNX", "getlistckindex/HNXIndex"), ("UPCOM", "getlistckindex/HNXUpcomIndex")]:
    try:
        res = requests.get(f"https://{vps_host}/{path}", headers=headers, timeout=15).json()
        for item in res:
            code = item.get("sym", "")
            if len(code) == 3 and code.isalpha():
                symbols.append({"s": code, "n": floor})
    except Exception:
        pass

# Lọc trùng lặp
unique_symbols = list({v['s']: v for v in symbols}.values())

with open('data/symbols.json', 'w', encoding='utf-8') as f:
    json.dump(unique_symbols, f, ensure_ascii=False)

print(f"Đã lưu danh sách {len(unique_symbols)} mã toàn thị trường.")
