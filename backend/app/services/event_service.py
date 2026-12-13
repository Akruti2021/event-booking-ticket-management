from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models import Event
from app.schemas import EventCreateRequest, EventUpdateRequest


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def create_event(db: Session, payload: EventCreateRequest) -> Event:
    code = payload.event_code.strip().upper()
    existing = db.query(Event).filter(Event.event_code == code).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Event code '{code}' already exists",
        )

    event = Event(
        event_code=code,
        name=payload.name.strip(),
        venue=payload.venue.strip(),
        category=payload.category.strip().lower(),
        event_datetime=_ensure_utc(payload.event_datetime),
        ticket_price=payload.ticket_price,
        seats_available=payload.seats_available,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def get_upcoming_events(db: Session) -> list[Event]:
    now = datetime.now(timezone.utc)
    return (
        db.query(Event)
        .filter(Event.event_datetime > now)
        .order_by(Event.event_datetime.asc())
        .all()
    )


def search_events(
    db: Session,
    name: Optional[str] = None,
    venue: Optional[str] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_price: Optional[Decimal] = None,
    max_price: Optional[Decimal] = None,
) -> list[Event]:
    query = db.query(Event)

    if name:
        query = query.filter(Event.name.ilike(f"%{name.strip()}%"))
    if venue:
        query = query.filter(Event.venue.ilike(f"%{venue.strip()}%"))
    if category:
        query = query.filter(Event.category.ilike(category.strip()))
    if start_date:
        query = query.filter(Event.event_datetime >= _ensure_utc(start_date))
    if end_date:
        query = query.filter(Event.event_datetime <= _ensure_utc(end_date))
    if min_price is not None:
        query = query.filter(Event.ticket_price >= min_price)
    if max_price is not None:
        query = query.filter(Event.ticket_price <= max_price)

    return query.order_by(Event.event_datetime.asc()).all()


def update_event(db: Session, event_id: int, payload: EventUpdateRequest) -> Event:
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")

    update_data = payload.model_dump(exclude_unset=True)
    if "event_code" in update_data:
        new_code = update_data["event_code"].strip().upper()
        conflict = (
            db.query(Event)
            .filter(Event.event_code == new_code, Event.id != event_id)
            .first()
        )
        if conflict:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Event code '{new_code}' already exists",
            )
        update_data["event_code"] = new_code

    if "category" in update_data:
        update_data["category"] = update_data["category"].strip().lower()
    if "event_datetime" in update_data:
        update_data["event_datetime"] = _ensure_utc(update_data["event_datetime"])

    for key, value in update_data.items():
        setattr(event, key, value)

    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int) -> None:
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    db.delete(event)
    db.commit()


def add_seats_to_event(db: Session, event_id: int, seats: int) -> Event:
    event = db.query(Event).filter(Event.id == event_id).with_for_update().first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")

    event.seats_available += seats
    db.commit()
    db.refresh(event)
    return event