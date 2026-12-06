from fastapi import APIRouter, Depends, Request,Response
from fastapi.responses import RedirectResponse,HTMLResponse,JSONResponse
from app.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.schema import UserLogin,UserRegister
from app.models import User, Decision
from app.auths.auth_utility import PasswordManger
from fastapi.templating import Jinja2Templates
import os
from pathlib import Path
from app.auths.jwt import createAccessToken


auths_router = APIRouter()

# find the root then go to templates...
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=BASE_DIR / "templates")

# create instance of class
password_manager = PasswordManger()

@auths_router.post('/register')
async def register(request: Request, user : UserRegister, db : AsyncSession = Depends(get_db)):
   # hash the pass then save to db...
   hashed_password = password_manager.hashPassword(user.password)

   # new user
   new_user = User(
      profile_name = user.profile_name,
      username = user.username,
      email = user.email,
      hashed_password = hashed_password
   )

   db.add(new_user)
   db.commit()

   # redirect to login..
   # return templates.TemplateResponse(request=request,name="login.html")
   return JSONResponse(
    status_code=201,
    content={"message": "Registration successful"}
   )

@auths_router.post('/login')
async def login(response:Response, user: UserLogin, db : AsyncSession = Depends(get_db)):
   # check username in db and verify password 
   is_user = db.query(User).filter(User.username == user.username).first()

   if not is_user:
      return JSONResponse(status_code=401,content={"message":"Invalid Username or Password"})
   # verify password against 
   if not password_manager.verifyPassword(user.password,is_user.password):
      return JSONResponse(status_code=401,content={"message":"Incorrect Password, try again."})
   
   # create access token
   token = createAccessToken({"sub":is_user.username,'id':is_user.id})

   # Save to httOnly cookies
   response.set_cookie(
      key="access_token",
      value=token,
      httponly=True,
      samesite="lax",
      max_age=30*60
      
   )

   # login success return json response as frontend handles the navigations
   return JSONResponse(
    status_code=201,
    content={"message": "Login successful"}
   )