from sqlmodel import Session, select
from app.database import engine
from app.models import User

email = input("Enter the email of the user to make admin: ").strip()

with Session(engine) as session:
    user = session.exec(
        select(User).where(User.email == email)
    ).first()

    if user:
        user.role = "admin"
        session.add(user)
        session.commit()
        session.refresh(user)

        print(f"Success! {user.email} is now an admin.")
        print(f"Role: {user.role}")
    else:
        print("User not found.")