[English](/README.md) | [Русский](/README.ru_RU.md)

# UniFi Whitelist Inspector

A utility for interacting with the UniFi OS API. It allows you to discover available sites (`site_id`) and extract the MAC address whitelist for a specific Wi-Fi network (SSID).

## Project Structure

- `find_my_site.py` — displays a list of available sites on the UniFi controller.
- `get_mac_whitelist.py` — retrieves the whitelist MAC addresses for the specified SSID, including last seen date and hostname.
- `.env.example` — a template file for environment variables used to authenticate with the UniFi controller.
- The project uses [`uv`](https://github.com/astral-sh/uv) for dependency management and virtual environments.

## Installation and Usage

### 1. Create a virtual environment and install dependencies

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

### 2. Set up environment variables

Copy the example file:

```bash
cp .env.example .env
```

Then fill in .env:

```
UNIFI_USERNAME=admin
UNIFI_PASSWORD=SuperSecretPassword
```

### 3. List available sites

```bash
python find_my_site.py
```

### 4. Retrieve MAC whitelist

Print to terminal:

```bash
python get_mac_whitelist.py
```

Export to a CSV file:

```bash
python get_mac_whitelist.py -o whitelist.csv
```
