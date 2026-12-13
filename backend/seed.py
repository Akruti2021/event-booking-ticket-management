from datetime import datetime, timedelta, timezone
from decimal import Decimal
from app.database import Base, engine, SessionLocal
from app.models import User, Event
from app.utils.security import hash_password


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == "admin@eventpass.com").first():
            admin = User(
                name="Admin Organizer",
                email="admin@eventpass.com",
                password_hash=hash_password("Admin@123"),
                role="ADMIN",
            )
            user = User(
                name="Demo Attendee",
                email="user@eventpass.com",
                password_hash=hash_password("User@123"),
                role="USER",
            )
            db.add_all([admin, user])

        if db.query(Event).count() == 0:
            now = datetime.now(timezone.utc)
            events = [
                Event(
                    event_code="EVT-CON-01",
                    name="Arijit Singh Live in Concert",
                    venue="Jio World Garden, Mumbai",
                    category="concert",
                    event_datetime=now + timedelta(days=7),
                    ticket_price=Decimal("2499.00"),
                    seats_available=120,
                ),
                Event(
                    event_code="EVT-CNF-02",
                    name="Cloud & GenAI Developers Summit 2026",
                    venue="BIEC, Bengaluru",
                    category="conference",
                    event_datetime=now + timedelta(days=14),
                    ticket_price=Decimal("999.00"),
                    seats_available=80,
                ),
                Event(
                    event_code="EVT-SPT-03",
                    name="Champions T20 Night Clash",
                    venue="M. Chinnaswamy Stadium",
                    category="sports",
                    event_datetime=now + timedelta(days=21),
                    ticket_price=Decimal("1800.00"),
                    seats_available=45,
                ),
                Event(
                    event_code="EVT-THR-04",
                    name="Hamlet: Modern Stage Adaptation",
                    venue="Prithvi Theatre, Mumbai",
                    category="theatre",
                    event_datetime=now + timedelta(days=3),
                    ticket_price=Decimal("650.00"),
                    seats_available=0,  # Demonstrates Sold Out state in UI
                ),
            ]
            db.add_all(events)

        db.commit()
        print("Database seeded successfully!")
    finally:
        db.close()


if __name__ == "__main__":
    seed()