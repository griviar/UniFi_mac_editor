import requests
import urllib3
import os
from dotenv import load_dotenv

# Загрузить переменные из .env
load_dotenv()

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Настройки
controller_url = "https://cloudkey.mccc.loc"
username = os.getenv("UNIFI_USERNAME")
password = os.getenv("UNIFI_PASSWORD")

if not username or not password:
    raise ValueError("UNIFI_USERNAME и UNIFI_PASSWORD должны быть заданы в .env")

# Сессия
session = requests.Session()
session.verify = False


# Авторизация через Unifi OS
def login():
    login_url = f"{controller_url}/api/auth/login"
    headers = {"Content-Type": "application/json"}
    resp = session.post(
        login_url, json={"username": username, "password": password}, headers=headers
    )
    resp.raise_for_status()

    # Получаем CSRF-токен из cookie
    csrf_token = session.cookies.get("TOKEN")
    if not csrf_token:
        raise RuntimeError("Не удалось получить CSRF-токен.")

    # Добавляем его в заголовки сессии
    session.headers.update({"x-csrf-token": csrf_token})


# Получение списка сайтов
def get_sites():
    url = f"{controller_url}/proxy/network/api/self/sites"
    resp = session.get(url)
    resp.raise_for_status()
    return resp.json()


def main():
    login()
    sites = get_sites()
    print("🔍 Найденные сайты:")
    for site in sites.get("data", []):
        print(f"- ID: {site['name']}, Название: {site.get('desc', '(без имени)')}")


if __name__ == "__main__":
    main()
