from app.database import Base
from sqlalchemy import String,Text,Integer,DateTime,ForeignKey,Boolean,UUID,Enum
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Mapped, mapped_column
import uuid
import enum



class DecisionPriority(enum.Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"

class DecisionStatus(enum.Enum):
    DRAFT = "Draft"
    ACTIVE = "Active"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"

class DecisionCategory(enum.Enum):
    PERSONAL = "Personal"
    CAREER = "Career"
    EDUCATION = "Education"
    FINANCIAL = "Financial"
    BUSINESS = "Business"
    OTHER = "Other"


class User(Base):
   __tablename__ = "users"

   id: Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True)
   profile_name: Mapped[str] = mapped_column(String(55),nullable=False)
   username: Mapped[str] = mapped_column(String(55),nullable=False,unique=True)
   email:Mapped[str] = mapped_column(String(55),nullable=False,unique=True)
   hashed_password: Mapped[str] = mapped_column(String(255),nullable=False)
   created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))



class Decision(Base):
    __tablename__ = "decisions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    title: Mapped[str] = mapped_column(String(155), nullable=False)

    reason: Mapped[str] = mapped_column(Text, nullable=False)
    
    decided: Mapped[str] = mapped_column(Text, nullable=False)

    category: Mapped[DecisionCategory] = mapped_column(
        Enum(DecisionCategory),
        default=DecisionCategory.OTHER,
        nullable=False
    )

    priority: Mapped[DecisionPriority] = mapped_column(
        Enum(DecisionPriority),
        default=DecisionPriority.MEDIUM,
        nullable=False
    )

    status: Mapped[DecisionStatus] = mapped_column(
        Enum(DecisionStatus),
        default=DecisionStatus.DRAFT,
        nullable=False
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

class RefreshToken(Base):
   __tablename__ = "refresh_tokens"

   id: Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True)
   user_id : Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), nullable=False) # fk 
   family_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),default=uuid.uuid4, nullable=False)
   refresh_token : Mapped[str] = mapped_column(String(64),nullable=False)# hashed token is saved here
   is_revoked : Mapped[bool] = mapped_column(Boolean, default=False) 
   created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda: datetime.now(timezone.utc))
   expire_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda: datetime.now(timezone.utc) + timedelta(days=7))