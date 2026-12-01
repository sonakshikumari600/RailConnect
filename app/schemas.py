from datetime import date, time
from pydantic import BaseModel, EmailStr, Field, field_validator


# -------------------------
# USER SCHEMAS
# -------------------------

class UserRegister(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    is_active: bool


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


# -------------------------
# FORGOT PASSWORD SCHEMAS
# -------------------------

class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    message: str
    reset_token: str | None = None


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    reset_token: str
    new_password: str = Field(min_length=8)


class ResetPasswordResponse(BaseModel):
    message: str


# -------------------------
# STATION SCHEMAS
# -------------------------

class StationCreate(BaseModel):
    station_code: str = Field(min_length=2, max_length=10)
    station_name: str = Field(min_length=1)
    city: str = Field(min_length=1)


class StationResponse(BaseModel):
    id: int
    station_code: str
    station_name: str
    city: str


# -------------------------
# TRAIN SCHEMAS
# -------------------------

class TrainCreate(BaseModel):
    train_number: str = Field(min_length=1)
    train_name: str = Field(min_length=1)
    source_station_id: int = Field(gt=0)
    destination_station_id: int = Field(gt=0)
    departure_time: str
    arrival_time: str
    fare: float = Field(gt=0)
    total_seats: int = Field(gt=0)

    @field_validator("departure_time", "arrival_time")
    @classmethod
    def validate_time(cls, value):
        try:
            time.fromisoformat(value)
        except ValueError:
            raise ValueError("Time must be in valid HH:MM format")
        return value


class TrainResponse(BaseModel):
    id: int
    train_number: str
    train_name: str
    source_station_id: int
    destination_station_id: int
    departure_time: str
    arrival_time: str
    fare: float
    total_seats: int
    available_seats: int
    is_active: bool


# -------------------------
# TRAIN SEARCH SCHEMA
# -------------------------

class TrainSearchResponse(BaseModel):
    id: int
    train_number: str
    train_name: str
    source_station_id: int
    destination_station_id: int
    departure_time: str
    arrival_time: str
    fare: float
    total_seats: int
    available_seats: int


# -------------------------
# BOOKING SCHEMAS
# -------------------------

class BookingCreate(BaseModel):
    train_id: int = Field(gt=0)
    journey_date: str
    seats_booked: int = Field(default=1, gt=0)

    @field_validator("journey_date")
    @classmethod
    def validate_journey_date(cls, value):
        try:
            date.fromisoformat(value)
        except ValueError:
            raise ValueError("Journey date must be in YYYY-MM-DD format")
        return value


class BookingResponse(BaseModel):
    id: int
    pnr: str
    user_id: int
    train_id: int
    journey_date: str
    seats_booked: int
    total_fare: float
    status: str


# -------------------------
# BOOKING HISTORY SCHEMA
# -------------------------

class BookingHistoryResponse(BaseModel):
    id: int
    pnr: str
    train_id: int
    journey_date: str
    seats_booked: int
    total_fare: float
    status: str


# -------------------------
# TRAIN UPDATE SCHEMA
# -------------------------

class TrainUpdate(BaseModel):
    train_name: str | None = Field(default=None, min_length=1)
    departure_time: str | None = None
    arrival_time: str | None = None
    fare: float | None = Field(default=None, gt=0)
    total_seats: int | None = Field(default=None, gt=0)
    source_station_id: int | None = Field(default=None, gt=0)
    destination_station_id: int | None = Field(default=None, gt=0)

    @field_validator("departure_time", "arrival_time")
    @classmethod
    def validate_time(cls, value):
        if value is None:
            return value

        try:
            time.fromisoformat(value)
        except ValueError:
            raise ValueError("Time must be in valid HH:MM format")

        return value