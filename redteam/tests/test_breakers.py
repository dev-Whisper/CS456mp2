import requests

BASE = "http://127.0.0.1:5000"


def login(username, password):
    """Create an authenticated session for testing."""
    session = requests.Session()

    response = session.post(
        f"{BASE}/login",
        data={"username": username, "password": password},
        allow_redirects=False,
        timeout=5,
    )

    assert response.status_code == 302, (
        f"Login failed: {response.status_code} - {response.text}"
    )

    return session


def test_negative_deposit():
    """Breaker 1: Reject negative transaction amounts."""
    session = login("ribbit", "frog")

    before = session.request(
        "QUERY",
        f"{BASE}/balance",
        json={"name": "ribbit"},
        timeout=5,
    )

    assert before.status_code == 200

    response = session.post(
        f"{BASE}/deposit",
        json={"name": "ribbit", "amount": -1},
        timeout=5,
    )

    after = session.request(
        "QUERY",
        f"{BASE}/balance",
        json={"name": "ribbit"},
        timeout=5,
    )

    print("\n--- BREAKER 1: NEGATIVE DEPOSIT ---")
    print("Balance before:", before.text)
    print("Deposit status:", response.status_code)
    print("Deposit response:", response.text)
    print("Balance after:", after.text)

    assert response.status_code == 400, (
        "SECURITY FAILURE: Negative deposit was not rejected."
    )

    assert after.status_code == 200
    assert after.json() == before.json(), (
        "SECURITY FAILURE: Account state changed after invalid deposit."
    )


def test_logout_invalidates_session():
    """Breaker 2: Reject reuse of a logged-out session."""
    session = login("meow", "cat")

    token = session.cookies.get("session_token")
    assert token, "No session token was created."

    before = session.get(
        f"{BASE}/dashboard",
        allow_redirects=False,
        timeout=5,
    )

    logout = session.get(
        f"{BASE}/logout",
        allow_redirects=False,
        timeout=5,
    )

    replay = requests.get(
        f"{BASE}/dashboard",
        cookies={"session_token": token},
        allow_redirects=False,
        timeout=5,
    )

    print("\n--- BREAKER 2: LOGOUT REPLAY ---")
    print("Dashboard before logout:", before.status_code)
    print("Logout status:", logout.status_code)
    print("Replay status:", replay.status_code)
    print("Replay redirect:", replay.headers.get("Location"))

    assert before.status_code == 200, (
        "Test setup failed: Session was not authenticated."
    )

    assert replay.status_code in (401, 403, 302), (
        "SECURITY FAILURE: Logged-out session remained usable."
    )

    if replay.status_code == 302:
        assert replay.headers.get("Location") == "/", (
            "SECURITY FAILURE: Session redirected somewhere other "
            "than the login page."
        )


def test_cookie_security():
    """Breaker 3: Inspect authentication cookie attributes."""
    response = requests.post(
        f"{BASE}/login",
        data={"username": "bark", "password": "dog"},
        allow_redirects=False,
        timeout=5,
    )

    assert response.status_code == 302

    cookie = response.headers.get("Set-Cookie", "")

    print("\n--- BREAKER 3: COOKIE SECURITY ---")
    print("HttpOnly present:", "httponly" in cookie.lower())
    print("Secure present:", "secure" in cookie.lower())
    print("SameSite present:", "samesite=" in cookie.lower())

    assert "httponly" in cookie.lower(), (
        "SECURITY FAILURE: HttpOnly attribute missing."
    )

    assert "secure" in cookie.lower(), (
        "SECURITY FAILURE: Secure attribute missing."
    )

    assert "samesite=" in cookie.lower(), (
        "SECURITY FAILURE: SameSite attribute missing."
    )
