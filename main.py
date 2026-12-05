import os
from pathlib import Path
from dotenv import load_dotenv
import logging
from logging.handlers import RotatingFileHandler
from contextlib import asynccontextmanager

# 1.Load variables from .env file immediately
load_dotenv()

from fastapi import FastAPI, Depends, Form, Request, status,HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import Session
from  sqlalchemy import text
from typing import Optional
import models, schemas, crud
from database import engine, get_db


# 2. Configure Production Logging (writes to terminal + rotating 'app.log' file)
# ---------------------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[
        RotatingFileHandler("app.log", maxBytes=5_000_000, backupCount=3), # 5MB per file, keeps last 3
        logging.StreamHandler() # Also prints to your console/terminal
    ]
)
logger = logging.getLogger("fastapi_app")

# 3. Lifespan Event (Replaces top-level models.Base.metadata.create_all)
# ----------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs safely when the server starts up
    try:
        models.Base.metadata.create_all(bind=engine)
        logger.info("Database tables verified/created successfully.")
    except Exception as e:
        logger.error(f"Database initialization error: {e}")
        raise e
    yield
    # Runs on server shutdown (closes idle DB connections cleanly)
    engine.dispose()
    logger.info("Database connections closed cleanly.")

# 4. Initialize FastAPI (Hide docs in production)
# --------------------------------------------------
IS_PROD = os.getenv("ENV", "development").strip().lower() == "production"
app = FastAPI(
     lifespan=lifespan,
    docs_url=None if IS_PROD else "/docs",
    redoc_url=None if IS_PROD else "/redoc",
    openapi_url=None if IS_PROD else "/openapi.json"
)
#  for image
app.mount("/static", StaticFiles(directory="static"), name="static")

# 5. Add CORS Middleware
# -----------------------
raw_origins = os.getenv("ALLOWED_ORIGINS", "")
if IS_PROD and not raw_origins.strip():
    logger.warning("SECURITY WARNING: ALLOWED_ORIGINS is not set in production!")

allowed_origins = [
    origin.strip().rstrip("/")
    for origin in (raw_origins or "http://localhost:8000").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"], # Restrict to only methods your app uses
    allow_headers=["*"],
)

# 6. block endpoint direct access
# -------------------------------
secret_key = os.getenv("SECRET_KEY")

if IS_PROD and (not secret_key or secret_key == "fallback-dev-secret-key"):
    raise RuntimeError("CRITICAL: You must set a strong SECRET_KEY in production!")

app.add_middleware(
    SessionMiddleware,
    secret_key=secret_key or "fallback-dev-secret-key",
    max_age=3600,          # Auto-logout after 1 hour (3600 seconds) of inactivity
    https_only=IS_PROD,    # True on live HTTPS server, False on localhost
    same_site="lax"        # Protects login cookies from cross-site attacks
)

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
logger.info(f"Application started in {'PRODUCTION' if IS_PROD else 'DEVELOPMENT'} mode.")

# 6(a) . To avoid direct endpoint access 
# --------------------------------------
def require_login(request: Request):
    user = request.session.get("user")
    if not user:
        logger.warning(f"Blocked unauthorized direct access to {request.url.path}")
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER,
            headers={"Location": "/home"}
        )
    return user
                                      
# --- Health Check Route (For Hosting Server Monitoring) ---
# @app.get("/health")
# def health_check():
#     return {"status": "ok"}

# Health check route to verify TiDB connection
@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1")).scalar()
    return {"status": "connected", "tidb_response": result}

# --- HTML Page Routes ---
# *************************** '/' redirects to the '/home' endpoint ****************************
@app.get("/", response_class=HTMLResponse)
def home():
    return RedirectResponse(url="/home")

@app.get("/home", response_class=HTMLResponse)
def home_page(request:Request):
    return templates.TemplateResponse(request,"home.html")

@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(request,"register.html")

@app.get("/forgot-password", response_class=HTMLResponse)
def forgot_password(request:Request):
    return templates.TemplateResponse(request,"forgot_password.html")

@app.get("/hospital", response_class= HTMLResponse)
def showhospital_page(request:Request,current_user: str = Depends(require_login)):
    return templates.TemplateResponse(request, "hospital.html")

@app.get("/cosmetics",response_class=HTMLResponse)
def showcosmetics_page(request: Request,current_user: str = Depends(require_login)):
    return templates.TemplateResponse(request,"cosmetics.html")

@app.get("/temple",response_class=HTMLResponse)
def showTemple_page(request:Request,current_user: str = Depends(require_login)):
    return templates.TemplateResponse(request,"temple.html")

# --- Form / API Action Routes ---
# *************************************************  User Registration **********************************************************
@app.post("/register", response_class=HTMLResponse)
def create_user( request: Request,
     username: str = Form(...),
     email:str = Form(...),
     contactno:str = Form(...),
     password: str = Form(...),
     db: Session = Depends(get_db)):   
    existing_user = crud.get_user_by_username(db, username)
    if existing_user:
        return templates.TemplateResponse(
            request=request,
            name = "register.html",
            context={"error": "Username already registered"},
            status_code=400
        )
    existing_email = crud.get_user_by_email(db, email)
    if existing_email:
        return templates.TemplateResponse(
            request=request,
            # name="register.html",  # Replace with your registration template name
            name = "register.html",
            context={"error": "Email already registered"},
            status_code=400
        )
    user = schemas.UserCreate(username=username,email=email,contactno=contactno,password=password)

    crud.create_user(db=db, user=user)
    return templates.TemplateResponse(
         request = request,
        #  name="login.html",
        name = "register.html",
         context={ "message": "Registration successful! Please log in."}
    )

#  ************************************  login ***********************************************
@app.post("/login", response_class=HTMLResponse)
def login_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = crud.get_user_by_username(db, username=username)

    if not user or not crud.verify_password(password, user.hashed_password):
        logger.warning(f"Failed login attempt for username: {username}")
        return templates.TemplateResponse(
            request,
            # name="login.html",
            name = "home.html",
            context={"error": "Invalid username or password."}
        )    
      
    # Save user in encrypted session cookie - 'To make only logged in user only access the endpoint'
    request.session["user"] = user.username
    logger.info(f"User logged in: {user.username}")
   
    return templates.TemplateResponse(        
        request, 
        name="landing.html",
        context={ "message": f"Welcome back, {user.username}!"}       
    )

# *********************************** logout ******************************************************
@app.get("/logout")
def logout_user(request: Request):
    user = request.session.get("user")
    request.session.clear()
    logger.info(f"User logged out: {user}")
    return RedirectResponse(url="/home", status_code=status.HTTP_303_SEE_OTHER)

# ********************************  password reset or forgot password ******************************* 
@app.post("/forgot-password", response_class=HTMLResponse)
def reset_password(
    request: Request,
    email: str = Form(...),
    contactno: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    updated_user = crud.reset_user_password(
        db=db,
        email=email,
        contactno=contactno,
        new_password=password
    )

    if not updated_user:
        return templates.TemplateResponse(
            request=request,
            name="forgot_password.html",
            context={"error": "No account found matching that email and contact number."},
            status_code=400
        )

    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={"message": "Password reset successful! Please sign in with your new password."}
    )
    
# ***************************************** hospital ************************************************************************
@app.post("/hospitalinfo", response_class=HTMLResponse)
def save_hospital_info(request: Request,
                       hospitalname : str = Form(...),
                       location : str = Form(...),
                       district: str = Form(...),
                       state: str = Form(...),
                       hospitaltype: str = Form(None),
                       treatment:Optional[str] = Form(None),
                       importantnote:Optional[str] = Form(None),
                       comments:Optional[str] = Form(None),
                       contactno:Optional[str] = Form(None),
                       db:Session = Depends(get_db)
                       ):
    hospital_data = schemas.HospitalCreate(
        hospitalname = hospitalname,
        location = location,
        district = district,
        state = state,
        hospitaltype = hospitaltype,
        treatment=treatment,
        importantnote = importantnote,
        comments = comments,
        contactno=contactno
    )
    # crud.create_hospital(db=db, hospital=hospital_data)
    crud.create_hospital(db=db, hospital=hospital_data, enteredby= request.session.get("user"))
    return templates.TemplateResponse(request,name="hospital.html",context={"success":True})

#  ********************************** Hospital  ->  To show All Hospital List ***********************************************
@app.get("/hospitals", response_class=HTMLResponse)
def list_hospitals(request:Request, db:Session = Depends(get_db)):
    hospitals = crud.get_hospitals(db)
    return templates.TemplateResponse(request,name="hospital_list.html",context={"hospitals":hospitals})

# ********************************** Cosmetics  -> To store cosmetics details ******************************************************************************
@app.post("/cosmetics", response_class=HTMLResponse)
def save_cosmetics(request:Request, 
                    category :str = Form(...),
                    product_name:str  = Form(...),
                    brand_name:str  = Form(...),
                    feedback_0:str  = Form(...),
                    comments:Optional[str] = Form(None),
                    db:Session = Depends(get_db)):

    cosmetics_data = schemas.Cosmetics( category = category,
        product_name = product_name,
        brand_name  = brand_name,
        feedback_0  = feedback_0,
        comments  =  comments if comments else None )

    crud.create_cosmetics(db=db,cosmetics=cosmetics_data,enteredby= request.session.get("user"))
    return templates.TemplateResponse(request,
                                       name="cosmetics.html",
                                      context={"success":True})

# ********************************** Cosmetics  - To display cosmetics list ********************
@app.get("/cosmeticslist", response_class=HTMLResponse)
def cosmetics_list_page(request:Request,  db:Session = Depends(get_db)):
   cosmetics =  crud.get_cosmetics_list(db=db)
   return templates.TemplateResponse(request, name="cosmetics_list.html",context={"cosmetics":cosmetics})

# ************************************ Temple  -> To Store Temple Information *************************************************
@app.post("/storetemple", response_class=HTMLResponse)
def save_temple_info(
    request: Request,
    templename: str = Form(...),
    nameofgod: str = Form(...),
    latitude: Optional[str] = Form(None),
    longitude: Optional[str] = Form(None),
    location: str = Form(...),
    district: str = Form(...),
    state: str = Form(...),
    yearsold: Optional[str] = Form(None),
    timing: Optional[str] = Form(None),
    templespecial: Optional[str] = Form(None),
    specialday: Optional[str] = Form(None),
    dresscode: Optional[str] = Form(None),
    railwaystation: Optional[str] = Form(None),
    templecontact: Optional[str] = Form(None),
    precaution: Optional[str] = Form(None),
    comments: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    temple_data = schemas.TempleinfoCreate(
        templename=templename,
        nameofgod=nameofgod,
        latitude=latitude,
        longitude=longitude,
        location=location,
        district=district,
        state=state,
        yearsold=yearsold,
        timing=timing,
        templespecial=templespecial,
        specialday=specialday,
        dresscode=dresscode,
        railwaystation=railwaystation,
        templecontact=templecontact,
        precaution=precaution,
        comments=comments
    )
    crud.create_temple(db=db, temple=temple_data, enteredby=request.session.get("user"))
    return templates.TemplateResponse(request, name="temple.html", context={"success": True})

# ************************************ Temple  ->  To Show All Temples To The User ***************************************
@app.get("/temples", response_class=HTMLResponse)
async def get_all_temples(request: Request, search: str = "", db: Session = Depends(get_db)):
    limit = 50
    page = 1
    temples = crud.get_temples(db=db, limit=limit,search=search)
    return templates.TemplateResponse(request,name="temple_list.html",context={"temples":temples,"page": page,
            "search": search})

# ************************************** Temple -> customer Temple Visit Booking ****************************************
@app.post("/book-temple")
def save_temple_booking(
    temple_id: int = Form(...),
    templename: str = Form(...),
    visitor_name: str = Form(...),
    phone: str = Form(...),
    email: Optional[str] = Form(None),
    visit_date: str = Form(...),
    persons: int = Form(1),
    pickup_city: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    booking_data = {
        "temple_id": temple_id,
        "templename": templename,
        "visitor_name": visitor_name,
        "phone": phone,
        "email": email,
        "visit_date": visit_date,
        "persons": persons,
        "pickup_city": pickup_city,
    }
    crud.create_temple_booking(db=db, booking_data=booking_data)
    return JSONResponse(content={"status": "success", "message": "Booking saved"})

#  **********************************  Temple  getBookings **************************************************
def mask_phone(phone: str) -> str:
    if not phone or len(phone) < 4:
        return "******"
    return "******" + phone[-4:]  # e.g., ******3210

def mask_email(email: str) -> str:
    if not email or "@" not in email:
        return "-"
    name, domain = email.split("@", 1)
    return f"{name[0]}***@{domain}" if len(name) > 1 else f"*@{domain}"  # e.g., r***@gmail.com

@app.get("/bookings", response_class=HTMLResponse)
def view_bookings(request: Request, page: int = 1, db: Session = Depends(get_db)):
    limit = 15
    if page < 1:
        page = 1
    skip = (page - 1) * limit

    bookings = crud.get_temple_bookings(db=db, skip=skip, limit=limit)

    # Adjust this condition to match how you store admin status in your session
    # is_admin = (request.session.get("role") == "raj") or (request.session.get("user") == "raj")
    is_admin =  (request.session.get("user") != "raj")

    if not is_admin:
        for b in bookings:
            b.phone = mask_phone(b.phone)
            b.email = mask_email(b.email)

    return templates.TemplateResponse(
        request,
        name="booking_list.html",
        context={
            "bookings": bookings,
            "page": page,
            "is_admin": is_admin
        }
    )
