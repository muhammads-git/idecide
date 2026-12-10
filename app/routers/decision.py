from fastapi import FastAPI,HTTPException,Request,Response,Depends,Form, APIRouter
from app.database import get_db
from app.models import User,Decision
from sqlalchemy.ext.asyncio import AsyncSession
from app.auths.auth_utility import getCurrentUser
from app.schema import createDecision 
from typing import Annotated


d_router = APIRouter()

@d_router.post('/decisions/new')
async def decide(decision = Annotated[createDecision,Form()],db : AsyncSession = Depends(get_db),current_user=Depends(getCurrentUser)):
   return {'title':decision.title,'reason':decision.reason,'decide':decision.decide}