from fastapi import FastAPI, HTTPException
from typing import List, Optional
import json
import os
from models import Student, StudentCreate, StudentUpdate

app = FastAPI()

JSON_FILE = "students.json"

def read_students_from_file() -> List[Student]:
    if not os.path.exists(JSON_FILE):
        return []
    
    try:
        with open(JSON_FILE, 'r', encoding='utf-8') as file:
            data = json.load(file)
            return [Student(**student) for student in data]
    except (json.JSONDecodeError, KeyError, ValueError):
        return []

def write_students_to_file(students: List[Student]):
    with open(JSON_FILE, 'w', encoding='utf-8') as file:
        json.dump([student.dict() for student in students], file, 
                 indent=2, ensure_ascii=False)

def get_next_student_id() -> int:
    students = read_students_from_file()
    if not students:
        return 1
    return max(student.student_id for student in students) + 1

@app.get("/")
async def root():
    return {"message": "Hello world"}

#Создание нового студента
@app.post("/students/", response_model=Student, status_code=201)
async def create_student(student: StudentCreate):
    students = read_students_from_file()
    
    new_student = Student(
        student_id=get_next_student_id(),
        **student.dict()
    )
    
    students.append(new_student)
    write_students_to_file(students)
    
    return new_student

#Получение всех студентов
@app.get("/students/", response_model=List[Student])
async def get_all_students(course: Optional[int] = None):
    students = read_students_from_file()
    
    if course is not None:
        students = [s for s in students if s.course == course]
    
    return students

#Получение студента по ID
@app.get("/students/{student_id}", response_model=Student)
async def get_student(student_id: int):
    students = read_students_from_file()
    
    for student in students:
        if student.student_id == student_id:
            return student
    
    raise HTTPException(status_code=404, detail="Student not found")

#Полное обновление студента
@app.put("/students/{student_id}", response_model=Student)
async def update_student(student_id: int, student_update: StudentUpdate):
    students = read_students_from_file()
    
    for i, student in enumerate(students):
        if student.student_id == student_id:
            update_data = student_update.dict(exclude_unset=True)
            
            updated_student = student.copy(update=update_data)
            students[i] = updated_student
            write_students_to_file(students)
            
            return updated_student
    
    raise HTTPException(status_code=404, detail="Student not found")

#Частичное обновление студента
@app.patch("/students/{student_id}", response_model=Student)
async def patch_student(student_id: int, student_update: StudentUpdate):
    students = read_students_from_file()
    
    for i, student in enumerate(students):
        if student.student_id == student_id:
            update_data = student_update.dict(exclude_unset=True)
            
            if not update_data:
                raise HTTPException(status_code=400, detail="No fields to update")
            
            updated_student = student.copy(update=update_data)
            students[i] = updated_student
            write_students_to_file(students)
            
            return updated_student
    
    raise HTTPException(status_code=404, detail="Student not found")

#Удаление студента
@app.delete("/students/{student_id}")
async def delete_student(student_id: int):
    students = read_students_from_file()
    
    for i, student in enumerate(students):
        if student.student_id == student_id:
            deleted_student = students.pop(i)
            write_students_to_file(students)
            return {
                "message": "Student deleted successfully",
                "deleted_student": deleted_student.dict()
            }
    
    raise HTTPException(status_code=404, detail="Student not found")
