from fastapi import APIRouter, Depends, Request,Response
from fastapi.responses import RedirectResponse,HTMLResponse,JSONResponse
from app.database import get_db
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.schema import UserLogin,UserRegister
from app.models import User, Decision,RefreshToken
from app.auths.auth_utility import PasswordManger
from fastapi.templating import Jinja2Templates
from app.database import get_db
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
   await db.commit()

   # redirect to login..
   # return templates.TemplateResponse(request=request,name="login.html")
   return JSONResponse(
    status_code=201,
    content={"message": "Registration successful"}
   )

@auths_router.post('/login')
async def login(response:Response, user: UserLogin, db : AsyncSession = Depends(get_db)):
   # check username in db and verify password 
   result = await db.execute(select(User).where(User.username == user.username))
   is_user = result.scalar_one_or_none()
   
   if not is_user:
      return JSONResponse(status_code=401,content={"message":"Invalid Username or Password"})
   # verify password against 
   if not password_manager.verifyPassword(user.password,is_user.hashed_password):
      return JSONResponse(status_code=401,content={"message":"Incorrect Password, try again."})
   
   # create access token
   token = createAccessToken({"sub":is_user.username,'user_id':is_user.id})

   # login success return json response as frontend handles the navigations
   response =  JSONResponse(
    status_code=201,
    content={"message": "Login successful"}
   )

   # Save to httOnly cookies
   response.set_cookie(
      key="access_token",
      value=token,
      httponly=True,
      samesite="lax",
      max_age=30*60
      
   )

   return response


# refreshh token POST
@auths_router.post('/refresh')
async def refresh_token(request:Request, db:AsyncSession=Depends(get_db)):
   refresh_token = request.cookies.get("refresh_token")
   if not refresh_token:
      # raise HTTPException(status_code=401,detail="Unauthorized access")
      return RedirectResponse(url="/login",status_code=401)

   # fetch refresh_token from db
   result = await db.execute(select(RefreshToken).where(RefreshToken.refresh_token == refresh_token))
   db_refresh_token = result.scalar_one_or_none()

   if not db_refresh_token:
      return RedirectResponse(url="/login",status_code=401)

   # check if the db token is not revoked and equal to the cookies refresh token
   if db_refresh_token.is_revoked == False:
      if db_refresh_token == refresh_token:
         #  create new access token
         # create new refresh token
         # save both to cookies...
         #  refresh token to db as well
         # is_revoked = True
   
   # If not:
             # terminate all the tokens related to this user
             # redirect to login ... as somebody is using, comporomised token

   
         pass