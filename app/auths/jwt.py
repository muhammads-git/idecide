from jose import jwt,JWTError
from datetime import datetime,timedelta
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

   if not expire:
     expire = datetime.now + timedelta(minutes=ACCESS_TOKEN_EXPIRY)

   payload.update({'exp':expire})

   encoded_token = jwt.encode(payload,SECRET_KEY,algorithm=JWT_ALGORITHM)
   print(f"ENCODED TOKEN: {encoded_token}")

   return encoded_token


   
def decodeAccessToken(token: str):
    try:
       payload = jwt.decode(token, SECRET_KEY, algorithms=JWT_ALGORITHM)
       username: str = payload.get('sub')
       return username
    except JWTError:
       return None
    
    
