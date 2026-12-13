def test_register_user_success(client):
    res = client.post(
        "/api/auth/register",
        json={
            "name": "Alice Smith",
            "email": "alice@example.com",
            "password": "strongpassword",
            "role": "USER",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["email"] == "alice@example.com"
    assert data["role"] == "USER"
    assert "password" not in data
    assert "password_hash" not in data


def test_register_duplicate_email_rejected(client):
    payload = {
        "name": "Alice Smith",
        "email": "alice@example.com",
        "password": "strongpassword",
    }
    first = client.post("/api/auth/register", json=payload)
    assert first.status_code == 201

    second = client.post("/api/auth/register", json=payload)
    assert second.status_code == 400
    assert "already registered" in second.json()["detail"].lower()


def test_login_success_and_invalid_credentials(client):
    client.post(
        "/api/auth/register",
        json={
            "name": "Bob",
            "email": "bob@example.com",
            "password": "secret123",
        },
    )

    good = client.post(
        "/api/auth/login",
        json={"email": "bob@example.com", "password": "secret123"},
    )
    assert good.status_code == 200
    assert "access_token" in good.json()
    assert good.json()["token_type"] == "bearer"

    bad = client.post(
        "/api/auth/login",
        json={"email": "bob@example.com", "password": "wrongpassword"},
    )
    assert bad.status_code == 401


def test_protected_endpoint_requires_token(client):
    res = client.get("/api/events")
    assert res.status_code in (401, 403)


def test_non_admin_cannot_create_event(client, user_token):
    res = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "event_code": "EVT-999",
            "name": "Unauthorized Event",
            "venue": "City Hall",
            "category": "conference",
            "event_datetime": "2027-05-10T18:00:00Z",
            "ticket_price": 500,
            "seats_available": 50,
        },
    )
    assert res.status_code == 403