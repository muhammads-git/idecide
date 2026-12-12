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
from zoneinfo import ZoneInfo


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

    ##### timezone conversion
    pakistan_tz = ZoneInfo("Asia/Karachi")
    for decision in decisions:
        if decision.created_at:
            decision.created_at = decision.created_at.astimezone(pakistan_tz)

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
        decisions = result.scalars.all()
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
async def update_decision(
    decision_id: int,
    decision: Annotated[createDecision, Form()],
    db: AsyncSession = Depends(get_db),
    current_user = Depends(getCurrentUser)
):
    result = await db.execute(
        select(Decision).where(
            Decision.id == decision_id,
            Decision.user_id == current_user['user_id']
        )
    )

    existing_decision = result.scalar_one_or_none()

    if existing_decision is None:
        raise HTTPException(status_code=404, detail="Decision not found")

    try:
        existing_decision.title = decision.title
        existing_decision.reason = decision.reason
        existing_decision.decided = decision.decided
        existing_decision.category = decision.category
        existing_decision.priority = decision.priority
        existing_decision.status = decision.status

        await db.commit()

    except SQLAlchemyError:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update decision"
        )

    return RedirectResponse(
        url="/decisions",
        status_code=303
    )


@d_router.post('/decisions/{decision_id}/delete')
async def delete_decision(decision_id:int,request:Request, db:AsyncSession=Depends(get_db),current_user=Depends(getCurrentUser)):
    # 
    result = await db.execute(select(Decision).where(
        Decision.id == decision_id, 
        Decision.user_id == current_user['user_id']))
    decision = result.scalar_one_or_none()

    if not decision:
        raise HTTPException(status_code=404, detail="Decision not found")

    try:
        await db.delete(decision) # 
        await db.commit()

    except SQLAlchemyError:
        await db.rollback()
        raise HTTPException(status_code=500,detail='Failed to delete decision, try again later.')

    # return the redirect response..
    return RedirectResponse(url='/decisions',status_code=303)

