# RailConnect – Railway Booking Backend

A railway booking backend built using **FastAPI, SQLite, and SQLModel**. The application provides user authentication, train management, train search, ticket booking, booking history, and cancellation functionality.

## Tech Stack

- Python 3.11+
- FastAPI
- SQLite
- SQLModel
- Pydantic
- JWT Authentication
- bcrypt
- Uvicorn
- pytest

## Features

### Authentication
- User registration
- User login
- Password hashing using bcrypt
- JWT-based authentication
- User profile
- Logout
- Forgot password and reset password

### Admin Management
- Admin authentication and authorization
- Add stations
- Add trains
- Update train details
- Deactivate trains

### Train Management
- Train search based on source and destination stations
- Journey-date-based seat availability
- Train details including timings and fare
- Active train filtering

### Booking Management
- Book railway tickets
- Generate unique PNR numbers
- Calculate total fare
- Check seat availability
- View personal booking history
- Cancel bookings
- Restore seats after cancellation
- Prevent overbooking

### Validation and Security
- Input validation
- Duplicate user, station, and train prevention
- Protected API endpoints
- Admin-only operations
- Users can access only their own bookings
- Prevent repeated cancellation

## Project Structure

```text
RailConnect/
│
├── app/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   └── auth_utils.py
│
├── tests/
│   └── test_api.py
│
├── screenshots/
│
├── make_admin.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd RailConnect
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows:**

```powershell
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the application

```bash
python -m uvicorn app.main:app --reload
```

The backend will run at:

```text
http://127.0.0.1:8000
```

## API Documentation

FastAPI automatically provides interactive API documentation.

**Swagger UI:**

http://127.0.0.1:8000/docs

**ReDoc:**

http://127.0.0.1:8000/redoc

## Important API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Login |
| GET | `/auth/me` | Get user profile |
| POST | `/auth/logout` | Logout |
| POST | `/auth/forgot-password` | Request password reset |
| POST | `/auth/reset-password` | Reset password |
| POST | `/stations` | Add a station (Admin) |
| POST | `/trains` | Add a train (Admin) |
| GET | `/trains/search` | Search trains |
| POST | `/bookings` | Book a ticket |
| GET | `/bookings/my-bookings` | View booking history |
| POST | `/bookings/{booking_id}/cancel` | Cancel a booking |
| PUT | `/trains/{train_id}` | Update train (Admin) |
| PATCH | `/trains/{train_id}/deactivate` | Deactivate train (Admin) |

## Database

The application uses SQLite for persistent storage. Database tables are created automatically when the application starts.

## Testing

The project includes automated tests using **pytest** and FastAPI TestClient.

Run the tests using:

```bash
python -m pytest tests/ -v
```

The tests cover application availability, invalid journey dates, same source and destination, and invalid station IDs.

## Screenshots

### 1. User Registration
![Signup](screenshots/signup.png)

### 2. Successful Login
![Login](screenshots/login.png)

### 3. Failed Login
![Failed Login](screenshots/failed_login.png)

### 4. Forgot Password
![Forgot Password](screenshots/forgot_password.png)

### 5. Reset Password
![Reset Password](screenshots/reset_password.png)

### 6. Admin Adding a Train
![Admin Add Train](screenshots/admin_add_train.png)

### 7. Train Search and Seat Availability
![Train Search](screenshots/train_search.png)

### 8. Booking Confirmation and PNR
![Booking Confirmation](screenshots/booking_confirmation.png)

### 9. Booking History
![Booking History](screenshots/booking_history.png)

### 10. Booking Cancellation
![Booking Cancellation](screenshots/booking_cancellation.png)

### 11. Automated Tests
![Tests Passed](screenshots/tests_passed.png)

## Project Purpose

RailConnect was developed as a backend development assignment to implement railway booking functionality using REST APIs, database management, authentication, authorization, and validation.
