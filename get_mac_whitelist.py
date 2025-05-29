import requests
import urllib3
import os
import csv
import argparse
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
site = os.getenv("UNIFI_SITE")
ssid_name = os.getenv("UNIFI_SSID")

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
    url = f"{controller_url}/api/auth/login"
    resp = session.post(url, json={"username": username, "password": password})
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
        return "Never"
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


# Основной код
def main(output_file=None):
    login()

    wlan_list = get_wlanconf()
    target_wlan = next(
        (wlan for wlan in wlan_list if wlan.get("name") == ssid_name), None
    )

    if not target_wlan:
        print(f"❌ Wi-Fi сеть с именем {ssid_name} не найдена.")
        return

    mac_filter_enabled = target_wlan.get("mac_filter_enabled", False)
    mac_filter_list = target_wlan.get("mac_filter_list", [])

    print(
        f"✅ MAC-фильтрация {'включена' if mac_filter_enabled else 'отключена'} для сети 'GKINH'"
    )
    if not mac_filter_list:
        print("⚠️ Список whitelist пуст.")
        return

    # Получаем клиентов (user stats)
    users = get_user_stats()
    user_by_mac = {u["mac"].lower(): u for u in users}

    rows = []
    for mac in mac_filter_list:
        user = user_by_mac.get(mac.lower())
        row = {
            "MAC-адрес": mac.upper(),
            "Последнее подключение": (
                format_timestamp(user.get("last_seen")) if user else "Never"
            ),
            "Имя хоста": user.get("hostname", "") if user else "",
            "SSID": user.get("essid", "") if user else "",
        }
        rows.append(row)

    if output_file:
        with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
            fieldnames = ["MAC-адрес", "Последнее подключение", "Имя хоста", "SSID"]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print(f"✅ Список MAC-адресов сохранён в {output_file}")
    else:
        print(
            f"✅ MAC-фильтрация {'включена' if mac_filter_enabled else 'отключена'} для '{ssid_name}'"
        )
        for row in rows:
            print(
                f" - {row['MAC-адрес']:17} | Последнее подключение: {row['Последнее подключение']:19} | Hostname: {row['Имя хоста']}"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Экспорт whitelist MAC-адресов из UniFi OS"
    )
    parser.add_argument("-o", "--output", help="Имя CSV-файла для сохранения")
    args = parser.parse_args()

    main(output_file=args.output)
