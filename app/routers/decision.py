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
from fastapi.templating import Jinja2Templates
from pathlib import Path


d_router = APIRouter()

# find the root then go to templates...
BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=BASE_DIR / "templates")



@d_router.get('/decisions')
async def get_decisions(request: Request,db: AsyncSession = Depends(get_db),current_user=Depends(getCurrentUser)):
    result = await db.execute(
        select(Decision).where(
            Decision.user_id == current_user['user_id']
        )
    )

    decisions = result.scalars().all()

    return templates.TemplateResponse(
        name='dashboard.html',
        request=request,
        context={
            'decisions': decisions,
            'current_user': current_user,
            'query': '',
            'error': None,
            'message': None
        }
    )


@d_router.post('/decisions/new')
async def decide(request: Request, decision : Annotated[createDecision,Form()],db : AsyncSession = Depends(get_db),current_user=Depends(getCurrentUser)):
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
      #  fetch all the decision from db related to this users..
        result = await db.execute(select(Decision).where(Decision.user_id==current_user['user_id']))
        decisions = result.all()
        return templates.TemplateResponse(name='dashboard.html',request=request,context={
            'decisions':decisions,
            'current_user':current_user,
            'query':'',
            'form_data':decision,
            'error':'Unable to save your decision. Please try again.'
         },status_code=500)

   # return
   return RedirectResponse(url='/decisions',status_code=303)



@d_router.post('/decisions/{decision_id}/update')
def update_decision(request:Request,decision_id:int, decision : Annotated[createDecision,Form()],db:AsyncSession=Depends(get_db),current_user= Depends(getCurrentUser)):
   # enforce the ownership
   pass