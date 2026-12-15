# Multi-API Environment Status Dashboard

A Python command-line tool that tells a network engineer whether a remote site is ready for provisioning. Enter the site's public IP and the dashboard:

1. **Locates the site** with the ipapi.co geolocation API (city, region, country, ISP, coordinates).
2. **Checks live weather** at those coordinates with the Open-Meteo API and flags unsafe field conditions.
3. **Checks the target router** over NETCONF and reads its hostname from the Cisco IOS XE YANG model.
4. **Posts a readiness report** to a Webex Teams space so the whole team sees it.

All external calls use HTTPS (REST APIs) or SSH (NETCONF). Every change is tested automatically by a Jenkins CI pipeline.

> IT26210 System Integration and Architecture (DEVASC) · Final Project · Group 6
> Project board: https://github.com/users/vincent944/projects/1

---

## How it works

```mermaid
flowchart LR
    E[Network engineer] -->|site public IP| M[src/main.py<br/>CLI dashboard]
    M -->|HTTPS GET| IP[ipapi.co<br/>geolocation]
    M -->|HTTPS GET lat/lon| W[Open-Meteo<br/>weather]
    M -->|NETCONF over SSH, port 830| R[Cisco IOS XE<br/>router]
    M -->|HTTPS POST /v1/messages| X[Webex Teams<br/>space]
    G[GitHub repo] -->|new commit, polled every minute| J[Jenkins pipeline]
    J -->|pytest| T[Unit tests]
```

| Module | Responsibility |
|---|---|
| `src/api_client.py` | `get_site_location(ip)` calls ipapi.co; `get_site_weather(lat, lon)` calls Open-Meteo and sets `environment_status` |
| `src/netconf_webex.py` | `get_device_netconf_status(...)` reads the running hostname with a NETCONF subtree filter; `send_webex_notification(markdown)` posts to Webex |
| `src/main.py` | Prompts for the site IP, runs the four checks in order, prints the dashboard, and sends the Webex report |

**Weather risk rule:** a site is flagged **HIGH RISK** when the temperature is above **38 °C** or the wind is above **50 km/h**; otherwise it is **NORMAL**.

---

## Project structure

```
.
├── src/
│   ├── api_client.py          # ipapi.co + Open-Meteo REST clients
│   ├── netconf_webex.py       # NETCONF device check + Webex Teams alert
│   └── main.py                # CLI dashboard (entry point)
├── tests/
│   ├── test_dashboard.py      # tests for the REST API clients
│   └── test_netconf_webex.py  # tests for NETCONF and Webex
├── Jenkinsfile                # CI pipeline: install dependencies, run tests
├── pytest.ini                 # lets tests import the src package
├── requirements.txt           # requests, python-dotenv, ncclient, pytest
└── .env.example               # template for credentials (copy to .env)
```

---

## Requirements

- Python 3.10 or newer (developed and tested on 3.12)
- Git
- A Cisco DevNet Sandbox reservation or always-on IOS XE device with NETCONF enabled
- A Webex bot token and a Webex space the bot belongs to

---

## Setup

```powershell
git clone https://github.com/vincent944/4ITE-GRP6-Devasc-Final-Project.git
cd 4ITE-GRP6-Devasc-Final-Project

py -m venv venv
.\venv\Scripts\Activate.ps1          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

copy .env.example .env               # macOS/Linux: cp .env.example .env
```

Then fill in `.env`. It is listed in `.gitignore` and must never be committed.

| Variable | What to put there |
|---|---|
| `WEBEX_ACCESS_TOKEN` | A **bot** token from developer.webex.com → *My Webex Apps* → *Create a Bot*. Personal tokens expire after 12 hours. |
| `WEBEX_ROOM_ID` | The ID of the space that receives reports. Add the bot to the space, then list room IDs with `GET https://webexapis.com/v1/rooms`. |
| `NETCONF_HOST` | Hostname of the target router (from the DevNet Sandbox portal) |
| `NETCONF_PORT` | NETCONF port, usually `830` |
| `NETCONF_USER` / `NETCONF_PASS` | Device login. DevNet always-on sandboxes now generate credentials per launch, so copy the current ones from the portal. |

---

## Usage

```powershell
python -m src.main
```

Example run:

```
Enter Site Public IP (e.g., 8.8.8.8): 8.8.8.8

=== SITE ENVIRONMENT & PROVISIONING DASHBOARD (8.8.8.8) ===
[Location]  Mountain View, California, United States (ISP: Google LLC)
[Coords]    Lat: 37.42301, Lon: -122.083352
[Weather]   9.0°C | Wind: 2.3 km/h | Risk: NORMAL
[NETCONF]   Target: <NETCONF_HOST> | Hostname: <device hostname> | Reachable: True
[Webex]     Alert dispatched successfully (HTTP 200)
```

The same summary is posted to the Webex space as a formatted message.

**Errors are reported, not crashed on.** An invalid IP or a missing Webex token prints a single `[ERROR]` line. If the router cannot be reached, the dashboard still finishes and reports `Reachable: False`.

---

## Testing

```powershell
python -m pytest -v
```

| Test | What it checks |
|---|---|
| `test_get_site_location` | ipapi.co JSON is parsed into city, region, country, ISP and coordinates |
| `test_get_site_weather_hazard` | 41 °C is flagged as `HIGH RISK` |
| `test_netconf_unreachable_returns_false` | A NETCONF connection failure returns `reachable: False` instead of crashing |
| `test_webex_missing_token_raises` | A missing Webex token raises a clear error |
| `test_webex_sends_markdown` | The Webex request carries the report as Markdown |

All external services are replaced with `unittest.mock`, so the tests run offline, always give the same result, and never hit API rate limits. That makes them safe to run on every commit in CI.

---

## CI/CD with Jenkins

The `Jenkinsfile` defines a three-stage pipeline:

1. **Checkout**: pulls the commit from GitHub.
2. **Install Dependencies**: creates a virtual environment and installs `requirements.txt`.
3. **Run Unit Tests**: runs `pytest -v`. A failing test fails the build.

`pollSCM('* * * * *')` makes Jenkins check GitHub every minute, so a new commit starts a build within about a minute. (Polling is used because GitHub webhooks cannot reach a Jenkins server running on a local machine.)

**Job setup:** *New Item → Pipeline* → *Pipeline script from SCM* → *Git*, repository URL `https://github.com/vincent944/4ITE-GRP6-Devasc-Final-Project.git`, branch specifier `**`, script path `Jenkinsfile`. Click **Build Now** once so Jenkins registers the trigger. The pipeline uses `bat` steps, so it expects a Windows Jenkins agent with Python on its `PATH`.

---

## Development workflow

We worked in Scrum with two sprints, tracked on the [project board](https://github.com/users/vincent944/projects/1) (Backlog → Sprint 1 → In Progress → Review → Done).

- **Issues:** each feature was an issue assigned to one member.
- **Branches:** every change was made on its own branch (`feature/rest-apis`, `feature/netconf-webex`, `feature/cli-and-cicd`, `fix/...`, `docs/...`).
- **Pull requests:** `main` is protected. Every change needs a pull request with at least one approving review from another member before it can merge. PRs reference their issue (`Closes #n`) so issues close automatically.
- **Commits:** messages follow the Conventional Commits style (`feat:`, `fix:`, `docs:`, `chore:`).

---

## Team

| Member | GitHub | Role | Built |
|---|---|---|---|
| Member 1 | [@vincent944](https://github.com/vincent944) | Scrum Leader · REST API Engineer | `src/api_client.py`, repository setup, project board, README |
| Member 2 | [@BPchenlei](https://github.com/BPchenlei) | Recorder · Network Integration Engineer | `src/netconf_webex.py` (NETCONF + Webex) |
| Member 3 | [@jacey-mapue](https://github.com/jacey-mapue) | QA / DevOps Engineer | `src/main.py`, unit tests, `Jenkinsfile` |

---

## Limitations

- Built for lab use: NETCONF connects with `hostkey_verify=False`, and credentials are stored in a local `.env` file instead of a secrets manager.
- Checks one site per run, from the command line only.
- Relies on the free tiers of ipapi.co and Open-Meteo, which limit daily requests.
- The Jenkins pipeline uses Windows `bat` steps and needs changes to run on a Linux agent.

## Roadmap

From the project backlog:

- Check multiple sites in one batch run
- A web GUI dashboard
- Store API tokens in a secrets vault
- Enable SSH host key verification for NETCONF

---

## References

- ipapi.co API documentation: https://ipapi.co/api/
- Open-Meteo forecast API: https://open-meteo.com/en/docs
- Webex Messages API: https://developer.webex.com/docs/api/v1/messages/create-a-message
- ncclient (Python NETCONF client): https://ncclient.readthedocs.io/
- Cisco DevNet Sandbox: https://devnetsandbox.cisco.com/
- Jenkins Pipeline documentation: https://www.jenkins.io/doc/book/pipeline/
