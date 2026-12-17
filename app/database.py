from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from dotenv import load_dotenv
import os
from sqlalchemy.orm import DeclarativeBase

# call the load dotenv()
load_dotenv(override=True)

# create engine
async_engine = create_async_engine(os.getenv('DATABASE_URL'))
print("ENGINE TYPE: ",type(async_engine))

# create a sessions factory using async_sessionmaker
AsyncSessionLocal = async_sessionmaker(bind=async_engine,class_=AsyncSession,expire_on_commit=False)

# declarative base classs
class Base(DeclarativeBase):
   pass

# get db method to get a single db session // for dependencyyyyy
async def get_db():
   async with AsyncSessionLocal() as db:
      yield db