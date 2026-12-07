from app import app

client = app.test_client()


def test_home_shows_banner():
    r = client.get("/")
    assert r.status_code == 200
    assert b"This is a tiny app" in r.data


def test_health_returns_ok():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok"}


def test_time_returns_timestamp():
    r = client.get("/time")
    assert r.status_code == 200
    assert "time" in r.get_json()