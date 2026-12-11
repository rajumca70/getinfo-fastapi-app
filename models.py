from sqlalchemy import Column, Integer, String,DateTime,Text, ForeignKey
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"
    __table_args__ = {"mysql_auto_id_cache": "1"} 
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    contactno = Column(String(20), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

# Hospital
class Hospital(Base):
    __tablename__ = "hospitals"
    __table_args__ = {"mysql_auto_id_cache": "1"} 

    id = Column(Integer, primary_key=True, index=True)
    hospitalname = Column(String(150), index=True, nullable=False)
    location = Column(String(100), nullable=False)
    district = Column(String(60), index=True, nullable=False)
    state = Column(String(60), nullable=False)
    hospitaltype = Column(String(60), nullable=False)
    
     # Changed to Text/String(2000) to match Pydantic schema
    treatment = Column(Text, nullable=True)
    importantnote = Column(Text, nullable=True)
    comments = Column(Text, nullable=True)
    contactno = Column(String(40), nullable=True)

    # Audit fields (handled automatically by the backend/DB)
    enteredby = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    editedby = Column(String(100), nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

# Cosmetics
class Cosmetics(Base):
    __tablename__ = "cosmetics"
    __table_args__ = {"mysql_auto_id_cache": "1"} 

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(60), index=True, nullable=False)
    product_name = Column(String(100), nullable=False)
    brand_name = Column(String(80), nullable=False)
    feedback_0 = Column(String(50), nullable=False)
    comments = Column(String(2000), nullable=True)

    # Audit fields (handled automatically by the backend/DB)
    enteredby = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    editedby = Column(String(100), nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)


# Temple
class Temple(Base):
    __tablename__ = "temples"
    __table_args__ = {"mysql_auto_id_cache": "1"} 

    id = Column(Integer, primary_key=True, index=True)
    templename = Column(String(150), index=True, nullable=True)
    nameofgod = Column(String(100), nullable=True)
    location = Column(String(100), nullable=True)
    latitude = Column(String(30), nullable=True)
    longitude = Column(String(30), nullable=True)
    district = Column(String(60), index=True, nullable=True)
    state = Column(String(60), nullable=True)
    yearsold = Column(String(100), nullable=True)
    timing = Column(String(100), nullable=True)
    templespecial = Column(String(2000), nullable=True)
    specialday = Column(String(255), nullable=True)
    dresscode = Column(String(255), nullable=True)
    railwaystation = Column(String(150), nullable=True)
    templecontact = Column(String(40), nullable=True)
    precaution = Column(String(700), nullable=True)
    comments = Column(String(700), nullable=True)

    # Audit fields (handled automatically by the backend/DB)
    enteredby = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    editedby = Column(String(100), nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)


# Temple Booking
class TempleBooking(Base):
    __tablename__ = "temple_bookings"

    id = Column(Integer, primary_key=True, index=True)
    temple_id = Column(Integer, ForeignKey("temples.id", ondelete="CASCADE"), index=True, nullable=False)
    templename = Column(String(150), nullable=False)
    visitor_name = Column(String(100), nullable=False)
    phone = Column(String(25), nullable=False)
    email = Column(String(255), nullable=True)
    visit_date = Column(String(20), nullable=False)
    persons = Column(Integer, default=1, nullable=False)
    pickup_city = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
