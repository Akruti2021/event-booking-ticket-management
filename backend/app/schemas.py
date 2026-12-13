from datetime import datetime
from decimal import Decimal
from typing import Literal, Optional
from pydantic import BaseModel, EmailStr, Field, StrictInt


# --- Auth Schemas ---
class UserRegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    role: Literal["USER", "ADMIN"] = "USER"


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# --- Event Schemas ---
class EventCreateRequest(BaseModel):
    event_code: str = Field(..., min_length=2, max_length=50)
    name: str = Field(..., min_length=2, max_length=200)
    venue: str = Field(..., min_length=2, max_length=200)
    category: str = Field(..., min_length=2, max_length=50)
    event_datetime: datetime
    ticket_price: Decimal = Field(..., ge=0)
    seats_available: StrictInt = Field(..., ge=0)


class EventUpdateRequest(BaseModel):
    event_code: Optional[str] = Field(None, min_length=2, max_length=50)
    name: Optional[str] = Field(None, min_length=2, max_length=200)
    venue: Optional[str] = Field(None, min_length=2, max_length=200)
    category: Optional[str] = Field(None, min_length=2, max_length=50)
    event_datetime: Optional[datetime] = None
    ticket_price: Optional[Decimal] = Field(None, ge=0)
    seats_available: Optional[StrictInt] = Field(None, ge=0)


class AddSeatsRequest(BaseModel):
    seats: StrictInt = Field(..., ge=1, description="Whole number >= 1")


class EventResponse(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: Decimal
    seats_available: int

    model_config = {"from_attributes": True}


# --- Booking Schemas ---
class BookTicketsRequest(BaseModel):
    tickets: StrictInt = Field(..., ge=1, description="Whole number >= 1")


class BookingResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: str
    event: Optional[EventResponse] = None

    model_config = {"from_attributes": True}