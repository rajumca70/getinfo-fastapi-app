from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field

class BaseSchema(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True
    )

# ****************************** User ***************************************************
class UserCreate(BaseSchema):
    username: str = Field(..., min_length=3, max_length=100)
    email: str = Field(..., min_length=5, max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    contactno: str = Field(..., min_length=7, max_length=20)
    password: str = Field(..., min_length=6, max_length=128)
    isactive: bool = True

class UserResponse(BaseSchema):
    id: int
    username: str

# **************************************** Hospital ****************************************
class HospitalCreate(BaseSchema):
    hospitalname: str = Field(..., min_length=2, max_length=150)
    location: str = Field(..., min_length=2, max_length=100)
    district: str = Field(..., min_length=2, max_length=60)
    state: str = Field(..., min_length=2, max_length=60)
    hospitaltype: str = Field(..., min_length=2, max_length=60)
    treatment: Optional[str] = Field(None, max_length=2000)
    importantnote: Optional[str] = Field(None, max_length=2000)
    comments: Optional[str] = Field(None, max_length=2000)    
    contactno: Optional[str] = Field(None, max_length=40)

class HospitalResponse(BaseSchema):
    id: int
    enteredby: str
    created_at: datetime
    editedby: Optional[str] = None
    updated_at: Optional[datetime] = None

# ******************************************* Cosmetics ***************************************
class Cosmetics(BaseSchema):
    category: str = Field(..., min_length=2, max_length=60)
    product_name: str = Field(..., min_length=2, max_length=100)
    brand_name: str = Field(..., min_length=2, max_length=80)
    feedback_0: str = Field(..., min_length=1, max_length=50)
    comments:Optional[str] = Field(default=None, max_length=2000)
    
# ********************************************* Temple *****************************************
class TempleinfoCreate(BaseSchema):
    templename: str = Field(..., min_length=2, max_length=150)
    nameofgod: str = Field(..., min_length=2, max_length=100)
    location: str = Field(..., min_length=2, max_length=100)
    latitude: Optional[str] = Field(None, max_length=30)
    longitude: Optional[str] = Field(None, max_length=30)
    district: str = Field(..., min_length=2, max_length=60)
    state: str = Field(..., min_length=2, max_length=60)
    yearsold: Optional[str] = Field(None, max_length=30)
    timing: Optional[str] = Field(None, max_length=100)
    templespecial: Optional[str] = Field(None, max_length=2000)
    specialday: Optional[str] = Field(None, max_length=255)
    dresscode: Optional[str] = Field(None, max_length=255)
    railwaystation: Optional[str] = Field(None, max_length=150)
    templecontact: Optional[str] = Field(None, max_length=40)
    precaution: Optional[str] = Field(None, max_length=2000)
    comments: Optional[str] = Field(None, max_length=2000)
