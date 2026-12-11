from pydantic import BaseModel,EmailStr,Field
from app.models import DecisionCategory,DecisionPriority,DecisionStatus

class UserRegister(BaseModel):
    profile_name: str = Field(max_length=55)
    username: str = Field(max_length=55)
    email: EmailStr = Field(max_length=55)
    password: str

class UserLogin(BaseModel):
    username : str  = Field(max_length=55)
    password : str 

############## Decision schemaaa ####################
class createDecision(BaseModel):
    title : str = Field(max_length=155)
    decided : str = Field(max_length=155)
    reason : str = Field(max_length=255)
    status : DecisionStatus  # use enum class directly as type hints pydantic will validate against our enum classes attributes
    category : DecisionCategory
    priority : DecisionPriority



    