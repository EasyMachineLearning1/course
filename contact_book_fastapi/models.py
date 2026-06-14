from pydantic import BaseModel

class ContactCreate(BaseModel):
    name: str
    phone: str
    email: str
    category: str = "Личное"

class ContactUpdate(BaseModel):
    name: str
    phone: str
    email: str
    category: str

