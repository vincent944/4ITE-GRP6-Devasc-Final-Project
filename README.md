# Multi-API Environment Status Dashboard

IT26210 (DEVASC) Final Project - Group 6, 4ITE

A Python command-line program that checks if a remote site is ready before we send equipment there. You type the site's public IP and it:

1. Finds the location with the **ipapi.co** API
2. Gets the current weather with the **Open-Meteo** API and marks it NORMAL or HIGH RISK (above 38 °C or wind above 50 km/h)
3. Connects to a Cisco IOS XE router with **NETCONF** and reads its hostname
4. Sends a report to our **Webex Teams** space

Project board: https://github.com/users/vincent944/projects/1

## Files

- `src/api_client.py` - ipapi.co and Open-Meteo functions
- `src/netconf_webex.py` - NETCONF check and Webex message
- `src/main.py` - the main program
- `tests/` - unit tests (pytest)
- `Jenkinsfile` - Jenkins pipeline
- `.env.example` - example settings file

## Setup

You need Python 3.10 or newer (we used 3.12).

```powershell
git clone https://github.com/vincent944/4ITE-GRP6-Devasc-Final-Project.git
cd 4ITE-GRP6-Devasc-Final-Project
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Then open `.env` and fill in:

- `WEBEX_ACCESS_TOKEN` - use a bot token, because personal tokens expire after 12 hours
- `WEBEX_ROOM_ID` - the Webex space that gets the report
- `NETCONF_HOST`, `NETCONF_PORT`, `NETCONF_USER`, `NETCONF_PASS` - the router login from the DevNet Sandbox portal (the always-on sandbox makes new login details each time it starts)

Do not commit `.env`. It is already in `.gitignore`.

## Run

```powershell
python -m src.main
```

Example:

```
Enter Site Public IP (e.g., 8.8.8.8): 8.8.8.8

=== SITE ENVIRONMENT & PROVISIONING DASHBOARD (8.8.8.8) ===
[Location]  Mountain View, California, United States (ISP: Google LLC)
[Coords]    Lat: 37.42301, Lon: -122.083352
[Weather]   9.0°C | Wind: 2.3 km/h | Risk: NORMAL
[NETCONF]   Target: <NETCONF_HOST> | Hostname: <device hostname> | Reachable: True
[Webex]     Alert dispatched successfully (HTTP 200)
```

If the IP is wrong or the Webex token is missing, it prints an `[ERROR]` line. If the router can't be reached, it shows `Reachable: False` and still finishes.

## Tests

```powershell
python -m pytest -v
```

There are 5 tests. They use `unittest.mock`, so they don't need the internet.

## Jenkins

The `Jenkinsfile` has three stages: Checkout, Install Dependencies and Run Unit Tests. Jenkins checks GitHub every minute (`pollSCM`) and runs the tests when there is a new commit.

To set it up: New Item > Pipeline > Pipeline script from SCM > Git, use this repo's URL, branch `**`, script path `Jenkinsfile`. Then click Build Now once. It uses `bat` steps, so it needs Jenkins on Windows with Python installed.

## Team

| Member | GitHub | Role | Part |
|---|---|---|---|
| Member 1 | vincent944 | Scrum Leader, REST API Engineer | `api_client.py`, repo setup, README |
| Member 2 | BPchenlei | Recorder, Network Integration Engineer | `netconf_webex.py` |
| Member 3 | jacey-mapue | QA / DevOps Engineer | `main.py`, tests, `Jenkinsfile` |
