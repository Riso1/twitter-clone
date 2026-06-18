import httpx

BASE_URL = "http://127.0.0.1:8010"


def test_create_tweet() -> None:
    response = httpx.post(
        f"{BASE_URL}/api/tweets",
        headers={"api-key": "test"},
        json={"tweet_data": "Тестовый твит", "tweet_media_ids": []},
    )

    assert response.status_code == 200
    data = response.json()

    assert data["result"] is True
    assert isinstance(data["tweet_id"], int)


def test_get_tweets_feed() -> None:
    httpx.post(
        f"{BASE_URL}/api/users/2/follow",
        headers={"api-key": "test"},
    )

    httpx.post(
        f"{BASE_URL}/api/tweets",
        headers={"api-key": "ivan"},
        json={"tweet_data": "Твит для ленты", "tweet_media_ids": []},
    )

    response = httpx.get(
        f"{BASE_URL}/api/tweets",
        headers={"api-key": "test"},
    )

    assert response.status_code == 200
    data = response.json()

    assert data["result"] is True
    assert isinstance(data["tweets"], list)
    