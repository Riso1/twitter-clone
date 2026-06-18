import httpx

BASE_URL = "http://127.0.0.1:8010"


def test_get_current_user() -> None:
    response = httpx.get(
        f"{BASE_URL}/api/users/me",
        headers={"api-key": "test"},
    )

    assert response.status_code == 200
    data = response.json()

    assert data["result"] is True
    assert data["user"]["name"] == "Александр"


def test_get_user_by_id() -> None:
    response = httpx.get(f"{BASE_URL}/api/users/1")

    assert response.status_code == 200
    data = response.json()

    assert data["result"] is True
    assert data["user"]["id"] == 1


def test_wrong_api_key() -> None:
    response = httpx.get(
        f"{BASE_URL}/api/users/me",
        headers={"api-key": "wrong"},
    )

    assert response.status_code == 401
    data = response.json()

    assert data["result"] is False
    assert data["error_type"] == "Unauthorized"
    