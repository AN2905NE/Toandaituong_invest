import json, os, time, requests
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor

os.makedirs('data', exist_ok=True)
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

# Bước 1: Tự động lấy danh sách TẤT CẢ mã cổ phiếu đang niêm yết (HOSE, HNX, UPCOM)
all_symbols = []
try:
    list_url = "https://vndirect.com.vn"
    res_list = requests.get(list_url, headers=headers, timeout=15).json()
    for item in res_list.get("data", []):
        code = item.get("code", "")
        floor = item.get("floor", "")
        # Chỉ lấy mã cổ phiếu chuẩn 3 ký tự trên 3 sàn chính
        if len(code) == 3 and floor in ["HOSE", "HNX", "UPCOM"]:
            all_symbols.append((code, floor))
except Exception as e:
    print("Lỗi lấy danh sách mã:", e)

print(f"Tìm thấy tổng cộng {len(all_symbols)} mã trên toàn thị trường. Bắt đầu quét...")

end_ts = int(time.time())
start_ts = int((datetime.now() - timedelta(days=110)).timestamp())

# Hàm quét dữ liệu kỹ thuật cho từng mã
def scan_stock(sym_info):
    sym, floor = sym_info
    try:
        url = f"https://vndirect.com.vn{sym}&from={start_ts}&to={end_ts}"
        res = requests.get(url, headers=headers, timeout=8).json()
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
        gtgd20 = round(sum(closes[i] * vols[i] for i in range(-20, 0)) / 20 / 1e6, 2)
        
        # Bỏ qua các mã thanh khoản quá thấp (< 0.1 tỷ/phiên) để file nhẹ và load web nhanh
        if gtgd20 < 0.1:
            return None

        # Tính hiệu suất 60 phiên để xếp hạng RS
        ret_60 = ((price - closes[0]) / closes[0]) * 100 if closes[0] > 0 else 0
        ma20 = sum(closes[-20:]) / 20
        
        # Phân loại hệ thống tín hiệu kỹ thuật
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
            "sector": floor, # Hiển thị sàn HOSE / HNX / UPCOM
            "price": price,
            "pct": pct,
            "volRatio": vol_ratio,
            "gtgd20": gtgd20,
            "ret60": ret_60,
            "system": sys_code,
            "status": status,
            "sigDate": sig_date,
            "tPlus": 0 if is_today else 3,
            "sigPrice": prev_price if is_today else round(ma20, 2),
            "isToday": is_today
        }
    except Exception:
        return None

# Bước 2: Chạy song song 15 luồng cùng lúc để quét xong 1.600 mã trong ~40 giây
results = []
with ThreadPoolExecutor(max_workers=15) as executor:
    for item in executor.map(scan_stock, all_symbols):
        if item is not None:
            results.append(item)

# Bước 3: Xếp hạng sức mạnh giá RS (0 đến 99) trên toàn bộ cổ phiếu lọc được
results.sort(key=lambda x: x["ret60"])
total = len(results)
for idx, item in enumerate(results):
    item["rs"] = int((idx / max(total - 1, 1)) * 99) if total > 1 else 50
    del item["ret60"] # Xóa biến phụ cho nhẹ file JSON

# Sắp xếp mặc định theo thanh khoản từ cao xuống thấp
results.sort(key=lambda x: x["gtgd20"], reverse=True)

with open('data/stocks.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False)

print(f"Hoàn thành! Đã quét và lưu dữ liệu của {len(results)} mã cổ phiếu đạt chuẩn thanh khoản.")
