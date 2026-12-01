
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlmodel import Session, select
import bcrypt
import secrets

from app.database import get_session, create_db_and_tables
from app.models import (
    User,
    RevokedToken,
    PasswordResetToken,
    Station,
    Train,
    Booking,
    JourneyAvailability
)
from app.schemas import (
    UserRegister, UserResponse, UserLogin, TokenResponse,
    ForgotPasswordRequest, ForgotPasswordResponse,
    ResetPasswordRequest, ResetPasswordResponse,
    StationCreate, StationResponse,
    TrainCreate, TrainResponse,TrainSearchResponse,BookingCreate, BookingResponse,BookingHistoryResponse,
    TrainUpdate
)
from app.auth_utils import (
    create_access_token,
    get_current_user,
    security,
    admin_required
)
from sqlalchemy import update


app = FastAPI(
    title="RailConnect",
    description="Railway Booking Backend",
    version="1.0.0"
)


# Create database tables when application starts
@app.on_event("startup")
def on_startup():
    create_db_and_tables()

    # -------------------------
# JOURNEY DATE AVAILABILITY
# -------------------------

def get_journey_availability(
    session: Session,
    train: Train,
    journey_date: str
):
    # Find availability for this train and date
    availability = session.exec(
        select(JourneyAvailability).where(
            JourneyAvailability.train_id == train.id,
            JourneyAvailability.journey_date == journey_date
        )
    ).first()

    # If no record exists, initialize availability
    if not availability:
        existing_bookings = session.exec(
            select(Booking).where(
                Booking.train_id == train.id,
                Booking.journey_date == journey_date,
                Booking.status == "Confirmed"
            )
        ).all()

        booked_seats = sum(
            booking.seats_booked for booking in existing_bookings
        )

        availability = JourneyAvailability(
            train_id=train.id,
            journey_date=journey_date,
            total_seats=train.total_seats,
            available_seats=max(0, train.total_seats - booked_seats)
        )

        session.add(availability)
        session.commit()
        session.refresh(availability)

    return availability


# -------------------------
# USER REGISTRATION
# -------------------------

@app.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_data: UserRegister,
    session: Session = Depends(get_session)
):
    existing_user = session.exec(
        select(User).where(User.email == user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    password_bytes = user_data.password.encode("utf-8")

    hashed_password = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    ).decode("utf-8")

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=hashed_password
    )

    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    return new_user


# -------------------------
# USER LOGIN
# -------------------------

@app.post("/auth/login", response_model=TokenResponse)
def login_user(
    login_data: UserLogin,
    session: Session = Depends(get_session)
):
    user = session.exec(
        select(User).where(User.email == login_data.email)
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    password_bytes = login_data.password.encode("utf-8")
    hashed_password = user.password_hash.encode("utf-8")

    if not bcrypt.checkpw(password_bytes, hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is inactive"
        )

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# -------------------------
# GET CURRENT USER PROFILE
# -------------------------

@app.get("/auth/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


# -------------------------
# USER LOGOUT
# -------------------------

@app.post("/auth/logout")
def logout_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    token = credentials.credentials

    revoked_token = RevokedToken(token=token)

    session.add(revoked_token)
    session.commit()

    return {
        "message": "Successfully logged out"
    }


# -------------------------
# FORGOT PASSWORD
# -------------------------

@app.post(
    "/auth/forgot-password",
    response_model=ForgotPasswordResponse
)
def forgot_password(
    request: ForgotPasswordRequest,
    session: Session = Depends(get_session)
):
    user = session.exec(
        select(User).where(User.email == request.email)
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    reset_token = secrets.token_urlsafe(32)

    reset_record = PasswordResetToken(
        user_id=user.id,
        token=reset_token
    )

    session.add(reset_record)
    session.commit()

    return {
        "message": "Password reset token generated successfully",
        "reset_token": reset_token
    }


# -------------------------
# RESET PASSWORD
# -------------------------

@app.post(
    "/auth/reset-password",
    response_model=ResetPasswordResponse
)
def reset_password(
    request: ResetPasswordRequest,
    session: Session = Depends(get_session)
):
    user = session.exec(
        select(User).where(User.email == request.email)
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    reset_record = session.exec(
        select(PasswordResetToken).where(
            PasswordResetToken.token == request.reset_token,
            PasswordResetToken.user_id == user.id
        )
    ).first()

    if not reset_record:
        raise HTTPException(
            status_code=400,
            detail="Invalid reset token"
        )

    if reset_record.is_used:
        raise HTTPException(
            status_code=400,
            detail="Reset token has already been used"
        )

    new_password_bytes = request.new_password.encode("utf-8")

    hashed_password = bcrypt.hashpw(
        new_password_bytes,
        bcrypt.gensalt()
    ).decode("utf-8")

    user.password_hash = hashed_password
    reset_record.is_used = True

    session.add(user)
    session.add(reset_record)
    session.commit()

    return {
        "message": "Password reset successfully"
    }


# -------------------------
# ADMIN: ADD STATION
# -------------------------

@app.post(
    "/stations",
    response_model=StationResponse,
    status_code=status.HTTP_201_CREATED
)
def add_station(
    station_data: StationCreate,
    current_admin: User = Depends(admin_required),
    session: Session = Depends(get_session)
):
    # Check whether station code already exists
    existing_station = session.exec(
        select(Station).where(
            Station.station_code == station_data.station_code
        )
    ).first()

    if existing_station:
        raise HTTPException(
            status_code=400,
            detail="Station code already exists"
        )

    # Create station
    new_station = Station(
        station_code=station_data.station_code.upper(),
        station_name=station_data.station_name,
        city=station_data.city
    )

    session.add(new_station)
    session.commit()
    session.refresh(new_station)

    return new_station
# ADMIN: ADD TRAIN
@app.post("/trains", response_model=TrainResponse, status_code=status.HTTP_201_CREATED)
def add_train(
    train_data: TrainCreate,
    current_admin: User = Depends(admin_required),
    session: Session = Depends(get_session)
):
    # Check if train number already exists
    existing_train = session.exec(
        select(Train).where(Train.train_number == train_data.train_number)
    ).first()

    if existing_train:
        raise HTTPException(
            status_code=400,
            detail="Train number already exists"
        )

    # Check if source station exists
    source_station = session.get(Station, train_data.source_station_id)
    if not source_station:
        raise HTTPException(
            status_code=404,
            detail="Source station not found"
        )

    # Check if destination station exists
    destination_station = session.get(Station, train_data.destination_station_id)
    if not destination_station:
        raise HTTPException(
            status_code=404,
            detail="Destination station not found"
        )

    # Prevent same source and destination
    if train_data.source_station_id == train_data.destination_station_id:
        raise HTTPException(
            status_code=400,
            detail="Source and destination cannot be the same"
        )

    # Create train
    new_train = Train(
        train_number=train_data.train_number,
        train_name=train_data.train_name,
        source_station_id=train_data.source_station_id,
        destination_station_id=train_data.destination_station_id,
        departure_time=train_data.departure_time,
        arrival_time=train_data.arrival_time,
        fare=train_data.fare,
        total_seats=train_data.total_seats,
        available_seats=train_data.total_seats
    )

    session.add(new_train)
    session.commit()
    session.refresh(new_train)

    return new_train
# -------------------------
# SEARCH TRAINS
# -------------------------

@app.get("/trains/search", response_model=list[TrainSearchResponse])
def search_trains(
    source_station_id: int,
    destination_station_id: int,
    journey_date: str,
    session: Session = Depends(get_session)
):
    # Validate journey date
    try:
        from datetime import date
        date.fromisoformat(journey_date)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid journey date. Use YYYY-MM-DD format."
        )

    # Validate source station
    source_station = session.get(Station, source_station_id)

    if not source_station:
        raise HTTPException(
            status_code=404,
            detail="Source station not found"
        )

    # Validate destination station
    destination_station = session.get(Station, destination_station_id)

    if not destination_station:
        raise HTTPException(
            status_code=404,
            detail="Destination station not found"
        )

    # Prevent searching same station
    if source_station_id == destination_station_id:
        raise HTTPException(
            status_code=400,
            detail="Source and destination cannot be the same"
        )

    # Search active trains on the selected route
    trains = session.exec(
        select(Train).where(
            Train.source_station_id == source_station_id,
            Train.destination_station_id == destination_station_id,
            Train.is_active == True
        )
    ).all()

    results = []

    for train in trains:
        availability = get_journey_availability(
            session,
            train,
            journey_date
        )

        # Only show trains with available seats for this date
        if availability.available_seats > 0:
            results.append({
                "id": train.id,
                "train_number": train.train_number,
                "train_name": train.train_name,
                "source_station_id": train.source_station_id,
                "destination_station_id": train.destination_station_id,
                "departure_time": train.departure_time,
                "arrival_time": train.arrival_time,
                "fare": train.fare,
                "total_seats": availability.total_seats,
                "available_seats": availability.available_seats
            })

    return results
# BOOK TICKET
import uuid

# -------------------------
# BOOK TICKET
# -------------------------

import uuid

@app.post(
    "/bookings",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED
)
def book_ticket(
    booking_data: BookingCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # Check if train exists
    train = session.get(Train, booking_data.train_id)

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Train not found"
        )

    # Check if train is active
    if not train.is_active:
        raise HTTPException(
            status_code=400,
            detail="Train is not available"
        )

    # Validate number of seats
    if booking_data.seats_booked <= 0:
        raise HTTPException(
            status_code=400,
            detail="Number of seats must be greater than zero"
        )

    # Get availability for the selected journey date
    availability = get_journey_availability(
        session,
        train,
        booking_data.journey_date
    )

    # Generate unique PNR
    pnr = uuid.uuid4().hex[:10].upper()

    # Calculate total fare
    total_fare = train.fare * booking_data.seats_booked

    # Atomically reduce seats only if enough seats are available
    result = session.exec(
        update(JourneyAvailability)
        .where(
            JourneyAvailability.id == availability.id,
            JourneyAvailability.available_seats >= booking_data.seats_booked
        )
        .values(
            available_seats=(
                JourneyAvailability.available_seats
                - booking_data.seats_booked
            )
        )
    )

    # Check if seats were successfully reserved
    if result.rowcount == 0:
        session.rollback()

        raise HTTPException(
            status_code=400,
            detail="Not enough seats available"
        )

    # Create booking
    new_booking = Booking(
        pnr=pnr,
        user_id=current_user.id,
        train_id=train.id,
        journey_date=booking_data.journey_date,
        seats_booked=booking_data.seats_booked,
        total_fare=total_fare,
        status="Confirmed"
    )

    session.add(new_booking)

    try:
        session.commit()
        session.refresh(new_booking)

    except Exception:
        session.rollback()

        raise HTTPException(
            status_code=500,
            detail="Booking failed. Please try again."
        )

    return new_booking
# BOOKING HISTORY
@app.get("/bookings/my-bookings", response_model=list[BookingHistoryResponse])
def get_my_bookings(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    bookings = session.exec(
        select(Booking).where(
            Booking.user_id == current_user.id
        )
    ).all()

    return bookings
# CANCEL BOOKING
# -------------------------
# CANCEL BOOKING
# -------------------------

@app.post("/bookings/{booking_id}/cancel")
def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # Find booking
    booking = session.get(Booking, booking_id)

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    # Verify booking ownership
    if booking.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot cancel this booking"
        )

    # Prevent repeated cancellation
    if booking.status == "Cancelled":
        raise HTTPException(
            status_code=400,
            detail="Booking is already cancelled"
        )

    # Find train
    train = session.get(Train, booking.train_id)

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Train not found"
        )

    # Get availability for the exact journey date
    availability = get_journey_availability(
        session,
        train,
        booking.journey_date
    )

    try:
        # Mark booking as cancelled
        booking.status = "Cancelled"
        session.add(booking)

        # Restore seats for this journey date only
        availability.available_seats += booking.seats_booked

        # Prevent availability from exceeding total seats
        availability.available_seats = min(
            availability.available_seats,
            availability.total_seats
        )

        session.add(availability)

        session.commit()
        session.refresh(booking)

    except Exception:
        session.rollback()

        raise HTTPException(
            status_code=500,
            detail="Cancellation failed. Please try again."
        )

    return {
        "message": "Booking cancelled successfully",
        "pnr": booking.pnr,
        "status": booking.status,
        "seats_restored": booking.seats_booked
    }
# ADMIN: UPDATE TRAIN
@app.put("/trains/{train_id}", response_model=TrainResponse)
def update_train(
    train_id: int,
    train_data: TrainUpdate,
    current_admin: User = Depends(admin_required),
    session: Session = Depends(get_session)
):
    train = session.get(Train, train_id)

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Train not found"
        )

    update_data = train_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No update data provided"
        )

    # Validate source station if provided
    if "source_station_id" in update_data:
        if not session.get(Station, update_data["source_station_id"]):
            raise HTTPException(
                status_code=404,
                detail="Source station not found"
            )

    # Validate destination station if provided
    if "destination_station_id" in update_data:
        if not session.get(Station, update_data["destination_station_id"]):
            raise HTTPException(
                status_code=404,
                detail="Destination station not found"
            )

    # Prevent same source and destination
    new_source = update_data.get(
        "source_station_id", train.source_station_id
    )
    new_destination = update_data.get(
        "destination_station_id", train.destination_station_id
    )

    if new_source == new_destination:
        raise HTTPException(
            status_code=400,
            detail="Source and destination cannot be the same"
        )

    # Update seat count safely
    if "total_seats" in update_data:
        new_total_seats = update_data["total_seats"]

        booked_seats = train.total_seats - train.available_seats

        if new_total_seats < booked_seats:
            raise HTTPException(
                status_code=400,
                detail="Total seats cannot be less than already booked seats"
            )

        train.available_seats = new_total_seats - booked_seats
        train.total_seats = new_total_seats

        update_data.pop("total_seats")

    # Apply remaining updates
    for key, value in update_data.items():
        setattr(train, key, value)

    session.add(train)
    session.commit()
    session.refresh(train)

    return train
# ADMIN: DEACTIVATE TRAIN
@app.patch("/trains/{train_id}/deactivate")
def deactivate_train(
    train_id: int,
    current_admin: User = Depends(admin_required),
    session: Session = Depends(get_session)
):
    train = session.get(Train, train_id)

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Train not found"
        )

    if not train.is_active:
        raise HTTPException(
            status_code=400,
            detail="Train is already deactivated"
        )

    train.is_active = False

    session.add(train)
    session.commit()
    session.refresh(train)

    return {
        "message": "Train deactivated successfully",
        "train_number": train.train_number,
        "is_active": train.is_active
    }
