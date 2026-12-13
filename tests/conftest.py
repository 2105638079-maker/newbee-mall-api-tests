import pytest
import requests

from config import BASE_URL, LOGIN_NAME, PASSWORD_MD5


@pytest.fixture
def auth_token():
    payload = {
        "loginName": LOGIN_NAME,
        "passwordMd5": PASSWORD_MD5,
    }

    response = requests.post(
        f"{BASE_URL}/api/v1/user/login",
        json=payload,
        timeout=10,
    )

    body = response.json()
    assert body["resultCode"] == 200
    assert isinstance(body["data"], str)
    assert len(body["data"]) == 32

    return body["data"]
