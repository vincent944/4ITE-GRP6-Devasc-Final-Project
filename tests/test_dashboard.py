from unittest.mock import patch
from src.api_client import get_site_location, get_site_weather

@patch("src.api_client.requests.get")
def test_get_site_location(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {
        "city": "Manila",
        "region": "Metro Manila",
        "country_name": "Philippines",
        "org": "PLDT",
        "latitude": 14.5995,
        "longitude": 120.9842
    }
    result = get_site_location("1.1.1.1")
    assert result["city"] == "Manila"
    assert result["latitude"] == 14.5995

@patch("src.api_client.requests.get")
def test_get_site_weather_hazard(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {
        "current_weather": {"temperature": 41.0, "windspeed": 20.0, "weathercode": 0}
    }
    result = get_site_weather(14.59, 120.98)
    assert result["environment_status"] == "HIGH RISK"