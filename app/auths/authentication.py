from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse,HTMLResponse
from app.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.schema import UserLogin,UserRegister
from app.models import User, Decision
from app.auths.auth_utility import PasswordManger
from fastapi.templating import Jinja2Templates
import os
from pathlib import Path



auths_router = APIRouter()

# find the root then go to templates...
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=BASE_DIR / "templates")

@auths_router.post('/register')
async def register(request: Request, user : UserRegister, db : AsyncSession = Depends(get_db)):
   # hash the pass then save to db...
   hashed_password = PasswordManger.hashPassword(user.password)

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
   return RedirectResponse(url='/login',status_code=303)




@auths_router.post('/login')
async def login(request:Request, user: UserLogin, db : AsyncSession = Depends(get_db)):
   """
      get the username and password..
      verify password...
      issue accesstoken....{ understand the flow,,, issue,save to browser only httOnly cookies}
      login successful...
   """
   return templates.TemplateResponse(request=request, name="dashboard.html")