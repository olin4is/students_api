from pydantic import BaseModel, EmailStr
from typing import List, Optional

class Student(BaseModel):
    student_id: int
    first_name: str
    last_name: str
    date_of_birth: str
    email: str
    phone_number: str
    course: int

class StudentCreate(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: str
    email: str
    phone_number: str
    course: int

class StudentUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    course: Optional[int] = None