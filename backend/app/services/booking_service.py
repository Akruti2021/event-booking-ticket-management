from datetime import datetime, timezone
from decimal import Decimal
from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload
from app.models import Booking, Event, User


def book_event_tickets(db: Session, user: User, event_id: int, tickets: int) -> Booking:
    if tickets < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ticket count must be at least 1",
        )

    # Row-level lock prevents race conditions on concurrent bookings
    event = db.query(Event).filter(Event.id == event_id).with_for_update().first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")

    now = datetime.now(timezone.utc)
    event_dt = event.event_datetime
    if event_dt.tzinfo is None:
        event_dt = event_dt.replace(tzinfo=timezone.utc)

    if event_dt <= now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot book tickets for an event that has already started or passed",
        )

    if tickets > event.seats_available:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Only {event.seats_available} seats available",
        )

    total_price = Decimal(event.ticket_price) * tickets
    event.seats_available -= tickets

    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=tickets,
        total_price=total_price,
        status="confirmed",
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def get_user_bookings(db: Session, user: User) -> list[Booking]:
    return (
        db.query(Booking)
        .options(joinedload(Booking.event))
        .filter(Booking.user_id == user.id)
        .order_by(Booking.booked_at.desc())
        .all()
    )


def cancel_booking(db: Session, user: User, booking_id: int) -> Booking:
    booking = (
        db.query(Booking)
        .filter(Booking.id == booking_id)
        .with_for_update()
        .first()
    )
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    if booking.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only cancel your own bookings",
        )

    if booking.status == "cancelled":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking is already cancelled",
        )

    event = db.query(Event).filter(Event.id == booking.event_id).with_for_update().first()
    now = datetime.now(timezone.utc)
    event_dt = event.event_datetime
    if event_dt.tzinfo is None:
        event_dt = event_dt.replace(tzinfo=timezone.utc)

    if event_dt <= now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel a booking after the event has started",
        )

    booking.status = "cancelled"
    event.seats_available += booking.tickets

    db.commit()
    db.refresh(booking)
    return booking