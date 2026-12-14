from jose import jwt,JWTError
from datetime import datetime,timedelta,timezone
from dotenv import load_dotenv
import os
from fastapi import HTTPException

load_dotenv()


# get the things from .env
ACCESS_TOKEN_EXPIRY=os.getenv('ACCESS_TOKEN_EXPIRY')
JWT_ALGORITHM=os.getenv('JWT_ALGORITHM')
SECRET_KEY=os.getenv('SECRET_KEY')


def createAccessToken(data:dict, expire:timedelta=None):
   payload =  data.copy()

   try:
      if not expire:
         expire = datetime.now(timezone.utc) + timedelta(minutes=int(ACCESS_TOKEN_EXPIRY))

      payload.update({'exp':expire})

      encoded_token = jwt.encode(payload,SECRET_KEY,algorithm=JWT_ALGORITHM)
      print(f"ENCODED TOKEN: {encoded_token}")

      return encoded_token
   except JWTError:
      return None


def decodeAccessToken(token: str):
    try:
       payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])    
       return payload
    except JWTError:
       return None

   

# def createRefreshToken(data:dict):
#    payload = data.copy()
#    try:
#       refresh_token = jwt.encode(payload,SECRET_KEY,algorithm=[JWT_ALGORITHM])
#       return refresh_token

#    except JWTError:
#       return None

    
