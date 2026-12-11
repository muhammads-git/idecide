from fastapi import FastAPI,HTTPException,Request,Response,Depends,Form, APIRouter
from app.database import get_db
from fastapi.responses import HTMLResponse,RedirectResponse
from app.models import User,Decision
from sqlalchemy.ext.asyncio import AsyncSession
from app.auths.auth_utility import getCurrentUser
from app.schema import createDecision 
from typing import Annotated
from sqlalchemy.exc import SQLAlchemyError # for raising sqlalchemy errors
from sqlalchemy import select

d_router = APIRouter()




@d_router.get('/decisions')
async def get_decisions(db: AsyncSession = Depends(get_db),current_user=Depends(getCurrentUser)):
    # fetch decision for this user 
   result = await db.execute(select(Decision).where(Decision.user_id == current_user['user_id']))
   user_decisions =result.all()


   pass
@d_router.post('/decisions/new')
async def decide(decision : Annotated[createDecision,Form()],db : AsyncSession = Depends(get_db),current_user=Depends(getCurrentUser)):
   # put in db....
  
   new_decision = Decision(
         user_id=current_user['user_id'],
         title=decision.title,
         decided = decision.decided,
         reason = decision.reason,
         status = decision.status,
         priority = decision.priority,
         category = decision.category
      )
   try:
      db.add(new_decision)
      await db.commit()

   except SQLAlchemyError:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save your decision. Please try again."
            )

   # return
   return RedirectResponse(url='/decisions',status_code=303)


