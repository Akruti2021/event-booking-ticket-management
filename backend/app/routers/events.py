from datetime import datetime
from decimal import Decimal
from typing import Optional
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.dependencies import get_db, get_current_user, require_admin
from app.models import User
from app.schemas import (
    EventCreateRequest,
    EventUpdateRequest,
    EventResponse,
    AddSeatsRequest,
    BookTicketsRequest,
    BookingResponse,
)
from app.services import event_service, booking_service

router = APIRouter(prefix="/api/events", tags=["Events"])


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    return event_service.create_event(db, payload)


@router.get("", response_model=list[EventResponse])
def list_events(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return event_service.get_upcoming_events(db)


@router.get("/search", response_model=list[EventResponse])
def search_events(
    name: Optional[str] = None,
    venue: Optional[str] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_price: Optional[Decimal] = None,
    max_price: Optional[Decimal] = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return event_service.search_events(
        db=db,
        name=name,
        venue=venue,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_price=min_price,
        max_price=max_price,
    )


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    payload: EventUpdateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    return event_service.update_event(db, event_id, payload)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    event_service.delete_event(db, event_id)


@router.post("/{event_id}/add-seats", response_model=EventResponse)
def add_seats(
    event_id: int,
    payload: AddSeatsRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    return event_service.add_seats_to_event(db, event_id, payload.seats)


@router.post("/{event_id}/book", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def book_tickets(
    event_id: int,
    payload: BookTicketsRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return booking_service.book_event_tickets(db, current_user, event_id, payload.tickets)