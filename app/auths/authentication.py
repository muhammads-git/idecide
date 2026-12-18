from fastapi import APIRouter, Depends, Request,Response,Form
from fastapi.responses import RedirectResponse,HTMLResponse,JSONResponse
from app.database import get_db
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select,update
from app.schema import UserLogin,UserRegister
from app.models import User, Decision,RefreshToken
from app.auths.auth_utility import PasswordManger
from fastapi.templating import Jinja2Templates
from app.database import get_db
import os
from pathlib import Path
from app.auths.jwt import createAccessToken
from app.auths.auth_utility import generateRefreshToken,hashRefreshToken
from datetime import datetime, timezone
from pydantic import Field
from typing import Annotated
from app.auths.auth_utility import getCurrentUser
from sqlalchemy.exc import SQLAlchemyError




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
   access_token = createAccessToken({"sub":is_user.username,"user_id":is_user.id})
   # gen random refresh token
   refresh_token = generateRefreshToken()
   # print(refresh_token)


   # login success return json response as frontend handles the navigations
   response =  JSONResponse(
    status_code=200,
    content={"message": "Login successful"}
   )

   # Save access to httOnly cookies
   response.set_cookie(
      key="access_token",
      value=access_token,
      httponly=True,
      samesite="lax",
      max_age=30*60
      
   )

   # Save refresh token to httpOnly cookies
   response.set_cookie(
      key="refresh_token",
      value=refresh_token,
      httponly=True,
      samesite="lax",
      path='/',
      max_age=7 * 24 * 60 * 60
   )

   # hash teh refresh token and save to db
   hashed_ref_token = hashRefreshToken(refresh_token)

   # save refresh token to db 
   new_refresh_token = RefreshToken(
      user_id=is_user.id,
      refresh_token=hashed_ref_token
   )
   db.add(new_refresh_token)
   await db.commit()

   print(f'User: {user.username} just joined the app.')
   return response


def auth_cookie_removal(response:Response):
   response.delete_cookie(
      key="access_token",
      path="/",
      httponly=False,
      samesite="lax"
   )

   response.delete_cookie(
      key="refresh_token",
      path="/",
      httponly=False,
      samesite="lax"
      )
   return response

# sign out

@auths_router.post("/logout")
async def logout(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    response = RedirectResponse(
        url="/login",
        status_code=303
    )

    refresh_token = request.cookies.get("refresh_token")

    if refresh_token:
        try:
            result = await db.execute(
                select(RefreshToken).where(
                    RefreshToken.refresh_token == hashRefreshToken(refresh_token)
                )
            )

            db_refresh_token = result.scalar_one_or_none()

            if db_refresh_token:
                family_id = db_refresh_token.family_id

                await db.execute(
                    update(RefreshToken)
                    .where(
                        RefreshToken.family_id == family_id,
                        RefreshToken.is_revoked == False
                    )
                    .values(is_revoked=True)
                )

                await db.commit()

        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Server issue, try again later."
            )

    return auth_cookie_removal(response)





# # refreshh token POST
# @auths_router.post('/refresh')
# async def refresh_token(request:Request,response : Response, db:AsyncSession=Depends(get_db)):
#    refresh_token = request.cookies.get("refresh_token")
#    if not refresh_token:
#       # raise HTTPException(status_code=401,detail="Unauthorized access")
#       return JSONResponse(status_code=401,content={
#          'message':'Session expired.'
#       })

#    # hash the cookie token then find the one in db
#    # as we are storing the hashed refresh token rather than
#    # random generated.....
#    hashed_ref_token = hashRefreshToken(refresh_token)

#    # fetch refresh_token from db
#    result = await db.execute(select(RefreshToken).where(RefreshToken.refresh_token == hashed_ref_token))
#    db_refresh_token = result.scalar_one_or_none()

#    if not db_refresh_token:
#       return JSONResponse(status_code=401,content={
#          'message':'Invalid Token.'
#       })

#    # check expiry
#    # time_now = datetime.now(timezone.utc)
#    if datetime.now(timezone.utc) > db_refresh_token.expire_at:
#       return JSONResponse(status_code=401,content={
#          'message':'Token is expired.'
#       })
   
#    # check if the db token is not revoked and equal to the cookies refresh token
#    if not db_refresh_token.is_revoked:
#          # get username for access token payload
#          user_id = db_refresh_token.user_id
#          # fetch this user username from db
#          result = await db.execute(select(User).where(User.id == user_id))
#          user = result.scalar_one_or_none()

#          ######## save the response before filling response object with cookies
#          response =  JSONResponse(
#          status_code=201,
#          content={"message": "Token rotation successful."}
#             )  
#          # create new access token
#          access_token = createAccessToken({'sub':user.username,'user_id':user.id})
#          # create new refresh token
#          refresh_token = generateRefreshToken()
         
#          # rotates the tokenss
#           # Save access to httOnly cookies
#          response.set_cookie(
#             key="access_token",
#             value=access_token,
#             httponly=True,
#             samesite="lax",
#             max_age=30*60
            
#          )

#          # Save refresh token to httpOnly cookies
#          response.set_cookie(
#             key="refresh_token",
#             value=refresh_token,
#             httponly=True,
#             samesite="lax",
#             path='/',
#             max_age=7 * 24 * 60 * 60
#          )
#          # revoke the old refresh token 
#          db_refresh_token.is_revoked = True

#          # hash the refresh token and save to db
#          hashed_ref_token = hashRefreshToken(refresh_token)
#          new_refresh_token = RefreshToken(
#             user_id=user.id,
#             family_id = db_refresh_token.family_id,
#             refresh_token=hashed_ref_token
#          )
#          # add 
#          db.add(new_refresh_token)

   
#    else:
#       # if the refresh token is revoked already terminate the whole token family
#       family_id = db_refresh_token.family_id
#       await db.execute(update(RefreshToken).where(RefreshToken.family_id == family_id).values(is_revoked=True))
#       response = JSONResponse(status_code=401,content={'message':'Unauthorized access.'})

#    try:

#       await db.commit()
#    except Exception as e:
#       await db.rollback()
#       raise

#    return response


