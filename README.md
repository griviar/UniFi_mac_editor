# UniFi Whitelist Inspector

Утилита для взаимодействия с UniFi OS API: позволяет находить доступные сайты (`site_id`) и извлекать белые списки MAC-адресов (whitelist) для заданной Wi-Fi сети (SSID).

## Состав проекта

- `find_my_site.py` — выводит список доступных сайтов на UniFi-контроллере.
- `get_mac_whitelist.py` — извлекает список MAC-адресов из whitelist указанного SSID, с данными о последнем подключении и hostname.
- `.env.example` — шаблон файла окружения с настройками доступа.
- Проект использует [`uv`](https://github.com/astral-sh/uv) для управления зависимостями.

## Установка и запуск

### 1. Создание виртуального окружения и установка зависимостей

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

### 2. Настройка окружения

Создайте `.env` на основе шаблона:

```bash
cp .env.example .env
```

Заполните файл .env:

```
UNIFI_USERNAME=admin
UNIFI_PASSWORD=SuperSecretPassword
```

### 3. Получение списка сайтов

```
python find_my_site.py
```

### 4. Получение whitelist MAC-адресов

Вывод в терминал:

```bash
python get_mac_whitelist.py
```

Сохранение в CSV-файл:

```bash
python get_mac_whitelist.py -o whitelist.csv
```
