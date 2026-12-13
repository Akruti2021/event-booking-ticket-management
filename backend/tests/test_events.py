from datetime import datetime, timedelta, timezone


def _future_iso(days=5):
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def _past_iso(days=2):
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


def test_admin_create_event_and_reject_duplicate_code(client, admin_token):
    payload = {
        "event_code": "CON-2026",
        "name": "Rock Fest",
        "venue": "National Stadium",
        "category": "concert",
        "event_datetime": _future_iso(10),
        "ticket_price": 1500.00,
        "seats_available": 100,
    }
    res1 = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload,
    )
    assert res1.status_code == 201
    assert res1.json()["event_code"] == "CON-2026"

    # Duplicate event_code must be rejected
    res2 = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload,
    )
    assert res2.status_code == 400
    assert "already exists" in res2.json()["detail"].lower()


def test_list_upcoming_events_excludes_past_events(client, admin_token, user_token):
    client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "PAST-01",
            "name": "Old Show",
            "venue": "Old Arena",
            "category": "theatre",
            "event_datetime": _past_iso(2),
            "ticket_price": 300,
            "seats_available": 20,
        },
    )
    client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "FUT-01",
            "name": "Future Show",
            "venue": "New Arena",
            "category": "theatre",
            "event_datetime": _future_iso(3),
            "ticket_price": 600,
            "seats_available": 50,
        },
    )

    res = client.get("/api/events", headers={"Authorization": f"Bearer {user_token}"})
    assert res.status_code == 200
    events = res.json()
    assert len(events) == 1
    assert events[0]["event_code"] == "FUT-01"


def test_search_events_by_filters(client, admin_token, user_token):
    client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "SPT-01",
            "name": "Premier Cricket Final",
            "venue": "Wankhede Stadium",
            "category": "sports",
            "event_datetime": _future_iso(7),
            "ticket_price": 2000,
            "seats_available": 200,
        },
    )
    client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "CNF-01",
            "name": "PyCon India",
            "venue": "Convention Center",
            "category": "conference",
            "event_datetime": _future_iso(14),
            "ticket_price": 800,
            "seats_available": 150,
        },
    )

    res = client.get(
        "/api/events/search",
        params={"category": "sports", "min_price": 1500, "max_price": 2500},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["event_code"] == "SPT-01"


def test_update_delete_and_add_seats(client, admin_token, user_token):
    created = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "UPD-01",
            "name": "Tech Meetup",
            "venue": "Hub",
            "category": "conference",
            "event_datetime": _future_iso(5),
            "ticket_price": 400,
            "seats_available": 30,
        },
    ).json()
    event_id = created["id"]

    # Add 20 seats -> 50 total
    seats_res = client.post(
        f"/api/events/{event_id}/add-seats",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"seats": 20},
    )
    assert seats_res.status_code == 200
    assert seats_res.json()["seats_available"] == 50

    # Invalid seat addition (0) rejected
    bad_seats = client.post(
        f"/api/events/{event_id}/add-seats",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"seats": 0},
    )
    assert bad_seats.status_code == 422

    # Update event name
    upd_res = client.put(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"name": "AI & Cloud Summit"},
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["name"] == "AI & Cloud Summit"

    # Delete event
    del_res = client.delete(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert del_res.status_code == 204