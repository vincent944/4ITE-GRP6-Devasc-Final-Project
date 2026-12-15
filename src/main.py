import os
from dotenv import load_dotenv
from src.api_client import get_site_location, get_site_weather
from src.netconf_webex import get_device_netconf_status, send_webex_notification

load_dotenv()


def run_dashboard(target_ip: str, device_host: str):
    print(f"\n=== SITE ENVIRONMENT & PROVISIONING DASHBOARD ({target_ip}) ===")

    # 1. Geolocation API
    loc = get_site_location(target_ip)
    print(f"[Location]  {loc['city']}, {loc['region']}, {loc['country']} (ISP: {loc['isp']})")
    print(f"[Coords]    Lat: {loc['latitude']}, Lon: {loc['longitude']}")

    # 2. Weather API
    weather = get_site_weather(loc["latitude"], loc["longitude"])
    print(f"[Weather]   {weather['temperature_c']}°C | Wind: {weather['windspeed_kmh']} km/h | Risk: {weather['environment_status']}")

    # 3. NETCONF Check (settings come from .env only)
    dev = get_device_netconf_status(
        host=device_host,
        port=int(os.getenv("NETCONF_PORT", "830")),
        user=os.getenv("NETCONF_USER"),
        password=os.getenv("NETCONF_PASS"),
    )
    print(f"[NETCONF]   Target: {device_host} | Hostname: {dev['hostname']} | Reachable: {dev['reachable']}")

    # 4. Webex Teams Notification
    report = (
        f"### Site Pre-Provisioning Status: {loc['city']}, {loc['country']}\n"
        f"* *Target IP:* {target_ip} ({loc['isp']})\n"
        f"* *Environment:* {weather['temperature_c']}°C, Wind {weather['windspeed_kmh']} km/h (*{weather['environment_status']}*)\n"
        f"* *NETCONF Device:* {dev['hostname']} (Reachable: {dev['reachable']})"
    )
    status_code = send_webex_notification(report)
    print(f"[Webex]     Alert dispatched successfully (HTTP {status_code})\n")


if __name__ == "__main__":
    site_ip = input("Enter Site Public IP (e.g., 8.8.8.8): ").strip() or "8.8.8.8"
    router_ip = os.getenv("NETCONF_HOST")
    try:
        run_dashboard(site_ip, router_ip)
    except (ValueError, OSError) as e:
        print(f"[ERROR]     {e}")