import json
import os
from vnstock import Screener

# Tạo thư mục data nếu chưa có
os.makedirs('data', exist_ok=True)

# Dùng bộ lọc có sẵn của vnstock để lấy toàn bộ chỉ số thị trường trong 1 lần gọi
screener = Screener()
df = screener.stock(params={"exchangeName": "HOSE,HNX,UPCOM"}, limit=2000)

# Chọn lấy các cột quan trọng và đổi tên cho dễ dùng
cols = ['ticker', 'exchange', 'close', 'pe', 'pb', 'roe', 'marketCap']
df_clean = df[cols].fillna(0)

# Xuất ra file JSON
data = df_clean.to_dict(orient='records')
with open('data/stocks.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False)
