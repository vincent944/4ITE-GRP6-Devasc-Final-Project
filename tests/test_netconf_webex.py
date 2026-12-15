from unittest.mock import patch
import pytest
from src.netconf_webex import get_device_netconf_status, send_webex_notification


@patch("src.netconf_webex.manager.connect", side_effect=Exception("auth failed"))
def test_netconf_unreachable_returns_false(mock_connect):
    result = get_device_netconf_status("10.0.0.1", 830, "user", "pass")
    assert result["reachable"] is False


def test_webex_missing_token_raises(monkeypatch):
    monkeypatch.delenv("WEBEX_ACCESS_TOKEN", raising=False)
    monkeypatch.delenv("WEBEX_ROOM_ID", raising=False)
    with pytest.raises(EnvironmentError):
        send_webex_notification("test")


@patch("src.netconf_webex.requests.post")
def test_webex_sends_markdown(mock_post, monkeypatch):
    monkeypatch.setenv("WEBEX_ACCESS_TOKEN", "fake-token")
    monkeypatch.setenv("WEBEX_ROOM_ID", "fake-room")
    mock_post.return_value.status_code = 200
    assert send_webex_notification("*hello*") == 200
    assert mock_post.call_args.kwargs["json"]["markdown"] == "*hello*"