from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    DateTime,
    ForeignKey,
    CheckConstraint,
)
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="USER")  # USER | ADMIN
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    bookings = relationship("Booking", back_populates="user")


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    event_code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(200), nullable=False)
    venue = Column(String(200), nullable=False)
    category = Column(String(50), nullable=False)  # concert, conference, sports, theatre
    event_datetime = Column(DateTime(timezone=True), nullable=False)
    ticket_price = Column(Numeric(10, 2), nullable=False)
    seats_available = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    __table_args__ = (
        CheckConstraint("ticket_price >= 0", name="check_ticket_price_non_negative"),
        CheckConstraint("seats_available >= 0", name="check_seats_non_negative"),
    )

    bookings = relationship("Booking", back_populates="event", cascade="all, delete-orphan")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    tickets = Column(Integer, nullable=False)
    total_price = Column(Numeric(10, 2), nullable=False)
    booked_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    status = Column(String(20), nullable=False, default="confirmed")  # confirmed | cancelled

    __table_args__ = (
        CheckConstraint("tickets >= 1", name="check_tickets_positive"),
    )

    user = relationship("User", back_populates="bookings")
    event = relationship("Event", back_populates="bookings")