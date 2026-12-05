from app.database import Base
from sqlalchemy import String,Text,Integer,DateTime,ForeignKey
from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column


class User(Base):
   __tablename__ = "users"

   id: Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True)
   profile_name: Mapped[str] = mapped_column(String(55),nullable=False)
   username: Mapped[str] = mapped_column(String(55),nullable=False,unique=True)
   email:Mapped[str] = mapped_column(String(255),nullable=False,unique=True)
   hashed_password: Mapped[str] = mapped_column(String(255),nullable=False)
   created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))


class Decision(Base):
   __tablename__ = "decisions"

   id: Mapped[int] = mapped_column(Integer, primary_key=True,autoincrement=True)
   title : Mapped[str]= mapped_column(String(155),nullable=False)
   reason : Mapped[str] = mapped_column(Text, nullable=False)
   decided : Mapped[str] = mapped_column(Text, nullable=False)
   user_id : Mapped[int] = mapped_column(Integer, ForeignKey("users.id"),nullable=False)
   created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda: datetime.now(timezone.utc)) 
