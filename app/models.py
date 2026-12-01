from typing import Optional
from sqlmodel import SQLModel, Field


# -------------------------
# USER MODEL
# -------------------------

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: str = Field(unique=True, index=True)
    password_hash: str
    role: str = "user"
    is_active: bool = True


# -------------------------
# REVOKED TOKEN MODEL
# -------------------------

class RevokedToken(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    token: str = Field(unique=True, index=True)


# -------------------------
# PASSWORD RESET TOKEN MODEL
# -------------------------

class PasswordResetToken(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    token: str = Field(unique=True, index=True)
    is_used: bool = False


# -------------------------
# STATION MODEL
# -------------------------

class Station(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    station_code: str = Field(unique=True, index=True)
    station_name: str
    city: str
# TRAIN MODEL
class Train(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    train_number: str = Field(unique=True, index=True)
    train_name: str

    source_station_id: int = Field(foreign_key="station.id")
    destination_station_id: int = Field(foreign_key="station.id")

    departure_time: str
    arrival_time: str

    fare: float
    total_seats: int
    available_seats: int

    is_active: bool = True    
# BOOKING MODEL
class Booking(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    pnr: str = Field(unique=True, index=True)

    user_id: int = Field(foreign_key="user.id")
    train_id: int = Field(foreign_key="train.id")

    journey_date: str
    seats_booked: int = 1

    total_fare: float

    status: str = "Confirmed"    
# -------------------------
# JOURNEY AVAILABILITY MODEL
# -------------------------

class JourneyAvailability(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    train_id: int = Field(foreign_key="train.id", index=True)
    journey_date: str = Field(index=True)

    total_seats: int
    available_seats: int

    __table_args__ = (
        {"sqlite_autoincrement": True},
    )    