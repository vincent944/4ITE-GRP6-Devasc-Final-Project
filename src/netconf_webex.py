import os
import xml.etree.ElementTree as ET
import requests
from ncclient import manager
from dotenv import load_dotenv

load_dotenv()

def get_device_netconf_status(host: str, port: int, user: str, password: str) -> dict:
    """Connects via NETCONF to retrieve the target router's hostname."""
    netconf_filter = """
    <filter>
      <native xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-native">
        <hostname/>
      </native>
    </filter>
    """
    try:
        with manager.connect(
            host=host,
            port=port,
            username=user,
            password=password,
            hostkey_verify=False,
            timeout=10
        ) as m:
            reply = m.get_config(source="running", filter=netconf_filter)
            root = ET.fromstring(reply.xml)
            hostname_el = root.find(".//{http://cisco.com/ns/yang/Cisco-IOS-XE-native}hostname")
            hostname = hostname_el.text if hostname_el is not None else "IOS-XE-Device"
            return {"reachable": True, "hostname": hostname}
    except Exception as e:
        return {"reachable": False, "hostname": f"Unreachable ({str(e)[:40]})"}

def send_webex_notification(summary_markdown: str) -> int:
    """Posts the environment & device readiness report to Webex Teams."""
    token = os.getenv("WEBEX_ACCESS_TOKEN")
    room_id = os.getenv("WEBEX_ROOM_ID")
    
    if not token or not room_id:
        raise EnvironmentError("Missing WEBEX_ACCESS_TOKEN or WEBEX_ROOM_ID in environment.")

    url = "https://webexapis.com/v1/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "roomId": room_id,
        "markdown": summary_markdown
    }
    response = requests.post(url, headers=headers, json=payload, timeout=10)
    response.raise_for_status()
    return response.status_code

if __name__ == "__main__":
    dev = get_device_netconf_status(
        os.getenv("NETCONF_HOST", "sandbox-iosxe-latest-1.cisco.com"),
        int(os.getenv("NETCONF_PORT", 830)),
        os.getenv("NETCONF_USER", "developer"),
        os.getenv("NETCONF_PASS", "C1sco12345")
    )
    print("NETCONF Result:", dev)
    code = send_webex_notification(
        f"**Member 2 Test:** NETCONF Device `{dev['hostname']}` Reachable: `{dev['reachable']}`"
    )
    print("Webex HTTP Status:", code)