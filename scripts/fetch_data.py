import json, os, time, requests
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor

os.makedirs('data', exist_ok=True)
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json"
}

# Bước 1: Lấy danh sách toàn bộ mã cổ phiếu trên 3 sàn từ nguồn mở SSI
all_symbols = []
try:
    url_list = "https://iboard-query." + "ssi.com.vn/stock/exchange/hose"
    for floor in ["hose", "hnx", "upcom"]:
        res = requests.get(f"https://ssi.com.vn{floor}", headers=headers, timeout=15).json()
        for item in res.get("data", []):
            code = item.get("stockSymbol", "")
            if len(code) == 3 and code.isalpha():
                all_symbols.append((code, floor.upper()))
except Exception as e:
    print("Lỗi lấy danh sách SSI:", e)

print(f"Tìm thấy {len(all_symbols)} mã. Bắt đầu quét...")

end_ts = int(time.time())
start_ts = int((datetime.now() - timedelta(days=110)).timestamp())

# Bước 2: Quét dữ liệu lịch sử giá D1 từ nguồn mở Entrade/DNSE (không chặn IP nước ngoài)
def scan_stock(sym_info):
    sym, floor = sym_info
    try:
        url = f"https://services.entrade." + f"com.vn/chart-api/v2/ohlcs/stock?from={start_ts}&to={end_ts}&symbol={sym}&resolution=1D"
        res = requests.get(url, headers=headers, timeout=10).json()
        closes = res.get("c", [])
        vols = res.get("v", [])
        times = res.get("t", [])
        
        if len(closes) < 25:
            return None

        price = closes[-1]
        prev_price = closes[-2]
        pct = round(((price - prev_price) / prev_price) * 100, 2) if prev_price > 0 else 0
        
        # Tính GTGD TB 20 phiên (tỷ đồng) và đột biến Vol/TB20
        avg_vol20 = sum(vols[-20:]) / 20
        vol_ratio = round(vols[-1] / avg_vol20, 2) if avg_vol20 > 0 else 0
        # Giá trên Entrade tính theo nghìn đồng (VD: 25.5), nhân khối lượng rồi chia 1e6 ra tỷ đồng
        gtgd20 = round(sum(closes[i] * vols[i] for i in range(-20, 0)) / 20 / 1e6, 2)
        
        if gtgd20 < 0.2:
            return None

        ret_60 = ((price - closes[0]) / closes[0]) * 100 if closes[0] > 0 else 0
        ma20 = sum(closes[-20:]) / 20
        
        # Phân loại tín hiệu kỹ thuật
        if vol_ratio >= 1.5 and price > ma20 and pct > 1.5:
            sys_code, status, is_today = "XANHHONG", "Mới Xanh", True
        elif price < ma20 * 0.92 and vol_ratio >= 1.3 and pct > 0:
            sys_code, status, is_today = "BATDAY", "Bắt đáy", True
        elif price > ma20 and ret_60 > 15:
            sys_code, status, is_today = "TREND", "Đang Trend", False
        else:
            sys_code, status, is_today = "CHANSOMG", "Theo dõi SMC", False

        sig_date = datetime.fromtimestamp(times[-1]).strftime("%d/%m")
        return {
            "ticker": sym,
            "sector": floor,
            "price": round(price, 2),
            "pct": pct,
            "volRatio": vol_ratio,
            "gtgd20": gtgd20,
            "ret60": ret_60,
            "system": sys_code,
            "status": status,
            "sigDate": sig_date,
            "tPlus": 0 if is_today else 3,
            "sigPrice": round(prev_price if is_today else ma20, 2),
            "isToday": is_today
        }
    except Exception:
        return None

results = []
with ThreadPoolExecutor(max_workers=15) as executor:
    for item in executor.map(scan_stock, all_symbols):
        if item is not None:
            results.append(item)

# Bước 3: Xếp hạng RS (0-99) và sắp xếp thanh khoản
results.sort(key=lambda x: x["ret60"])
total = len(results)
for idx, item in enumerate(results):
    item["rs"] = int((idx / max(total - 1, 1)) * 99) if total > 1 else 50
    del item["ret60"]

results.sort(key=lambda x: x["gtgd20"], reverse=True)

with open('data/stocks.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False)

print(f"Hoàn thành! Đã lưu {len(results)} mã cổ phiếu.")
