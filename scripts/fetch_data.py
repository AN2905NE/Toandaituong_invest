import json, os, requests

os.makedirs('data', exist_ok=True)
headers = {"User-Agent": "Mozilla/5.0"}
symbols_map = {}

# Nguồn 1: Kho dữ liệu mở danh sách chứng khoán Việt Nam trên GitHub (không bao giờ chặn GitHub Actions)
open_sources = [
    "https://githubusercontent.com",
    "https://githubusercontent.com"
]

try:
    res = requests.get(open_sources[0], timeout=15)
    if res.status_code == 200:
        lines = res.text.splitlines()
        for line in lines[1:]:
            parts = line.split(',')
            if len(parts) >= 2:
                code = parts[0].strip().strip('"')
                floor = parts[1].strip().strip('"').upper()
                if len(code) == 3 and code.isalpha() and floor in ["HOSE", "HNX", "UPCOM"]:
                    symbols_map[code] = {"s": code, "f": floor}
except Exception as e:
    print("Lỗi nguồn 1:", e)

# Nguồn 2: Thử bổ sung thêm từ API công khai VPS
vps_host = "bgapidatafeed." + "vps.com.vn"
for floor, path in [("HOSE", "getlistckindex/VNINDEX"), ("HNX", "getlistckindex/HNXIndex"), ("UPCOM", "getlistckindex/HNXUpcomIndex")]:
    try:
        res = requests.get(f"https://{vps_host}/{path}", headers=headers, timeout=15).json()
        for item in res:
            code = item.get("sym", "")
            if len(code) == 3 and code.isalpha():
                symbols_map[code] = {"s": code, "f": floor}
    except Exception:
        pass

result_list = list(symbols_map.values())
with open('data/symbols.json', 'w', encoding='utf-8') as f:
    json.dump(result_list, f, ensure_ascii=False)

print(f"Đã lưu thành công {len(result_list)} mã cổ phiếu trên 3 sàn!")
