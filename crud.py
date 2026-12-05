from sqlalchemy import or_
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from sqlalchemy.dialects import mysql
import models, schemas

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# --- Queries ---
def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

#   ---------------------   create new user ------------------------
def create_user(db: Session, user: schemas.UserCreate):
    hashed_pw = get_password_hash(user.password)
    db_user = models.User(username=user.username,email=user.email,contactno = user.contactno, hashed_password=hashed_pw)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

#  -----------------------  reset password -----------------------------
def reset_user_password(db: Session, email: str, contactno: str, new_password: str):
    # Find user where BOTH email and contactno match
    user = db.query(models.User).filter(
        models.User.email == email.strip(),
        models.User.contactno == contactno.strip()
    ).first()

    if not user:
        return None

    # Hash the new password using the same hashing method you use in create_user()
    user.hashed_password = pwd_context.hash(new_password)  # or get_password_hash(new_password)
    db.commit()
    db.refresh(user)
    return user

# -------------------------- temple --------------------------------

def create_temple(db:Session, temple:schemas.TempleinfoCreate,enteredby :str):
    db_temple = models.Temple(**temple.model_dump(), enteredby = enteredby)
    db.add(db_temple)
    db.commit()
    db.refresh(db_temple)
    return db_temple

#  -----------------------  showing the temple list  --------------------------
def get_temples(db: Session, limit: int, search: str = ""):
    query = db.query(models.Temple)

    if search and search.strip():
        search_term = f"%{search.strip()}%"

        query = query.filter(
            or_(
                models.Temple.templename.like(search_term),
                models.Temple.nameofgod.like(search_term),
                models.Temple.location.like(search_term),
                models.Temple.district.like(search_term),
                models.Temple.state.like(search_term),
            )
        )
    return query.order_by(models.Temple.id.asc()).limit(limit).all()

# -----------   temple visit  customer booking ------------------------------------
def create_temple_booking(db: Session, booking_data: dict):
    db_booking = models.TempleBooking(**booking_data)
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    return db_booking

#  ------------------ temple -> view Bookings  ---------------------------------------
def get_temple_bookings(db: Session, skip: int = 0, limit: int = 50):
    return db.query(models.TempleBooking).order_by(models.TempleBooking.id.desc()).offset(skip).limit(limit).all()


# ---------------- cosmetics  -------------------------------------------------------
def create_cosmetics(db:Session, cosmetics: schemas.Cosmetics, enteredby:str):
    db_cosmetics = models.Cosmetics(**cosmetics.model_dump(),enteredby = enteredby)
    db.add(db_cosmetics)
    db.commit()
    db.refresh(db_cosmetics)
    return  db_cosmetics

#  ----------------  cosmetics_list -------------------------------------------------
def get_cosmetics_list(db:Session):
    return db.query(models.Cosmetics).all()

#  -----------------------  hospital ------------------------------------------------

def create_hospital(db:Session, hospital: schemas.HospitalCreate,enteredby:str):
    db_hospital = models.Hospital(**hospital.model_dump(),enteredby = enteredby)
    db.add(db_hospital)
    db.commit()
    db.refresh(db_hospital)
    return db_hospital

#  ------------------------- get all hospital list --------------------------------------
def get_hospitals(db: Session):
    return db.query(models.Hospital).all()