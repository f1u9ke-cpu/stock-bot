
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from zoneinfo import ZoneInfo
import os
import re

token = os.environ["BOT_TOKEN"]
chat_id = os.environ["CHAT_ID"]

url = "https://www.dgpa.gov.tw/typh/daily/nds.html"

headers = {"User-Agent": "Mozilla/5.0"}

r = requests.get(url, headers=headers, timeout=30)
r.raise_for_status()

soup = BeautifulSoup(r.content, "html.parser")
text = soup.get_text(" ", strip=True)

now = datetime.now(ZoneInfo("Asia/Taipei"))
today = now.strftime("%Y-%m-%d")

# 取得官方公告日期
match = re.search(
    r"\d+年\s*\d+月\s*\d+日\s*天然災害停止上班及上課情形",
    text
)

date_info = match.group() if match else "公告日期未取得"

# 判斷停班停課訊息
if "無停班停課訊息" in text:
    status = "官方頁面顯示：無停班停課訊息。"

else:
    results = []

    for row in soup.find_all("tr"):
        cells = row.find_all("td", recursive=False)

        if len(cells) == 2:
            city = cells[0].get_text(" ", strip=True)
            info = cells[1].get_text(" ", strip=True)

            if city and info and "上班" in info:
                results.append(f"{city}：{info}")

    if results:
        status = "\n".join(results)
    else:
        status = "無法解析公告，請查看官方網站。"

message = (
    f"📢 台灣停班停課通知\n"
    f"查詢日期：{today}\n"
    f"{date_info}\n\n"
    f"{status}"
)

api_url = f"https://api.telegram.org/bot{token}/sendMessage"

# 分段發送，避免超過 Telegram 訊息長度限制
for i in range(0, len(message), 3500):
    response = requests.post(api_url, data={
        "chat_id": chat_id,
        "text": message[i:i + 3500]
    }, timeout=30)

    if not response.ok:
        raise RuntimeError("Telegram 發送失敗")

response = requests.post(api_url, data={
    "chat_id": chat_id,
    "text": f"官方查詢網址：\n{url}"
}, timeout=30)

if not response.ok:
    raise RuntimeError("Telegram 發送失敗")

print("停班停課通知傳送成功")
