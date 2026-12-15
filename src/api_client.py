"""REST API clients for site geolocation (ipapi.co) and weather (Open-Meteo).

Both services are called over HTTPS and return JSON, which is parsed into
plain dictionaries for the dashboard to display.
"""

import requests

HEADERS = {"User-Agent": "env-status-dashboard/1.0"}
TIMEOUT = 10

# Thresholds above which outdoor conditions are unsafe for field work.
MAX_SAFE_TEMP_C = 38
MAX_SAFE_WIND_KMH = 50


def get_site_location(ip_address: str) -> dict:
    """Fetches geolocation data for a site's public IP over HTTPS (ipapi.co)."""
    url = f"https://ipapi.co/{ip_address}/json/"
    response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    data = response.json()

    if data.get("error"):
        raise ValueError(f"IP lookup error: {data.get('reason', 'unknown')}")
    if data.get("latitude") is None or data.get("longitude") is None:
        raise ValueError(f"No coordinates returned for {ip_address}")

    return {
        "ip": ip_address,
        "city": data.get("city", "Unknown"),
        "region": data.get("region", "Unknown"),
        "country": data.get("country_name", "Unknown"),
        "isp": data.get("org", "Unknown"),
        "latitude": data["latitude"],
        "longitude": data["longitude"],
    }


def get_site_weather(lat: float, lon: float) -> dict:
    """Fetches current weather at the site's coordinates over HTTPS (Open-Meteo)."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {"latitude": lat, "longitude": lon, "current_weather": "true"}
    response = requests.get(url, params=params, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    current = response.json().get("current_weather", {})

    temp_c = current.get("temperature")
    wind_kmh = current.get("windspeed")
    too_hot = temp_c is not None and temp_c > MAX_SAFE_TEMP_C
    too_windy = wind_kmh is not None and wind_kmh > MAX_SAFE_WIND_KMH

    return {
        "temperature_c": temp_c,
        "windspeed_kmh": wind_kmh,
        "weather_code": current.get("weathercode"),
        "environment_status": "HIGH RISK" if (too_hot or too_windy) else "NORMAL",
    }
