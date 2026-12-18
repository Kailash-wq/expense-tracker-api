from pydantic import BaseModel,Field,EmailStr
from datetime import date as Date

class Expense(BaseModel):
    title:str
    amount:float
    category:str
    description:str
    date:Date = Field(default_factory = Date.today)


class UserCreate(BaseModel):
    username:str
    email:EmailStr
    password:str = Field(min_length=8)


