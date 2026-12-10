from fastapi import FastAPI,HTTPException,Request,Response,Depends,Form
from app.database import get_db
from app.models import User,Decision
from sqlalchemy.ext.asyncio import AsyncSession
from app.auths.auth_utility import getCurrentUser

app = FastAPI()



@app.post('/decision')
async def decide(db : AsyncSession = Depends(get_db),current_user=Depends(getCurrentUser)):
   pass
