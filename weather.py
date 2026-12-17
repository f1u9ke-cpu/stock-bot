
import requests
import os

token = os.environ["BOT_TOKEN"]
chat_id = os.environ["CHAT_ID"]

location = "新北市板橋區"

url = "https://api.open-meteo.com/v1/forecast"

params = {
    "latitude": 25.014,
    "longitude": 121.467,
    "daily": "precipitation_probability_max",
    "timezone": "Asia/Taipei",
    "forecast_days": 1
}

r = requests.get(url, params=params, timeout=30)
r.raise_for_status()
data = r.json()

date = data["daily"]["time"][0]
rain = data["daily"]["precipitation_probability_max"][0]

if rain is None:
    raise RuntimeError("無法取得降雨機率")

print(f"{location}最高降雨機率：{rain}%")

if rain > 60:
    message = (
        f"☔ 今日帶傘通知\n"
        f"日期：{date}\n"
        f"地點：{location}\n"
        f"最高降雨機率：{rain}%\n"
        f"出門記得帶雨傘！"
    )

    api_url = f"https://api.telegram.org/bot{token}/sendMessage"

    response = requests.post(api_url, data={
        "chat_id": chat_id,
        "text": message
    }, timeout=30)

    if not response.ok:
        raise RuntimeError("Telegram 發送失敗")

    print("通知傳送成功")

else:
    print("降雨機率未超過60%，不發送通知")
