from datetime import datetime, timedelta, timezone


def _create_sample_event(client, admin_token, seats=10, offset_hours=48, code="EVT-101"):
    event_time = (datetime.now(timezone.utc) + timedelta(hours=offset_hours)).isoformat()
    res = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": code,
            "name": "Coldplay Live",
            "venue": "DY Patil Stadium",
            "category": "concert",
            "event_datetime": event_time,
            "ticket_price": 2500.00,
            "seats_available": seats,
        },
    )
    return res.json()


def test_book_tickets_success_and_reduces_seats(client, admin_token, user_token):
    event = _create_sample_event(client, admin_token, seats=10)
    res = client.post(
        f"/api/events/{event['id']}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"tickets": 3},
    )
    assert res.status_code == 201
    data = res.json()
    assert data["tickets"] == 3
    assert float(data["total_price"]) == 7500.00
    assert data["status"] == "confirmed"

    events_res = client.get("/api/events", headers={"Authorization": f"Bearer {user_token}"})
    assert events_res.json()[0]["seats_available"] == 7


def test_book_exceeding_seats_rejected_and_seats_unchanged(client, admin_token, user_token):
    event = _create_sample_event(client, admin_token, seats=2)
    res = client.post(
        f"/api/events/{event['id']}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"tickets": 3},
    )
    assert res.status_code == 400
    events_res = client.get("/api/events", headers={"Authorization": f"Bearer {user_token}"})
    assert events_res.json()[0]["seats_available"] == 2


def test_book_past_event_rejected(client, admin_token, user_token):
    event = _create_sample_event(client, admin_token, seats=10, offset_hours=-5)
    res = client.post(
        f"/api/events/{event['id']}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"tickets": 1},
    )
    assert res.status_code == 400


def test_cancel_booking_restores_seats_and_prevents_double_cancel(client, admin_token, user_token):
    event = _create_sample_event(client, admin_token, seats=10)
    booking = client.post(
        f"/api/events/{event['id']}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"tickets": 4},
    ).json()

    cancel_res = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert cancel_res.status_code == 200
    assert cancel_res.json()["status"] == "cancelled"

    # Seats restored to 10
    events_res = client.get("/api/events", headers={"Authorization": f"Bearer {user_token}"})
    assert events_res.json()[0]["seats_available"] == 10

    # Double cancel rejected
    second_cancel = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert second_cancel.status_code == 400