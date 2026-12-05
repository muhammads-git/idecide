from fastapi import APIRouter, Depends
from fastapi.responses import RedirectResponse
from app.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.schema import UserLogin,UserRegister

auths_router = APIRouter()




@auths_router.post('/register')
async def register(user : UserRegister, db : AsyncSession = Depends(get_db)):
   # hash the pass then save to db...

   password = user.password
   # hash the password
   




@auths_router.post('/login')
async def login(user: UserLogin, db : AsyncSession = Depends(get_db)):
   pass