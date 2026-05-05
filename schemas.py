from pydantic import BaseModel

class EventCreate(BaseModel):
    title: str
    description: str
    date: str
    category: str

class Event(EventCreate):
    id: int

    class Config:
        from_attributes = True
        
class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str