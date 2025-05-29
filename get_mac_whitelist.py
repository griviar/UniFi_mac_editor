import requests
import urllib3
import os
from dotenv import load_dotenv
from datetime import datetime

# Загрузить переменные из .env
load_dotenv()

# Отключить предупреждения об SSL-сертификате
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Настройки
controller_url = os.getenv("UNIFI_CONTROLLER")
username = os.getenv("UNIFI_USERNAME")
password = os.getenv("UNIFI_PASSWORD")
site = os.getenv("UNIFI_SITE")  # Замените, если у вас другой site name в UniFi

# Проверка
if not username or not password or not site:
    raise ValueError(
        "Не заданы UNIFI_USERNAME, UNIFI_PASSWORD и UNIFI_SITE в .env файле"
    )

# Сессия
session = requests.Session()
session.verify = False


# Вход
def login():
    login_data = {"username": username, "password": password}
    url = f"{controller_url}/api/auth/login"
    resp = session.post(url, json=login_data)
    resp.raise_for_status()

    csrf_token = session.cookies.get("TOKEN")
    if not csrf_token:
        raise RuntimeError("Не удалось получить CSRF-токен из ответа.")

    session.headers.update({"x-csrf-token": csrf_token})


# Получить список WLAN (SSID)
def get_wlanconf():
    url = f"{controller_url}/proxy/network/api/s/{site}/rest/wlanconf"
    resp = session.get(url)
    resp.raise_for_status()
    return resp.json()["data"]


# Получение списка клиентов с историей (включая last_seen)
def get_user_stats():
    url = f"{controller_url}/proxy/network/api/s/{site}/stat/sta"
    resp = session.get(url)
    resp.raise_for_status()
    return resp.json()["data"]


def format_timestamp(ts):
    if not ts:
        return "никогда"
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


# Основной код
def main():
    login()

    wlan_list = get_wlanconf()
    gk_wlan = next((wlan for wlan in wlan_list if wlan.get("name") == "GKINH"), None)

    if not gk_wlan:
        print("❌ Wi-Fi сеть с именем 'GK' не найдена.")
        return

    mac_filter_enabled = gk_wlan.get("mac_filter_enabled", False)
    mac_filter_list = gk_wlan.get("mac_filter_list", [])

    print(
        f"✅ MAC-фильтрация {'включена' if mac_filter_enabled else 'отключена'} для сети 'GKINH'"
    )
    if not mac_filter_list:
        print("⚠️ Список whitelist пуст.")
        return

    # Получаем клиентов (user stats)
    users = get_user_stats()
    user_by_mac = {u["mac"].lower(): u for u in users}

    print("📋 Разрешённые MAC-адреса:")
    for mac in mac_filter_list:
        user = user_by_mac.get(mac.lower())
        last_seen = format_timestamp(user.get("last_seen")) if user else "никогда"
        hostname = user.get("hostname") if user else "-"
        print(
            f" - {mac.upper():17} | Последнее подключение: {last_seen:19} | Hostname: {hostname}"
        )


if __name__ == "__main__":
    main()
