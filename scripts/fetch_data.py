import json, os, requests

os.makedirs('data', exist_ok=True)
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
symbols_map = {}

# Nguồn 1: Lấy danh sách 3 sàn từ bảng giá công khai VPS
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

# Nguồn 2 (Dự phòng): Nếu VPS chặn, tự động chuyển sang lấy từ nguồn SSI
if len(symbols_map) < 100:
    ssi_host = "iboard-query." + "ssi.com.vn"
    for floor in ["hose", "hnx", "upcom"]:
        try:
            res = requests.get(f"https://{ssi_host}/stock/exchange/{floor}", headers=headers, timeout=15).json()
            for item in res.get("data", []):
                code = item.get("stockSymbol", "")
                if len(code) == 3 and code.isalpha():
                    symbols_map[code] = {"s": code, "f": floor.upper()}
        except Exception:
            pass

result_list = list(symbols_map.values())
with open('data/symbols.json', 'w', encoding='utf-8') as f:
    json.dump(result_list, f, ensure_ascii=False)

print(f"Đã lưu danh sách {len(result_list)} mã cổ phiếu toàn thị trường.")
