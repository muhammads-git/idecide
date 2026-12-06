from pwdlib import PasswordHash
from fastapi import Request,Depends
from app.auths.jwt import decodeAccessToken
from jose import JWTError
from fastapi import HTTPException, status

class PasswordManger():
   def __init__(self):
      self.password_hash = PasswordHash.recommended()

   def hashPassword(self,plain_password : str):
      return self.password_hash.hash(plain_password)


   def verifyPassword(self,plain_password , hashed_password):
      return self.password_hash.verify(plain_password,hashed_password)


# get the cookies from browser 
def getCookie(request:Request):
   try:
      return request.cookies.get("access_token")
   except Exception as e:
      return {'message':str(e)}


# authenticate the user...
def getCurrentUser(cookie=Depends(getCookie)):
    if not cookie:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )

    payload = decodeAccessToken(cookie)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    return payload