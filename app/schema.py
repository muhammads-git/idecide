from pydantic import BaseModel,EmailStr




class UserRegister(BaseModel):
    profile_name: str
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    username : str
    password : str


# class NewDecision(BaseModel):
#     title : str
#     reason : str


    