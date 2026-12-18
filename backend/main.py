
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
import asyncio
from contextlib import asynccontextmanager
from worker import background_worker
from database import get_db
from models import User
from auth import (
    verify_password,
    create_access_token,
    get_current_user,
    require_admin,
    require_rider
)
@asynccontextmanager
async def lifespan(app: FastAPI):

    stop_event = asyncio.Event()

    task = asyncio.create_task(
        background_worker(stop_event)
    )

    try:
        yield

    finally:
        stop_event.set()
        await task
        
app = FastAPI(
    title="Delivery Management Console",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://delivery-management-console-inky.vercel.app"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@app.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):

    user = db.query(User).filter(
        User.email == data.email.lower()
    ).first()

    if not user or not verify_password(
        data.password, user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token(user)

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role,
        "name": user.name
    }


@app.get("/me")
def profile(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role
    }


@app.get("/admin/test")
def admin_test(user: User = Depends(require_admin)):
    return {
        "message": "Admin access successful"
    }


@app.get("/rider/test")
def rider_test(user: User = Depends(require_rider)):
    return {
        "message": "Rider access successful"
    }


from orders import router as orders_router

app.include_router(orders_router)